import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASELINE='4b49e6c4a3ef4a433b80312b83a6e98ebc910b4d'

class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts=[]
        self.hidden=0
    def handle_starttag(self,tag,attrs):
        if tag in ('script','style'):
            self.hidden+=1
    def handle_endtag(self,tag):
        if tag in ('script','style') and self.hidden:
            self.hidden-=1
    def handle_data(self,data):
        if not self.hidden:
            text=re.sub(r'[\U0001F1E6-\U0001F1FF\U0001F300-\U0001FAFF\u2600-\u27BF\ufe0f\u200d]','',data)
            text=re.sub(r'^[^\wÁÉÍÓÚÜÑáéíóúüñ]+|[^\wÁÉÍÓÚÜÑáéíóúüñ]+$','',text)
            text=re.sub(r'\s+',' ',text).strip()
            if text and '15.3.0' not in text and text!='Similar to the Sun':
                self.parts.append(text)

def visible_text(source):
    parser=VisibleText()
    parser.feed(source)
    return set(parser.parts)

baseline=subprocess.check_output(
    ['git','-C',str(ROOT),'show',f'{BASELINE}:index.html'],text=True
)
current=(ROOT/'index.html').read_text(encoding='utf8')
missing=sorted(visible_text(baseline)-visible_text(current))
print(f'V15.3 Spanish static text fragments retained: {len(visible_text(baseline))-len(missing)}/{len(visible_text(baseline))}')
for text in missing[:30]:
    print('MISSING:',text)
if missing:
    raise SystemExit(1)
