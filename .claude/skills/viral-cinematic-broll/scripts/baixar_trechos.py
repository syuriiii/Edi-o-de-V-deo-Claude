"""Baixa só o trecho de cada cena do plano (sem baixar o filme todo) já no formato da metade de cima do split (1080x960, 30fps, sem áudio).
uso: baixar_trechos.py plano.json pasta_saida   (plano: [{id, src, in, dur, zoom?}])
zoom (opcional, ex. 1.3): recorta o centro antes de escalar — tira moldura/borda de TV do filme."""
import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
P=json.load(open(sys.argv[1])); out=sys.argv[2]
def go(c):
    z=float(c.get("zoom",1)); pre=f"crop=iw/{z}:ih/{z}," if z>1 else ""
    vf=pre+"scale=1080:960:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:960,unsharp=5:5:0.6,fps=30,format=yuv420p"
    r=subprocess.run(["ffmpeg","-v","error","-y","-ss",str(c["in"]),"-i",c["src"],"-t",str(c["dur"]),"-vf",vf,"-an","-c:v","libx264","-crf","17","-preset","fast",f"{out}/{c['id']}.mp4"],capture_output=True,text=True)
    return c["id"],r.returncode,r.stderr[-200:]
with ThreadPoolExecutor(5) as ex:
    for x in ex.map(go,P): print(x)
