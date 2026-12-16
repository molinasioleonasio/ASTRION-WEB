import sys,json,re,subprocess,struct,tempfile
from html.parser import HTMLParser
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from harness import *
R=[]
def rec(name,ok,detail=''):
    R.append((name,ok,detail));print(('PASS ' if ok else 'FAIL ')+name+(' :: '+str(detail)[:230] if detail else ''))
ROOT=Path(__file__).resolve().parents[1]
BASELINE='4b49e6c4a3ef4a433b80312b83a6e98ebc910b4d'
new=(ROOT/'index.html').read_text(encoding='utf8')
base=subprocess.check_output(['git','-C',str(ROOT),'show',f'{BASELINE}:index.html'],text=True)
def ids(t):return re.findall(r'\bid="([^"]+)"',re.sub(r'<script.*?</script>','',t,flags=re.S))
# T1 static IDs: duplicates + preservation
import collections
dn=[k for k,v in collections.Counter(ids(new)).items() if v>1];db=[k for k,v in collections.Counter(ids(base)).items() if v>1]
rec('static IDs are unique',not dn,dn)
miss=set(ids(base))-set(ids(new));rec('all baseline IDs still present',not miss,sorted(miss)[:10])
# T2 functions preserved
fn=lambda t:set(re.findall(r'function\s+([A-Za-z_$][\w$]*)\s*\(',t))|set(re.findall(r'window\.([A-Za-z_$][\w$]*)\s*=',t))
mf=fn(base)-fn(new);rec('all baseline functions/window handlers still defined',not mf,sorted(mf))
nf=sorted(fn(new)-fn(base));print('  new functions:',nf)
# T3 storage keys preserved
keys=lambda t:set(re.findall(r"""['"]((?:astra|astrion)[\w:-]*)['"]""",t))
old_keys,new_keys=keys(base),keys(new)
rec('all previous storage keys remain present',old_keys<=new_keys,sorted(old_keys-new_keys))
rec('only the NASA privacy preference adds a storage key',new_keys-old_keys=={'astrion_external_services_enabled_v1'},sorted(new_keys-old_keys))
rec('no emoji icons left in source (excl. arrows ↗)',not re.search('[\U0001F300-\U0001FAFF\u2600-\u27BF\u3030]',re.sub('[☉⊕]','',new)))
rec('Chrome translate protection present',all(x in new for x in ['<html lang="es" translate="no" class="notranslate">','<meta name="google" content="notranslate"/>','translate="no"']))
rec('transit and Doppler modules present',all(x in new for x in ['function calculateTransit()','function updateTransitScene()','function updateDoppler()','id="u-transit"','id="uDopplerCard"']))

class LocalReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls=[]
        self.fragments=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        name='href' if tag in ('a','link') else 'src' if tag in ('script','img','source','iframe','audio','video') else None
        if name and attrs.get(name):
            self.urls.append(attrs[name])
            if tag=='a' and attrs[name].startswith('#'):
                self.fragments.append(attrs[name][1:])

class Scripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts=[]
        self.active=False
    def handle_starttag(self,tag,attrs):
        if tag=='script' and not dict(attrs).get('src'):
            self.active=True
            self.scripts.append('')
    def handle_endtag(self,tag):
        if tag=='script':
            self.active=False
    def handle_data(self,data):
        if self.active:
            self.scripts[-1]+=data

parser=LocalReferences();parser.feed(new)
static_urls=[]
for url in parser.urls:
    if re.match(r'^(?:[a-z][a-z0-9+.-]*:|//|#)',url,re.I):
        continue
    if url.startswith('/ASTRION-WEB/'):
        rel=url[len('/ASTRION-WEB/'):]
    elif url.startswith('/'):
        continue
    else:
        rel=url
    path=(ROOT/rel.split('?',1)[0].split('#',1)[0])
    if rel and not path.is_file():
        static_urls.append(url)
rec('local links and resources resolve',not static_urls,sorted(set(static_urls))[:15])
rec('internal fragment links resolve',set(parser.fragments)<=set(ids(new)),sorted(set(parser.fragments)-set(ids(new)))[:15])
manifest=json.loads((ROOT/'manifest.webmanifest').read_text(encoding='utf8'))
manifest_ok=(manifest.get('name')=='ASTRION UNIVERSE' and manifest.get('id')=='/ASTRION-WEB/' and manifest.get('start_url')=='/ASTRION-WEB/' and manifest.get('scope')=='/ASTRION-WEB/')
icon_errors=[]
for icon in manifest.get('icons',[]):
    icon_path=ROOT/icon.get('src','').removeprefix('/ASTRION-WEB/')
    if not icon_path.is_file():
        icon_errors.append(icon.get('src'))
        continue
    data=icon_path.read_bytes()
    if len(data)<24 or data[:8]!=b'\x89PNG\r\n\x1a\n':
        icon_errors.append(icon.get('src')+' (invalid PNG)')
    else:
        width,height=struct.unpack('>II',data[16:24])
        expected=icon.get('sizes','').split('x')
        if len(expected)!=2 or (width,height)!=(int(expected[0]),int(expected[1])):
            icon_errors.append(icon.get('src')+f' ({width}x{height})')
