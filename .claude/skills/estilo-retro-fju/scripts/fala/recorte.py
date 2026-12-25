# recorte.py <parte> <de>  -> recorta o fundo de cada bloco escolhido (RVM), gera quadros prontos p/ o Remotion
import onnxruntime as ort,cv2,json,os,sys,numpy as np
k,K=int(sys.argv[1]),int(sys.argv[2]);S=json.load(open('final/seg.json'))['segmentos_detalhe'];O='../remotion/public/fala'
so=ort.SessionOptions();so.intra_op_num_threads=2;m=ort.InferenceSession('../modelos/rvm_resnet50_fp32.onnx',so)
W,H=1280,720;cont={};plano=[]
for s in S:
    b=s['bloco'];n0=cont.get(b,0);plano.append((s,n0));cont[b]=n0+s['q1']-s['q0']
json.dump(cont,open(O+'/quadros.json','w')) if os.path.isdir(O) else None
el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))
def salva(b,i,f,fg,a,vi):
    p=f'{O}/{b}';os.makedirs(p,exist_ok=True)
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC) if vi else a
    a=np.clip((a-.14)/.72,0,1);n,l,st,_=cv2.connectedComponentsWithStats((a>.05).astype(np.uint8))
    for q in range(1,n):
        z=l==q
        if st[q,4]<900 or a[z].max()<.8:a[z]=0
    if vi:
        f=cv2.resize(f,(W,H),interpolation=cv2.INTER_LANCZOS4);fg=cv2.resize(fg,(W,H),interpolation=cv2.INTER_CUBIC);g=cv2.GaussianBlur(f,(0,0),1.6);f=np.clip(f*1.45-g*.45,0,255)
        f=f[:,::-1];fg=fg[:,::-1];a=a[:,::-1]
    A=a[...,None];cor=np.where(A>.93,f,fg*255*(1-np.clip((A-.5)/.43,0,1))+f*np.clip((A-.5)/.43,0,1)).astype(np.float32)
    if not vi:g=cv2.GaussianBlur(cor,(0,0),1.3);cor=np.clip(cor*1.25-g*.25,0,255)
    d=cv2.GaussianBlur(cv2.dilate(a.astype(np.float32),el),(0,0),.9);d=np.clip((d-.3)/.4,0,1)[...,None]   # contorno creme de figurinha
    creme=np.array([217,240,255],np.float32);al=np.maximum(d,A);rgb=cor*A+creme*(1-A)
    cv2.imwrite(f'{p}/{i:04d}.webp',np.dstack([rgb,al*255]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
    cv2.imwrite(f'{p}/r{i:04d}.jpg',f.clip(0,255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,91])
for j,(s,n0) in enumerate(plano):
    if j%K!=k:continue
    vi=s['arq']==0;c=cv2.VideoCapture('brutos/'+('virginia' if vi else 'yuri')+'.mov');pre=min(12,s['q0']);c.set(cv2.CAP_PROP_POS_FRAMES,s['q0']-pre);r=[np.zeros((1,1,1,1),np.float32)]*4
    for q in range(-pre,s['q1']-s['q0']):
        ok,f=c.read()
        if not ok:break
        fg,a,*r=m.run(None,dict(src=f[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.6 if vi else .4],np.float32)))
        if q>=0:salva(s['bloco'],n0+q,f,fg[0].transpose(1,2,0)[:,:,::-1],a[0,0],vi)
    print(s['bloco'],n0,s['q1']-s['q0'],flush=True)
