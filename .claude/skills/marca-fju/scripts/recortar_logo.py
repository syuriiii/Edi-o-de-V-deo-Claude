#!/usr/bin/env python3
"""Acha a logo da FJU (com a pomba) numa imagem, recorta só ela e devolve limpa em alta.
uso: recortar_logo.py IMAGEM SAIDA.png [--original]   (--original recorta os pixels da imagem; sem isso, redesenha com a forma oficial na cor achada)"""
import sys,os,argparse,cv2,numpy as np
AQ=os.path.dirname(os.path.abspath(__file__)); OF=os.path.join(AQ,'..','assets','fju.png')
def oficial():
    a=cv2.imread(OF,-1)[...,3]; y,x=np.where(a>20); return a[y.min():y.max()+1,x.min():x.max()+1]
def achar(im):
    """im BGRA -> (nota, x, y, w, h, clara?)"""
    a=im[...,3:].astype(np.float32)/255; transp=a.min()<.1
    g=(a[...,0]*255) if transp else cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32)
    H,W=g.shape; k=min(1,1100/W); g=cv2.resize(g,(int(W*k),int(H*k)),interpolation=cv2.INTER_AREA).astype(np.float32); m=oficial(); r=m.shape[0]/m.shape[1]
    g=cv2.copyMakeBorder(g,8,8,8,8,cv2.BORDER_REPLICATE if not transp else cv2.BORDER_CONSTANT); h,w=g.shape; best=(-1,)
    def busca(ws,area=None):
        nonlocal best
        for tw in ws:
            tw=int(tw); th=int(tw*r)
            if tw<36 or tw+8>w or th+8>h: continue
            t=cv2.copyMakeBorder(cv2.resize(m,(tw,th),interpolation=cv2.INTER_AREA),4,4,4,4,cv2.BORDER_CONSTANT).astype(np.float32)
            if t.shape[0]>h or t.shape[1]>w: continue
            c=np.nan_to_num(cv2.matchTemplate(g,t,cv2.TM_CCOEFF_NORMED),nan=0,posinf=0,neginf=0)
            mu=cv2.boxFilter(g,-1,t.shape[::-1],anchor=(0,0),borderType=cv2.BORDER_REPLICATE); m2=cv2.boxFilter(g*g,-1,t.shape[::-1],anchor=(0,0),borderType=cv2.BORDER_REPLICATE); dp=np.sqrt(np.maximum(m2-mu*mu,0))[:c.shape[0],:c.shape[1]]
            c[dp<14]=0                               # area lisa engana a correlacao
            c=np.clip(c,-1,1)*(1+.0004*min(tw,250)); lo,hi,pl,ph=cv2.minMaxLoc(c)
            for v,q,cl in((hi,ph,True),(-lo,pl,False)):
                if v>best[0]: best=(v,q[0]+4,q[1]+4,tw,th,cl)
    busca(np.geomspace(40,w-8,46)); 
    if best[0]>0: b=best[3]; busca(np.linspace(b*.95,b*1.05,21))
    v,x,y,tw,th,cl=best; return v,int((x-8)/k),int((y-8)/k),int(tw/k),int(th/k),cl
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('imagem'); ap.add_argument('saida'); ap.add_argument('--original',action='store_true'); o=ap.parse_args()
    im=cv2.imread(o.imagem,-1)
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    if im.shape[2]==3: im=np.dstack([im,np.full(im.shape[:2],255,np.uint8)])
    v,x,y,w,h,cl=achar(im); print(f'logo FJU: nota {v:.2f}, x={x} y={y} {w}x{h}')
    if v<.6: sys.exit('Não achei a logo da FJU com segurança (nota < 0.60). Olhe a imagem e recorte à mão, ou use assets/fju.png.')
    p=max(1,int(h*.03)); y0,y1,x0,x1=max(0,y-p),min(im.shape[0],y+h+p),max(0,x-p),min(im.shape[1],x+w+p); c=im[y0:y1,x0:x1]
    if o.original: cv2.imwrite(o.saida,c); print('recorte dos pixels ->',o.saida); return
    m=oficial(); t=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA); z=im[max(0,y):y+h,max(0,x):x+w]; t=t[:z.shape[0],:z.shape[1]]; dentro=(t>250)&(z[...,3]>200); cor=np.median(z[dentro][:,:3],0) if dentro.any() else np.array([255,255,255])
    out=np.zeros((*m.shape,4),np.uint8); out[...,:3]=cor; out[...,3]=m; out=cv2.copyMakeBorder(out,30,30,30,30,cv2.BORDER_CONSTANT); cv2.imwrite(o.saida,out); print(f'cor #{int(cor[2]):02x}{int(cor[1]):02x}{int(cor[0]):02x}, redesenhada em {out.shape[1]}x{out.shape[0]} ->',o.saida)
if __name__=='__main__': main()
