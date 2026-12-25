import subprocess,re,html,json,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def g(u,b=False):
    r=subprocess.run(['curl','-sL','--max-time','50',u],capture_output=True).stdout;return r if b else r.decode('utf8','ignore')
P=sys.argv[1].split()
def f(s):
    h=g('https://opengameart.org/content/'+s);lic=sorted(set(re.findall(r"license-name'>([^<]+)<",h)))
    d=re.search(r'field-name-body.*?<div class="field-item even"[^>]*>(.*?)</div>',h,re.S);d=html.unescape(re.sub('<[^>]+>',' ',d[1])) if d else ''
    au=re.search(r"username'?[^>]*>([^<]+)<",h) or re.search(r'field-name-author-submitter.*?<a[^>]*>([^<]+)</a>',h,re.S)
    tg=re.findall(r'field_art_tags_tid=[^"]*">([^<]+)<',h)
    fl=list(dict.fromkeys(re.findall(r'href="(https://opengameart.org/sites/default/files/[^"]+\.(?:mp3|ogg|wav|flac))"',h)))
    fl=sorted(fl,key=lambda x:('.wav' in x or '.flac' in x))[:1]
    o=[]
    for i,u in enumerate(fl):
        p=Path(f'{s[:34]}_{i}'+u[u.rfind('.'):]);
        if not p.exists():p.write_bytes(g(u,True))
        o.append([p.name,u])
    return dict(s=s,lic=lic,autor=au and au[1],tags=tg[:10],desc=re.sub(r'\s+',' ',d)[:230],arq=o)
with ThreadPoolExecutor(8) as e:R=list(e.map(f,P))
old=json.load(open('info.json')) if Path('info.json').exists() else [];json.dump(old+R,open('info.json','w'),ensure_ascii=False)
for r in R:print(r['s'],r['lic'],r['autor'],r['tags'],'|',r['desc'],'|',[a[0] for a in r['arq']])
