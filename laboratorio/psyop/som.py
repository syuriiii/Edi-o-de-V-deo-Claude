import numpy as np,json,subprocess,sys
SR=48000;LB='/home/user/Edi-o-de-V-deo-Claude/.claude/skills/efeitos-sonoros/biblioteca/'
BIB={s['id']:s for s in json.load(open(LB+'biblioteca.json'))};BAT={r[0][4:].split('_')[0]:r for r in json.load(open('bat.json'))}
def dec(f,ss=0,d=None):
    c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(d)] if d else [])+['-i',f,'-ac','2','-ar',str(SR),'-f','f32le','-'];return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def mus(id,bar,D):
    f,b,d,*_=BAT[id];i=int((d[bar]+.04+(60/b if id in('130','369') else 0))*SR);x=dec(f)[i:i+int(D*SR)];return x*10**((-15-20*np.log10(np.sqrt((x**2).mean())))/20)
# (som, instante da marca, ganho dB, duracao, porque)
def T(bpm):b=60/bpm;return b,4*b
b1,B1=T(122);b2,B2=T(128);b3,B3=T(140);b4,B4=T(123)
P={
'grid':dict(m=('130',7),D=8.6,corta=None,s=[('ui_7',b1,-9,None,'o quadro abre um degrau'),('ui_7',2*b1,-9,None,'abre de novo'),('subida_1',B1,-9,None,'chega no tabuleiro inteiro'),('seco_1',B1,-6,None,'tabuleiro completo trava'),
  ('curto_2',B1+b1+.1,-9,None,'colunas deslizam'),('curto_1',B1+3*b1+.1,-9,None,'colunas voltam'),('longo_2',2*B1+.08,-8,None,'jogador entra varrendo a tela'),('curto_7',2*B1+2*b1+.05,-8,None,'circulo do dancarino abre'),
  ('seco_4',3*B1+.06,-6,None,'TUDO trava'),('seco_4',3*B1+b1+.06,-6,None,'SE trava'),('grande_2',3*B1+2*b1+.08,-5,2,'MOVE: grande momento')]),
'tipo':dict(m=('162',23),D=8.6,corta=None,s=[('subida_2',B2,-8,None,'camera recua ate o corte'),('grande_2',B2,-6,1.6,'equalizador nasce'),('longo_1',2*B2+.1,-9,None,'rolos giram'),('organica_1',4*B2,-8,None,'tunel acelera ate o titulo'),('metal_3',4*B2+.12,-4,None,'letra de metal bate: grande momento'),('boom_3',4*B2+.1,-7,1.1,'peso do titulo')]),
'xerox':dict(m=('369',6),D=8.9,corta=None,s=[('glitch_1',b3*2,-6,.35,'falha no rosto'),('succao_3',B3,-7,None,'imagem se desfaz antes da cor'),('boom_3',B3,-7,1.2,'cor explode'),('caixa_1',B3+b3+.05,-9,None,'etiqueta colada'),('caixa_2',B3+2*b3+.05,-9,None,'segunda etiqueta'),
  ('curto_4',2*B3+.1,-7,None,'corpo passa com rastro'),('longo_3',3*B3+.12,-9,None,'giro no ar'),('glitch_1',4*B3-b3,-3,.42,'imagem escorre'),('grande_1',4*B3+.05,-6,1.5,'titulo: grande momento')]),
'hipno':dict(m=('133',15),D=8.6,corta=4*B4,s=[('curto_2',b4,-8,None,'PISCA chega'),('subida_1',B4,-9,None,'aneis viram espiral'),('longo_2',2*B4+.1,-9,None,'rostos giram'),('soco_1',3*B4,-6,None,'olho fecha'),('organica_3',4*B4,-6,None,'fila acelera na direcao da camera'),('queda_grave_1',4*B4,-5,.8,'tudo some: grande momento, no silencio')]),
}
for n,p in P.items():
    N=int(p['D']*SR);m=mus(*p['m'],p['D'])[:N];x=np.zeros((N,2));x[:len(m)]=m;tt=np.arange(N)/SR;x*=np.clip(tt/.01,0,1)[:,None]
    x*=(np.clip((p['corta']-tt)/.012,0,1) if p['corta'] else np.clip((p['D']-tt)/.55,0,1)**1.5)[:,None]
    bt=dict(grid=b1,tipo=b2,xerox=b3,hipno=b4)[n];print(n,'nivel por batida',[round(float(20*np.log10(np.sqrt((m[int(k*bt*SR):int((k+1)*bt*SR)]**2).mean())+1e-6)),1) for k in range(12)])
    fx=np.zeros_like(x);duck=np.ones(N)
    for id,t,gn,du,pq in p['s']:
        s=BIB[id];a=dec(LB+s['arquivo']);pk=s['pico_s'] if s['sinc'] in('fim','pico') else s['ataque_s']
        if s['sinc']=='fim':a=a[:int((s['pico_s']+.05)*SR)]
        if du:a=a[:int(du*SR)];
        if du or s['sinc']=='fim':k=min(len(a),int(.06*SR if s['sinc']=='fim' else .3*SR*min(1,(du or 1))));a[-k:]*=np.linspace(1,0,k)[:,None]
        a*=10**((-13-np.percentile(20*np.log10(np.abs(a).max(1)+1e-5),90)*0-20*np.log10(np.abs(a).max()+1e-6)+13)/20)*10**(gn/20)
        i=int((t-pk)*SR);j=0
        if i<0:j=-i;i=0
        L=min(len(a)-j,N-i)
        if L>0:fx[i:i+L]+=a[j:j+L]
    y=x*1.0+fx*.85;y=y/np.maximum(1,1);wavf=f'out/{n}.f32';(y.astype(np.float32)).tofile(wavf)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i',wavf,'-af','alimiter=limit=.8:attack=2:release=60:level=0,volume=1.5dB,alimiter=limit=.84:level=0','-ar','48000',f'out/{n}.wav'])
    r=subprocess.run(['ffmpeg','-i',f'out/{n}.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr;import re;print('  I',re.findall(r'I:\s+(\S+) LUFS',r)[-1],'pico',re.findall(r'Peak:\s+(\S+)',r)[-1])
