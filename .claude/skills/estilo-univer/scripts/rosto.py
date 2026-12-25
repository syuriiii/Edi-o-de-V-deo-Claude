# nenhum texto na cara de ninguém: detecta rostos no quadro (com o zoom/deslocamento aplicados) x área de cada texto
# precisa de yunet.onnx na pasta do projeto (opencv_zoo, face_detection_yunet_2023mar.onnx)
import cv2,json,os,subprocess,numpy as np
os.makedirs('tst',exist_ok=True);subprocess.run('ffmpeg -v error -y -i rm/public/base.mp4 -vf fps=2,scale=540:960 -pix_fmt bgr24 -f rawvideo tst/p.raw',shell=True,check=True)
D=json.load(open('rm/src/dados.json'));A=np.memmap('tst/p.raw',np.uint8,'r').reshape(-1,960,540,3);det=cv2.FaceDetectorYN.create('yunet.onnx','',(540,960),.6)
def seg(f): return max(i for i,s in enumerate(D['segs']) if s['t0']<=f)
bad={}
for t in np.arange(0,D['total']/30-5.6,.5):
    f=int(t*30);i=seg(f);s=D['segs'][i]
    if s['sec']=='vinheta': continue
    j=int(round(t*2))
    if j>=len(A): continue
    im=np.ascontiguousarray(A[j])
    _,F=det.detect(im); k=(f-s['t0'])/s['nf'];z=(1.045-.045*k if i%2 else 1+.045*k)
    H=[h for h in D['H'] if h['a']+.2<t<h['b']-.2]; h=H[0] if H else None
    dy=s['dy'] if h and h['tipo'] in('serie','site','posters') else 0
    if h and h['tipo']=='titulo': z+=.055
    R=[('legenda',125,1375,955,1500)]
    if h and h['tipo']=='titulo': R.append(('titulo '+h['big'],125,1090,955,1290))
    if dy: R.append(('painel '+h.get('big','site'),0,0,1080,780))
    for q in (F if F is not None else []):
        x,y,w,hh=q[:4]*2
        if w<70: continue
        x0=(x-540)*z+540;x1=(x+w-540)*z+540;y0=(y-691)*z+691+dy;y1=(y+hh-691)*z+691+dy
        for n,a,b,c,d in R:
            ox=min(x1,c)-max(x0,a);oy=min(y1,d)-max(y0,b)
            if ox>12 and oy>.12*(y1-y0): bad.setdefault((i,n),[]).append((round(float(t),1),int(x0),int(y0),int(x1),int(y1)))
for k,v in bad.items(): print(k,len(v),v[0],v[-1])
print('fim')
