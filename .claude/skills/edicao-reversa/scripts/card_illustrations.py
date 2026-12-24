import numpy as np,cv2,json
P="/root/projetos/video3"
CARDS=[1578,1788,2872,3128,5668,7064,8006]
info={}
for a in CARDS:
    B=cv2.imread(f"{P}/cards/first_{a}.png").astype(np.float32)
    L=cv2.imread(f"{P}/cards/last_{a}.png").astype(np.float32)
    d=np.abs(L-B).max(2); d=cv2.GaussianBlur(d,(0,0),0.7); d=np.maximum(d-np.median(d[:1150])-2,0)
    al=np.clip((d-7)/38,0,1)
    al[(1105 if a==2872 else 1150):]=0
    al[:24]=0; al[:,:24]=0; al[:,-24:]=0
    m=(al>0.15).astype(np.uint8)
    m=cv2.dilate(m,np.ones((25,25),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros_like(m)
    for j in range(1,n):
        if st[j,4]>15000: keep[lab==j]=1
    al*=keep
    F=np.clip(B+(L-B)/np.maximum(al,0.05)[...,None],0,255)
    ys,xs=np.where(al>0.2)
    bb=[int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())]
    x0,y0,x1,y1=max(0,bb[0]-4),max(0,bb[1]-4),min(1080,bb[2]+5),min(1920,bb[3]+5)
    np.savez_compressed(f"{P}/assets/ill_{a}.npz",F=F[y0:y1,x0:x1].astype(np.uint8),A=(al[y0:y1,x0:x1]*255).astype(np.uint8))
    cv2.imwrite(f"{P}/assets/plate_{a}.png",B.astype(np.uint8))
    # label region colors: darkest saturated pixels in label band
    band=L[1150:1450]; db=np.abs(band-B[1150:1450]).max(2)
    sel=db>60
    col=np.median(band[sel],0) if sel.sum()>50 else None
    ys2=np.where(sel.any(1))[0]
    info[a]=dict(bb=[x0,y0,x1,y1],label_col=None if col is None else col.tolist(),label_y=[int(ys2.min())+1150,int(ys2.max())+1150] if len(ys2) else None)
    # preview over checker
    chk=np.full(F[y0:y1,x0:x1].shape,200,np.float32); chk[::40]=120
    pv=F[y0:y1,x0:x1]*al[y0:y1,x0:x1,None]+chk*(1-al[y0:y1,x0:x1,None])
    cv2.imwrite(f"{P}/t/ill_{a}.jpg",pv)
json.dump(info,open(f"{P}/assets/cards.json","w"),indent=0)
print(json.dumps(info))
