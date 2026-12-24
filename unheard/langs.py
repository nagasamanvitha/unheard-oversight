"""The Telugu cut-off check, unchanged, on other languages.

    python -m unheard.langs hi ta

Frozen before any Hindi or Tamil audio was sent: tail 4 s, pieces up to 6 s, threshold 0.45, the same
cut/complete rule, and the first 150 recordings by file name. Stops before total spend passes the cap.
"""
import csv
import io
import json
import os
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import soundfile as sf

from . import tailcheck as tc
from .voices import ROOT, distance, norm, transcribe

THRESHOLD, LIMIT, CAP_USD = 0.45, 150, 0.49


def spent():
    q = urllib.request.Request("https://openrouter.ai/api/v1/key",
                               headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"})
    with urllib.request.urlopen(q, timeout=30) as r:
        return json.load(r)["data"]["usage"]


def recordings(lang):
    folder = ROOT / f"data/real/fleurs_{lang}"
    rows = csv.reader((folder / "dev.tsv").open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE)
    have = {r[1]: r[2] for r in rows if (folder / "dev" / r[1]).exists()}
    return [(folder / "dev" / name, name, have[name]) for name in sorted(have)[:LIMIT]]


def one(lang, path, name, text):
    samples, rate = sf.read(path, dtype="float32")

    def hear(x):
        return transcribe(tc.MODEL, tc.wav_bytes(x, rate), tc.HOST, language=lang).strip()

    return {"id": name, "text": text, "seconds": len(samples) / rate, "heard": hear(samples),
            "tail": hear(samples[-int(tc.TAIL_SECONDS * rate):]),
            "repaired": " ".join(hear(p) for p in tc.pieces(samples, rate))}


def cut(heard, ref):
    return len(norm(heard)) < 0.85 * len(norm(ref)) and tc.echo_error(heard, ref) > 0.5


def summary(rows):
    lost = [cut(r["heard"], r["text"]) for r in rows]
    complete = [len(norm(r["heard"])) >= 0.95 * len(norm(r["text"])) and tc.echo_error(r["heard"], r["text"]) <= 0.5
                for r in rows]
    flag = [tc.echo_error(r["heard"], r["tail"]) > THRESHOLD for r in rows]
    return {"recordings": len(rows), "lost": sum(lost), "caught": sum(f and c for f, c in zip(flag, lost)),
            "complete": sum(complete), "false_alarms": sum(f and c for f, c in zip(flag, complete)),
            "unclear": len(rows) - sum(lost) - sum(complete),
            "lost_in_pieces": sum(cut(r["repaired"], r["text"]) for r in rows),
            "median_error": float(np.median([distance(norm(r["text"]), norm(r["heard"])) /
                                             max(1, len(norm(r["text"]))) for r in rows]))}


def main():
    for lang in sys.argv[1:]:
        path = ROOT / f"results/langs-{lang}.json"
        done = {r["id"]: r for r in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
        todo = [x for x in recordings(lang) if x[1] not in done]
        for start in range(0, len(todo), 10):
            if spent() >= CAP_USD:
                print(f"stopped at the spend cap, total ${spent():.3f}", flush=True)
                break
            with ThreadPoolExecutor(4) as pool:
                for row in pool.map(lambda x: one(lang, *x), todo[start:start + 10]):
                    done[row["id"]] = row
            path.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
            print(lang, len(done), "done, total spend", round(spent(), 3), flush=True)
        if done:
            print(lang, json.dumps(summary(list(done.values()))), flush=True)


if __name__ == "__main__":
    main()
