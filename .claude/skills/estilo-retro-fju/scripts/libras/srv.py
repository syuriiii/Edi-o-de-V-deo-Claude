import http.server,subprocess,os,hashlib,mimetypes
B='https://cdn.jsdelivr.net/gh/spbgovbr-vlibras/vlibras-portal@v7.12.3/app/'
os.makedirs('cache',exist_ok=True)
class H(http.server.BaseHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        p=s.path.split('?')[0]
        if p=='/':d=open('index.html','rb').read();t='text/html'
        elif p.startswith('/app/'):
            c='cache/'+hashlib.md5(p.encode()).hexdigest()
            if not os.path.exists(c):
                r=subprocess.run(['curl','-sfL','--retry','3','-m','60','-o',c+'.t',B+p[5:]])
                if r.returncode: s.send_error(404);print('404',p,flush=True);return
                os.replace(c+'.t',c)
            d=open(c,'rb').read();t={'.js':'text/javascript','.wasm':'application/wasm'}.get(os.path.splitext(p)[1]) or mimetypes.guess_type(p)[0] or 'application/octet-stream'
        elif p.startswith('/br/'):
            c='cache/'+hashlib.md5(p.encode()).hexdigest()
            if not os.path.exists(c):
                r=subprocess.run(['curl','-sfL','--retry','3','-m','30','-o',c+'.t'+str(id(s)),'https://dicionario2.vlibras.gov.br/static/BUNDLES/2018.3.1/WEBGL/BR/'+p[4:]])
                if r.returncode: s.send_error(404);print('404',p,flush=True);return
                os.replace(c+'.t'+str(id(s)),c)
            d=open(c,'rb').read();t='application/octet-stream'
        else:s.send_error(404);return
        s.send_response(200);s.send_header('Content-Type',t);s.send_header('Content-Length',str(len(d)));s.end_headers();s.command=='HEAD' or s.wfile.write(d)
H.do_HEAD=H.do_GET
http.server.ThreadingHTTPServer(('127.0.0.1',8123),H).serve_forever()
