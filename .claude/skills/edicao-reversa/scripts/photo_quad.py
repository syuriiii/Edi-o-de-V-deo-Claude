import cv2,numpy as np,json
def fit_quad(img,r,thr=244,pad=60):
    x,y,w,h=r; x0,y0=max(0,x-pad),max(0,y-pad); x1,y1=min(1080,x+w+pad),min(1920,y+h+pad)
    mn=img[y0:y1,x0:x1].astype(int).min(2)
    m=(mn<thr).astype(np.uint8)
    # restrict to around the expected rect (avoid neighbouring photo)
    lim=np.zeros_like(m); lim[pad-30:pad+h+30, pad-30:pad+w+30]=1; m&=lim
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4])
    cnt,_=cv2.findContours((lab==k).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    rr=cv2.minAreaRect(max(cnt,key=cv2.contourArea))
    box=cv2.boxPoints(rr)+np.float32([x0,y0])
    # order TL,TR,BR,BL
    s=box.sum(1); d=box[:,0]-box[:,1]
    return np.float32([box[np.argmin(s)],box[np.argmax(d)],box[np.argmax(s)],box[np.argmin(d)]]),rr
if __name__=="__main__":
    ph=json.load(open('photos.json'))['7208']; p=cv2.imread('cardsrc/plate_7208.png')
    for r in ph:
        q,rr=fit_quad(p,r); print(q.round(1).tolist(),rr)
def fit_lines(img,r,ranges,thr=242,pad=60):
    """ranges: dict side->(a,b) absolute coord range along the edge to sample"""
    x,y,w,h=r; mn=img.astype(int).min(2)
    m=np.zeros((1920,1080),np.uint8); y0,y1=max(0,y-30),min(1920,y+h+30); x0,x1=max(0,x-30),min(1080,x+w+30)
    m[y0:y1,x0:x1]=(mn[y0:y1,x0:x1]<thr)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); m=(lab==k)
    L={}
    for s,(a,b) in ranges.items():
        pts=[]
        for u in range(int(a),int(b),2):
            if s in "LR":
                row=np.nonzero(m[u])[0]
                if len(row): pts.append((row[0] if s=="L" else row[-1]+1,u))
            else:
                col=np.nonzero(m[:,u])[0]
                if len(col): pts.append((u,col[0] if s=="T" else col[-1]+1))
        p=np.array(pts,np.float64)
        if s in "LR": A=np.c_[p[:,1],np.ones(len(p))]; bb=p[:,0]
        else: A=np.c_[p[:,0],np.ones(len(p))]; bb=p[:,1]
        keep=np.ones(len(p),bool)
        for _ in range(5):
            c=np.linalg.lstsq(A[keep],bb[keep],rcond=None)[0]; res=np.abs(A@c-bb); keep=res<max(1.0,np.median(res)*3)
        L[s]=c
    def inter(v,hh):
        a,b=L[v]; c,d=L[hh]; yy=(c*b+d)/(1-c*a); return (a*yy+b,yy)
    return np.float32([inter("L","T"),inter("R","T"),inter("R","B"),inter("L","B")]),L
