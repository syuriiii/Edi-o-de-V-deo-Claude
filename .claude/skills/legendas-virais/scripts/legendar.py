#!/usr/bin/env python3
"""Legendas Virais: 42 modelos de legenda animada com contraste de fonte, sincronizados com a fala.

  legendar.py lista                                       modelos e combos
  legendar.py roteiro video.mp4 [--modelo X | --combo Y]  transcreve e escreve roteiro.txt (revise as palavras-chave!)
  legendar.py previa  video.mp4                           folha com um quadro de cada legenda
  legendar.py render  video.mp4 [--saida S] [--transparente]
  legendar.py mostruario saida.mp4 [--texto "isso vai *mudar* tudo"] [modelos...]
Trabalho em <video>_legenda/ (ou --pasta). Formato de uma linha do roteiro:  modelo | texto com *palavra-chave*
"""
import argparse,json,os,re,subprocess,sys,shutil,difflib,unicodedata,tempfile
from pathlib import Path
R=Path(__file__).resolve().parent.parent; CFG=json.load(open(R/'modelos.json')); MOD,COMBO=CFG['modelos'],CFG['combos']
sem=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
norm=lambda s:re.sub(r'[^a-z0-9]','',sem(s))
STOP=set(map(norm,"""a o as os um uma uns umas de do da dos das em no na nos nas por pelo pela pelos pelas para pra pro com sem sob sobre e ou mas que se como quando onde porque porquê pois então aí ai já lá la aqui ali isso isto esse essa esses essas este esta estes estas aquele aquela aquilo eu tu ele ela nós nos vós eles elas você vocês voce me te lhe lhes meu minha meus minhas seu sua seus suas teu tua nosso nossa ser é e era foi são sao sou está esta estão tá ta estar tem têm ter tinha vai vão vou ir há ha não nao sim muito muita mais menos só so também tambem até ate ao aos à às num numa né ne gente coisa ainda cada qual quem todo toda todos todas fazer faz fez pode podem quer quero vamos bem agora depois antes assim tipo""".split()))
FORTE=set(map(norm,"nunca sempre grátis segredo erro erros dinheiro vida deus fé amor resultado resultados medo verdade mentira pior melhor único única zero cem mil milhão milhões hoje mudar mudou transformar vender perder ganhar parar pare cuidado atenção urgente incrível impossível fácil difícil simples rápido errado certo ninguém tudo nada primeiro última último chance oportunidade sucesso liberdade cura salvação novo nova".split()))

def ff(*a): return subprocess.run(a,check=True,capture_output=True,text=True).stdout
def info(v):
    if re.search('smpte2084|arib-std-b67',ff('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_transfer','-of','csv=p=0',v)): sys.exit('Vídeo HDR (iPhone): converta antes com a skill conversao-hdr, senão a cor sai errada.')
    s=json.loads(ff('ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate:stream_side_data=rotation:format=duration','-of','json',v)); x=s['streams'][0]
    W,H=x['width'],x['height']; rot=next((abs(int(d.get('rotation',0))) for d in x.get('side_data_list',[]) if 'rotation' in d),0)
    if rot in(90,270): W,H=H,W
    a,b=map(int,x['r_frame_rate'].split('/')); return W,H,a/b,float(s['format']['duration']),x['r_frame_rate']
def acha(n):
    k=norm(n); num=re.fullmatch(r'\D*?(\d+)',str(n).strip()) if not norm(n) in {norm(m['ref']) for m in MOD.values()} else None
    if num and norm(n) not in {norm(a) for m in MOD.values() for a in m['apelidos']} and 1<=int(num[1])<=len(MOD): return list(MOD)[int(num[1])-1] # número da página das 42
    for i,m in MOD.items():
        if k in {norm(i),norm(m['nome']),norm(m['ref'])}|{norm(a) for a in m['apelidos']}: return i
    c=difflib.get_close_matches(k,[norm(i) for i in MOD]+[norm(m['nome']) for m in MOD.values()],1,.75)
    if c: return next(i for i,m in MOD.items() if c[0] in(norm(i),norm(m['nome'])))
    sys.exit(f'Modelo "{n}" não existe. Veja: legendar.py lista')

