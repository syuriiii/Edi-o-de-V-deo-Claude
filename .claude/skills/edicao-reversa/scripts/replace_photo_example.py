import sys;sys.path.insert(0,'sc')
from quad import *
p=cv2.imread('cardsrc/plate_7208.png'); q=p.astype(np.float32); P=p.astype(np.float32)
Q1,_=fit_lines(p,[160,165,520,690],{'L':(250,750),'R':(250,750),'T':(250,600),'B':(200,360)})
Q2,_=fit_lines(p,[395,825,525,705],{'L':(900,1450),'R':(900,1450),'T':(480,850),'B':(450,850)})
srcs=[cv2.imread('fotos/circo.jpg'),cv2.imread('fotos/porquinhos.jpg')]
def expand(Q,l,t,r,b):
    ux=(Q[1]-Q[0])/np.linalg.norm(Q[1]-Q[0]); uy=(Q[3]-Q[0])/np.linalg.norm(Q[3]-Q[0])
    return np.float32([Q[0]-ux*l-uy*t,Q[1]+ux*r-uy*t,Q[2]+ux*r+uy*b,Q[3]-ux*l+uy*b])
def polymask(Q):
    m=np.zeros((1920*4,1080*4),np.uint8); cv2.fillPoly(m,[np.round(Q*4).astype(np.int32)],255,cv2.LINE_AA,0)
    return cv2.resize(m,(1080,1920),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255
def put(q,Q,im,fy,a_extra=None):
    Q=expand(Q,1,1,1,1); w=np.linalg.norm(Q[1]-Q[0]); h=np.linalg.norm(Q[3]-Q[0])
    H,W=im.shape[:2]; s=max(w/W,h/H)*2
    big=cv2.resize(im,(round(W*s),round(H*s)),interpolation=cv2.INTER_AREA)
    cw,ch=round(w*2),round(h*2); y0=int((big.shape[0]-ch)*fy); x0=(big.shape[1]-cw)//2
    crop=big[y0:y0+ch,x0:x0+cw]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[cw,0],[cw,ch],[0,ch]]),Q)
    warped=cv2.warpPerspective(crop,M,(1080,1920),flags=cv2.INTER_AREA)
    a=polymask(Q)
    if a_extra is not None: a=a*a_extra
    return q*(1-a)+warped*a
bot_outer=polymask(expand(Q2,17,17,17,52))
q=put(q,Q1,srcs[0],0.55,1-bot_outer)
q=put(q,Q2,srcs[1],0.5)
v=np.clip(q,0,255).astype(np.uint8); cv2.imwrite('cardsrc/plate_7208_new.png',v)
cv2.imwrite('t/q3.png',np.vstack([cv2.resize(v[700:900,300:1000],None,fx=1.5,fy=1.5),cv2.resize(p[700:900,300:1000],None,fx=1.5,fy=1.5)]))
