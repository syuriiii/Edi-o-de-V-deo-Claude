import numpy as np,cv2
W,H=1080,1920
_cache={}
def load(p):
    if p not in _cache:
        im=cv2.imread(p).astype(np.float32)
        # background: cover + heavy blur + darker
        h,w=im.shape[:2]; s=max(W/w,H/h)*1.15
        bg=cv2.resize(im,(int(w*s),int(h*s)),interpolation=cv2.INTER_AREA)
        bg=cv2.GaussianBlur(bg,(0,0),38)
        # card: width 780, rounded corners + white border
        cw=720; ch=int(round(h*cw/w)); ph=cv2.resize(im,(cw,ch),interpolation=cv2.INTER_AREA)
        B=14; R=40
        cardw,cardh=cw+2*B,ch+2*B
        card=np.full((cardh,cardw,3),255,np.float32); card[B:B+ch,B:B+cw]=ph
        m=np.zeros((cardh,cardw),np.float32); cv2.rectangle(m,(R,0),(cardw-R,cardh),1,-1); cv2.rectangle(m,(0,R),(cardw,cardh-R),1,-1)
        for cx,cy in [(R,R),(cardw-R,R),(R,cardh-R),(cardw-R,cardh-R)]: cv2.circle(m,(cx,cy),R,1,-1,lineType=cv2.LINE_AA)
        _cache[p]=(bg,card,m,im)
    return _cache[p]
def ease_back(x):
    x=min(max(x,0),1); c1=1.40158; c3=c1+1
    return 1+c3*(x-1)**3+c1*(x-1)**2
def frame(p,r,n,cy=725,rot0=-5.0,zdir=1):
    """r = frames since start, n = total frames of the insert"""
    bg,card,m,im=load(p)
    t=r/max(1,n-1)
    # background slow zoom
    bh,bw=bg.shape[:2]; z=1.0+0.05*t
    M=cv2.getRotationMatrix2D((bw/2,bh/2),0,z); M[0,2]+=W/2-bw/2; M[1,2]+=H/2-bh/2
    out=cv2.warpAffine(bg,M,(W,H),borderMode=cv2.BORDER_REFLECT)*0.62+np.float32([40,30,45])*0.0
    # card: pop in (ease-out-back) + slow zoom + gentle float
    e=ease_back(r/22.0); s=(0.82+0.18*e)*(1.0+0.035*t*zdir)
    ang=rot0*(1-min(1,r/22.0))+1.2*np.sin(2*np.pi*t*0.5)*0.5
    y=cy+6*np.sin(2*np.pi*t*0.7)
    ch,cw=card.shape[:2]
    M=cv2.getRotationMatrix2D((cw/2,ch/2),ang,s); M[0,2]+=W/2-cw/2; M[1,2]+=y-ch/2
    cw_=cv2.warpAffine(card,M,(W,H),flags=cv2.INTER_CUBIC); mw=cv2.warpAffine(m,M,(W,H),flags=cv2.INTER_LINEAR)
    a=min(1,r/6.0); mw*=a
    # shadow
    sh=cv2.GaussianBlur(cv2.warpAffine(mw,np.float32([[1,0,0],[0,1,16]]),(W,H)),(0,0),22)*0.55
    out=out*(1-sh[...,None])
    out=out*(1-mw[...,None])+cw_*mw[...,None]
    return out
