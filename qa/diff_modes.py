import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from harness import *
JS="""()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentNode;if(['SCRIPT','STYLE'].includes(p.nodeName))continue;const t=n.data.trim();if(t.length>1&&/[A-Za-zÁ-ú]{2}/.test(t))out.push(t)}
document.querySelectorAll('[placeholder],[title],[aria-label]').forEach(e=>{['placeholder','title','aria-label'].forEach(a=>{const v=e.getAttribute(a);if(v)out.push('@'+a+':'+v)})});return out}"""
def crawl(lang):
    res={}
    with sync_playwright() as p:
        b,ctx,pg,errs=page(p,lang)
        pg.goto(f'http://127.0.0.1:{PORT}/ASTRION-WEB/index.html');pg.wait_for_timeout(1200)
        secs=pg.evaluate("[...document.querySelectorAll('section[id]')].map(s=>s.id)")
        for sid in secs:
            pg.evaluate(f"show('{sid}')");pg.wait_for_timeout(150)
            if sid=='universe':
                for tab in ['overview','planner','transit','stellar','spectra','campaigns','knowledge','guided','offline']:
                    pg.evaluate(f"selectUniverseTab('{tab}')");pg.wait_for_timeout(120)
                    res[f'u:{tab}']=pg.evaluate(JS)
            res[sid]=pg.evaluate(JS)
        res['_errs']=errs
        b.close()
    return res
if __name__=='__main__':
    s=serve()
    es=crawl('es');en=crawl('en')
    Path('/tmp/astrion-crawl.json').write_text(json.dumps({'es':es,'en':en},ensure_ascii=False),encoding='utf8')
    print('errors es',es['_errs'][:5],'en',en['_errs'][:5])
    left={}
    for k in es:
        if k=='_errs':continue
        a=set(es[k]);b=set(en.get(k,[]))
        for t in a&b:
            left.setdefault(t,[]).append(k)
    items=sorted(left)
    print(len(items))
    for t in items:print(t[:90],'|',left[t][0])
