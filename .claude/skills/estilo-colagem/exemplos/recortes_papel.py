from PIL import Image,ImageFilter,ImageDraw,ImageChops,ImageOps,ImageEnhance,ImageFont
import numpy as np,random,os
random.seed(4); np.random.seed(4)
P='pecas/'
def apara(i,m=6):
    b=i.getchannel('A').point(lambda v:255 if v>12 else 0).getbbox(); return i.crop((max(0,b[0]-m),max(0,b[1]-m),min(i.width,b[2]+m),min(i.height,b[3]+m)))
def irreg(m,amp,esc):  # borda de tesoura: desloca a máscara com ruído suave
    h,w=m.shape; n=np.random.rand(2,h//esc+2,w//esc+2).astype('f4')
    d=[np.asarray(Image.fromarray(k).resize((w,h),Image.BICUBIC))*2*amp-amp for k in n]
    y,x=np.mgrid[0:h,0:w]; return m[np.clip(y+d[0],0,h-1).astype(int),np.clip(x+d[1],0,w-1).astype(int)]
def adesivo(i,b=16,pad=40,cor=(247,243,236)):  # contorno de papel branco (recorte Vox)
    c=Image.new('RGBA',(i.width+2*pad,i.height+2*pad)); c.paste(i,(pad,pad)); a=c.getchannel('A')
    e=max(1,b//4); s=a.resize((a.width//4,a.height//4)).filter(ImageFilter.MaxFilter(2*e+1)).resize(a.size,Image.BICUBIC).filter(ImageFilter.GaussianBlur(b*.35))
    m=irreg(np.asarray(s),4,40); m=Image.fromarray(np.clip((m.astype('f4')-110)*8,0,255).astype('uint8'))
    o=Image.new('RGBA',c.size,cor+(0,)); o.putalpha(m); o.alpha_composite(c); return o
def pb(i,c=1.15,b=1.0):
    a=i.getchannel('A'); g=ImageEnhance.Brightness(ImageEnhance.Contrast(ImageOps.grayscale(i.convert('RGB'))).enhance(c)).enhance(b); o=Image.merge('RGB',(g,g,g)); o.putalpha(a); return o
def red(i,m): i=i.copy(); i.thumbnail((m,m),Image.LANCZOS); return i
ab=lambda f:Image.open(f).convert('RGBA')
if __name__=='__main__':
    for n,o,t in (('a1','jovem',1500),('a5','disco',1000),('a6','carta',1000),('a7','cel2000',1000),('a3','dedo',1900)):
        i=red(apara(ab(f'cut/{n}.png'),0),t)
        pad=40; s=adesivo(pb(i),14 if n!='a3' else 18,pad)
        if n=='a3': s=s.crop((0,0,s.width,s.height-pad-30))   # braço sai do quadro
        s.save(P+o+'.png')
    red(apara(ab('cut/a8.png'),0),1200).save(P+'relogio.png')
    # mão + celular: tela verde vira buraco
    i=ab('cut/a2.png'); a=np.asarray(i).astype(int).copy(); v=(a[...,1]-np.maximum(a[...,0],a[...,2])); ys,xs=np.where(v>120); print('tela',xs.min(),ys.min(),xs.max(),ys.max(),i.size)
    k=np.clip((v-20)/60,0,1); g=a[...,:3].min(2); 
    a[...,3]=(a[...,3]*(1-k)).astype(int); 
    for c in range(3): a[...,c]=np.where(v>8,g,a[...,c])
    m=Image.fromarray(a.astype('uint8'),'RGBA'); m.save(P+'_mao0.png')
    # borda de papel só por fora
    cheio=ab('cut/a2.png'); s=adesivo(cheio,18,40); base=np.asarray(s).copy(); fur=np.asarray(m); pp=40
    H,Wd=fur.shape[:2]; reg=base[pp:pp+H,pp:pp+Wd]; hole=k>0; reg[...,3]=np.where(hole,(255*(1-k)).astype('uint8'),reg[...,3])
    for c in range(3): reg[...,c]=np.where(v>8,g,reg[...,c])
    base[pp:pp+H,pp:pp+Wd]=reg; o=Image.fromarray(base).crop((0,0,Wd+80,H+pp-20)); o.save(P+'mao.png'); print('mao',o.size)
    # aperto dividido em duas mãos
    i=ab('cut/a4.png'); s=adesivo(i,18,0); s.save(P+'aperto.png'); print('aperto',s.size)
    # grade -> 25 rostos
    g=Image.open('ger/grade.png').convert('RGB'); L=g.width/5
    for n in range(25):
        x,y=n%5,n//5; g.crop((int(x*L)+14,int(y*L)+14,int((x+1)*L)-14,int((y+1)*L)-14)).resize((520,520),Image.LANCZOS).save(f'ui/r{n}.png')
    # mosaico de milhares
    C=24;R=42;T=96; mos=Image.new('RGBA',(C*T,R*T)); mk=Image.new('L',(T*2,T*2)); ImageDraw.Draw(mk).ellipse((8,8,T*2-8,T*2-8),fill=255); mk=mk.resize((T,T),Image.LANCZOS)
    rs=[Image.open(f'ui/r{n}.png').convert('L').crop((70,30,450,410)).resize((T,T),Image.LANCZOS) for n in range(25)]; ant=[]
    for y in range(R):
        for x in range(C):
            n=random.choice([q for q in range(25) if q not in ant[-6:] and (len(ant)<C or q not in ant[-C-1:-C+2])]); ant.append(n)
            r=rs[n]; r=ImageOps.mirror(r) if random.random()<.5 else r
            lo,hi=random.choice([((22,40,62),(224,236,246)),((25,25,28),(245,240,232)),((12,60,72),(214,238,240)),((30,30,34),(232,232,232))])
            mos.paste(ImageOps.colorize(r,lo,hi),(x*T,y*T),mk)
    mos.save(P+'mosaico.png')
    # logo: alfa medido entre os 14 finais
    F=np.load('web/F.npy'); sd=F.std(0).mean(2); amb=np.asarray(Image.fromarray(sd).resize((51,33),Image.BOX)).max(); 
    al=np.clip(1-(sd-1.5)/9,0,1); md=np.median(F,0)
    ma=Image.fromarray((al*255).astype('uint8'))
    # maior componente: enche a partir da borda externa
    b=(al<.35); from collections import deque
    fora=np.zeros_like(b); q=deque([(0,x) for x in range(b.shape[1])]+[(b.shape[0]-1,x) for x in range(b.shape[1])]+[(y,0) for y in range(b.shape[0])]+[(y,b.shape[1]-1) for y in range(b.shape[0])])
    while q:
        y,x=q.popleft()
        if 0<=y<b.shape[0] and 0<=x<b.shape[1] and not fora[y,x] and b[y,x]: fora[y,x]=1; q.extend(((y+1,x),(y-1,x),(y,x+1),(y,x-1)))
    dentro=Image.fromarray(((~fora)*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
    o=Image.fromarray(md.astype('uint8')).convert('RGBA'); o.putalpha(dentro); o=o.resize((o.width*2,o.height*2),Image.LANCZOS); o.save('web/logo0.png')
