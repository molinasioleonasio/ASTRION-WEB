import re,sys,json,threading,http.server,socketserver,shutil
from pathlib import Path
from urllib.parse import unquote,urlsplit
from playwright.sync_api import sync_playwright
PORT=8765
ROOT=Path(__file__).resolve().parents[1]
APP_PATH='/ASTRION-WEB/'
def serve():
    class Q(http.server.SimpleHTTPRequestHandler):
        def __init__(self,*args,**kwargs):
            super().__init__(*args,directory=str(ROOT),**kwargs)
        def translate_path(self,path):
            route=unquote(urlsplit(path).path)
            if route=='/':
                route=APP_PATH
            if route==APP_PATH:
                mapped='/'
            elif route.startswith(APP_PATH):
                mapped='/'+route[len(APP_PATH):]
            else:
                mapped='/__astrion_qa_not_found__'
            return super().translate_path(mapped)
        def log_message(self,*a):pass
    socketserver.TCPServer.allow_reuse_address=True
    s=socketserver.TCPServer(('127.0.0.1',PORT),Q)
    threading.Thread(target=s.serve_forever,daemon=True).start();return s
SPW=re.compile(r"\b(el|la|los|las|del|de|que|para|con|una|un|por|es|en|y|se|su|sus|al|más|como|tu|tus|mi|o|no)\b",re.I)
def spanishish(line):
    if re.search(r'[áéíóúñ¿¡]',line):return True
    return len(SPW.findall(line))>=3 and len(line)>25
def page(p,lang='en',w=390,h=800):
    executable=shutil.which('google-chrome') or shutil.which('chromium')
    options={'executable_path':executable} if executable else {}
    b=p.chromium.launch(**options)
    ctx=b.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True,device_scale_factor=2)
    ctx.add_init_script(f"try{{if(!localStorage.getItem('astrion_language_v1'))localStorage.setItem('astrion_language_v1','{lang}')}}catch(e){{}}")
    pg=ctx.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append('PAGEERROR '+str(e)[:200]))
    pg.on('console',lambda m:errs.append('CONSOLE '+m.text[:200]) if m.type=='error' else None)
    return b,ctx,pg,errs