# ---------- transcrição ----------
def le_palavras(p):
    d=json.load(open(p)); d=d.get('words') or d.get('palavras') or d.get('segments') if isinstance(d,dict) else d
    if d and 'words' in d[0]: d=[w for s in d for w in s['words']]
    g=lambda w,*k:next(w[x] for x in k if x in w)
    ps=[{'t':str(g(w,'t','w','text','word','palavra','texto')).strip(),'i':float(g(w,'i','s','start','ini','inicio')),'f':float(g(w,'f','e','end','fim'))} for w in d]
    o=[]
    for p in ps: # "90" "%" -> "90%";  "R$" "50" -> "R$50"
        if o and (re.fullmatch(r'%[.,;:!?…]*',p['t']) or re.fullmatch(r'R?\$',o[-1]['t'])): o[-1]['t']+=p['t']; o[-1]['f']=p['f']
        elif p['t']: o.append(p)
    return o
def transcreve(video,out,modelo,idioma):
    import wave,numpy as np; from faster_whisper import WhisperModel
    wav=str(out.with_suffix('.wav')); ff('ffmpeg','-y','-v','error','-i',video,'-ac','1','-ar','16000','-c:a','pcm_s16le',wav)
    with wave.open(wav) as w: som=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    segs,_=WhisperModel(modelo,device='cpu',compute_type='int8').transcribe(som,language=idioma,word_timestamps=True,vad_filter=True,condition_on_previous_text=False)
    ps=[{'t':w.word.strip(),'i':round(w.start,3),'f':round(w.end,3)} for s in segs for w in s.words if w.word.strip()]
    json.dump(ps,open(out,'w'),ensure_ascii=False,indent=0); os.remove(wav); return ps

# ---------- direção automática ----------
def frases(ps):
    """Corta em blocos de 2 a 7 palavras: pontuação, pausa e nunca terminar em artigo/preposição."""
    out,l=[],[]
    for n,p in enumerate(ps):
        l.append(p); prox=ps[n+1] if n+1<len(ps) else None; car=sum(len(x['t'])+1 for x in l); dur=p['f']-l[0]['i']
        if not prox: out.append(l); break
        gap=prox['i']-p['f']; fim=p['t'][-1] in '.?!…'; virg=p['t'][-1] in ',;:'; solto=norm(p['t']) in STOP and not fim and not virg
        if fim or gap>.55 or (virg and len(l)>=3) or (not solto and (len(l)>=7 or car>=30 or dur>2.6 or (gap>.22 and len(l)>=3))) or len(l)>=9: out.append(l); l=[]
    j=[]
    for l in out: # palavra sozinha cola no vizinho mais perto
        if j and len(l)==1 and len(j[-1])<=6 and l[0]['i']-j[-1][-1]['f']<.35 and j[-1][-1]['t'][-1] not in '.?!…': j[-1]+=l
        else: j.append(l)
    return j
def nota(p,l,n):
    k=norm(p['t']); 
    if not k: return -9
    if k in FORTE: s=5
    elif k in STOP: return -5
    else: s=1.5+min(len(k),10)*.16
    if re.search(r'\d',k): s+=4
    med=sum(x['f']-x['i'] for x in l)/max(1,sum(len(x['t']) for x in l)); s+=min(1.5,max(-.5,((p['f']-p['i'])/len(p['t'])/max(.02,med)-1)*1.6)) # palavra esticada = ênfase na voz
    if n==len(l)-1: s+=.7
    if len(k)>13: s-=1
    return s
