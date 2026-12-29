#!/usr/bin/env python3
"""Clipes da página "42 legendas virais": cada modelo em cada diagramação, com frase do clima dele.
Uso: python3 catalogo.py PASTA   -> PASTA/pg/v/<modelo>.mp4 (mural), pg/x/<modelo>.mp4 (diagramações empilhadas), pg/i/<modelo>.jpg e pg/index.html. Os clipes soltos ficam em PASTA/v e PASTA/i.
Modelo da página: ../pagina/index.html. Com ids no fim, só refaz esses clipes; com 'juntar', só remonta a página.
Legenda nova: entra no fim do modelos.json (a ordem é o número dela), ganha frase em F e entra em C e COR na página."""
import sys,json,subprocess,tempfile,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).parent)); import legendar as L
F=dict(neon='agora o jogo *virou* pra você',escada='para de *perder* tempo com isso',lilas='chegou a nova *coleção* de verão',cool='esse lanche é *bom* demais',verde='como *guardar* dinheiro todo mês',carmim='nunca *cometa* esse erro',
subida='vou te *contar* uma coisa',azul='a sua *empresa* mais rápida',impulso='presta *atenção* nisso aqui',lima='mais *energia* todo dia',roxo='a noite mais *linda* do ano',descida='e a *resposta* é bem simples',lateral='primeiro *passo* bem rápido',
rosa='meu *cuidado* de todo dia',nevoa='Deus nunca *esquece* de você',menta='venda *mais* em menos tempo',nuvem='tinha um *segredo* ali dentro',trio='entenda o *motivo* em um minuto',laranja='foi ali que *tudo* começou',centro='não é *sorte* é constância',
brasa='isso vai dar *polêmica* na certa',amarelo='ninguém te *conta* essa verdade',sopro='respira e *confia* no processo',placar='últimas *vagas* só hoje',ciano='seu *nome* vale muito',triplo='o que *muda* na prática',cartaz='a *verdade* sobre o assunto',
marcatexto='anota essa *dica* de ouro',etiqueta='só hoje com *desconto* na loja',contorno='chegou o *drop* da semana',anotado='guarda esse *conselho* pra vida',assinado='feito com *carinho* pra você',revista='a nova *beleza* do verão',ouro='uma *conquista* para sempre',
bloco3d='olha a *cara* dele gente',expandida='o *futuro* já começou',circulo='o *detalhe* que ninguém viu',cinema='baseado em uma *história* real',cromo='treino *pesado* sem desculpa',pordosol='o melhor *verão* da sua vida',carimbo='isso aqui é *verdade* comprovada',tubo='hoje a *noite* é nossa')
LADO=['mais de *90%* das pessoas','sem pagar *nada*','fica até o *fim*']
def main():
    P=Path(sys.argv[1]).resolve(); (P/'v').mkdir(parents=True,exist_ok=True); (P/'i').mkdir(exist_ok=True); so=set(sys.argv[2:])
    falta=set(L.MOD)-set(F); assert not falta,f'faltam frases: {falta}'
    so=so-{'juntar'} if so!={'juntar'} else {'-'} # 'juntar': só remonta a página
    it=[(m,d,LADO[n%3] if d=='lado' else F[m]) for n,m in enumerate(L.MOD) for d in L.MOD[m]['diag'] if not so or m in so]
    T=2.8; por=8; W,H=1620,2880; pags=[it[i:i+por] for i in range(0,len(it),por)]
    def pagina(pg):
        t=Path(tempfile.mkdtemp()); out=[]
        for c,(m,d,tx) in enumerate(pg):
            ps=[{'t':x,'i':.1+.17*i,'f':.26+.17*i} for i,x in enumerate(tx.replace('*','').split())]; (t/'l.txt').write_text(f'{m} | {tx}'); b=L.le_roteiro(t/'l.txt',ps)[0]
            b['op'].update(x=.25+.5*(c%2),y=.125+.25*(c//2),d=d); b['larg']=.42; r=L.blocos([b],W,H,999,None)[0]; r.update(n=c,ini=.02,fim=T,some=False,tam=.62); out.append(r)
        q=L.motor(dict(W=W,H=H,fps=30,dur=T,blocos=out,fontes=L.fontes(),quadroInteiro=1),t/'q')
        L.compoe(q,t/'q','30',['-f','lavfi','-i',f'color=#141416:s={W}x{H}:r=30:d={T}'],str(t/'g.mp4'),'',audio=False,dur=T)
        for c,(m,d,_) in enumerate(pg):
            x,y=c%2*810+20,c//2*720+60; vf=f'crop=770:600:{x}:{y}'; n=f'{m}-{d}'
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(t/'g.mp4'),'-an','-vf',vf,'-c:v','libx264','-crf','24','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',str(P/f'v/{n}.mp4')],check=True)
            subprocess.run(['ffmpeg','-v','error','-y','-ss',str(T-.2),'-i',str(t/'g.mp4'),'-frames:v','1','-vf',vf,'-q:v','4',str(P/f'i/{n}.jpg')],check=True)
        shutil.rmtree(t); print('página ok',flush=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(pagina,pags))
    G=P/'pg'; [(G/x).mkdir(parents=True,exist_ok=True) for x in 'vxi']
    def junta(k): # as diagramações empilhadas num vídeo só: a página mostra uma faixa por vez
        c=[P/f'v/{k}-{d}.mp4' for d in L.MOD[k]['diag']]; shutil.copy(c[0],G/f'v/{k}.mp4'); shutil.copy(P/f"i/{k}-{L.MOD[k]['diag'][0]}.jpg",G/f'i/{k}.jpg')
        subprocess.run(['ffmpeg','-v','error','-y',*[y for x in c for y in('-i',str(x))],'-filter_complex',f'vstack=inputs={len(c)}','-an','-c:v','libx264','-crf','24','-pix_fmt','yuv420p','-movflags','+faststart',str(G/f'x/{k}.mp4')],check=True)
    with ThreadPoolExecutor(4) as ex: list(ex.map(junta,L.MOD))
    dados=[dict(id=k,n=i+1,nome=m['nome'],clima=m['clima'],diag=m['diag'],ap=m.get('apelidos',[]),livre=not any(m[p]['f'] in 'SC' for p in('pre','key','pos'))) for i,(k,m) in enumerate(L.MOD.items())]
    (G/'index.html').write_text((L.R/'pagina/index.html').read_text().replace('/*DADOS*/[]','[\n'+',\n'.join(json.dumps(x,ensure_ascii=False) for x in dados)+'\n]'))
if __name__=='__main__': main()
