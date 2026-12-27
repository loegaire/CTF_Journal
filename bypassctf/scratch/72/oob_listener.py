import http.server,sys,time
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        with open('/home/thinh/ctf/bypassctf/scratch/72/oob_hits.log','a') as f:
            f.write(f"GET {self.path} from {self.client_address}\n")
            for k,v in self.headers.items(): f.write(f"  {k}: {v}\n")
        self.send_response(200); self.end_headers(); self.wfile.write(b"OOB_OK")
    def log_message(self,*a): pass
http.server.HTTPServer(('0.0.0.0',8000),H).serve_forever()