DIAG=['encaixe','camada','bloco','degrau','lado','simples']
def dirige(bl,modelo,combo):
    out=[];us={};ant='';nf=0;nb=0;ult=-9
    for n,l in enumerate(bl):
        ns=[nota(p,l,i) for i,p in enumerate(l)]; k=max(range(len(l)),key=lambda i:ns[i]); forca=ns[k]
        if modelo: m=modelo
        else:
            c=COMBO[combo]; forte=n==0 or n==len(bl)-1 or forca>=4.6 or n-ult>=3
            if forte and not(n-ult==1 and forca<5 and n!=len(bl)-1): m=c['fortes'][nf%len(c['fortes'])]; nf+=1; ult=n
            else: m=c['base'][nb%len(c['base'])]; nb+=1
        ch={k} if forca>0 else set()
        if ch and re.search(r'\d',l[k]['t']) and '%' not in l[k]['t'] and k+1<len(l) and norm(l[k+1]['t']) not in STOP and len(l[k+1]['t'])<10: ch.add(k+1) # "3 segundos" é uma ideia só
        # diagramação: chave curta ganha apoio ao lado; no resto, gira entre as do modelo para o vídeo não ficar repetido
        ds=MOD[m]['diag']; tk=' '.join(l[i]['t'] for i in sorted(ch)); poss=[x for x in ds if x!='lado']
        if 'lado' in ds and 0<len(tk.strip('.,!?'))<=5 and ant!='lado' and 2<=len(l)-len(ch)<=6: dg='lado'
        else: dg=poss[us.get(m,0)%len(poss)]; us[m]=us.get(m,0)+1
        ant=dg
        out.append((f'{m} d={dg}',[('*'+p['t']+'*' if i in ch else p['t']) for i,p in enumerate(l)]))
    return out
NOMES={'deus','jesus','cristo','senhor','messias','jeova','instagram','tiktok','brasil','universal','natal','google','whatsapp','youtube','facebook'} # nunca perdem a maiúscula
def limpa(t,minus): 
    if sem(re.sub(r'\W','',t)) in NOMES: minus=False
    t=re.sub(r'^[\"“”\'«]+|[\"“”\'»,.;:…]+$','',t)
    return t[0].lower()+t[1:] if minus and t[:1].isupper() and not t[1:2].isupper() and len(t)>0 else t

def le_roteiro(arq,ps):
    bl=[]
    for ln in open(arq,encoding='utf8'):
        ln=ln.split('#')[0].strip() if ln.lstrip().startswith('#') else ln.strip()
        if not ln: continue
        cab,_,tx=ln.rpartition('|'); cab=[c.strip() for c in cab.split('|') if c.strip()]; op={}
        m=None
        for c in cab:
            for q in c.split():
                if '=' in q: a,b=q.split('=',1); op[a]=b
            c=' '.join(q for q in c.split() if '=' not in q)
            if c: m=acha(c)
        ks=[];dentro=False
        for tok in tx.split():
            ab=tok.startswith('*'); fe=tok.rstrip('.,;:!?…').endswith('*') and len(tok)>1
            if ab: dentro=True
            ks.append({'t':tok.replace('*',''),'k':1 if dentro else 0})
            if fe: dentro=False
        bl.append({'modelo':m,'op':op,'p':[k for k in ks if k['t']]})
    # tempo: casa com a transcrição, aceitando correção de palavra
    novo=[p for b in bl for p in b['p']]; A=[norm(p['t']) for p in ps]; B=[norm(p['t']) for p in novo]
    for op,a0,a1,b0,b1 in difflib.SequenceMatcher(None,A,B,autojunk=False).get_opcodes():
        if op=='delete': continue
        if op=='equal' or a1-a0==b1-b0:
            for x,y in zip(range(a0,a1),range(b0,b1)): novo[y]['i'],novo[y]['f']=ps[x]['i'],ps[x]['f']
        else:
            i=ps[a0]['i'] if a1>a0 else (ps[a0-1]['f'] if a0 else 0); f=ps[a1-1]['f'] if a1>a0 else (ps[a0]['i'] if a0<len(ps) else i+.4); f=max(f,i+.12*(b1-b0)); d=(f-i)/(b1-b0)
            for q,y in enumerate(range(b0,b1)): novo[y]['i'],novo[y]['f']=i+d*q,i+d*(q+1)
    return bl

