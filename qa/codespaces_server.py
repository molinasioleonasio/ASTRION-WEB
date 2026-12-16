#!/usr/bin/env python3
import argparse
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path,PurePosixPath
from urllib.parse import unquote,urlsplit

ROOT=Path(__file__).resolve().parents[1]
APP_PREFIX='/ASTRION-WEB/'
PUBLIC_FILES={
    'index.html',
    'privacy.html',
    'manifest.webmanifest',
    'sw.js',
    'icons/icon-192.png',
    'icons/icon-512.png',
    'icons/icon-maskable-512.png',
}

class Handler(SimpleHTTPRequestHandler):
    def public_path(self):
        route=unquote(urlsplit(self.path).path)
        if route=='/':
            return None
        if not route.startswith(APP_PREFIX):
            return False
        rel=route[len(APP_PREFIX):]
        if not rel:
            return 'index.html'
        parts=PurePosixPath(rel).parts
        if rel not in PUBLIC_FILES or any(part.startswith('.') or part=='..' for part in parts):
            return False
        return rel

    def do_GET(self):
        if urlsplit(self.path).path=='/':
            self.send_response(302)
            self.send_header('Location',APP_PREFIX)
            self.end_headers()
            return
        if not self.public_path():
            self.send_error(404)
            return
        super().do_GET()

    def do_HEAD(self):
        if not self.public_path():
            self.send_error(404)
            return
        super().do_HEAD()

    def translate_path(self,path):
        rel=self.public_path()
        return str(ROOT/rel) if rel else str(ROOT/'__not_public__')

    def log_message(self,format,*args):
        print('%s - %s' % (self.address_string(),format%args))

def main():
    parser=argparse.ArgumentParser(description='Serve ASTRION only under /ASTRION-WEB/ for Codespaces tests.')
    parser.add_argument('--host',default='0.0.0.0')
    parser.add_argument('--port',type=int,default=8000)
    args=parser.parse_args()
    server=ThreadingHTTPServer((args.host,args.port),Handler)
    print(f'ASTRION V15.5 test server: http://{args.host}:{args.port}/ASTRION-WEB/')
    server.serve_forever()

if __name__=='__main__':
    main()
