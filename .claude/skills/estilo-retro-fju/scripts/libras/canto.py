# boneca recortada no canto do video original: canto.py mestre.mp4 ini fim saida.mp4 | folha saida.jpg lado
import sys,subprocess,numpy as np,cv2
cv2.setNumThreads(1);E=.5;VIS=440;k=np.ones((3,3),np.float32);CX=205
kr=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
def boneca(n):
    a=cv2.imread(f'q/{n:05d}.png',-1);al=a[...,3];op=(al==255).astype(np.float32);m=(al>0)&(al<255);c=a[...,:3].astype(np.float32)
    s=cv2.filter2D(c*op[...,None],-1,k);q=cv2.filter2D(op,-1,k);z=m&(q>0);c[z]=s[z]/q[z][:,None];c[m&(q==0)]=40
    g=al.astype(np.float32)/255;return cv2.resize(np.dstack([c*g[...,None],g]),None,fx=E,fy=E,interpolation=cv2.INTER_AREA)
def poe(Q,n,lado='e'):
    p=boneca(n);h,w=p.shape[:2];W=470;cx=CX if lado=='e' else W-CX
    p=cv2.warpAffine(p,np.float32([[1,0,cx-w/2],[0,1,12]]),(W,VIS+12))
    a=p[...,3];o=cv2.GaussianBlur(cv2.dilate(a,kr),(0,0),.8);sh=cv2.GaussianBlur(cv2.dilate(a,kr),(0,0),9)*.55
    y=1080-VIS-12;x=0 if lado=='e' else 1920-W;r=Q[y:,x:x+W].astype(np.float32)
    for al,cor in((sh,(51,11,20)),(o,(217,240,255))):r=r*(1-al[...,None])+np.float32(cor)*al[...,None]
    r=r*(1-a[...,None])+p[...,:3];Q[y:,x:x+W]=np.clip(r+.5,0,255);return Q
VF='scale=in_color_matrix=bt709:in_range=pc'
if __name__=='__main__':
    if sys.argv[1]=='folha':
        L=[];
        for i in range(30):
            n=150+i*300;f=cv2.imread(f'fo/{i+1:02d}.jpg');L.append(cv2.resize(poe(f,n,sys.argv[3]),(480,270),interpolation=cv2.INTER_AREA))
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(L[j:j+5]) for j in range(0,30,5)]))
    else:
        V,i,f,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        import json;R=json.load(open('remendos.json'));PT='/root/projetos/retro-fju/remotion/out/lib/p%05d.mp4'
        def le(v,ini,n):return subprocess.Popen(['ffmpeg','-v','error','-ss',f'{max(0,(ini-.5)/30):.5f}','-i',v,'-frames:v',str(n),'-vf',VF,'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
        # trechos: do mestre ou da cena refeita
        S=[];p=i
        for x,y in R:
            if y<=i or x>=f:continue
            x0,y0=max(x,i),min(y,f)
            if x0>p:S.append((V,p,p,x0))
            S.append((PT%x,x0-x,x0,y0));p=y0
        if p<f:S.append((V,p,p,f))
        e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-g','60','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],stdin=subprocess.PIPE)
        for v,ini,x,y in S:
            d=le(v,ini,y-x)
            for n in range(x,y):
                b=d.stdout.read(1920*1080*3);assert len(b)==1920*1080*3,(v,n)
                e.stdin.write(poe(np.frombuffer(b,np.uint8).reshape(1080,1920,3).copy(),n).tobytes())
            d.kill()
        e.stdin.close();e.wait();print('ok',i,f)
