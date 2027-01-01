#!/usr/bin/env python3
"""로컬에서 보기: python3 scripts/serve.py  → http://127.0.0.1:4803"""
import os, sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
SITE = Path(__file__).resolve().parent.parent / "site"; PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 4803
class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=str(SITE), **k)
    def end_headers(self): self.send_header("Cache-Control", "no-store"); super().end_headers()
    def send_error(self, code, *a, **k):
        page = SITE / "404.html"
        if code != 404 or not page.exists(): return super().send_error(code, *a, **k)
        b = page.read_bytes(); self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
class S(ThreadingHTTPServer): request_queue_size = 128  # 여러 창이 한꺼번에 열려도 끊지 않는다
if __name__ == "__main__": S(("127.0.0.1", PORT), H).serve_forever()