rec('manifest JSON, scope, and icon dimensions are valid',manifest_ok and not icon_errors,icon_errors)
syntax_errors=[]
for html_name in ('index.html','privacy.html'):
    script_parser=Scripts()
    script_parser.feed((ROOT/html_name).read_text(encoding='utf8'))
    for index,script in enumerate(script_parser.scripts):
        with tempfile.NamedTemporaryFile(mode='w',suffix='.js',encoding='utf8') as file:
            file.write(script);file.flush()
            result=subprocess.run(['node','--check',file.name],capture_output=True,text=True)
            if result.returncode:
                syntax_errors.append(f'{html_name} script {index+1}: {result.stderr.strip()}')
result=subprocess.run(['node','--check',str(ROOT/'sw.js')],capture_output=True,text=True)
if result.returncode:
    syntax_errors.append(f'sw.js: {result.stderr.strip()}')
rec('application, privacy, and service worker JavaScript syntax',not syntax_errors,syntax_errors[:2])
s=serve()
with sync_playwright() as p:
    # T4 runtime: every section/tab, both langs, errors + overflow
    for lang in ['es','en']:
        for width,height in [(360,740),(390,800)]:
            b,ctx,pg,errs=page(p,lang,width,height)
            pg.goto(f'http://127.0.0.1:{PORT}/ASTRION-WEB/index.html');pg.wait_for_timeout(1200)
            secs=pg.evaluate("[...document.querySelectorAll('section[id]')].map(s=>s.id)")
            over=[]
            for sid in secs:
                pg.evaluate(f"show('{sid}')");pg.wait_for_timeout(150)
                if sid=='universe':
                    for t in pg.evaluate("[...document.querySelectorAll('.u-tab')].map(b=>b.dataset.uTab)"):
                        pg.evaluate(f"selectUniverseTab('{t}')");pg.wait_for_timeout(100)
                        if pg.evaluate("document.documentElement.scrollWidth>window.innerWidth+1"):over.append('u:'+t)
                if pg.evaluate("document.documentElement.scrollWidth>window.innerWidth+1"):over.append(sid)
            label=f'{width}x{height}px {lang}'
            rec(f'[{label}] {len(secs)} sections + universe tabs: no JS errors',not errs,errs[:3])
            rec(f'[{label}] no horizontal overflow',not over,over)
            dyn=pg.evaluate("(()=>{const c={};document.querySelectorAll('[id]').forEach(e=>c[e.id]=(c[e.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1)})()")
            rec(f'[{label}] duplicate IDs in live DOM',not dyn or set(dyn)<=set(db),dyn)
            b.close()
    # T5 language switch live, persistence, no reload
    b,ctx,pg,errs=page(p,'es')
    pg.goto(f'http://127.0.0.1:{PORT}/ASTRION-WEB/index.html');pg.wait_for_timeout(1000)
    pg.evaluate("show('observatory');window.__marker=1;show('universe');openSettings()")
    pg.select_option('#languageSelect','en');pg.wait_for_timeout(500)
    rec('language changes live (no reload)',pg.evaluate("window.__marker===1 && document.documentElement.lang==='en'"))
    rec('language stored',pg.evaluate("localStorage.getItem('astrion_language_v1')")=='en')
    rec('dynamic lunar phase translates live to English',pg.evaluate("document.getElementById('moonPhaseName').textContent===moonPhaseDisplayName(lunarData(document.getElementById('moonDate').value).name)"))
    en_txt=pg.evaluate("document.body.innerText")
    rec('no Spanish in Universe view after live switch (spot check)','Simulá' not in en_txt and 'Ejecutar modelo' not in en_txt)
    pg.reload();pg.wait_for_timeout(900);pg.evaluate('openSettings()')
    rec('language persists after reload',pg.evaluate("document.documentElement.lang")=='en')
    pg.evaluate("document.getElementById('moonDate').value='2026-12-16';updateMoonPhase()")
    pg.select_option('#languageSelect','es');pg.wait_for_timeout(400)
    rec('switch back to Spanish restores text',pg.evaluate("document.getElementById('u-transit').innerText.includes('Ejecutar modelo de tránsito')"))
    rec('dynamic lunar phase restores Spanish',pg.evaluate("document.getElementById('moonPhaseName').textContent===lunarData(document.getElementById('moonDate').value).name"))
    rec('no errors during switching',not errs,errs[:3]);b.close()
    b,ctx,pg,errs=page(p,'es')
    pg.goto(f'http://127.0.0.1:{PORT}/ASTRION-WEB/privacy.html');pg.wait_for_timeout(300)
    rec('privacy policy opens locally',pg.title()=='Privacidad · ASTRION V15.5.0')
    pg.evaluate("setPolicyLanguage('en')")
    rec('privacy language setting persists',pg.evaluate("document.documentElement.lang==='en' && localStorage.getItem('astrion_language_v1')==='en'"))
    rec('no JavaScript errors on privacy page',not errs,errs[:3]);b.close()
    # Transit geometry, Doppler calculation, and default external-service privacy setting
    b,ctx,pg,errs=page(p,'es')
    nasa_requests=[]
    pg.on('request',lambda request:nasa_requests.append(request.url) if 'nasa.gov' in request.url else None)
    pg.goto(f'http://127.0.0.1:{PORT}/ASTRION-WEB/index.html');pg.wait_for_timeout(1000)
    pg.evaluate("""()=>{
      selectUniverseTab('transit');
      document.getElementById('uPlanetRadius').value='10';
      document.getElementById('uTransitPos').value='0';
      updateTransitScene();
    }""")
    transit=pg.evaluate("document.getElementById('uTsReadout').innerText")
    rec('transit geometry calculates central overlap','Tránsito completo' in transit and '0.8386%' in transit,transit)
    pg.evaluate("""()=>{
      document.getElementById('uDopplerV').value='15000';
      updateDoppler();
    }""")
    red=pg.evaluate("document.getElementById('uDopplerReadout').innerText")
    pg.evaluate("""()=>{
      document.getElementById('uDopplerV').value='-15000';
      updateDoppler();
    }""")
    blue=pg.evaluate("document.getElementById('uDopplerReadout').innerText")
    rec('Doppler redshift and blueshift calculate wavelength','689.1 nm' in red and '623.5 nm' in blue,(red,blue))
    rec('NASA API calls are disabled by default',pg.evaluate("isExternalServicesEnabled()===false") and not nasa_requests,nasa_requests)
    rec('no JavaScript errors in transit/Doppler tests',not errs,errs[:3]);b.close()
    # T6 data preservation
    b,ctx,pg,errs=page(p,'es')
    seed={'astra_lab_v1_records':json.dumps([{"id":"r1","kind":"observación","title":"Prueba","text":"Nota previa","date":"2026-01-01"}]),
     'astrion_research_projects_v1':json.dumps([{"id":"p1","title":"Proyecto previo","area":"Astronomía"}]),
     'astrion_watchlist_v1':json.dumps(["Sirius"]),'astrion_theme':'pink','astrion_language_v1':'es',
     'astrion_v11_exoplanet_favorites':json.dumps(["TRAPPIST-1 e"]),'astrion_telescope_profiles_v1':json.dumps([{"id":"t1","name":"Equipo previo"}])}
    pg.goto(f'http://127.0.0.1:{PORT}/ASTRION-WEB/index.html')
    pg.evaluate("s=>{for(const k in s)localStorage.setItem(k,s[k])}",seed);pg.reload();pg.wait_for_timeout(1000)
    for sid in ['archive','research','observatory','exoplanets']:
        pg.evaluate(f"show('{sid}')");pg.wait_for_timeout(150)
    pg.evaluate('openSettings()');pg.select_option('#languageSelect','en');pg.wait_for_timeout(300);pg.select_option('#languageSelect','es');pg.wait_for_timeout(300)
    after=pg.evaluate("k=>k.map(x=>localStorage.getItem(x))",list(seed))
    same=[after[i]==v for i,v in enumerate(seed.values())]
    rec('existing local data not modified by load/navigation/language switch',all(same),[k for k,sm in zip(seed,same) if not sm])
    rec('legacy records still shown in Archive','Nota previa' in pg.evaluate("document.getElementById('archive').innerText") or 'Prueba' in pg.evaluate("document.getElementById('archive').innerText"))
    b.close()
    # T7 PWA
    b,ctx,pg,errs=page(p,'es')
    pg.goto(f'http://127.0.0.1:{PORT}/ASTRION-WEB/index.html');pg.wait_for_timeout(2500)
    sw=pg.evaluate("navigator.serviceWorker?navigator.serviceWorker.getRegistration().then(r=>!!r):false")
    rec('service worker registers',bool(sw))
    ck=pg.evaluate("caches.keys()");rec('shell cache created',any('15.5.0' in k for k in ck),ck)
    ctx.set_offline(True)
    try:
        pg.reload();pg.wait_for_timeout(1200);ok=pg.evaluate("!!document.querySelector('.logo')")
    except Exception as e: ok=False
    rec('app shell loads offline',ok)
    man=json.loads((ROOT/'manifest.webmanifest').read_text(encoding='utf8'));rec('manifest valid JSON',bool(man.get('name')),man.get('start_url'))
    b.close()
json.dump(R,open('/tmp/astrion-suite-results.json','w'))
print('SUMMARY',sum(1 for r in R if r[1]),'pass',sum(1 for r in R if not r[1]),'fail')
