"""Run the cut-off check and repair on your own recording (any audio format PyAV reads).

    python -m unheard.mine path/to/recording.mp4

Saves results/mine.json. The audio is sent to OpenRouter (Whisper on Together, and Fish Audio).
"""
import json
import sys

import av
import numpy as np

from . import tailcheck as tc
from .voices import ROOT, transcribe

FISH, THRESHOLD = "fish-audio/transcribe-2-pro:free", 0.45


def decode(path, rate=16000):
    with av.open(path) as container:
        resampler = av.AudioResampler(format="s16", layout="mono", rate=rate)
        frames = [f for frame in container.decode(audio=0) for f in resampler.resample(frame)]
        frames += resampler.resample(None)
    return np.concatenate([f.to_ndarray().ravel() for f in frames]).astype("float32") / 32768, rate


def main():
    samples, rate = decode(sys.argv[1])
    hear = lambda x, model=tc.MODEL: transcribe(model, tc.wav_bytes(x, rate), tc.HOST).strip()
    out = {"seconds": round(len(samples) / rate, 1), "whole": hear(samples),
           "tail": hear(samples[-int(tc.TAIL_SECONDS * rate):]),
           "pieces": " ".join(hear(p) for p in tc.pieces(samples, rate))}
    out["flagged"] = tc.echo_error(out["whole"], out["tail"]) > THRESHOLD
    try:
        out["fish"] = hear(samples, FISH)
    except SystemExit as e:
        print("Fish unavailable:", str(e)[:150])
    (ROOT / "results/mine.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
