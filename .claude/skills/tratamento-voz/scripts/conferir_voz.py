#!/usr/bin/env python3
"""O tratamento de voz comeu o final de alguma fala ou abafou alguma palavra? Compara voz_tratada.wav com o áudio bruto antes de cada corte e palavra por palavra. Palavra abafada: remendar_voz.py. Uso: conferir_voz.py <projeto> ..."""
import json,os,sys,subprocess,numpy as np
ERRO=0
def L(f,ss=0,t=None):
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-vn","-ac","1","-ar","16000","-af","highpass=f=90","-f","f32le","-"],capture_output=True).stdout,np.float32)
    return np.array([10*np.log10(np.mean(x[i:i+320]**2)+1e-10) for i in range(0,len(x)-320,160)])
for v in sys.argv[1:]:
    P=v.rstrip("/")+"/";A=json.load(open(P+"trabalho/frases.json"))["arquivos"];S=json.load(open(P+"final/decupado_relatorio.json"))["segmentos_detalhe"]
    T=L(P+"audio/voz_tratada.wav");c={};t=0;W=json.load(open(P+"trabalho/final/palavras.json"))["palavras"];ruim=[]
    for s in S:
        d=s["fim"]-s["ini"];r=c.setdefault(s["arq"],None)
        if r is None: r=c[s["arq"]]=L(A[s["arq"]])
        a=r[int(s["ini"]*100):int(s["fim"]*100)];b=T[int(t*100):int(t*100)+len(a)];n=min(len(a),len(b));a=a[:n]-np.percentile(a,85);b=b[:n]-np.percentile(b,85)
        k=[i for i in range(max(0,n-45),n) if a[i]>-14 and b[i]<-28]
        t+=d
        if len(k)>=4: ruim.append((round(t,2),[w["w"] for w in W if w["ini"]<t-.02][-1],len(k)*10,"ms sumidos"))
    print(v,"finais conferidos:",len(S),"| voz sumida no tratamento:",ruim or "nenhuma")
    # palavra por palavra: ganho (tratado - decupado) muito abaixo do ganho mediano do mesmo clipe = palavra abafada
    D=L(P+"final/decupado.mp4");t=0;ab=[];e=lambda x,i,j:10*np.log10(np.mean(10**(x[i:max(j,i+6)]/10))+1e-10)
    for s in S:
        d=s["fim"]-s["ini"];ws=[w for w in W if t-.02<=w["ini"]<t+d-.02];t+=d
        g=[e(T,int(w["ini"]*100),int(w["fim"]*100))-e(D,int(w["ini"]*100),int(w["fim"]*100)) for w in ws]
        ab+=[(w["w"],round(w["ini"],2),round(float(x-np.median(g))),"dB") for w,x in zip(ws,g) if x<np.median(g)-9]
    print(v,"palavras abafadas:",ab or "nenhuma")
    if ab and not os.path.exists(P+"trabalho/voz_ok"): ERRO=1   # ouviu e está bom? crie trabalho/voz_ok
sys.exit(ERRO)
