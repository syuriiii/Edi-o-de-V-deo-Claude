import subprocess,sys,numpy as np
sys.path.insert(0,__import__('os').environ.get('PROJETO','.')); import plano as p
rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-af','highpass=f=1000,lowpass=f=4000','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
v,h=rd('som/voz.wav'),rd(sys.argv[1]); n=min(len(v),len(h)); v=v[:n]; h=h[:n]; s=slice(38*16000,41*16000); g=(v[s]@h[s])/(v[s]@v[s]); r=h-g*v; w=1600; l=lambda x:10*np.log10((x**2).mean()+1e-12)
for F,N in zip(p.F,p.F[1:]+[(75.3,)]):
    a,b=int(F[0]*16000),int(min(N[0],F[0]+7)*16000); d=[l(g*v[i:i+w])-l(r[i:i+w]) for i in range(a,b-w,w) if l(v[i:i+w])>-42]; print(F[0],'med %.0f'%np.median(d),'coberta %d%%'%(100*np.mean(np.array(d)<3)),end=' | ')
