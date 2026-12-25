"""Baixa cenas (backdrops em resolução original) de um filme ou série do TMDB e monta uma folha de contato.
Uso: python3 buscar_cenas_tmdb.py "<título>" <pasta_saida> [movie|tv] [max=16]
Saída: <pasta>/NN_<id>.jpg e <pasta>/_folha.jpg (abra a folha, escolha pelo índice NN)."""
import sys,re,os,subprocess,urllib.parse
from PIL import Image,ImageDraw
def get(u): return subprocess.run(["curl","-sfL","-m","40","-A","Mozilla/5.0","-H","Accept-Language: en-US",u],capture_output=True,check=True).stdout
q,out=sys.argv[1],sys.argv[2]; kind=sys.argv[3] if len(sys.argv)>3 else "movie"; mx=int(sys.argv[4]) if len(sys.argv)>4 else 16
os.makedirs(out,exist_ok=True)
h=get(f"https://www.themoviedb.org/search/{kind}?query="+urllib.parse.quote(q)).decode()
slug=re.search(rf'href="/{kind}/(\d+[^"?#/]*)"',h).group(1); print("tmdb:",slug)
h=get(f"https://www.themoviedb.org/{kind}/{slug}/images/backdrops").decode()
ids=[]
for i in re.findall(r'/t/p/[^/"]+/([A-Za-z0-9]+\.jpg)',h):
    if i not in ids: ids.append(i)
th=[]
for n,i in enumerate(ids[:mx]):
    p=f"{out}/{n:02d}_{i}"
    if not os.path.exists(p): open(p,"wb").write(get("https://image.tmdb.org/t/p/original/"+i))
    th.append(Image.open(p).convert("RGB").resize((320,180)))
if th:
    rows=(len(th)+3)//4; s=Image.new("RGB",(1280,180*rows))
    for k,im in enumerate(th):
        s.paste(im,((k%4)*320,(k//4)*180)); ImageDraw.Draw(s).text(((k%4)*320+4,(k//4)*180+4),f"{k:02d}",fill="red")
    s.save(f"{out}/_folha.jpg"); print("folha:",f"{out}/_folha.jpg")
