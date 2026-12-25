from armadura import *
import sys
def parte(a):
    cv2.setNumThreads(1);b,i,j=a;est={};fu=0
    for q in range(max(0,i-8),j):
        pr=None
        if b=='y1':pr=float(np.clip((q-243)/21,0,1.2)) if q<268 else None
        o=veste(b,q,est,pr);fu+=FUROS[0]>0
        if q>=i:cv2.imwrite(f'../remotion/public/fala/{b}/{q:04d}.webp',o,[cv2.IMWRITE_WEBP_QUALITY,91])
    return b,i,j,fu
if __name__=='__main__':
    L=[]
    for b in (sys.argv[1:] or list(R)):
        n=len(R[b]);i=186 if b=='y1' else 0
        while i<n:L.append((b,i,min(n,i+60)));i+=60
    with Pool(4) as p:
        for r in p.imap_unordered(parte,L):print(*r,flush=True)
    print('PRONTO')
