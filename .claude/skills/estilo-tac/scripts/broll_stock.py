#!/usr/bin/env python3
"""Busca B-roll GRATUITO (uso comercial) no Mixkit e no Coverr e monta uma folha de miniaturas para escolher.
Substitui a busca do Magnific (removida). Pexels/Pixabay só com chave de API própria (não há aqui).

Uso:
  broll_stock.py busca <pasta> "<termo em inglês p/ Coverr>" "<tags-mixkit,separadas-por-virgula>"
      -> <pasta>/contato.jpg (miniaturas numeradas) + <pasta>/itens.json   (olhe a folha e escolha pela IMAGEM)
  broll_stock.py licenca <pasta> N [N ...]
      -> confere a licença na página do clipe. Mixkit: só "Free" (Stock Video Free License); "Restricted" NÃO usar.
  broll_stock.py baixar <pasta> N <saida.mp4>
      -> baixa o MP4 1080p oficial (depois: broll_preparar.py <saida.mp4> <seg> public/broll/bN.mp4 --in X)
Busque em inglês por ação + ambiente + enquadramento ("signing contract close up", "business team meeting office").
"""
import sys,re,json,os,subprocess,urllib.parse,html as H
cmd=sys.argv[1]; out=sys.argv[2]
def get(u):
    return subprocess.run(["curl","-sL","--max-time","40",u],capture_output=True).stdout.decode("utf8","ignore")
if cmd=="licenca":
    its=json.load(open(f"{out}/itens.json"))
    for n in map(int,sys.argv[3:]):
        it=its[n]; h=get(it["pagina"])
        lic=(re.findall(r'"copyrightNotice":"([^"]+)"',h) or ["Coverr License (gratuita, uso comercial)" if it["src"]=="coverr" else "?"])[0]
        print(n,it["pagina"],"->",lic, "OK" if lic in ("Free","Mixkit Stock Video Free License") or it["src"]=="coverr" else "NAO USAR")
    sys.exit()
if cmd=="baixar":
    it=json.load(open(f"{out}/itens.json"))[int(sys.argv[3])]
    subprocess.run(["curl","-sL","--max-time","180","-o",sys.argv[4],it["mp4"]],check=True); print("->",sys.argv[4],it["pagina"]); sys.exit()
qc=sys.argv[3]; qm=sys.argv[4] if len(sys.argv)>4 else ""
os.makedirs(out,exist_ok=True)
items=[]
if qm:
    for q in qm.split(","):
        h=get(f"https://mixkit.co/free-stock-video/{q}/")
        ids=re.findall(r'href="/free-stock-video/([a-z0-9-]+-(\d+))/"',h); u=[]
        [u.append(i) for i in ids if i not in u]
        for slug,i in u[:16]:
            items.append({"src":"mixkit","titulo":slug.rsplit("-",1)[0].replace("-"," "),"pagina":f"https://mixkit.co/free-stock-video/{slug}/",
              "lic":"verificar","thumb":f"https://assets.mixkit.co/videos/{i}/{i}-thumb-720-0.jpg","mp4":f"https://assets.mixkit.co/videos/{i}/{i}-1080.mp4"})
if qc:
    h=get("https://coverr.co/s?q="+urllib.parse.quote(qc))
    for href,tit in re.findall(r'<a class="video-link" title="([^"]+)" href="([^"]+)"',h) and [(b,a) for a,b in re.findall(r'<a class="video-link" title="([^"]+)" href="([^"]+)"',h)]:
        items.append({"src":"coverr","titulo":H.unescape(tit),"pagina":"https://coverr.co"+href,"lic":"Coverr License (free)","thumb":None,"mp4":None})
    vids=re.findall(r'https://cdn\.coverr\.co/videos/([^/"]+)/360p\.mp4',h)
    seen=[];[seen.append(v) for v in vids if v not in seen]
    cv=[i for i in items if i["src"]=="coverr"]
    for i,v in zip(cv,seen):
        i["thumb"]=f"https://cdn.coverr.co/videos/{v}/thumbnail?width=640"; i["mp4"]=f"https://cdn.coverr.co/videos/{v}/1080p.mp4"
items=[i for i in items if i["thumb"]][:28]
for k,i in enumerate(items):
    subprocess.run(["curl","-sL","--max-time","30","-o",f"{out}/t{k:02d}.jpg",i["thumb"]])
json.dump(items,open(f"{out}/itens.json","w"),ensure_ascii=False,indent=1)
for k,i in enumerate(items): print(k,i["src"],i["titulo"],"|",i["lic"])
# folha de contato
fs=[f"{out}/t{k:02d}.jpg" for k in range(len(items)) if os.path.getsize(f"{out}/t{k:02d}.jpg")>1000]
from PIL import Image,ImageDraw
W=320;Hh=180;cols=4;rows=(len(items)+cols-1)//cols
sheet=Image.new("RGB",(cols*W,rows*Hh),"black");d=ImageDraw.Draw(sheet)
for k in range(len(items)):
    try: im=Image.open(f"{out}/t{k:02d}.jpg").convert("RGB")
    except: continue
    im.thumbnail((W,Hh)); x,y=(k%cols)*W,(k//cols)*Hh; sheet.paste(im,(x,y)); d.rectangle([x,y,x+34,y+22],fill="black"); d.text((x+4,y+4),str(k),fill="yellow")
sheet.save(f"{out}/contato.jpg",quality=80)