# ---------- contraste: olha o vídeo atrás da legenda ----------
BRANCA=False; DGERAL=None
def rgb_(h): return [int(h[i:i+2],16) for i in(1,3,5)] if isinstance(h,str) else h
def lum(h): return sum(k*((v/255/12.92) if v<=10 else ((v/255+.055)/1.055)**2.4) for k,v in zip((.2126,.7152,.0722),rgb_(h)))
def razao(a,b): return (max(a,b)+.05)/(min(a,b)+.05)
def amarela(h): r,g,b=rgb_(h); return r>200 and g>150 and b<150
def mistura(a,b,q): return '#'+''.join('%02x'%round(int(a[i:i+2],16)*(1-q)+int(b[i:i+2],16)*q) for i in(1,3,5))
def fundo(cap,W,H,b,y):
    import cv2,numpy as np
    px=[]
    for q in(.15,.5,.85):
        cap.set(cv2.CAP_PROP_POS_MSEC,(b['ini']+(b['fim']-b['ini'])*q)*1000); ok,fr=cap.read()
        if ok: h,w=fr.shape[:2]; r=fr[int(h*(y-.07)):int(h*(y+.07)),int(w*.12):int(w*.88)]; px.append(cv2.resize(r,(48,24),interpolation=cv2.INTER_AREA))
    if not px: return .3,(60,60,60),0
    p=np.concatenate([x.reshape(-1,3) for x in px])[:,::-1].astype(float); L=(p@[.2126,.7152,.0722])/255; return float(L.mean()),tuple(np.median(p,0)),float(L.std())
def contrasta(m,cor,L,rgb,tex):
    """Ajusta uma cópia do modelo ao fundo: mede a razão de contraste, anda com a cor que some, levanta o pé do degradê, dosa a sombra."""
    m=json.loads(json.dumps(m)); av=[]
    if cor:
        k=m['key']; c0=k.get('cor')
        k['cor']=[cor,mistura(cor,'#0a0a12',.68)] if isinstance(c0,list) else cor
        if (k.get('fundo') or {}).get('cor'): k['fundo']['cor']=cor; k['cor']='#111114' if lum(cor)>.3 else '#ffffff'
        if k.get('risco'): k['risco']['cor']=cor; k['cor']=c0 or '#ffffff'
        if k.get('extrusa'): k['extrusa']=mistura(cor,'#0a0a12',.5)
        for pp in('pre','pos'):
            e=m.get(pp)
            if not e: continue
            if e.get('cor') and e['cor']!='#ffffff': e['cor']=cor if e['f']==k['f'] or e['f']=='S' else e['cor']
            if (e.get('acento') or {}).get('cor'): e['acento']['cor']=cor
    vistos={}; claro=L>.62 and tex<.2 and not BRANCA; fl=lum(rgb)
    def passa(c,alvo):
        """anda com a cor (mesma família) até ela se destacar do fundo; devolve igual se já se destaca"""
        for q in range(0,20):
            k=mistura(c,('#b23a00' if amarela(c) else '#08080c') if claro else '#ffffff',q*.05)
            if razao(lum(k),fl)>=alvo: break
        if q: vistos['cor escurecida' if claro else 'cor clareada']=1
        return k
    for pp in('pre','key','pos'):
        e=m.get(pp)
        if not e: continue
        if e.get('risco'): e['risco']['cor']=passa(e['risco']['cor'],1.8)
        if (e.get('fundo') or {}).get('cor'): # a tarja é o próprio contraste: só ajusta se ela sumir no vídeo
            if razao(lum(e['fundo']['cor']),fl)<1.35 and not claro: e['fundo']['cor']=passa(e['fundo']['cor'],1.6)
            continue
        if e.get('extrusa'): continue
        c=e.get('cor','#ffffff'); alvo=2.3 if pp=='key' else 2.8
        if claro: # fundo claro: branco com sombra fica sujo; vira tinta escura com respiro claro
            vistos['fundo claro: tinta escura']=1; e['brilho']=None; alvo+=.7
            if isinstance(c,list): t=passa(c[0],alvo); e['cor']=[t,mistura(c[1],t,.15)]
            else: e['cor']='#121217' if c.lower()=='#ffffff' else passa(c,alvo)
            if (e.get('acento') or {}).get('cor'): e['acento']['cor']=passa(e['acento']['cor'],alvo)
            continue
        if isinstance(c,list):
            t=passa(c[0],1.9); q=0; pe=c[1]
            while q<.6 and razao(lum(pe),fl)<1.35 and lum(pe)<lum(t): q+=.06; pe=mistura(c[1],t,q)
            if q: vistos['pé do degradê clareado']=1
            e['cor']=[t,pe]
        elif c.lower()!='#ffffff': e['cor']=passa(c,min(alvo,razao(1,fl)*.8))
        a=(e.get('acento') or {}).get('cor')
        if a: e['acento']['cor']=passa(a,min(alvo,razao(1,fl)*.8))
    s=.8 if claro else min(1.25,.42+L*.75+tex*.9)
    if not claro and L>.62: s=1.25; vistos['fundo claro: sombra forte']=1
    m['claro']=claro
    return m,s,list(vistos)
