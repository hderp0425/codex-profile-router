"""Serve exactly one synthetic page on a new loopback port. Ctrl-C to stop."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


class Form(BaseHTTPRequestHandler):
    def do_GET(self):
        expected = "127.0.0.1:" + str(self.server.server_port)
        if self.headers.get("Host") != expected or self.path != "/":
            self.send_error(404)
            return
        payload = Path(__file__).with_name("form.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'unsafe-inline'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 0), Form) as server:
        print(f"Both profiles must use http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
