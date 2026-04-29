"""
Tiny dev server for the QuestRAG frontend.

Serves static files from ./frontend and proxies /api/* to the FastAPI backend
so that CORS is never an issue during development.

Usage:
    python frontend/serve.py

Then open http://localhost:3000 in your browser.
"""

import http.server
import urllib.request
import urllib.error
import os
import sys

FRONTEND_DIR = os.path.dirname(os.path.abspath(__file__))
BACKEND_URL  = "http://127.0.0.1:8000"
PORT         = 3000


class ProxyHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static files; proxy anything that looks like an API call."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=FRONTEND_DIR, **kwargs)

    # --- Proxy helpers ---------------------------------------------------
    def _is_api(self):
        return self.path.startswith(("/chat", "/documents", "/health"))

    def _proxy(self, method):
        url = BACKEND_URL + self.path

        headers = {}
        for key in ("Content-Type", "Accept", "Content-Length"):
            val = self.headers.get(key)
            if val:
                headers[key] = val

        body = None
        content_length = self.headers.get("Content-Length")
        if content_length:
            body = self.rfile.read(int(content_length))

        req = urllib.request.Request(url, data=body, headers=headers, method=method)

        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                resp_body = resp.read()
                self.send_response(resp.status)
                for key, val in resp.getheaders():
                    if key.lower() not in ("transfer-encoding", "connection"):
                        self.send_header(key, val)
                self.end_headers()
                self.wfile.write(resp_body)
        except urllib.error.HTTPError as e:
            resp_body = e.read()
            self.send_response(e.code)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(resp_body)
        except Exception as e:
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(f'{{"detail":"Proxy error: {e}"}}'.encode())

    # --- HTTP methods ----------------------------------------------------
    def do_GET(self):
        if self._is_api():
            self._proxy("GET")
        else:
            super().do_GET()

    def do_POST(self):
        if self._is_api():
            self._proxy("POST")
        else:
            self.send_response(405)
            self.end_headers()


if __name__ == "__main__":
    print(f"🌐  QuestRAG frontend → http://localhost:{PORT}")
    print(f"🔗  Proxying API calls → {BACKEND_URL}")
    print(f"    Press Ctrl+C to stop.\n")

    server = http.server.HTTPServer(("127.0.0.1", PORT), ProxyHandler)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋  Server stopped.")
        server.server_close()
        sys.exit(0)
