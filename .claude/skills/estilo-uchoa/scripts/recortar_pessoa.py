"""Recorta a pessoa em todos os quadros (RobustVideoMatting ResNet50, CPU, ~0,2 s/quadro em 1080x1920).
Uso: python3 recortar_pessoa.py <projeto> [--modelo caminho.onnx] [--inicio s --dur s --saida arq]
Saída: <projeto>/trabalho/alpha.mp4 (máscara em cinza, 30 fps, mesmo tamanho do vídeo)."""
import sys,os,subprocess,argparse,time,numpy as np,onnxruntime as ort
ap=argparse.ArgumentParser(); ap.add_argument("projeto")
ap.add_argument("--modelo",default=os.path.expanduser("~/.cache/estilo-uchoa/rvm_resnet50_fp32.onnx"))
ap.add_argument("--inicio",default="0"); ap.add_argument("--dur"); ap.add_argument("--saida"); ap.add_argument("--tam",default="1080x1920")   # ex.: 1920x1080 para vídeo deitado
a=ap.parse_args()
W,H=map(int,a.tam.split('x')); FPS=os.environ.get('FPS','30')   # FPS=24 para vídeo de 24 quadros
so=ort.SessionOptions(); so.intra_op_num_threads=os.cpu_count() or 4
sess=ort.InferenceSession(a.modelo,so,providers=["CPUExecutionProvider"])
out=a.saida or os.path.join(a.projeto,"trabalho","alpha.mp4")
cmd=["ffmpeg","-v","error","-ss",a.inicio,"-i",os.path.join(a.projeto,"bruto.mp4")]+(["-t",a.dur] if a.dur else [])+ \
    ["-vf",f"fps={FPS},scale={W}:{H}","-f","rawvideo","-pix_fmt","rgb24","-"]
dec=subprocess.Popen(cmd,stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","gray","-s",f"{W}x{H}","-r",FPS,"-i","-",
    "-c:v","libx264","-crf","8","-preset","fast","-pix_fmt","yuv420p",out],stdin=subprocess.PIPE)
rec=[np.zeros([1,1,1,1],np.float32)]*4; dr=np.array([0.25],np.float32)   # downsample 0.25 = recomendado p/ 1080p+
n=0;t0=time.time()
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    src=(np.frombuffer(b,np.uint8).reshape(H,W,3).astype(np.float32)/255).transpose(2,0,1)[None]
    fgr,pha,*rec=sess.run(None,{"src":src,"r1i":rec[0],"r2i":rec[1],"r3i":rec[2],"r4i":rec[3],"downsample_ratio":dr})
    enc.stdin.write((pha[0,0]*255).clip(0,255).astype(np.uint8).tobytes()); n+=1
    if n%300==0: print(n,f"{(time.time()-t0)/n:.3f}s/quadro",flush=True)
enc.stdin.close(); enc.wait(); print("pronto",n,"quadros ->",out)
