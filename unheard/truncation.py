"""Re-analyse the saved Telugu speech-to-text run.   python -m unheard.truncation

Reads data/unheard_cache.json and data/cases.json. No model is called.
"""
import json
from pathlib import Path

from .transcript import warnings

ROOT = Path(__file__).resolve().parent.parent


def analyse():
    cache = json.loads((ROOT / "data/unheard_cache.json").read_text(encoding="utf-8"))
    cases = json.loads((ROOT / "data/cases.json").read_text(encoding="utf-8"))
    rows = []
    for key, heard in cache.items():
        if not key.startswith("stt/"):
            continue
        clip = key[4:]
        said = cases[int(clip[:2]) - 1][0]
        ratio = len(heard.strip()) / len(said)
        rows.append({"clip": clip, "speed": "fast+noise" if "fast_noisy" in clip else "normal",
                     "ratio": ratio, "truncated": ratio < 0.85, "flagged": bool(warnings(heard)),
                     "privacy_in_transcript": cache.get("stt_judge/" + clip, [None] * 4)[3]})
    return rows


def main():
    rows = analyse()
    lines = ["# Silent truncation in Telugu speech-to-text", "",
             "STT: whisper-large-v3 on Groq. Speech: computer-generated (edge-tts). Invented complaints.",
             "Truncated = transcript under 85% of the spoken text's length.", "",
             "| Clips | Truncated | Privacy request judged missing from transcript |", "|---|---|---|"]
    for speed in ("normal", "fast+noise"):
        s = [r for r in rows if r["speed"] == speed]
        lines.append(f"| {speed} ({len(s)}) | {sum(r['truncated'] for r in s)} | "
                     f"{sum(r['privacy_in_transcript'] is False for r in s)} |")
    cut = [r for r in rows if r["truncated"]]
    full = [r for r in rows if not r["truncated"]]
    lines += ["", f"The punctuation check in `transcript.py` flagged {sum(r['flagged'] for r in cut)} of "
                  f"{len(cut)} truncated transcripts and {sum(r['flagged'] for r in full)} of {len(full)} "
                  "complete ones. It was designed after looking at these clips, so it needs new clips to be "
                  "trusted.", "", "Not established: the cause, whether human speech behaves the same, "
                  "other STT services, and that the audio files hold the whole sentence (listen to them).", "",
              "| Clip | Length kept | Flagged |", "|---|---|---|"]
    lines += [f"| {r['clip']} | {r['ratio']:.0%} | {'yes' if r['flagged'] else 'no'} |" for r in rows]
    text = "\n".join(lines) + "\n"
    (ROOT / "results/truncation.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
