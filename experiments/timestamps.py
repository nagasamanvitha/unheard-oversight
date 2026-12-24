"""Does the service's own metadata catch cut transcripts as well as the tail echo?

Rules fixed before any timestamp result beyond one example recording was seen:
  labels      the same definition as unheard/tailcheck.py, applied to the NEW transcript
  timestamp   flag if (audio length - last segment end) > t
  compression flag if the highest segment compression_ratio > t
  confidence  flag if the lowest segment avg_logprob < t
  tail echo   echo error of the saved tail transcript against the new transcript > t
Every t is chosen on the tuning half (tailcheck's split) and scored on the other half.
"""
import base64, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from unheard import tailcheck as tc  # noqa: E402
from unheard.voices import audio, items, measure  # noqa: E402

SAVED = ROOT / "results/timestamps.json"


def call(item):
    wav, seconds = audio(item)
    body = {"model": tc.MODEL, "language": "te", "provider": {"only": [tc.HOST]}, "response_format": "verbose_json",
            "input_audio": {"data": base64.b64encode(wav).decode(), "format": "wav"}}
    req = urllib.request.Request("https://openrouter.ai/api/v1/audio/transcriptions", json.dumps(body).encode(),
                                 {"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"],
                                  "Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.load(r)
            break
        except Exception:
            if attempt == 4:
                raise
            time.sleep(10 * (attempt + 1))
    return {"id": item["id"], "seconds": seconds, "heard": out["text"].strip(), "segments": out["segments"],
            "cost": out.get("usage", {}).get("cost", 0)}


def score():
    new = {r["id"]: r for r in json.loads(SAVED.read_text(encoding="utf-8"))}
    meta = {i["id"]: i for i in items()}
    old = {r["id"]: r for r in tc.rows()}
    data = []
    for i, r in new.items():
        ref = meta[i]["text"]
        m = measure(ref, r["heard"])
        label = True if m["cut"] else False if m["kept"] >= 0.95 and tc.echo_error(r["heard"], ref) <= 0.5 else None
        segs = r["segments"]
        data.append({"label": label, "test": old[i]["test"], "single": meta[i]["kind"] == "single",
                     "gap": r["seconds"] - (segs[-1].get("end", r["seconds"]) if segs else 0),
                     "comp": max((s.get("compression_ratio", 0) for s in segs), default=0),
                     "logp": min((s.get("avg_logprob", 0) for s in segs), default=-99),
                     "echo": tc.echo_error(r["heard"], old[i]["tail"])})
    rules = {"timestamp gap": ("gap", 1, [x / 4 for x in range(0, 41)]),
             "compression ratio": ("comp", 1, [x / 10 for x in range(10, 61)]),
             "confidence (avg_logprob)": ("logp", -1, [x / 20 for x in range(-30, 1)]),
             "tail echo": ("echo", 1, [x / 20 for x in range(1, 20)])}
    lines = ["# Tail echo against the service's own metadata", "",
             "Whisper large v3, Together host, FLEURS Telugu. Thresholds chosen on the tuning half.", ""]
    for scope, keep in (("All held-out items", lambda r: True), ("Single recordings only", lambda r: r["single"])):
        dev = [r for r in data if keep(r) and not r["test"]]
        test = [r for r in data if keep(r) and r["test"]]
        pos = [r for r in test if r["label"] is True]
        neg = [r for r in test if r["label"] is False]
        lines += [f"## {scope} ({len(test)} scored, {len(dev)} for tuning)", "",
                  "| Check | Threshold | Cut caught | Good wrongly flagged |", "|---|---|---|---|"]
        flags = {}
        for name, (key, sign, grid) in rules.items():
            flag = lambda r, t, k=key, s=sign: s * r[k] > s * t
            t = tc.best(dev, flag, grid)
            flags[name] = [flag(r, t) for r in pos]
            lines.append(f"| {name} | {t} | {sum(flags[name])} of {len(pos)} | {sum(flag(r, t) for r in neg)} of {len(neg)} |")
        a, b = flags["tail echo"], flags["timestamp gap"]
        lines += ["", f"Cut transcripts caught only by tail echo: {sum(x and not y for x, y in zip(a, b))}; "
                      f"only by timestamps: {sum(y and not x for x, y in zip(a, b))}.", ""]
    text = "\n".join(lines)
    (ROOT / "results/timestamps.md").write_text(text, encoding="utf-8")
    print(text)


def main():
    done = {r["id"]: r for r in json.loads(SAVED.read_text(encoding="utf-8"))} if SAVED.exists() else {}
    todo = [i for i in items() if i["id"] not in done]
    with ThreadPoolExecutor(6) as pool:
        for n, row in enumerate(pool.map(call, todo), 1):
            done[row["id"]] = row
            if n % 20 == 0 or n == len(todo):
                SAVED.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
    print("items", len(done), "cost", round(sum(r["cost"] or 0 for r in done.values()), 4))
    score()


if __name__ == "__main__":
    main()
