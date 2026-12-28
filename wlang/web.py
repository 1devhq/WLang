"""Loopback-only, trusted-source development server for WLang WPY."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import sys
from .core import WLangError
from .native import native_run

def render_response(source, path):
    if path.partition("?")[0] != "/":
        return 404,b"Not found\n","text/plain; charset=utf-8"
    try:
        body,errors=native_run("WPY",source,trusted=True,timeout=5)
        body.decode("utf-8",errors="strict")
        if errors:
            print(errors.decode("utf-8",errors="replace"),file=sys.stderr)
        return 200,body,"text/html; charset=utf-8"
    except (WLangError,UnicodeDecodeError) as exc:
        print(f"WPY render failed: {exc}",file=sys.stderr)
        return 500,b"Page generation failed\n","text/plain; charset=utf-8"

def create_server(source, port=8000, *, trusted=False):
    if trusted is not True:
        raise WLangError("serve requires explicit --trusted-local; never serve untrusted Python")
    if type(port) is not int or not 0 <= port <= 65535:
        raise WLangError("invalid port")
    try: source=Path(source).resolve(strict=True)
    except (OSError,ValueError,RuntimeError) as exc:
        raise WLangError("WPY source not found") from exc
    if not source.is_file():
        raise WLangError("WPY source must be a file")

    class Handler(BaseHTTPRequestHandler):
        def _reply(self, head=False):
            status,body,media=render_response(source,self.path)
            self.send_response(status)
            self.send_header("Content-Type",media)
            self.send_header("Content-Length",str(len(body)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            if not head:
                self.wfile.write(body)
        def do_GET(self): self._reply()
        def do_HEAD(self): self._reply(head=True)

    try:
        return HTTPServer(("127.0.0.1",port),Handler)
    except OSError as exc:
        raise WLangError(f"cannot start loopback server: {exc}") from exc

def serve(source, port=8000, *, trusted=False):
    with create_server(source,port,trusted=trusted) as server:
        print(f"WLang WPY server: http://127.0.0.1:{server.server_port}/",flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
