"""PlantCare AI — Lightweight static frontend server with /api and /uploads proxy."""
from __future__ import annotations

import functools
import http.server
import sys
import urllib.error
import urllib.request
from pathlib import Path

FRONTEND_DIR = Path(__file__).resolve().parent
HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
}


class FrontendProxyHandler(http.server.SimpleHTTPRequestHandler):
    """Serve static frontend assets and proxy /api and /uploads to the FastAPI backend."""

    backend_url: str = "http://127.0.0.1:8000"

    def _should_proxy(self) -> bool:
        return self.path.startswith("/api/") or self.path == "/api" or self.path.startswith("/uploads/")

    def _proxy_request(self) -> None:
        target_url = f"{self.backend_url}{self.path}"
        content_length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(content_length) if content_length > 0 else None

        headers = {
            k: v
            for k, v in self.headers.items()
            if k.lower() not in HOP_BY_HOP_HEADERS
        }

        req = urllib.request.Request(
            target_url,
            data=body,
            headers=headers,
            method=self.command,
        )

        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                resp_body = resp.read()
                self.send_response(resp.status)
                for k, v in resp.getheaders():
                    if k.lower() not in HOP_BY_HOP_HEADERS and k.lower() != "content-length":
                        self.send_header(k, v)
                self.send_header("Content-Length", str(len(resp_body)))
                self.end_headers()
                self.wfile.write(resp_body)
        except urllib.error.HTTPError as err:
            err_body = err.read()
            self.send_response(err.code)
            for k, v in err.headers.items():
                if k.lower() not in HOP_BY_HOP_HEADERS and k.lower() != "content-length":
                    self.send_header(k, v)
            self.send_header("Content-Length", str(len(err_body)))
            self.end_headers()
            self.wfile.write(err_body)
        except Exception as exc:
            msg = f'{{"detail":"Backend proxy error: {exc}"}}'.encode("utf-8")
            self.send_response(502)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(msg)))
            self.end_headers()
            self.wfile.write(msg)

    def do_GET(self) -> None:
        if self._should_proxy():
            self._proxy_request()
        else:
            super().do_GET()

    def do_HEAD(self) -> None:
        if self._should_proxy():
            self._proxy_request()
        else:
            super().do_HEAD()

    def do_POST(self) -> None:
        if self._should_proxy():
            self._proxy_request()
        else:
            self.send_error(405, "Method Not Allowed")

    def do_PUT(self) -> None:
        if self._should_proxy():
            self._proxy_request()
        else:
            self.send_error(405, "Method Not Allowed")

    def do_DELETE(self) -> None:
        if self._should_proxy():
            self._proxy_request()
        else:
            self.send_error(405, "Method Not Allowed")

    def do_OPTIONS(self) -> None:
        if self._should_proxy():
            self._proxy_request()
        else:
            self.send_response(204)
            self.end_headers()


def main() -> None:
    frontend_port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    backend_port = int(sys.argv[2]) if len(sys.argv) > 2 else 8000

    FrontendProxyHandler.backend_url = f"http://127.0.0.1:{backend_port}"
    handler = functools.partial(FrontendProxyHandler, directory=str(FRONTEND_DIR))

    server = http.server.ThreadingHTTPServer(("0.0.0.0", frontend_port), handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
