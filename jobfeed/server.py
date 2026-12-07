"""GET /jobs?city=Pune&q=analyst[&all=1] -> JSON list, newest first. Stdlib only."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit, parse_qs

from jobfeed.feed import load, search

JOBS = load()

class JobsHandler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        path = url.path.rstrip("/").removesuffix(".py")
        if path == "":
            return self._send(200, {"endpoint": "GET /jobs?city=<city>&q=<title words>[&all=1]",
                                    "example": "/jobs?city=Pune&q=analyst"})
        if path not in ("/jobs", "/api/jobs"):
            return self._send(404, {"error": "not found", "try": "/jobs?city=Pune&q=analyst"})
        qs = parse_qs(url.query)
        arg = lambda k: (qs.get(k) or [None])[0]
        fresher_only = (arg("all") or "").lower() not in ("1", "true", "yes")
        self._send(200, search(JOBS, city=arg("city"), role_contains=arg("q"), fresher_only=fresher_only))

def main(port=8000):
    import os
    port = int(os.environ.get("PORT", port))
    print(f"Serving on http://localhost:{port}/jobs?city=Pune&q=analyst")
    ThreadingHTTPServer(("0.0.0.0", port), JobsHandler).serve_forever()

if __name__ == "__main__":
    main()
