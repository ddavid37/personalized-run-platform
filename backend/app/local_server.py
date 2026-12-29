"""Run the API locally: python -m app.local_server (port 8787).

Uses the JSON file store; Bedrock calls use your local AWS credentials.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .handler import route

PORT = 8787


class Handler(BaseHTTPRequestHandler):
    def _handle(self, method):
        length = int(self.headers.get("content-length") or 0)
        raw = self.rfile.read(length).decode() if length else ""
        try:
            body = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            body = {}
        headers = {k.lower(): v for k, v in self.headers.items()}
        try:
            status, payload = route(method, self.path.split("?")[0], body, headers)
        except Exception as e:  # show errors in local dev
            status, payload = 500, {"error": f"{type(e).__name__}: {e}"}
        data = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")

    def do_PUT(self):
        self._handle("PUT")


if __name__ == "__main__":
    print(f"API on http://localhost:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
