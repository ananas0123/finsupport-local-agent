"""Local-only REST API with a simple review UI. Python 3.10+, no packages."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import argparse, json, secrets, time
from agent import TicketStore, SAMPLES, propose, normalize, suspicious_request

ROOT=Path(__file__).resolve().parent
class Handler(BaseHTTPRequestHandler):
    def respond(self, code, data):
        payload=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(payload)))
        self.end_headers(); self.wfile.write(payload)
    def do_GET(self):
        if self.path=="/":
            payload=(ROOT/"index.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(payload))); self.end_headers(); self.wfile.write(payload)
        elif self.path=="/api/samples":
            self.respond(200,SAMPLES)
        elif self.path=="/api/tickets":
            self.respond(200,self.server.store.list())
        else: self.respond(404,{"error":"Not found"})
    def do_POST(self):
        try:
            # Local browser only; prevent cross-origin browser writes.
            host=self.headers.get("Host","")
            if host not in {f"127.0.0.1:{self.server.server_port}",f"localhost:{self.server.server_port}"}:
                raise ValueError("Invalid host.")
            origin=self.headers.get("Origin")
            if origin and origin != "http://"+host: raise ValueError("Invalid origin.")
            if self.headers.get("Content-Type","").split(";")[0]!="application/json":
                raise ValueError("JSON required.")
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=30000: raise ValueError("Invalid payload size.")
            data=json.loads(self.rfile.read(length))
            if not isinstance(data,dict): raise ValueError("JSON object required.")
            if self.path=="/api/triage":
                subject,body=normalize(data.get("subject"),data.get("body"))
                mode=data.get("mode","demo")
                ticket=propose(subject,body,mode,data.get("model",""))
                current=time.monotonic()
                self.server.pending={k:v for k,v in self.server.pending.items() if current-v[0]<600}
                if len(self.server.pending)>=100: raise ValueError("Too many pending proposals; restart the demo or wait.")
                token=secrets.token_urlsafe(24)
                self.server.pending[token]=(current,subject,body,ticket,mode)
                self.respond(200,{"token":token,"ticket":ticket,"mode":mode,"route":"policy-review" if suspicious_request(subject,body) else mode})
            elif self.path=="/api/approve":
                token=data.get("token")
                if not isinstance(token,str): raise ValueError("Proposal token required.")
                record=self.server.pending.pop(token,None)
                if not record or time.monotonic()-record[0]>600:
                    raise ValueError("Proposal expired or already used. Analyze again.")
                _,subject,body,ticket,mode=record
                self.respond(200,self.server.store.create(subject,body,ticket,mode))
            else: self.respond(404,{"error":"Not found"})
        except (ValueError, TypeError) as e: self.respond(400,{"error":str(e)})
        except RuntimeError as e: self.respond(502,{"error":str(e)})
    def log_message(self, format,*args):
        super().log_message(format,*args) # method/path/status only, not message body
def make_server(port=8765,db=ROOT/"tickets.sqlite3"):
    server=HTTPServer(("127.0.0.1",port),Handler)
    server.store=TicketStore(db); server.pending={}
    return server
if __name__=="__main__":
    parser=argparse.ArgumentParser(); parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--db",type=Path,default=ROOT/"tickets.sqlite3")
    args=parser.parse_args(); server=make_server(args.port,args.db)
    print(f"FinSupport at http://127.0.0.1:{server.server_port} (Ctrl+C to stop)",flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
