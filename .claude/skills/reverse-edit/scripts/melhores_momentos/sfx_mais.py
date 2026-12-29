import json,subprocess,numpy as np,soundfile as sf
SR=48000; S,_=sf.read('sfx.wav',dtype='float32'); L=dict(whoosh=.7,whoosh2=.7,brilho=1.6,pop=.4,camera=.6)
for n,at,g in json.load(open('sfx_extra.json')):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'sfx/{n}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').copy()
    k=np.argmax(np.abs(x)>.02*np.abs(x).max()); x=x[k:k+int(L[n]*SR)]; r=np.sqrt(np.convolve(x**2,np.ones(2400)/2400,'same').max()); x*=10**((-27+g)/20)/r; q=min(len(x),int(.12*SR)); x[-q:]*=np.linspace(1,0,q)
    i=int(at*SR); S[i:i+len(x)]+=x[:len(S)-i]
sf.write('sfx.wav',S,SR)
