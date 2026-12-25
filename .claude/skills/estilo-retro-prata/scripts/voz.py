import soundfile as sf,numpy as np,glob,torch
from df.enhance import enhance,init_df
torch.set_num_threads(2)
m,st,_=init_df()
for f in sorted(glob.glob('PROJETO_AQUI/dep_*.wav')):
    a,r=sf.read(f,dtype='float32'); assert r==48000
    a=a if a.ndim==1 else a.mean(1); a=a/max(1e-6,np.abs(a).max())*.5
    o=enhance(m,st,torch.from_numpy(a)[None],atten_lim_db=15)[0].numpy(); sf.write(f.replace('dep_','dep_t/'),o,r,subtype='FLOAT')
    q=[]
    for x in(a,o): n=r//20; e=20*np.log10(np.sqrt((x[:len(x)//n*n].reshape(-1,n)**2).mean(1))+1e-7); q.append([round(np.percentile(e,p)) for p in(10,50,90)])
    print(f[-14:],q,len(a),len(o))