def rosto(video,dur):
    """y (0-1) do queixo, para a legenda nunca cobrir o rosto."""
    try:
        import cv2; cap=cv2.VideoCapture(video); c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml'); ys=[]
        for k in range(8):
            cap.set(cv2.CAP_PROP_POS_MSEC,dur*(k+.5)/8*1000); ok,f=cap.read()
            if not ok: continue
            e=480/f.shape[1]; g=cv2.cvtColor(cv2.resize(f,None,fx=e,fy=e),cv2.COLOR_BGR2GRAY)
            r=c.detectMultiScale(g,1.1,7,minSize=(60,60))
            if len(r): x=max(r,key=lambda v:v[2]); ys.append((x[1]+x[3])/g.shape[0])
        return sorted(ys)[len(ys)*3//4] if len(ys)>=2 else None
    except Exception: return None

def fontes():
    B=R/'fontes/baixadas'
    if not all((B/x).exists() for x in('Coolvetica.otf','Melodrame.ttf','HeyNovember.ttf')): subprocess.run(['bash',str(R/'scripts/fontes.sh')])
    L=[]; u=lambda p:p.as_uri()
    for w,n in((300,'Light'),(400,'Regular'),(600,'SemiBold'),(700,'Bold'),(800,'ExtraBold'),(900,'Black')): L.append(dict(fam='Virais Grotesk',w=w,url=u(R/f'fontes/ViraisGrotesk-{n}.ttf')))
    for w,n in((300,'LightItalic'),(700,'BoldItalic'),(800,'ExtraBoldItalic'),(900,'BlackItalic')): L.append(dict(fam='Virais Grotesk',w=w,it=1,url=u(R/f'fontes/ViraisGrotesk-{n}.ttf')))
    for w in(300,500,800): L.append(dict(fam='PoppinsV',w=w,url=u(R/f'fontes/Poppins-{w}.ttf')))
    for fam,a,w,it in(('Anton','Anton',400,0),('Oswald','Oswald','200 700',0),('Unbounded','Unbounded','200 900',0),('ViraisTubo','ViraisTubo',700,0),('Caveat','Caveat','400 700',0),('Kaushan','Kaushan',400,0),('Playfair','Playfair','400 900',0),('Playfair','PlayfairIt','400 900',1),('Bodoni','BodoniIt','400 900',1)): L.append(dict(fam=fam,w=w,url=u(R/f'fontes/livres/{a}.ttf'),**({'it':1} if it else {})))
    L.append(dict(fam='InstrumentIt',url=u(R/'fontes/InstrumentSerif-Italic.ttf')))
    livre=os.environ.get('SO_LIVRES')
    for fam,a,res in(('Coolvetica','Coolvetica.otf','ViraisGrotesk-ExtraBold.ttf'),('Melodrame','Melodrame.ttf','InstrumentSerif-Italic.ttf'),('HeyNovember','HeyNovember.ttf','ProtestRevolution.ttf')):
        p=B/a
        if livre or not p.exists(): p=R/'fontes'/res; print(f'aviso: {fam} -> reserva livre {res}') if not livre else 0
        L.append(dict(fam=fam,url=u(p)))
    return L
def blocos(bl,W,H,dur,video=None,y=.66,cor=None,padrao=None,minus=True):
    cap=None
    if video: import cv2; cap=cv2.VideoCapture(video)
    out=[]
    for n,b in enumerate(bl):
        b['ini']=max(0,b['p'][0]['i']-.08); b['f']=b['p'][-1]['f']
    for n,b in enumerate(bl):
        px=bl[n+1]['ini'] if n+1<len(bl) else None; fim=min(b['f']+.38,dur); some=True
        if px is not None and px-b['f']<.75: fim=px; some=False
        b['fim']=max(fim,b['ini']+.2) if px is None else min(max(fim,b['ini']+.05),px); mid=b['modelo'] or padrao; m=MOD[mid]; yy=float(b['op'].get('y',y))
        L,rgb,tex=fundo(cap,W,H,b,yy) if cap else (b.get('L',.06),(16,16,16),0)
        mm,s,av=contrasta(m,b['op'].get('cor',cor),L,rgb,tex)
        ps=[]
        for i,p in enumerate(b['p']):
            t=p['t']; q=limpa(t,minus and i==0 and b.get('inicio',True)); 
            if q: ps.append({'t':q,'i':p['i'],'f':p['f'],'k':p['k'],'s':int(norm(q) in STOP or len(q)<4)})
        if not ps: continue
        dg=b['op'].get('d',DGERAL) or m['diag'][0]
        if dg not in DIAG: sys.exit('diagramações: '+', '.join(DIAG))
        if dg=='simples' and m.get('frase'): [p.update(k=0) for p in ps]
        elif not any(p['k'] for p in ps): ps[max(range(len(ps)),key=lambda i:nota(ps[i],ps,i))]['k']=1
        out.append({'n':n,'diag':dg,'fixo':'y' in b['op'],'m':mm,'modelo':mid,'p':ps,'ini':b['ini'],'fim':b['fim'],'some':some,'y':yy,'x':float(b['op'].get('x',.5)),'tam':float(b['op'].get('tam',1)),'larg':b.get('larg',.84),'sombra':round(s,2),'av':av,'L':round(L,2)})
    return out
def motor(job,pasta):
    pasta.mkdir(parents=True,exist_ok=True); [f.unlink() for f in pasta.glob('*.png')]; j=pasta/'job.json'; json.dump(job,open(j,'w'),ensure_ascii=False)
    subprocess.run(['node',str(R/'motor/render.js'),str(j),str(pasta)],check=True); return json.load(open(pasta/'quadros.json'))
def compoe(q,pasta,fps,entrada,saida,filtro='',transp=False,W=0,H=0,audio=True,dur=None):
    import zlib,struct
    ck=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    vazio=b'\x89PNG\r\n\x1a\n'+ck(b'IHDR',struct.pack('>IIBBBBB',q['W'],q['h'],8,6,0,0,0))+ck(b'IDAT',zlib.compress((b'\0'+b'\0'*q['W']*4)*q['h']))+ck(b'IEND',b'')
    cano=['-f','image2pipe','-c:v','png','-framerate',str(fps),'-i','-']
    if transp: cmd=['ffmpeg','-y','-v','error',*cano,'-vf',f"format=rgba,pad={W}:{H}:0:{q['y']}:color=black@0,scale=out_color_matrix=bt709:out_range=tv,format=yuva444p10le",'-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:v','prores_ks','-profile:v','4444','-alpha_bits','16','-vendor','apl0',saida]
    else: cmd=['ffmpeg','-y','-v','error',*entrada,*cano,'-filter_complex',f"[0:v]{filtro+',' if filtro else ''}scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[b];[1:v]format=rgba,scale=out_color_matrix=bt709:out_range=tv,format=yuva420p[l];[b][l]overlay=0:{q['y']}:format=yuv420:eof_action=pass,format=yuv420p[v]",'-map','[v]',*(['-map','0:a?','-c:a','copy'] if audio else []),'-c:v','libx264','-crf','16','-preset','medium','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',*(['-t',str(dur)] if dur else []),saida]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE); ca,cb='?',vazio
    try:
        for a in q['mapa']:
            if a!=ca: ca,cb=a,(open(pasta/a,'rb').read() if a else vazio)
            p.stdin.write(cb)
        p.stdin.close()
    except BrokenPipeError: pass
    if p.wait(): sys.exit('ffmpeg falhou na composição')

