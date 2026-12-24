"""Folha com TODAS as imagens da timeline já recortadas como vão aparecer (confira enquadramento e o checklist
de conteúdo antes de renderizar). Uso: python3 previa_imagens.py <projeto>  ->  <projeto>/trabalho/previa_imagens.jpg"""
import sys,os,json,glob
from PIL import Image,ImageDraw
sys.argv=[sys.argv[0],sys.argv[1]]
P=sys.argv[1]; cfg=json.load(open(os.path.join(P,"timeline.json")))
SK=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(SK,"montar.py")).read()
ns={"__file__":os.path.join(SK,"montar.py"),"P":P}
exec(src.split("FONT=ImageFont")[0].replace("A=ap.parse_args()","A=ap.parse_args([P])"),ns)
th=[]
for t,p,mode,o in ns["TL"]:
    if not p: continue
    im=Image.fromarray(ns["prep_box"](p,o).astype("uint8")) if mode=="box" else Image.open(p).convert("RGB")
    im.thumbnail((300,300)); th.append((t,mode,im))
s=Image.new("RGB",(310*6,310*((len(th)+5)//6)),"gray")
for k,(t,m,im) in enumerate(th):
    s.paste(im,((k%6)*310,(k//6)*310)); ImageDraw.Draw(s).text(((k%6)*310+3,(k//6)*310+3),f"{t:.2f}s {m}",fill="red")
o=os.path.join(P,"trabalho","previa_imagens.jpg"); s.save(o); print(o)
