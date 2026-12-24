"""Legenda de fala do estilo-uchoa: blocos curtos (até 3 palavras / 20 caracteres) sincronizados por palavra.
Uso (prévia em texto): python3 legendas.py <projeto>
Correções de transcrição: <projeto>/correcoes.json, lista de {"de": "palavras erradas", "para": "palavras certas"}
(compara sem diferenciar maiúsculas; troca sequências de palavras inteiras e redistribui o tempo)."""
import json,re,os,sys
def load_words(proj):
    d=json.load(open(os.path.join(proj,"trabalho","palavras.json"))); ws=[]
    for s in d:
        for w in s["words"]: ws.append([w["w"].strip(),w["s"],w["e"]])
    cp=os.path.join(proj,"correcoes.json")
    rules=json.load(open(cp)) if os.path.exists(cp) else []
    norm=lambda x: re.sub(r"[.,?!:;“”\"]","",x).lower()
    for r in rules:
        de=r["de"].split(); para=r["para"].split(); i=0
        while i+len(de)<=len(ws):
            if [norm(x[0]) for x in ws[i:i+len(de)]]==[norm(x) for x in de]:
                s,e=ws[i][1],ws[i+len(de)-1][2]; tail=re.search(r"[.,?!:;”]*$",ws[i+len(de)-1][0]).group(0)
                step=(e-s)/len(para); new=[[p,s+k*step,s+(k+1)*step] for k,p in enumerate(para)]
                if tail and not re.search(r"[.,?!:;”]$",new[-1][0]): new[-1][0]+=tail
                ws[i:i+len(de)]=new; i+=len(para)
            else: i+=1
    return ws
WEAK={"o","a","os","as","de","do","da","dos","das","e","em","um","uma","que","pra","pro","no","na","se","ao","com","por","é","eu","tu","você","mais","muito","essa","esse","essas","cada"}
def chunks(ws,maxw=3,maxc=20,gap=0.55):
    res=[];cur=[]
    def flush():
        nonlocal cur
        if cur: res.append(cur); cur=[]
    for w in ws:
        if cur and (w[1]-cur[-1][2]>gap): flush()           # pausa = bloco novo
        txt=" ".join(x[0] for x in cur+[w])
        if cur and (len(cur)>=maxw or len(txt)>maxc):
            carry=[]                                        # não termina bloco em artigo/preposição solta
            while len(cur)>1 and cur[-1][0].lower() in WEAK and not re.search(r"[.,?!]$",cur[-1][0]): carry.insert(0,cur.pop())
            flush(); cur=carry
        cur.append(w)
        if re.search(r"[.,?!:”]$",w[0]): flush()            # pontuação fecha o bloco
    flush()
    out=[]
    for n,c in enumerate(res):
        e=c[-1][2]+0.25
        if n+1<len(res):
            ns=res[n+1][0][1]; e=ns if ns-c[-1][2]<0.8 else min(e,ns)   # emenda no próximo se a pausa for curta
        out.append((c[0][1],e," ".join(x[0] for x in c)))
    return out
if __name__=="__main__":
    for s,e,t in chunks(load_words(sys.argv[1])): print(f"{s:7.2f} {e:7.2f}  {t}")
