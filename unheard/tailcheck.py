"""Catch and repair silently cut transcripts, using only the audio (no reference text).

Tail echo: transcribe the last few seconds on their own; those words should appear at the end of the
full transcript. Repair: cut the audio at its quietest points into short pieces and transcribe each.

    python -m unheard.tailcheck          # call the service, then score
    python -m unheard.tailcheck --score  # score saved calls only

The threshold is chosen on one half of the sentences and scored on the other half.
"""
import argparse
import hashlib
import io
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

from .transcript import warnings
from .voices import ROOT, audio, distance, items, norm, transcribe

MODEL, HOST = "openai/whisper-large-v3", "together"
TAIL_SECONDS, PIECE_SECONDS = 4.0, 6.0
SAVED = ROOT / "results/tailcheck.json"


def wav_bytes(samples, rate):
    out = io.BytesIO()
    sf.write(out, samples, rate, format="WAV", subtype="PCM_16")
    return out.getvalue()


def pieces(samples, rate, longest=PIECE_SECONDS):
    """Split at the quietest 100 ms in the second half of each window, so words are not cut."""
    step, out = int(rate * 0.1), []
    while len(samples) > longest * rate:
        lo, hi = int(longest * rate * 0.5), int(longest * rate)
        cut = min(range(lo, hi - step, step), key=lambda i: float(np.mean(samples[i:i + step] ** 2))) + step // 2
        out.append(samples[:cut])
        samples = samples[cut:]
    return out + [samples]


def echo_error(full, tail):
    """0 = the tail's words are at the end of the full transcript, 1 = they are not there at all."""
    want, have = norm(tail)[-20:], norm(full)[-45:]
    if not want:
        return 0.0
    n = len(want)
    return min(distance(want, have[i:i + n]) for i in range(max(1, len(have) - n + 1))) / n


def call(item):
    wav, _ = audio(item)
    samples, rate = sf.read(io.BytesIO(wav))
    tail = transcribe(MODEL, wav_bytes(samples[-int(TAIL_SECONDS * rate):], rate), HOST)
    parts = [transcribe(MODEL, wav_bytes(p, rate), HOST) for p in pieces(samples, rate)]
    return {"id": item["id"], "tail": tail.strip(), "repaired": " ".join(p.strip() for p in parts),
            "calls": 1 + len(parts)}


def rows():
    full = {r["id"]: r for r in json.loads((ROOT / "results" / f"voices-{MODEL.replace('/', '-')}-{HOST}.json")
                                            .read_text(encoding="utf-8"))}
    extra = json.loads(SAVED.read_text(encoding="utf-8"))
    out = []
    for e in extra:
        r = full[e["id"]]
        ref = norm(r["text"])
        label = True if r["cut"] else False if r["kept"] >= 0.95 and echo_error(r["heard"], r["text"]) <= 0.5 else None
        out.append({**r, **e, "label": label, "echo": echo_error(r["heard"], e["tail"]),
                    "rate": len(r["heard"]) / r["seconds"],
                    "test": hashlib.sha256(ref.encode()).digest()[0] % 2 == 1,
                    "repaired_cut": len(norm(e["repaired"])) < 0.85 * len(ref)
                    and echo_error(e["repaired"], r["text"]) > 0.5,
                    "repaired_cer": distance(ref, norm(e["repaired"])) / max(1, len(ref))})
    return out


def best(dev, flag, choices):
    """The setting with the best balance of catches and false alarms on the tuning half."""
    pos = [r for r in dev if r["label"] is True]
    neg = [r for r in dev if r["label"] is False]
    return max(choices, key=lambda t: np.mean([flag(r, t) for r in pos]) - np.mean([flag(r, t) for r in neg]))


def score():
    data = rows()
    dev = [r for r in data if not r["test"]]
    test = [r for r in data if r["test"]]
    grid = [i / 20 for i in range(1, 20)]
    t_echo = best(dev, lambda r, t: r["echo"] > t, grid)
    t_rate = best(dev, lambda r, t: r["rate"] < t, [i / 2 for i in range(10, 40)])
    checks = {
        "ends without punctuation (old check)": lambda r: bool(warnings(r["heard"])),
        "ends in a broken character": lambda r: r["heard"].rstrip().endswith("\ufffd"),
        f"under {t_rate} characters per second": lambda r: r["rate"] < t_rate,
        f"tail echo error over {t_echo}": lambda r: r["echo"] > t_echo,
        "tail echo OR broken character": lambda r: r["echo"] > t_echo or r["heard"].rstrip().endswith("\ufffd"),
    }
    pos = [r for r in test if r["label"] is True]
    neg = [r for r in test if r["label"] is False]
    unclear = [r for r in test if r["label"] is None]
    lines = ["# Catching and repairing cut transcripts", "",
             f"Whisper large v3 on the Together host, FLEURS Telugu. Settings chosen on {len(dev)} items, "
             f"scored on the other {len(test)} (no sentence in both).", "",
             f"| Check (needs no reference text) | Cut transcripts caught | Good ones wrongly flagged | "
             f"Unclear ones flagged |", "|---|---|---|---|"]
    for name, f in checks.items():
        lines.append(f"| {name} | {sum(map(f, pos))} of {len(pos)} | {sum(map(f, neg))} of {len(neg)} | "
                     f"{sum(map(f, unclear))} of {len(unclear)} |")
    lines += ["", "## Repair: transcribe short pieces split at pauses (same held-out half)", "",
              "| | Lost the end | Median character error |", "|---|---|---|",
              f"| Whole recording | {sum(r['cut'] for r in test)} of {len(test)} | "
              f"{np.median([r['cer'] for r in test]):.0%} |",
              f"| Short pieces | {sum(r['repaired_cut'] for r in test)} of {len(test)} | "
              f"{np.median([r['repaired_cer'] for r in test]):.0%} |", "",
              "Cut = under 85% of the reference length and the ending absent. Good = at least 95% and the "
              "ending present. The rest are unclear. The tail check costs one extra short request.", ""]
    text = "\n".join(lines)
    (ROOT / "results/tailcheck.md").write_text(text, encoding="utf-8")
    print(text)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--score", action="store_true")
    if not p.parse_args().score:
        done = {r["id"]: r for r in json.loads(SAVED.read_text(encoding="utf-8"))} if SAVED.exists() else {}
        todo = [i for i in items() if i["id"] not in done]
        with ThreadPoolExecutor(4) as pool:
            for n, row in enumerate(pool.map(call, todo), 1):
                done[row["id"]] = row
                if n % 20 == 0 or n == len(todo):
                    SAVED.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
                    print(n, "of", len(todo), flush=True)
    score()


if __name__ == "__main__":
    main()
