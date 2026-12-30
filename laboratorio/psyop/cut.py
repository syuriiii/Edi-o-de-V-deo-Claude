# recorte RGBA (webp) + campo de distancia para os aneis
import cv2,numpy as np,os,sys
from concurrent.futures import ProcessPoolExecutor
def go(a):
    n,sz,crop,sdf=a;os.makedirs(f'f/{n}_c',exist_ok=True);v=cv2.VideoCapture(f'rec/{n}/bruto.mp4');m=cv2.VideoCapture(f'rec/{n}/alpha.mp4');i=0
    if sdf:os.makedirs(f'f/{n}_d',exist_ok=True)
    pr=None
    while 1:
        o,f=v.read();p,al=m.read()
        if not(o and p):break
        i+=1;x0=crop;f=f[:,x0:x0+1080];al=al[:,x0:x0+1080,0]
        al=np.clip((al.astype(np.float32)-20)*255/225,0,255)
        g=f if sdf else cv2.cvtColor(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
        im=np.dstack([g,al.astype(np.uint8)]);cv2.imwrite(f'f/{n}_c/{i:04d}.webp',cv2.resize(im,(sz,sz),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,92])
        if sdf: # canvas 270x480, pessoa colada embaixo
            M=np.zeros((480,270),np.uint8);M[210:]=cv2.resize((al>128).astype(np.uint8)*255,(270,270));M=(M>128).astype(np.uint8)
            M=cv2.copyMakeBorder(M,0,200,0,0,cv2.BORDER_REPLICATE)
            d=cv2.distanceTransform(1-M,cv2.DIST_L2,5)[:480];d=cv2.GaussianBlur(d,(0,0),5);pr=d if pr is None else pr*.7+d*.3
            pr.astype(np.float16).tofile(f'f/{n}_d/{i:04d}.bin')
    return n,i
if __name__=='__main__':
    for r in ProcessPoolExecutor(3).map(go,[('ator',1080,0,1)]):print(r)
