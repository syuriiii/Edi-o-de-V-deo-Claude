# confere no video pronto, 3x por segundo: boneco presente, legenda certa, imagem viva
import sys,subprocess,numpy as np,cv2
p=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[1],'-vf','select=not(mod(n\\,10)),scale=960:540','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
T=[l.rstrip('\n').split('|') for l in open('leg.txt')];n=0;sb=[];sl=[];er=[];prev=None
REF={}
while 1:
    b=p.stdout.read(960*540*3)
    if len(b)<960*540*3:break
    f=np.frombuffer(b,np.uint8).reshape(540,960,3);pn=f[180:300,705:945].astype(int)
    if ((pn[...,0]>170)&(pn[...,2]<110)).mean()<.12:sb.append(n)
    q=cv2.cvtColor(f[412:530,14:946],cv2.COLOR_BGR2GRAY)>150
    j=next((k for k,(a,z,_) in enumerate(T) if round(float(a)*30)<=n<round(float(z)*30)),None)
    if j is None:
        if q[8:-8,20:-20].mean()>.002:er.append((n,'texto fora de hora'))
    else:
        if j not in REF:
            r=cv2.imread(f'm/l{j}.png',-1);r=(r[...,:3].max(2)*(r[...,3]>0)).astype(np.uint8);REF[j]=cv2.resize(r,(960,135),interpolation=cv2.INTER_AREA)[7:125,14:946]>150
        u=(q&REF[j]).sum()/max(1,(q|REF[j]).sum())
        if u<.7:er.append((n,round(float(u),2),T[j][2]))
    n+=10
print('quadros',n,'sem boneco',sb[:20],'legenda',len(er),er[:12])
