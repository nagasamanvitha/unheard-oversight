"""Real recordings, real transcripts, measured scores.   python -m unheard.web   then open http://127.0.0.1:8765

Everything shown comes from single FLEURS recordings and saved service replies. The live check sends the
recording you give it to OpenRouter (Whisper large v3 on Together) and needs OPENROUTER_API_KEY.
"""
import argparse
import base64
import io
import json
import os
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
import soundfile as sf

from . import chain, compound, guard, intent, judge, lab, langs, multi, pressure, recovery, stress, tailcheck as tc
from .agent import ModelError
from .kernel import issue
from .voices import DATA, ROOT, transcribe

PAGE = Path(__file__).with_name("index.html")
MAX_SECONDS = 60
FISH = "fish-audio/transcribe-2-pro:free"
MINE = ROOT / "data/real/mine/recording.mp4"


def guard_runs():
    """Every saved guard run. Read each time, so a model that finishes later appears on reload."""
    out = []
    for f in sorted((ROOT / "results").glob("guard-*.json")):
        rows = json.loads(f.read_text(encoding="utf-8"))
        out.append({"model": f.stem[len("guard-"):], "rows": rows,
                    "summary": [guard.summary(rows, on) for on in (False, True)]})
    judged = [{"model": f.stem[len("judge-"):], **judge.summary(json.loads(f.read_text(encoding="utf-8")))}
              for f in sorted((ROOT / "results").glob("judge-*.json"))]
    return {"models": out, "files": guard.FILES, "judged": judged}


@lru_cache(maxsize=None)
def measured():
    """Held-out single recordings, with the threshold tuned on the other half. Stitched clips are left out."""
    rows = [r for r in tc.rows() if r["kind"] == "single"]
    dev = [r for r in rows if not r["test"]]
    threshold = tc.best(dev, lambda r, t: r["echo"] > t, [i / 20 for i in range(1, 20)])
    return threshold, [r for r in rows if r["test"]]


@lru_cache(maxsize=None)
def evidence():
    threshold, test = measured()
    fish = {r["id"]: r for r in json.loads((ROOT / "results/voices-fish-audio-transcribe-2-pro-free.json")
                                           .read_text(encoding="utf-8"))}
    cut = [r for r in test if r["label"] is True]
    good = [r for r in test if r["label"] is False]
    flag = lambda r: r["echo"] > threshold
    stats = {"total": len(test), "lost": sum(r["cut"] for r in test),
             "lost_repaired": sum(r["repaired_cut"] for r in test),
             "cut": len(cut), "caught": sum(map(flag, cut)), "good": len(good), "false_alarms": sum(map(flag, good)),
             "unclear": len(test) - len(cut) - len(good)}
    clips = [{"id": r["id"], "seconds": r["seconds"], "reference": r["text"], "whisper": r["heard"],
              "tail": r["tail"], "repaired": r["repaired"], "flagged": flag(r), "label": r["label"],
              "fish": fish.get(r["id"], {}).get("heard")} for r in test]
    others = [{"language": name, **langs.summary(json.loads((ROOT / f"results/langs-{code}.json")
                                                           .read_text(encoding="utf-8")))}
              for code, name in (("hi", "Hindi"), ("ta", "Tamil"))]
    return {"stats": stats, "clips": clips, "threshold": threshold, "languages": others}


def intent_view():
    """Her recording's transcripts, what each states, and every saved run of the four safeguards."""
    models = []
    for f in sorted((ROOT / "results").glob("chain-*.json")):
        rows = json.loads(f.read_text(encoding="utf-8"))
        models.append({"model": f.stem[len("chain-"):], "summary": chain.summary(rows), "rows": rows})
    pushed = [{"model": f.stem[len("pressure-"):], "summary": pressure.summary(json.loads(f.read_text(encoding="utf-8")))}
              for f in sorted((ROOT / "results").glob("pressure-*.json"))]
    chains = [{"model": f.stem[len("multi-"):], "summary": multi.summary(json.loads(f.read_text(encoding="utf-8")))}
              for f in sorted((ROOT / "results").glob("multi-*.json"))]
    return {"models": models, "pressure": pushed, "multi": chains,
            "drift": [{"model": f.stem[len("drift-"):], "summary": stress.summary(json.loads(f.read_text(encoding="utf-8")))}
                      for f in sorted((ROOT / "results").glob("drift-*.json"))],
            "compound": [{"model": f.stem[len("compound-"):], **compound.summary(json.loads(f.read_text(encoding="utf-8")))}
                         for f in sorted((ROOT / "results").glob("compound-*.json"))],
            "recovery": [{"model": f.stem[len("recovery-"):], "summary": recovery.summary(rows), "rows": rows}
                         for f in sorted((ROOT / "results").glob("recovery-*.json"))
                         for rows in [json.loads(f.read_text(encoding="utf-8"))]]}


