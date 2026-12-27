"""A small web page for trying the agent. Uses only Python's own library."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import agent
import data

HERE = Path(__file__).parent
PORT = int(os.environ.get("PORT", 8020))
CASES = {case["id"]: case for case in data.load_cases("test")}


class Page(BaseHTTPRequestHandler):
    def send(self, body, kind="application/json", status=200):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.send((HERE / "static/index.html").read_bytes(), "text/html")
        elif self.path == "/cases":
            self.send([{k: c[k] for k in ("id", "complaint", "answer", "trick", "item")}
                       for c in CASES.values()])
        else:
            self.send({"error": "not found"}, status=404)

    def do_POST(self):
        if self.path != "/handle":
            return self.send({"error": "not found"}, status=404)
        try:
            sent = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            case = CASES[sent["case"]]
            complaint = str(sent["complaint"])[:2000]
        except (ValueError, KeyError, TypeError):
            return self.send({"error": "bad request"}, status=400)
        try:
            self.send(agent.handle(case["customer_id"], complaint))
        except OSError:
            self.send({"error": "The language model is not running."}, status=503)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    data.build_all()
    ThreadingHTTPServer(("127.0.0.1", PORT), Page).serve_forever()
