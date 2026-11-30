import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from app.service import handle_ping, handle_save

PAGE = b"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Python HTTP</title></head>
<body><main>
<button onclick="fetch('/api/save', { method: 'POST' })">Save</button>
<button onclick="fetch('/api/ping')">Ping</button>
</main></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path == "/api/ping":
            body = json.dumps(handle_ping()).encode("utf-8")
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(200)
        self.send_header("content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(PAGE)

    def do_POST(self):
        if self.path == "/api/save":
            body = json.dumps(handle_save("book")).encode("utf-8")
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()


def main():
    print("Listening on http://localhost:8000/", flush=True)
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()


if __name__ == "__main__":
    main()
