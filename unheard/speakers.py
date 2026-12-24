"""The Telugu cut-off check, unchanged, on other speakers (OpenSLR 66, female voices, CC BY-SA 4.0).

    python -m unheard.speakers

Settings are the ones frozen for Hindi and Tamil (langs.py). Recordings: the longest ones, taken in turn from
each speaker so that no one dominates. Stops before this run spends more than $0.25.
"""
import csv
import io
import json
import re
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

import soundfile as sf

from . import langs
from .voices import ROOT

FOLDER = ROOT / "data/real/slr66"
SAVED = ROOT / "results/speakers-te.json"
LIMIT, BUDGET = 150, 0.25


# Number words (stems) and digits. Sentences write numbers as words and the service writes digits, so both
# are removed from every text before scoring. Frozen before the fresh recordings were sent.
NUMBERS = re.compile(r"\d[\d,.]*|(?<!\S)(?:సున్న|ఒకటి|ఒక్క|రెండు|మూడు|నాలుగు|అయిదు|ఐదు|ఆరు|ఏడు|ఎనిమిది|తొమ్మిది|పది|పదకొండు|"
                     r"పన్నెండు|పదమూడు|పధ్నాలుగు|పదునాలుగు|పదిహేను|పదునయిదు|పదహారు|పదిహేడు|పధ్ధెనిమిది|పద్దెనిమిది|పంతొమ్మిది|"
                     r"ఇరవై|ముప్పై|నలభై|యాభై|ఏభై|అరవై|డెబ్బై|ఎనభై|తొంభై|వంద|నూట|వెయ్యి|వేల|వేలు|వెలు|లక్ష|కోటి|కోట్ల)\S*")


def without_numbers(row):
    clean = lambda t: " ".join(NUMBERS.sub(" ", t).split())
    return {**row, **{k: clean(row[k]) for k in ("text", "heard", "tail", "repaired")}}


def pick(skip=0):
    """[(path, name, written sentence)]. Only the chosen files are taken out of the archive."""
    index = csv.reader((FOLDER / "line_index_female.tsv").open(encoding="utf-8"), delimiter="\t",
                       quoting=csv.QUOTE_NONE)
    text = {r[0].strip(): r[-1].strip() for r in index}
    by_speaker = {}
    with zipfile.ZipFile(FOLDER / "te_in_female.zip") as z:
        for info in z.infolist():
            name = info.filename.rsplit("/", 1)[-1]
            if name.endswith(".wav") and name[:-4] in text:
                by_speaker.setdefault(name.split("_")[1], []).append((info.file_size, name, info))
        queues = [sorted(v, key=lambda x: (-x[0], x[1])) for _, v in sorted(by_speaker.items())]
        chosen = [q[i] for i in range(max(map(len, queues))) for q in queues if i < len(q)][skip:skip + LIMIT]
        (FOLDER / "wav").mkdir(exist_ok=True)
        for _, name, info in chosen:  # written under our own plain file name, never a path from the archive
            (FOLDER / "wav" / name).write_bytes(z.read(info))
    print(len(by_speaker), "speakers in the set;", len({n.split("_")[1] for _, n, _ in chosen}), "used", flush=True)
    return [(FOLDER / "wav" / n, n, text[n[:-4]]) for _, n, _ in chosen]


def main():
    global SAVED
    fresh = "fresh" in sys.argv
    if fresh:
        SAVED = SAVED.with_name("speakers-te-fresh.json")
    chosen = pick(LIMIT if fresh else 0)
    seconds = [sf.info(str(p)).duration for p, _, _ in chosen]
    print(f"{len(chosen)} recordings, {min(seconds):.1f} to {max(seconds):.1f} s", flush=True)
    done = {r["id"]: r for r in json.loads(SAVED.read_text(encoding="utf-8"))} if SAVED.exists() else {}
    todo = [x for x in chosen if x[1] not in done]
    start_spend = langs.spent()
    for i in range(0, len(todo), 10):
        used = langs.spent() - start_spend
        if used >= BUDGET - 0.03:
            print(f"stopped near the budget, ${used:.3f}", flush=True)
            break
        with ThreadPoolExecutor(4) as pool:
            for row in pool.map(lambda x: langs.one("te", *x), todo[i:i + 10]):
                done[row["id"]] = row
        SAVED.write_text(json.dumps(list(done.values()), ensure_ascii=False, indent=1), encoding="utf-8")
        print(len(done), "done, this run $", round(langs.spent() - start_spend, 3), flush=True)
    print("as written", json.dumps(langs.summary(list(done.values()))))
    print("numbers removed", json.dumps(langs.summary([without_numbers(r) for r in done.values()])))


if __name__ == "__main__":
    main()
