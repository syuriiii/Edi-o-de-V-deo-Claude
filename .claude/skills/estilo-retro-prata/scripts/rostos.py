import cv2,json,glob,os
P='PROJETO_AQUI/rt/'; T=json.load(open(P+'src_fotos.json')); R={}
for k in T:
    a=cv2.imread(P+f'public/f/{k}.jpg'); h,w=a.shape[:2]; r=[]
    for M in(640,1280):
        s=M/max(w,h); b=cv2.resize(a,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA); d=cv2.FaceDetectorYN.create('/root/.u2net/yunet.onnx','',(b.shape[1],b.shape[0]),.6,.3,500); _,f=d.detect(b)
        for q in(f if f is not None else []):
            x,y,W,H=q[:4]/s; bx=[round(float(v),4) for v in(x/w,y/h,(x+W)/w,(y+H)/h)]
            if not any(min(bx[2],c[2])>max(bx[0],c[0])+.3*(bx[2]-bx[0]) and min(bx[3],c[3])>max(bx[1],c[1])+.3*(bx[3]-bx[1]) for c in r): r.append(bx)
    R[k]=r
json.dump(R,open('PROJETO_AQUI/rostos.json','w')); print({k:len(v) for k,v in list(R.items())[:40]})
