"""Экрани даста: http://127.0.0.1:8765 (танҳо дар ҳамин компютер дида мешавад)."""
import json
import sys
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
PORT = 8765
STALE = 20 * 60


def state(now=None):
    now = now or time.time()
    agents, log = {}, []
    path = HERE / "events.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    for line in lines:
        try:
            r = json.loads(line)
            t, event, name = float(r["t"]), r["e"], r["a"]
        except (ValueError, KeyError, TypeError):
            continue
        a = agents.setdefault(name, {"runs": {}, "text": "", "result": "", "last": 0})
        run = r.get("id") or r.get("s", "")
        a["last"] = max(a["last"], t)
        if event in ("SubagentStart", "UserPromptSubmit"):
            a["runs"][run] = {"since": t, "seen": t, "wait": False}
            a["text"] = ""
        elif event in ("SubagentStop", "Stop"):
            a["runs"].pop(run, None)
            if r.get("x"):
                a["result"] = r["x"]
        else:
            job = a["runs"].setdefault(run, {"since": t, "seen": t, "wait": False})
            job["seen"] = t
            job["wait"] = event == "PermissionRequest"
            if event != "PostToolUse" and r.get("x"):
                a["text"] = r["x"]
        if event != "PostToolUse":
            log.append({"t": t, "e": event, "a": name, "x": r.get("x", "")})
    out = {}
    for name, a in agents.items():
        live = [j for j in a["runs"].values() if now - j["seen"] < STALE]
        status = "wait" if any(j["wait"] for j in live) else "work" if live else "idle"
        out[name] = {"status": status, "count": len(live), "text": a["text"],
                     "result": a["result"], "last": a["last"],
                     "since": min((j["since"] for j in live), default=None)}
    videos, error = [], ""
    board = HERE / "korho.json"
    if board.exists():
        try:
            loaded = json.loads(board.read_text(encoding="utf-8-sig"))
            videos = [v for v in loaded if isinstance(v, dict)]
        except (ValueError, TypeError):
            error = "korho.json вайрон аст"
    return {"now": now, "agents": out, "videos": videos, "log": log[-14:][::-1], "error": error}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get("Host", "") not in (f"127.0.0.1:{PORT}", f"localhost:{PORT}"):
            return self.send_error(403)
        if self.path == "/state":
            body, kind = json.dumps(state(), ensure_ascii=False).encode(), "application/json"
        elif self.path == "/":
            body, kind = (HERE / "index.html").read_bytes(), "text/html"
        else:
            return self.send_error(404)
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    url = f"http://127.0.0.1:{PORT}"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print("Panel is already running:", url)
        webbrowser.open(url)
        sys.exit(0)
    print("Panel:", url, "(close this window to stop)")
    if "--no-browser" not in sys.argv:
        webbrowser.open(url)
    server.serve_forever()
