import re,urllib.parse,subprocess
from concurrent.futures import ThreadPoolExecutor
def g(u): return subprocess.run(['curl','-sL','-m','18',u],capture_output=True,text=True,errors='ignore').stdout
Q=['chiptune','8-bit funk','synthwave','retro disco','arcade','chip dance','80s']
def s(q): return re.findall(r'href="(/content/[^"#?]+)"><img|field-name-title.*?href="(/content/[^"]+)"',g('https://opengameart.org/art-search-advanced?'+urllib.parse.urlencode({'keys':q,'field_art_type_tid[]':12,'sort_by':'count','sort_order':'DESC','items_per_page':24})),re.S)
with ThreadPoolExecutor(4) as ex: L=[a or b for r in ex.map(s,Q) for a,b in r]
L=list(dict.fromkeys(L))[:45]
def p(u):
    h=g('https://opengameart.org'+u); lic=re.findall(r"license-name'>([^<]+)|license-name\">([^<]+)",h)
    t=re.search(r'<title>(.*?)\|',h,re.S); f=re.findall(r'https://opengameart.org/sites/default/files/[^"]+?\.(?:mp3|ogg|wav)',h)
    return u,(t.group(1).strip() if t else ''),[a or b for a,b in lic],list(dict.fromkeys(f))[:3]
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(p,L):
        if any('CC0' in x or 'CC-BY 3' in x or 'CC-BY 4' in x for x in r[2]) and r[3]: print(*r,sep=' | ')
