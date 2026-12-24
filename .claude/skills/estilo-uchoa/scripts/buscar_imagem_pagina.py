"""Baixa a imagem principal (og:image / twitter:image) de uma página, ou a própria URL se já for imagem.
Bom para Know Your Meme, Wikipedia, Imgflip, sites de notícia e de cinema.
Uso: python3 buscar_imagem_pagina.py <url_da_pagina> <saida.jpg>"""
import sys,re,html,subprocess
def get(u):
    r=subprocess.run(["curl","-sfL","-m","40","-A","Mozilla/5.0","-D","/dev/stderr",u],capture_output=True,check=True)
    return r.stdout,("content-type: image" in r.stderr.decode("latin1").lower())
u,out=sys.argv[1],sys.argv[2]
data,is_img=get(u)
if not is_img:
    h=data.decode("utf8","ignore")
    m=re.search(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)(?::src)?["\'][^>]+content=["\']([^"\']+)',h) or \
      re.search(r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:property|name)=["\'](?:og:image|twitter:image)',h)
    if not m: sys.exit("sem og:image nesta página")
    iu=html.unescape(m.group(1)); print(iu); data,_=get(iu)
open(out,"wb").write(data)
from PIL import Image; print(out,Image.open(out).size)
