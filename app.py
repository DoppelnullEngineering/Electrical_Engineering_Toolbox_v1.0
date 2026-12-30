import csv, json, os, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from calculations import groups, calculate

root = Path(__file__).resolve().parent
with (root/'materials.csv').open(encoding='utf8') as f:
    rows = list(csv.reader(f, delimiter='|'))
data = json.dumps([groups,rows], default=lambda _:None).replace('<',r'\u003c')
page = (root/'index.html').read_text(encoding='utf8').replace('DATA_HERE',data).encode()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def reply(self, body, mime='application/json'):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path=='/':
            self.reply(page,'text/html')
        else:
            self.send_error(404)

    def do_POST(self):
        if self.headers.get('Origin') != url or self.path!='/compute':
            return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<4096:
                raise ValueError()
            value=calculate(*json.loads(self.rfile.read(size)))
            result={'value':format(value,'.9g')}
        except (ValueError,TypeError,KeyError,ArithmeticError) as e:
            result={'error':str(e) if isinstance(e,ValueError) and str(e) and len(str(e))<60 else 'Check all values and divisors.'}
        self.reply(json.dumps(result).encode())

if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        url='http://127.0.0.1:'+str(server.server_port)
        print('Electrical Engineering Toolbox',url,'\nKeep this window open. Press Ctrl+C to exit.',flush=True)
        if os.name=='nt':
            os.startfile(url)
        else:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
