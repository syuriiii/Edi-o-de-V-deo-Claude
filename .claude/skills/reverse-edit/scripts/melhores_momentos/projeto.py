# monta a pasta de projeto que a revisao-final entende (cortes reais em vez de adivinhar pelo quadro)
import json,os,glob
P=os.getcwd(); rel=json.load(open('rel.json')); R=json.load(open('rot/video.json'))['roteiro']
os.makedirs('final',exist_ok=True); os.makedirs('trabalho/final',exist_ok=True)
clips=sorted({r['clip'] for r in rel}); n={c:i for i,c in enumerate(clips)}; Z=len(clips)
F=[dict(arq=n[c],arquivo=f'{P}/sdr/{n[c]:02d}.mp4',audio=f'{P}/dfc/{c}.wav',palavras=[dict(w=w[0].strip(),ini=w[1],fim=w[2],p=w[3]) for g in json.load(open(f'tx/{c}.json')) for w in g['w']]) for c in clips]
F.append(dict(arq=Z,arquivo=f'{P}/melhores_momentos.mp4',audio=f'{P}/voz.wav',palavras=[]))
seg=[];t=0
for r in rel:
    if r['ini']-t>.02: seg.append(dict(arq=Z,ini=round(t,3),fim=round(r['ini'],3)))
    x=r['ini']
    for a,b in r['tr']: seg.append(dict(arq=n[r['clip']],ini=a,fim=b)); x+=b-a
    t=max(x,r['ini'])
if R['dur']-t>.02: seg.append(dict(arq=Z,ini=round(t,3),fim=R['dur']))
json.dump(dict(segmentos_detalhe=seg),open('final/decupado_relatorio.json','w')); A=[f['arquivo'] for f in F]; json.dump(dict(clipes=[dict(arq=x['arq'],ini=x['ini'],fim=x['fim']) for x in seg]),open('trabalho/cortes.json','w')); json.dump(dict(cliente='geral'),open('projeto.json','w')); json.dump(dict(frases=F,arquivos=A),open('trabalho/frases.json','w'),ensure_ascii=False)
pal=[]
for l in R['legendas']:
    ws=l['w'].split(); d=(l['ate']-l['de'])/len(ws); pal+=[dict(w=w,ini=l['de']+i*d,fim=l['de']+(i+1)*d) for i,w in enumerate(ws)]
json.dump(dict(palavras=pal),open('trabalho/final/palavras.json','w'),ensure_ascii=False); print(len(seg),'trechos',{v:k for k,v in n.items()})