def folha(ims,out,col=4,w=360):
    from PIL import Image,ImageDraw
    c=[]
    for t,i in ims: i=i.convert('RGB').resize((w,round(i.height*w/i.width))); ImageDraw.Draw(i).text((8,6),t,fill=(255,230,0)); c.append(i)
    h=c[0].height; F=Image.new('RGB',(col*w,-(-len(c)//col)*h))
    for n,i in enumerate(c): F.paste(i,((n%col)*w,n//col*h))
    F.save(out,quality=90)

def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('cmd',choices=['lista','roteiro','previa','render','mostruario']); a.add_argument('video',nargs='?'); a.add_argument('mais',nargs='*')
    for f,d in(('--modelo',None),('--combo',None),('--palavras',None),('--pasta',None),('--saida',None),('--cor',None),('--texto',None),('--diagramacao',None),('--idioma','pt'),('--whisper','small')): a.add_argument(f,default=d)
    a.add_argument('--y',type=float); a.add_argument('--transparente',action='store_true'); a.add_argument('--sempre-branca',action='store_true',help='nunca vira tinta escura em fundo claro'); a.add_argument('--manter-maiuscula',action='store_true'); o=a.parse_intermixed_args()
    if o.cmd=='lista':
        for i,m in MOD.items(): print(f"{m['ref']:3} {i:9} {m['nome']:18} {m['clima']}")
        print('\nCOMBOS (base + destaque alternando):'); [print(f"  {k:10} {'/'.join(c['base'])} + {'/'.join(c['fortes'])}  → {c['quando']}") for k,c in COMBO.items()]; return
    global BRANCA,DGERAL; BRANCA=o.sempre_branca; DGERAL=o.diagramacao
    if o.cor and not re.fullmatch(r'#[0-9a-fA-F]{6}',o.cor): sys.exit('--cor precisa ser #rrggbb')
    if o.cmd=='mostruario': return mostruario(o)
    if not o.video or not os.path.exists(o.video): sys.exit('vídeo não encontrado')
    W,H,fps,dur,rf=info(o.video); P=Path(o.pasta or Path(o.video).with_suffix('').as_posix()+'_legenda'); P.mkdir(parents=True,exist_ok=True); pj,rt=P/'palavras.json',P/'roteiro.txt'
    if o.palavras: json.dump(le_palavras(o.palavras),open(pj,'w'),ensure_ascii=False)
    if o.cmd=='roteiro':
        if not pj.exists(): transcreve(o.video,pj,o.whisper,o.idioma)
        ps=le_palavras(pj)
        if not ps: sys.exit('nenhuma fala encontrada')
        if o.combo and o.combo not in COMBO: sys.exit('combos: '+', '.join(COMBO))
        d=dirige(frases(ps),acha(o.modelo) if o.modelo else None,o.combo or 'viral')
        if rt.exists(): shutil.copy(rt,P/'roteiro_anterior.txt')
        with open(rt,'w',encoding='utf8') as f:
            f.write('# modelo | texto com a *palavra-chave* entre asteriscos. Pode corrigir palavra, juntar/quebrar linhas, trocar modelo.\n# Opções por linha: escada d=camada cor=#ff0000 y=0.6 tam=1.1 | texto  (d= encaixe, camada, bloco, degrau, lado, simples)\n')
            for m,t in d: f.write(f"{m} | {' '.join(t)}\n")
        print(open(rt,encoding='utf8').read()); print('->',rt); return
    if not rt.exists(): sys.exit('rode antes: legendar.py roteiro')
    y=o.y
    if y is None:
        q=rosto(o.video,dur); y=min(.735,max(.62,(q or .53)+.13)) if H>W else .8
        print(f'altura da legenda: {y:.2f}'+(f' (queixo em {q:.2f})' if q else ''))
    bl=blocos(le_roteiro(rt,le_palavras(pj)),W,H,dur,o.video,y,o.cor,acha(o.modelo) if o.modelo else 'escada',not o.manter_maiuscula)
    for b in bl:
        if b['av']: print(f"  {b['ini']:6.2f}s {b['modelo']}: {', '.join(b['av'])}")
    for u,b in zip(bl,bl[1:]):
        if u['fim']-u['ini']<.45: print(f"  ATENÇÃO {u['ini']:.2f}s: legenda de {u['fim']-u['ini']:.2f}s é curta demais para ler; junte com a vizinha")
    job=dict(W=W,H=H,fps=fps,dur=dur,hud=.82 if H>W else .95,blocos=bl,fontes=fontes())
    if o.cmd=='previa':
        import cv2; from PIL import Image
        t=[max(b['ini'],b['fim']-.16) for b in bl]; job['fotos']=t; q=motor(job,P/'previa'); cap=cv2.VideoCapture(o.video); ims=[]
        for n,(b,x) in enumerate(zip(bl,t)):
            cap.set(cv2.CAP_PROP_POS_MSEC,x*1000); ok,f=cap.read()
            if not ok: continue
            i=Image.fromarray(f[:,:,::-1]).convert('RGBA').resize((W,H)); i.alpha_composite(Image.open(P/f'previa/foto_{n:03d}.png')); ims.append((f"{x:.1f}s {b['modelo']}",i.resize((W//2,H//2))))
        folha(ims,P/'previa.jpg',5 if H>W else 3); print('->',P/'previa.jpg'); return
    q=motor(job,P/'quadros'); s=o.saida or str(P/(Path(o.video).stem+('_legenda.mov' if o.transparente else '_legendado.mp4')))
    compoe(q,P/'quadros',rf,['-i',o.video],s,transp=o.transparente,W=W,H=H); shutil.rmtree(P/'quadros'); print('->',s,f'({len(bl)} legendas)')

EX={'neon':'isso vai *mudar* a forma que você *edita* seus vídeos','escada':'edite sua *legenda* aqui','cool':'cool *vetica*'}
def mostruario(o):
    """Folha animada: cada modelo num cartão com nome, em 9:16, 2 por linha."""
    sai=o.video or 'mostruario.mp4'; ps_=[x.partition(':') for x in o.mais] or [(x,'','') for x in MOD]; ms=[acha(x[0]) for x in ps_]; T=2.6; por=8; W,H=1080,1920; bl=[]; P=Path(tempfile.mkdtemp())
    tx=o.texto or 'isso vai *mudar* tudo hoje'; rot=[]
    for n,m in enumerate(ms):
        pg,c=divmod(n,por); t0=pg*T+.1; ks=[]; ln=P/'l.txt'; ln.write_text(f'{m} | {tx}'); w=tx.replace('*','').split(); ps=[{'t':x,'i':t0+.17*i,'f':t0+.17*i+.16} for i,x in enumerate(w)]
        b=le_roteiro(ln,ps)[0]; b['op'].update(x=.25+.5*(c%2),y=(210+c//2*450)/H+.02); b['larg']=.42; b['op'].update({'d':ps_[n][2]} if ps_[n][2] else {}); bl.append(b); rot.append((pg,c,{**MOD[m],'ref':ps_[n][2] or MOD[m]['ref']}))
    out=[]; 
    for b in bl:
        r=blocos([b],W,H,999,None,cor=o.cor)[0]; r['n']=len(out); pg=int(b['p'][0]['i']/T); r['fim']=(pg+1)*T; r['ini']=pg*T+.02; r['some']=False; r['tam']=.62; out.append(r)
    pgs=-(-len(ms)//por); foto=sai.lower().endswith(('.png','.jpg')); job=dict(W=W,H=H,fps=30,dur=pgs*T,blocos=out,fontes=fontes(),quadroInteiro=1)
    if foto: job['fotos']=[(g+1)*T-.2 for g in range(pgs)]
    q=motor(job,P/'q')
    from PIL import Image,ImageDraw,ImageFont
    f1=ImageFont.truetype(str(R/'fontes/Poppins-500.ttf'),26); f2=ImageFont.truetype(str(R/'fontes/Poppins-300.ttf'),22)
    for pg in range(pgs):
        i=Image.new('RGB',(W,H),'#0a0a0b'); d=ImageDraw.Draw(i)
        for g,c,m in rot:
            if g!=pg: continue
            x0,y0=24+c%2*522,40+c//2*462; d.rounded_rectangle((x0,y0,x0+510,y0+446),26,fill='#141416',outline='#2a2a2e',width=2); d.text((x0+26,y0+392),m['nome'],font=f1,fill='#d8d8dc'); d.text((x0+484,y0+394),m['ref'],font=f2,fill='#77777d',anchor='ra')
        i.save(P/f'f{pg}.png')
    if foto: # folha parada, rápida, para conferir a diagramação
        fo=Image.new('RGB',(W*pgs,H))
        for g in range(pgs): i=Image.open(P/f'f{g}.png').convert('RGBA'); i.alpha_composite(Image.open(P/f'q/foto_{g:03d}.png')); fo.paste(i.convert('RGB'),(W*g,0))
        fo.resize((540*pgs,960)).save(sai); shutil.rmtree(P); print('->',sai); return
    compoe(q,P/'q','30',['-framerate',f'1/{T}','-i',str(P/'f%d.png')],sai,'fps=30',audio=False,dur=pgs*T); shutil.rmtree(P); print('->',sai)
if __name__=='__main__': main()
