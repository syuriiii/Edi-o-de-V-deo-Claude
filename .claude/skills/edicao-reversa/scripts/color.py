import numpy as np
def feats(x):  # x: N x 3 float 0..1 (BGR)
    b,g,r=x[:,0],x[:,1],x[:,2]
    one=np.ones_like(b)
    return np.stack([one,b,g,r,b*b,g*g,r*r,b*g,b*r,g*r,b**3,g**3,r**3,b*b*g,b*b*r,g*g*b,g*g*r,r*r*b,r*r*g,b*g*r],1)
def apply(img,C):
    h,w,_=img.shape; x=img.reshape(-1,3).astype(np.float32)/255
    y=feats(x)@C.astype(np.float32)
    return np.clip(y*255,0,255).reshape(h,w,3)
def warpM(Mh):
    M=np.array(Mh,np.float64); A=M.copy(); A[:,:2]*=0.75; A[:,2]*=2; return A
