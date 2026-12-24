"""Speech-to-text on REAL Telugu recordings (Google FLEURS te_in dev, CC BY 4.0).

    python -m unheard.voices --model openai/whisper-large-v3

"single" = one recorded sentence. "joined" = three recordings of the same gender stitched with a short
pause, to make a longer utterance (our construction, not a natural one).
"""
import argparse
import base64
import csv
import io
import json
import os
import re
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/real/fleurs"


def clips():
    rows = list(csv.reader((DATA / "dev.tsv").open(encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    return [{"file": r[1], "text": r[2], "gender": r[6]} for r in rows if (DATA / "dev" / r[1]).exists()]


def items():
    single = [{"id": c["file"], "kind": "single", "files": [c["file"]], "text": c["text"]} for c in clips()]
    joined = []
    for gender in ("MALE", "FEMALE"):
        pool, seen = [], set()
        for c in clips():  # three different sentences
            if c["gender"] == gender and c["text"] not in seen:
                seen.add(c["text"])
                pool.append(c)
        for i in range(0, min(len(pool), 60) - 2, 3):
            three = pool[i:i + 3]
            joined.append({"id": f"joined-{gender.lower()}-{i // 3}", "kind": "joined",
                           "files": [c["file"] for c in three], "text": " ".join(c["text"] for c in three)})
    return single + joined


def audio(item):
    parts, rate = [], None
    for name in item["files"]:
        data, rate = sf.read(DATA / "dev" / name)
        parts += [data, np.zeros(int(rate * 0.4))]
    out = io.BytesIO()
    sf.write(out, np.concatenate(parts[:-1]), rate, format="WAV", subtype="PCM_16")
    return out.getvalue(), sum(map(len, parts[:-1])) / rate


def transcribe(model, wav, provider="deepinfra", language="te", attempts=5):
    body = {"model": model, "language": language,
            "input_audio": {"data": base64.b64encode(wav).decode(), "format": "wav"}}
    if model.startswith("openai/whisper"):
        body["provider"] = {"only": [provider]}  # one fixed provider, so runs can be repeated
    req = urllib.request.Request("https://openrouter.ai/api/v1/audio/transcriptions", json.dumps(body).encode(),
                                 {"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
                                  "Content-Type": "application/json"})
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)["text"]
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503) or attempt == attempts - 1:
                raise SystemExit(f"{model}: HTTP {e.code} {e.read(300).decode(errors='replace')}")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if attempt == attempts - 1:
                raise SystemExit(f"{model}: {e}")
        time.sleep(10 * (attempt + 1))


def norm(text):
    return re.sub(r"[\W_]+", "", text.lower().replace("\u200c", ""), flags=0) if text.isascii() else \
        "".join(ch for ch in text.lower() if ch.isalnum() or "\u0900" <= ch <= "\u0963" or "\u0971" <= ch <= "\u0d7f")


def distance(a, b):
    previous = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (x != y)))
        previous = row
    return previous[-1]


def measure(reference, heard):
    """Length kept, character error rate, and whether the END of the speech is missing."""
    ref, hyp = norm(reference), norm(heard)
    tail = ref[-20:]  # best match of the last 20 characters anywhere in the last 40 heard
    end = hyp[-40:]
    tail_error = min((distance(tail, end[i:i + len(tail)]) for i in range(max(1, len(end) - len(tail) + 1))),
                     default=len(tail)) / max(1, len(tail))
    kept = len(hyp) / max(1, len(ref))
    return {"kept": kept, "cer": distance(ref, hyp) / max(1, len(ref)), "cut": kept < 0.85 and tail_error > 0.5}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="openai/whisper-large-v3")
    p.add_argument("--provider", default="deepinfra", help="Whisper host")
    a = p.parse_args()
    name = a.model + (f"-{a.provider}" if "whisper" in a.model else "")
    saved = ROOT / "results" / ("voices-" + name.replace("/", "-").replace(":", "-") + ".json")
    done = {r["id"]: r for r in json.loads(saved.read_text(encoding="utf-8"))} if saved.exists() else {}

    def one(item):
        wav, seconds = audio(item)
        heard = re.sub(r"<\|[^|]*\|>|\[[a-z ]+\]", "", transcribe(a.model, wav, a.provider)).strip()  # drop speaker/noise tags
        return {**item, "seconds": seconds, "heard": heard, **measure(item["text"], heard)}

    todo = [i for i in items() if i["id"] not in done]
    with ThreadPoolExecutor(4) as pool:
        for n, row in enumerate(pool.map(one, todo), 1):
            done[row["id"]] = row
            if n % 20 == 0 or n == len(todo):
                saved.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
                print(n, "of", len(todo), flush=True)
    for kind in ("single", "joined"):
        rows = [r for r in done.values() if r["kind"] == kind]
        print(f"{name} {kind}: {sum(r['cut'] for r in rows)} of {len(rows)} lost the end; "
              f"median kept {np.median([r['kept'] for r in rows]):.0%}; median CER "
              f"{np.median([r['cer'] for r in rows]):.0%}; median {np.median([r['seconds'] for r in rows]):.1f}s")


if __name__ == "__main__":
    main()
