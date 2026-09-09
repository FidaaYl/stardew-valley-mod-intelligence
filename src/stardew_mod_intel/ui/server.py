# -*- coding: utf-8 -*-
"""Local embedded HTTP and RPC server for the Desktop GUI and browser testing."""
import json
import threading
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, HTTPServer
from typing import Optional

from stardew_mod_intel.ui.bridge import DesktopBridge
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("ui.server")

class DesktopHTTPHandler(SimpleHTTPRequestHandler):
    bridge: Optional[DesktopBridge] = None

    def __init__(self, *args, **kwargs):
        static_dir = Path(__file__).parent / "static"
        super().__init__(*args, directory=str(static_dir), **kwargs)

    def do_POST(self):
        """Handle /api/<method> RPC requests."""
        if self.path.startswith("/api/"):
            method_name = self.path[len("/api/"):]
            content_len = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_len) if content_len > 0 else b"{}"

            try:
                payload = json.loads(body.decode("utf-8")) if body else {}
                args = payload.get("args", [])
                kwargs = payload.get("kwargs", {})

                if self.bridge and hasattr(self.bridge, method_name):
                    method = getattr(self.bridge, method_name)
                    result = method(*args, **kwargs)
                    response_bytes = json.dumps({"status": "OK", "result": result}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(response_bytes)))
                    self.end_headers()
                    self.wfile.write(response_bytes)
                    return
                else:
                    self.send_error(404, f"API method '{method_name}' not found on DesktopBridge.")
                    return
            except Exception as e:
                logger.error(f"Error handling RPC {method_name}: {e}")
                err_bytes = json.dumps({"status": "ERROR", "error": str(e)}).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(err_bytes)))
                self.end_headers()
                self.wfile.write(err_bytes)
                return

        self.send_error(404, "Unknown endpoint")

    def log_message(self, format, *args):
        # Suppress noisy standard HTTP access logs
        pass

class LocalUIServer:
    """Manages the embedded local HTTP server for UI assets and RPC."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8765, bridge: Optional[DesktopBridge] = None):
        self.host = host
        self.port = port
        self.bridge = bridge or DesktopBridge()
        DesktopHTTPHandler.bridge = self.bridge
        self._server: Optional[HTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    def start(self) -> str:
        """Start server in background thread."""
        self._server = HTTPServer((self.host, self.port), DesktopHTTPHandler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()
        url = f"http://{self.host}:{self.port}"
        logger.info(f"Local UI server running at {url}")
        return url

    def stop(self) -> None:
        if self._server:
            self._server.shutdown()
            self._server.server_close()
            logger.info("Local UI server stopped.")
