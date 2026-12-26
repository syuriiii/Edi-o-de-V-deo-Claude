# acha o compasso (1o tempo) perto do refrao pedido e corta musica/seg/<id>.wav
import subprocess,numpy as np,glob,json,sys
P='PROJETO_AQUI/';D=P+'musica/orig/yt/'
M=dict(luau=('Y46fjZMYCQ8',143.0,.005,104.6),esporte1=('vfWBKv1m-nI',140.0,.098,77.29),danca=('c0s3D8Hpw3U',96.0,.222,167.7),ajuda=('d_4-GqWBQbs',129.0,.003,142.3),
 porsol=('coQv2kBKxWQ',160.0,.153,100.0),heranca=('keRKSN700zI',134.0,.188,114.2),encontroj=('QmrK817LnLI',119.0,.073,104.8),passou=('RkjV-p_yTlU',126.0,.24,104.2),vidanova=('PT8x7HKYVfA',143.7,.101,114.9),
 abre=('77iFfG5JY0w',90.0,.234,None),esporte2=('M2LPcwAjuzE',128.0,.009,37.56),night=('e4YHKSVw1CQ',129.0,.338,95.27))
from scipy.signal import stft
ids=sys.argv[1:] or [k for k in M if M[k][3]]
for k in ids:
    a=next((x for x in ids if 0),k); f,bpm,ph,t=M[k.split('=')[0]]; 
    if '=' in k: k,t=k.split('='); t=float(t)
    g=[x for x in glob.glob(D+f+'*') if not x.endswith('.txt')][0]
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',g,'-f','f32le','-ac','1','-ar','11025','-'],capture_output=True).stdout,'f4')
    fr,tt,Z=stft(y,11025,nperseg=4096,noverlap=4096-512); mg=np.abs(Z); sel=(fr>60)&(fr<1500); pc=np.round(12*np.log2(np.maximum(fr,1)/440)).astype(int)%12
    C=np.stack([np.log1p(50*mg[sel&(pc==i)]).sum(0) for i in range(12)]); C/=np.linalg.norm(C,axis=0)+1e-6; baixo=np.log1p(50*mg[(fr>35)&(fr<160)]).sum(0)
    bt=60/bpm; B=np.arange(ph,len(y)/11025-bt*2,bt); q=lambda s:int(s*11025/512)
    near=[i for i in range(4,len(B)-4) if abs(B[i]-t)<30]; sc=np.zeros(4)
    for i in near:
        a_=C[:,q(B[i]-bt*.9):q(B[i]-.05)].mean(1); b_=C[:,q(B[i]+.05):q(B[i]+bt*.9)].mean(1); sc[i%4]+=1-a_@b_/(np.linalg.norm(a_)*np.linalg.norm(b_)+1e-9)
    w=int(np.argmax(sc)); cand=[i for i in range(len(B)) if i%4==w]; j=min(cand,key=lambda i:abs(B[i]-(t-.05)))
    print(k,'compasso',np.round(sc/sc.max(),2),'refrao pedido',t,'->',round(B[j],3))
    ini=max(0,B[j]-40); subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{ini:.4f}','-t','72','-i',g,'-ar','48000','-ac','2',P+f'musica/seg/{k}.wav'],check=True)
    J=P+'musica/blocos.json'; import os; d=json.load(open(J)) if os.path.exists(J) else {}; d[k]=dict(bpm=bpm,c=round(B[j]-ini,4),orig=round(B[j],3),ini=round(ini,4)); json.dump(d,open(J,'w'),indent=0)
