"""Local development server; no third-party packages required."""
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from solver import solve

ROOT = Path(__file__).resolve().parents[1] / "frontend"
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,directory=str(ROOT),**kwargs)
    def do_POST(self):
        if self.path != "/api/optimize":
            self.send_error(404);return
        try:
            length=int(self.headers.get("Content-Length",0))
            if length<0 or length>2_000_000: raise ValueError("Request too large")
            result=solve(json.loads(self.rfile.read(length)))
            status=200
        except (ValueError,KeyError,TypeError) as e:
            result={"error":str(e)};status=400
        data=json.dumps(result).encode()
        self.send_response(status)
        self.send_header("Content-Type","application/json")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers(); self.wfile.write(data)

if __name__=="__main__":
    port=int(os.environ.get("PORT","8080"))
    server=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    print(f"ShaadiSync: http://127.0.0.1:{port}",flush=True)
    server.serve_forever()
