# recorte.py k K : RVM por fatia (com aquecimento), figurinha com contorno creme
import onnxruntime as ort,cv2,sys,glob,numpy as np
k,K=int(sys.argv[1]),int(sys.argv[2]);Q=sorted(glob.glob('q/*.jpg'));N=len(Q);a0,a1=N*k//K,N*(k+1)//K
so=ort.SessionOptions();so.intra_op_num_threads=1;m=ort.InferenceSession('modelos/rvm_resnet50_fp32.onnx',so)
el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15));r=[np.zeros((1,1,1,1),np.float32)]*4
lut=np.array([255*min(1,((i/255)**.80)*1.10) for i in range(256)],np.float32)
for i in range(max(0,a0-14),a1):
    F=cv2.imread(Q[i]);f=cv2.resize(F,(720,1280),interpolation=cv2.INTER_AREA)
    fg,a,*r=m.run(None,dict(src=f[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255,r1i=r[0],r2i=r[1],r3i=r[2],r4i=r[3],downsample_ratio=np.array([.4],np.float32)))
    if i<a0:continue
    a=cv2.resize(a[0,0],(1080,1920),interpolation=cv2.INTER_CUBIC);fg=cv2.resize(fg[0].transpose(1,2,0)[:,:,::-1],(1080,1920),interpolation=cv2.INTER_CUBIC)*255
    a=np.clip((a-.12)/.76,0,1);n,l,st,_=cv2.connectedComponentsWithStats((a>.05).astype(np.uint8))
    for q in range(1,n):
        if st[q,4]<4000:a[l==q]=0
    A=a[...,None];mx=np.clip((A-.5)/.43,0,1);cor=fg*(1-mx)+F*mx;cor=lut[cor.clip(0,255).astype(np.uint8)]
    g=cv2.GaussianBlur(cor,(0,0),1.6);cor=np.clip(cor*1.3-g*.3,0,255);Y=cor.mean(2,keepdims=True);cor=np.clip(Y+(cor-Y)*1.12,0,255)
    d=cv2.GaussianBlur(cv2.dilate(a.astype(np.float32),el),(0,0),1.1);d=np.clip((d-.3)/.4,0,1)[...,None]
    rgb=cor*A+np.array([217,240,255],np.float32)*(1-A)
    cv2.imwrite(f'rt/public/fala/{i:04d}.webp',np.dstack([rgb,np.maximum(d,A)*255]).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
