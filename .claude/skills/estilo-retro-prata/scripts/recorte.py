import sys,time
from rembg import new_session,remove
from PIL import Image
import sys,onnxruntime as ort
s=new_session('birefnet-general-lite')
for k in sys.argv[1:]:
    t=time.time(); a=Image.open(f'PROJETO_AQUI/rt/public/f/{k}.jpg').convert('RGB')
    r=remove(a,session=s,post_process_mask=False); r.save(f'PROJETO_AQUI/rt/public/r/{k}.png'); print(k,round(time.time()-t),flush=True)