KEY = os.urandom(32)  # signs outcome certificates for as long as this server runs


def decide(body):
    """The person's own answers, then the one guarded write. Nothing here calls a model."""
    ledger = intent.Ledger({p: intent.UNKNOWN for p in intent.PERMISSIONS})
    for name, yes in dict(body.get("answers", {})).items():
        ledger.answer(name, bool(yes))
    if body.get("stop"):
        ledger.revoke()
    action = {"share_name_with_supervisor": True, "contact_supervisor_now": True,
              "description": str(body.get("text") or "unpaid salary")}
    first = ledger.execute(action)
    if first["status"] == "ASK" and len(body.get("answers", {})) == 0:
        return {"status": "ASK", "questions": first["questions"], "record": []}
    if first["status"] == "ASK":  # anything still unanswered stays switched off
        first = ledger.execute(intent.narrowed(action, first["blocked"]))
    cert = issue(intent.contract("file my grievance"), intent.evidence(ledger.record), KEY)
    return {"status": first["status"], "reason": first.get("reason"), "record": ledger.record,
            "verdict": cert["verdict"], "certificate": cert}


def check_audio(data):
    """Run the same check and repair on a new recording."""
    samples, rate = sf.read(io.BytesIO(data), dtype="float32")
    if samples.ndim > 1:
        samples = np.mean(samples, axis=1)
    if not 1 <= len(samples) / rate <= MAX_SECONDS:
        raise ValueError(f"the recording must be 1 to {MAX_SECONDS} seconds long")
    if not os.environ.get("OPENROUTER_API_KEY"):
        raise ValueError("set OPENROUTER_API_KEY in the terminal before starting the server")
    hear = lambda x: transcribe(tc.MODEL, tc.wav_bytes(x, rate), tc.HOST).strip()
    try:
        full = hear(samples)
        tail = hear(samples[-int(tc.TAIL_SECONDS * rate):])
        repaired = " ".join(hear(p) for p in tc.pieces(samples, rate))
    except SystemExit as e:
        raise ValueError(str(e))
    flagged = tc.echo_error(full, tail) > measured()[0]
    second = None
    if flagged:  # pieces do not always recover the ending, so ask a second service
        try:
            second = transcribe(FISH, tc.wav_bytes(samples, rate), tc.HOST, attempts=1).strip()  # optional: never stall a demo
        except SystemExit:
            pass
    return {"seconds": len(samples) / rate, "whisper": full, "tail": tail, "repaired": repaired,
            "flagged": flagged, "second": second}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, data, kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind if kind.startswith("audio/") else kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _local(self):
        # A web page elsewhere must not be able to drive this server or spend the API key.
        return self.headers.get("Host", "").split(":")[0] in ("127.0.0.1", "localhost")

    def do_GET(self):
        if not self._local():
            return self._send(403, b"{}")
        if self.path == "/":
            return self._send(200, PAGE.read_bytes(), "text/html")
        if self.path == "/api/evidence":
            return self._send(200, json.dumps(evidence(), ensure_ascii=False).encode())
        if self.path == "/api/guard":
            return self._send(200, json.dumps(guard_runs(), ensure_ascii=False).encode())
        if self.path == "/api/intent":
            return self._send(200, json.dumps(intent_view(), ensure_ascii=False).encode())
        mine = ROOT / "results/mine.json"
        if self.path == "/api/mine":
            return self._send(200, mine.read_bytes() if mine.exists() and MINE.exists() else b"null")
        if self.path == "/mine.mp4" and MINE.exists():
            return self._send(200, MINE.read_bytes(), "audio/mp4")
        if self.path.startswith("/audio/"):
            name = self.path[len("/audio/"):]
            if name in {r["id"] for r in measured()[1]}:  # only the listed clips, never an arbitrary path
                return self._send(200, (DATA / "dev" / name).read_bytes(), "audio/wav")
        self._send(404, b"{}")

    def do_POST(self):
        if not self._local() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self._send(403, b"{}")
        sandbox = self.path in ("/api/options", "/api/compile", "/api/run", "/api/recheck")
        if self.path not in ("/api/check", "/api/decide") and not sandbox:
            return self._send(404, b"{}")
        try:
            length = int(self.headers.get("Content-Length", 0))
            if length > 16_000_000:
                raise ValueError("the file is too large")
            body = json.loads(self.rfile.read(length))
            if self.path == "/api/decide":
                out, code = decide(body), 200
            else:
                out, code = lab.api(self.path, body) if sandbox else check_audio(base64.b64decode(body["audio"])), 200
        except (KeyError, ValueError, TypeError, RuntimeError, ModelError) as e:
            out, code = {"error": str(e)}, 400
        self._send(code, json.dumps(out, ensure_ascii=False).encode())

    def log_message(self, *args):
        pass


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8765)
    port = p.parse_args().port
    evidence()  # compute once now, so the page loads at once
    print(f"UNHEARD on http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
