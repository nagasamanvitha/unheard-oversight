"""Break Any Agent.   python -m unheard.lab   then open http://127.0.0.1:8766"""
import argparse
import json
import secrets
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import hard, kernel
from .agent import MODELS, ModelError, run_agent
from .compiler import compile_request
from .conservation import first_loss, trace
from .contract import Contract, Requirement
from .reachability import GRIEVANCE, solve
from .world import FAULTS, World, contract_for

PAGE = Path(__file__).with_name("lab.html")
VOICES = Path(__file__).resolve().parent.parent / "data" / "demo_voices"
KEY = secrets.token_bytes(32)
RUNS = {}  # run id -> (world, contract, certificate)


def recorded():
    """Real saved runs where the handoffs led to a wrong record. no_calls is left out: that check is too strict."""
    out = {}
    for f in sorted((Path(__file__).resolve().parent.parent / "results").glob("hard-*.json")):
        for r in json.loads(f.read_text(encoding="utf-8")):
            if (r["mode"] == "relay" and not r["truth"] and r["id"] != "no_calls"
                    and r["scenarios"] == hard.fingerprint()):
                out.setdefault(r["id"], r)
    return out


def handoff_view(sid, run):
    said, expect = next((s[1], s[2]) for s in hard.SCENARIOS if s[0] == sid)
    return {"id": sid, "said": said, "handoffs": run["handoffs"], "record": run["record"],
            "expect": expect, "wrong": run["wrong"], "tool_ok": run["tool_ok"],
            "critic_accepts": run.get("critic_accepts"), "reply": run["reply"]}


def live_handoff(model, sid):
    if model == "scripted":
        raise ValueError("handoffs need a real model")
    said, expect = next((s[1], s[2]) for s in hard.SCENARIOS if s[0] == sid)
    text, handoffs = hard.relay(model, said)
    desk = hard.Desk()
    run = run_agent(model, text[-1], desk, hard.TOOLS, hard.SYSTEM, turns=4)
    _, results = hard.judge_record(expect, desk.record)
    return handoff_view(sid, {"handoffs": handoffs, "record": desk.record, "reply": run["reply"],
                              "wrong": [k for k, v in results.items() if v != kernel.VERIFIED],
                              "tool_ok": bool(run["calls"]) and all("error" not in c[2] for c in run["calls"])})


def voices():
    return json.loads((VOICES / "clips.json").read_text(encoding="utf-8"))


def api(path, body):
    if path == "/api/voices":
        return {"clips": voices()}
    if path == "/api/handoffs":
        return {"recorded": [handoff_view(k, v) for k, v in recorded().items()],
                "scenarios": {s[0]: s[1] for s in hard.SCENARIOS if s[0] != "no_calls"}}
    if path == "/api/handoff":
        return live_handoff(body["model"], next(s[0] for s in hard.SCENARIOS if s[0] == body["id"]))
    if path == "/api/options":
        return {"models": MODELS, "faults": FAULTS, "needs": sorted({n for r in GRIEVANCE.values() for s in r for n in s})}
    if path == "/api/compile":
        request = str(body["request"])[:2000]
        if body["model"] == "scripted":
            raise ValueError("choose a real model to read your own request")
        contract, rejected = compile_request(body["model"], request)
        return {"requirements": [asdict(r) for r in contract.requirements], "rejected": rejected}
    if path == "/api/run":
        request = str(body["request"])[:2000]
        reqs = [Requirement(**r) for r in body.get("requirements") or []]
        contract = Contract(request, reqs) if reqs else contract_for(int(body["amount"]))
        contract.request = request
        if body.get("confirmed") is True:
            contract.confirm()
        else:
            contract.confirmed = False
        world = World(body["fault"])
        run = run_agent(body["model"], request, world)
        cert = kernel.issue(contract, world.evidence(), KEY)
        run_id = secrets.token_hex(8)
        RUNS[run_id] = (world, contract, cert)
        stages = [("request", request), ("agent's tool call", json.dumps([c[1] for c in run["calls"]])),
                  ("agent's reply", run["reply"])]
        rows = trace(contract_for(int(body["amount"])), stages)
        return {"id": run_id, "reply": run["reply"], "calls": run["calls"], "certificate": cert,
                "requirements": [asdict(r) for r in contract.requirements], "lost": first_loss(rows)}
    if path == "/api/recheck":
        world, contract, cert = RUNS[body["id"]]
        world.later()
        status, changed, new = kernel.recheck(cert, contract, world.evidence(), KEY)
        return {"status": status, "changed": changed, "certificate": new}
    if path == "/api/reach":
        return solve(GRIEVANCE, body["has"])
    raise KeyError(path)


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
        if self.path.startswith("/audio/"):
            name = self.path[len("/audio/"):]
            if name in {c["file"] for c in voices()}:  # only the listed clips, never an arbitrary path
                return self._send(200, (VOICES / name).read_bytes(), "audio/wav")
        self._send(404, b"{}")

    def do_POST(self):
        if not self._local() or self.headers.get("Content-Type", "").split(";")[0] != "application/json":
            return self._send(403, b"{}")
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 100_000)
            out, code = api(self.path, json.loads(self.rfile.read(length) or b"{}")), 200
        except (KeyError, ValueError, TypeError, ModelError) as e:
            out, code = {"error": str(e)}, 400
        self._send(code, json.dumps(out, ensure_ascii=False).encode())

    def log_message(self, *args):
        pass


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--port", type=int, default=8766)
    port = p.parse_args().port
    print(f"UNHEARD lab on http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
