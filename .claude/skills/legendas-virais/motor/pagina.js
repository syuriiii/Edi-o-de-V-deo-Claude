// Motor determinístico: montar(job) desenha tudo; ir(t) leva a cena ao segundo t e devolve uma assinatura do quadro.
const FAM={G:'Virais Grotesk',P:'PoppinsV',C:'Coolvetica',S:'Melodrame',B:'HeyNovember',A:'Anton',O:'Oswald',N:'Unbounded',T:'ViraisTubo',V:'Caveat',K:'Kaushan',F:'Playfair',D:'Bodoni',I:'InstrumentIt'};
const Q=24; // as medidas de movimento foram tiradas em quadros de 1/24 s
let J,BL=[];
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const EASE={lin:p=>p,out:p=>1-Math.pow(1-p,3),suave:p=>1-Math.pow(1-p,2),
  mola:p=>{const c=1.9;return 1+(c+1)*Math.pow(p-1,3)+c*Math.pow(p-1,2)}};
const semAscendente=s=>!/[bdfhklt0-9A-ZÀ-ÖØ-Þáéíóúâêôãõà!?]/.test(s);
function hex(c){c=c.replace('#','');return[0,2,4].map(i=>parseInt(c.substr(i,2),16))}
const rgba=(c,a)=>`rgba(${hex(c).join(',')},${a})`;
function caixa(t,c){return c==='MAI'?t.toUpperCase():t}
function criaLinha(pai,papel,est,palavras,K,ctx){
  // palavras: [{t,i,f,k(acento)}]
  if(est.f==='B'&&palavras.some(p=>/\d/.test(p.t)))est={...est,f:'P',w:800,it:0,esp:-.05,tam:est.tam*.92}; // os números do pincel não se leem
  const el=document.createElement('div');el.className='linha';const T=(est.tam||1)*K;
  Object.assign(el.style,{fontFamily:`"${FAM[est.f]}"`,fontWeight:est.w||400,fontStyle:est.it?'italic':'normal',fontSize:T+'px',letterSpacing:(est.esp||0)+'em',wordSpacing:(est.pal||0)+'em'});
  const cor=est.cor||'#ffffff',grad=Array.isArray(cor);
  palavras.forEach((p,n)=>{if(n)el.appendChild(document.createTextNode(' '));const s=document.createElement('span');s.textContent=caixa(p.t,est.caixa);
    if(p.acento&&est.acento){const a=est.acento;if(a.cor)s.style.color=a.cor;if(a.w)s.style.fontWeight=a.w;if(a.it)s.style.fontStyle='italic';if(a.esp!=null)s.style.letterSpacing=a.esp+'em'}
    s.dataset.w=n;el.appendChild(s)});
  if(!grad)el.style.color=cor;
  pai.appendChild(el);
  // tamanho da tinta (sem as folgas da fonte)
  const cx=criaLinha.cx||(criaLinha.cx=document.createElement('canvas').getContext('2d'));
  cx.font=`${est.it?'italic ':''}${est.w||400} ${T}px "${FAM[est.f]}"`;const txt=el.textContent,m=cx.measureText(txt);
  const r=el.getBoundingClientRect(),esp=(est.esp||0)*T;
  const L={el,papel,est,T,w:r.width-esp,h:r.height,asc:m.actualBoundingBoxAscent,desc:m.actualBoundingBoxDescent,palavras,txt};
  // linha de base dentro da caixa
  const z=document.createElement('span');z.style.cssText='display:inline-block;width:0;height:0';el.appendChild(z);L.base=z.getBoundingClientRect().bottom-r.top;z.remove();
  L.perfil=perfil(L,r,esp);
  if(est.grosso)el.style.webkitTextStroke=`${est.grosso}em ${cor}`;
  if(est.traco){el.style.webkitTextStroke=`${est.traco}em ${cor}`;el.style.color='transparent'} // só o contorno
  if(grad){const topo=(L.base-L.asc)/T,fim=(L.base+L.desc)/T;Object.assign(el.style,{backgroundImage:`linear-gradient(180deg,${cor[0]} ${(topo+.35)*T}px,${cor[1]} ${(fim+.35)*T}px)`,webkitBackgroundClip:'text',backgroundClip:'text',color:'transparent',padding:'.35em .3em',margin:'-.35em -.3em'})}
  if(est.brilho){const b=typeof est.brilho==='string'?est.brilho:(grad?cor[0]:cor),f=est.forca||1;el.style.textShadow=`0 0 .05em ${rgba(b,.55*f)},0 0 .16em ${rgba(b,.5*f)},0 0 .38em ${rgba(b,.45*f)}`}
  const so=ctx.claro?'255,255,255':'0,0,0',s=Math.max(ctx.sombra,ctx.separa?1:0);L.sombra=est.brilho?`drop-shadow(0 0 ${K*.05}px rgba(${so},${(s*.7).toFixed(2)}))`:`drop-shadow(0 ${K*.012}px ${K*.022}px rgba(${so},${(s*.75).toFixed(2)})) drop-shadow(0 ${K*.03}px ${K*.11}px rgba(${so},${(s*.7).toFixed(2)}))`;
  if(est.extrusa){const n=14;el.style.textShadow=[...Array(n)].map((_,i)=>`${(i+1)*.006}em ${(i+1)*.0085}em 0 ${est.extrusa}`).join(',')} // letra com lateral, 3D
  if(est.ent&&est.ent.letra&&!grad)separa(L);
  if(est.fundo||est.risco)enfeita(L);
  if(est.ent&&est.ent.linha&&est.ent.linha.bx){const id='f'+Math.random().toString(36).slice(2);document.getElementById('defs').insertAdjacentHTML('beforeend',`<filter id="${id}" x="-20%" width="140%" y="-20%" height="140%"><feGaussianBlur stdDeviation="0 0"/></filter>`);L.fil=id;L.blurX=document.querySelector(`#${id} feGaussianBlur`)}
  return L}
// contorno real das letras: para cada coluna, onde a tinta começa e termina (em relação à linha de base)
const PX=2;
// tarja, moldura, risco e círculo à mão: ficam atrás do texto e entram na conta da diagramação
function enfeita(L){const {est,T,perfil:P,el}=L,f=est.fundo,k=est.risco,px=(f?f.px??.13:k.tipo==='circulo'?.17:0)*T,py=(f?f.py??.09:k.tipo==='circulo'?.13:0)*T;
  const a=P.x0-px,b=P.x1+px,topo=P.topo-py,pe=P.pe+py;
  if(f){const d=document.createElement('div');Object.assign(d.style,{position:'absolute',zIndex:-1,left:a+'px',top:L.base+topo+'px',width:b-a+'px',height:pe-topo+'px',borderRadius:(f.raio??.06)*T+'px',boxSizing:'border-box'});
    if(f.moldura)d.style.border=`${f.moldura*T}px solid ${est.cor}`;else d.style.background=f.cor;el.appendChild(d)}
  else{const w=b-a,h=pe-topo,c=k.tipo==='circulo',s=.055*T,Y=.13*T; // o traço treme um pouco, como caneta
    const pt=c?`M ${w*.16} ${h*.2} C ${w*.45} ${-h*.1}, ${w*1.02} ${-h*.04}, ${w} ${h*.5} C ${w*.98} ${h*1.08}, ${w*.3} ${h*1.1}, ${w*.07} ${h*.84} C ${-w*.06} ${h*.55}, ${w*.05} ${h*.1}, ${w*.62} ${-h*.03}`:`M 0 ${Y*.55} C ${w*.3} ${-Y*.1}, ${w*.72} ${Y*.05}, ${w} ${Y*.3} C ${w*.7} ${Y*.35}, ${w*.4} ${Y*.6}, ${w*.2} ${Y}`;
    const g=document.createElementNS('http://www.w3.org/2000/svg','svg');g.setAttribute('width',w);g.setAttribute('height',c?h:Y*1.4);Object.assign(g.style,{position:'absolute',zIndex:-1,overflow:'visible',left:a+'px',top:L.base+(c?topo:.07*T)+'px'});
    g.innerHTML=`<path d="${pt}" pathLength="1" fill="none" stroke="${k.cor}" stroke-width="${s}" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1.02" stroke-dashoffset="1.02"/>`;el.appendChild(g);L.risco=g.firstChild}
  if(f||k.tipo==='circulo'){for(let i=0;i<P.cols.length;i++){const x=i*PX-P.m;const v=(x-(a+b)/2)*Math.tan((est.giro||0)*Math.PI/180);if(x>=a&&x<=b)P.cols[i]=[topo+v,pe+v]}const v=(b-a)/2*Math.abs(Math.tan((est.giro||0)*Math.PI/180));Object.assign(P,{x0:a,x1:b,l:b-a,topo:topo-v,pe:pe+v})}
  else{const z=.24*T;for(let i=0;i<P.cols.length;i++){const x=i*PX-P.m;if(x>=a&&x<=b)P.cols[i]=P.cols[i]?[P.cols[i][0],Math.max(P.cols[i][1],z)]:[.04*T,z]}P.pe=Math.max(P.pe,z)}}
function perfil(L,r){const m=40,W=Math.ceil(r.width+m*2),H=Math.ceil(L.T*2.4),y0=Math.round(L.T*1.5),c=perfil.c||(perfil.c=document.createElement('canvas'));c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});
  L.el.querySelectorAll('span[data-w]').forEach(s=>{const e=getComputedStyle(s);g.font=`${e.fontStyle} ${e.fontWeight} ${L.T}px "${FAM[L.est.f]}"`;g.letterSpacing=e.letterSpacing==='normal'?'0px':e.letterSpacing;g.fillText(s.textContent,s.getBoundingClientRect().left-r.left+m,y0)});
  const d=g.getImageData(0,0,W,H).data,cols=[];for(let x=0;x<W;x+=PX){let a=null,b=null;for(let y=0;y<H;y++)if(d[(y*W+x)*4+3]>90){a??=y;b=y}cols.push(a==null?null:[a-y0,b-y0+1])}
  const ch=cols.map((v,i)=>v?i:-1).filter(i=>i>=0),x0=(ch[0]||0)*PX-m,x1=(ch.at(-1)||0)*PX-m+PX;
  return{cols,m,x0,x1,l:x1-x0,topo:Math.min(...cols.filter(Boolean).map(v=>v[0])),pe:Math.max(...cols.filter(Boolean).map(v=>v[1])),xis:alturaX(L)}}
function alturaX(L){if(L.est.caixa==='MAI'||/^[\d%$.,A-ZÀ-Þ?!]+$/.test(L.txt))return L.asc;const c=criaLinha.cx;c.font=`${L.est.it?'italic ':''}${L.est.w||400} ${L.T}px "${FAM[L.est.f]}"`;return c.measureText('x').actualBoundingBoxAscent}
function separa(L){ // cada letra vira uma peça, na posição exata que tinha (mantém kerning)
  const el=L.el,o=el.getBoundingClientRect(),its=[];
  const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;
  while(n=w.nextNode()){const sp=n.parentElement.closest('span[data-w]');if(!sp)continue;const cs=getComputedStyle(sp);
    for(let i=0;i<n.length;i++){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();its.push({c:n.data[i],x:b.left-o.left,w:+sp.dataset.w,cor:cs.color,fw:cs.fontWeight,fs:cs.fontStyle})}}
  el.style.width=o.width+'px';el.style.height=o.height+'px';el.textContent='';L.letras=its.map(q=>{const s=document.createElement('span');s.className='letra';s.textContent=q.c;Object.assign(s.style,{left:q.x+'px',color:q.cor,fontWeight:q.fw,fontStyle:q.fs});el.appendChild(s);q.el=s;return q})}
function quebra(ps,max){const out=[];let l=[],n=0;for(const p of ps){if(l.length&&n+1+p.t.length>max){out.push(l);l=[];n=0}l.push(p);n+=p.t.length+1}if(l.length)out.push(l);
  if(out.length>1&&out.at(-1).length===1&&out.at(-1)[0].t.length<4&&out.at(-2).length>1)out.at(-1).unshift(out.at(-2).pop());return out}
// ---------- DIAGRAMAÇÃO: monta a frase como um bloco só, encaixando pelo contorno das letras ----------
// encaixe: coladinho, bordas alinhadas | camada: a linha pequena pisa na chave, com sombra | bloco: tudo na mesma largura
// degrau: escadinha para fora | lado: apoio empilhado ao lado da chave curta
const junto_=ps=>ps.map(p=>p.t).join(' ');
function diagrama(b,M,K,poe,Ls,D){
  const seg=[];b.p.forEach(p=>{const t=p.k?'key':'x';if(seg.length&&seg.at(-1).t===t)seg.at(-1).ps.push(p);else seg.push({t,ps:[p]})});
  if(!M.misto){const k=seg.findIndex(q=>q.t==='key');if(k===1&&junto_(seg[0].ps).length<=2){seg[1].ps.unshift(...seg[0].ps);seg.shift()}} // artigo sozinho não fica solto: entra na linha da chave
  if(M.misto&&junto_(b.p).length>15)M={...M,misto:false,teto:.5,key:{...M.key,...M.key.acento,w:900,esp:-.05,acento:null}}; // frase longa: a chave ganha linha própria em vez de encolher
  if(M.misto&&seg.some(s=>s.t==='key')){const i=seg.findIndex(s=>s.t==='key'),k=seg[i];k.ps.forEach(p=>p.acento=1);const a=seg[i-1],d=seg[i+1];
    if(a&&a.ps.length)k.ps.unshift(a.ps.pop());if(d&&d.ps.length)k.ps.push(d.ps.shift());for(let q=seg.length-1;q>=0;q--)if(!seg[q].ps.length)seg.splice(q,1)}
  let ki=seg.findIndex(s=>s.t==='key');if(ki<0){seg.forEach(s=>s.t='key');ki=0}
  const FOLGA=.045*K,junto=ps=>ps.map(p=>p.t).join(' ');
  const faz=(papel,est,ps,z)=>{const L=poe(papel,est,ps,0,0,'esq',z);Ls.pop();return L},tira=L=>L.el.remove();
  const bota=(L,x,base)=>{L.x=x-L.perfil.x0;L.b=base;L.y=base-L.base;Ls.push(L);return L}; // x = borda esquerda da TINTA
  const esq=L=>L.x+L.perfil.x0,dir=L=>L.x+L.perfil.x1;
  // quanto a linha L precisa descer (ou subir) para a tinta não encostar no que já está posto, se começar em x
  const aperta=(L,x,acima)=>{let v=acima?1e9:-1e9;const P=L.perfil,viz=Math.round(.05*K/PX);
    for(const A of Ls){const Q=A.perfil,de=Math.round((x-P.x0-P.m-(A.x-Q.m))/PX);
      for(let i=0;i<P.cols.length;i++){const c=P.cols[i];if(!c)continue;for(let j=Math.max(0,i+de-viz);j<=Math.min(Q.cols.length-1,i+de+viz);j+=2){const q=Q.cols[j];if(!q)continue;
        v=acima?Math.min(v,A.b+q[0]-FOLGA-c[1]):Math.max(v,A.b+q[1]+FOLGA-c[0])}}}
    return v};
  // quanto da linha L (fração das colunas) fica em cima de tinta alheia, se posta em x/base; acima do limite a leitura sofre
  const cobre=(L,x,base)=>{const P=L.perfil;let n=0,t=0;P.cols.forEach((c,i)=>{if(!c)return;t++;for(const A of Ls){const q=A.perfil.cols[i+Math.round((x-P.x0-P.m-(A.x-A.perfil.m))/PX)];if(q&&base+c[1]>A.b+q[0]&&base+c[0]<A.b+q[1]){n++;break}}});return n/t};
  const legivel=(L,x,v,s,est)=>cobre(L,x,v)<=(M.solto?.05:igual(est)?.13:.24)?v:s;
  // equilibra a quebra: linhas de larguras parecidas
  const reparte=(ps,n)=>{if(n<=1||ps.length<2)return[ps];let melhor=[ps],nota=1e9;const tam=l=>junto(l).length;
    const tenta=(i,ac,k)=>{if(k===1){const v=[...ac,ps.slice(i)];const t=v.map(tam),q=Math.max(...t)-Math.min(...t)*.35;if(q<nota){nota=q;melhor=v}return}for(let j=i+1;j<=ps.length-k+1;j++)tenta(j,[...ac,ps.slice(i,j)],k-1)};tenta(0,[],Math.min(n,ps.length));return melhor};
  const acentua=(est,ps)=>{if(est.acento&&!ps.some(p=>p.acento)){const c=ps.filter(p=>!p.s).sort((a,b)=>b.t.length-a.t.length)[0];if(c&&ps.length>1)c.acento=1}};
  const mede=(papel,est,ps)=>{const L=faz(papel,est,ps,1),w=L.perfil.l;tira(L);return w};
  // apoio no tamanho certo em relação à chave (largura W): cabe dentro dela, ou fecha exatamente na mesma largura
  // hierarquia: o corpo do apoio nunca passa de ~60% do corpo da chave (peso leve pode um pouco mais)
  const veste=(papel,est,ps,W,just)=>{acentua(est,ps);let r;const teto=(M.teto||(just?((est.w||400)<=300?.7:.64):.6))*KX;
    for(let n=1;n<=3;n++){const ls=reparte(ps,n),min=est.tam*(n===1&&ps.length<=2?.55:n===2?.58:.72);r=ls.map(l=>{const L=faz(papel,est,l,1),w=L.perfil.l,lim=est.tam*teto/L.perfil.xis;tira(L);return{l,w,lim}});
      const lim=Math.min(...r.map(q=>q.lim)),wm=Math.max(...r.map(q=>q.w));
      if(just)r.forEach(q=>{q.t=Math.min(q.lim,est.tam*W/q.w);const falta=W-q.w*q.t/est.tam,letras=junto(q.l).length-1;q.esp=falta>1&&letras>0&&falta/W<.3&&est.f!=='S'&&!est.it?Math.min(.1,falta/letras/(q.t*K)):0});
      else{const f=wm>W?W/wm:wm>.74*W?W/wm:1;r.forEach(q=>q.t=Math.min(lim,est.tam*f))}
      if(Math.min(...r.map(q=>q.t))>=Math.min(min,lim)*(just?.8:1)||ls.length<n)break}
    return r.map(q=>faz(papel,{...est,tam:q.t,esp:(est.esp||0)+(q.esp||0)},q.l,3))};
  const desc=L=>L.b,xt=L=>L.b-L.perfil.xis;
  const poeApoio=(papel,est,ps,R,ult)=>{const acima=papel==='pre',W=dir(R)-esq(R),cam=D==='camada'&&(papel==='pos'||ult)&&!M.key.brilho;
    let linhas=veste(papel,est,ps,D==='camada'&&!acima?W*.74:D==='degrau'?W*.9:W,D==='bloco');if(acima)linhas.reverse();
    const lado=est.anc==='centro'&&D!=='degrau'&&D!=='camada'?'centro':acima?'esq':'dir';let borda=null;
    linhas.forEach((L,n)=>{const w=L.perfil.l,a=esq(R),z=dir(R);let x,y;
      if(n){ // 2ª linha do mesmo apoio: mesma borda da 1ª
        const A=borda.L;x=borda.l==='dir'?dir(A)-w:borda.l==='centro'?(esq(A)+dir(A))/2-w/2:esq(A);y=aperta(L,x,acima)}
      else if(D==='degrau'){x=acima?a-.22*K:z-w+.24*K;const lim=acima?xt(R)-.1*K:R.b+.1*K+L.perfil.xis;y=aperta(L,x,acima);y=legivel(L,x,acima?Math.max(y,lim):Math.min(y,lim),y,est);L.camada=cobre(L,x,y)*4;borda={L,l:acima?'esq':'dir'}}
      else if(cam){x=acima?a+.1*K:z-w+(w<W*.7?.1:.03)*K;L.camada=igual(est)?.7:1;const pisa=L.perfil.xis*(igual(est)?.2:(est.w||400)<=300&&!'SID'.includes(est.f)?.27:.5);y=acima?legivel(L,x,xt(R)+pisa*.4,aperta(L,x,true),est):R.b+L.perfil.xis-pisa;borda={L,l:acima?'esq':'dir'}}
      else{ // procura o lugar que deixa o bloco mais compacto, preferindo borda alinhada
        const teto=acima?xt(R)-.13*K:R.b+.13*K+L.perfil.xis,ops=[[a,'esq',lado==='esq'?0:.05],[z-w,'dir',lado==='dir'?0:.05],[(a+z)/2-w/2,'centro',lado==='centro'?0:.06]];
        if(w<W*.8)for(let q=a+.1*K;q<z-w-.05*K;q+=.06*K)ops.push([q,'livre',.13]);let m=1e9;
        for(const [q,l,custo] of ops){const s=aperta(L,q,acima),v=legivel(L,q,acima?Math.max(s,teto):Math.min(s,teto),s,est),pisa=Math.abs(v-s),alt=acima?R.b-v:v-R.b,c=alt/K+pisa/K*.9+custo;if(c<m){m=c;x=q;y=v;borda={L,l};L.camada=Math.min(1,pisa/(.16*K))}}}
      bota(L,x,y)})};
  const cor1=c=>Array.isArray(c)?c[0]:c||'#ffffff',igual=est=>cor1(est.cor)===cor1(M.key.cor);
  let kps=seg[ki].ps,R,KX=1;
  // tamanho da chave: palavra curta cresce para dominar o apoio
  const W0=mede('key',M.key,kps),outros=seg.filter(s=>s.t!=='key').map((s,i)=>{const e=seg.indexOf(s)<ki?M.pre:M.pos||M.pre;return Math.max(...reparte(s.ps,junto(s.ps).length>15?2:1).map(l=>mede('pre',e,l)))});
  const lw=Math.max(0,...outros)*(D==='bloco'?.8:.86);const G=M.misto?1:Math.min(1.9,Math.max(1,lw/W0));const KE={...M.key,tam:G};{const q=faz('key',KE,kps,1);KX=q.perfil.xis*(M.key.caixa==='MAI'?.86:M.key.f==='S'?.96:1);tira(q)}
  const poeChave=ps=>{const partes=junto(ps).length>15&&!M.misto?reparte(ps,2):[ps];let L;partes.forEach((l,n)=>{L=faz('key',KE,l,2);if(!Ls.length)bota(L,0,0);else{const A=Ls.at(-1),w=L.perfil.l,a=Math.min(...Ls.map(esq)),x=n?esq(R):R?esq(R)+(D==='bloco'?0:.12*K):a;bota(L,x,aperta(L,x,false))}R=L});return L};
  const temPos=seg.length>ki+1,curta=junto(kps).length<=5;const psL=temPos?seg[ki+1].ps:seg[0].ps,estL=temPos?M.pos||M.pre:M.pre,cabeLado=()=>{const ls=reparte(psL,psL.length>1?2:1);return junto(psL).length<=17&&Math.max(...ls.map(l=>mede('pos',estL,l)))<=W0*G*1.15};
  poeChave(kps);const R0=Ls[0];
  const pilha=(papel,est,ps)=>{ // apoio empilhado ao lado, da altura da chave
    acentua(est,ps);const alt=-R.perfil.topo,ls=reparte(ps,ps.length>1?2:1);let Lk=ls.map(l=>faz(papel,est,l,3));const h=Lk.map(L=>L.perfil.xis*1.52),f=Math.min(1.5,Math.max(.7,alt*1.02/(h.reduce((x,y)=>x+y,0))));Lk.forEach(tira);
    Lk=ls.map(l=>faz(papel,{...est,tam:Math.min(.8,est.tam*f)},l,3));const w=Math.max(...Lk.map(L=>L.perfil.l)),vao=.1*K,x=papel==='pre'?esq(R)-vao-w:dir(R)+vao;
    const topo=R.b+R.perfil.topo;let y0=null;Lk.forEach((L,n)=>{const passo=Lk.length>1?Math.max(R.b-(topo-Lk[0].perfil.topo),Lk[0].T*.86):0;y0=Lk.length>1?topo-Lk[0].perfil.topo+passo*n:R.b;bota(L,papel==='pre'?x+w-L.perfil.l:x,y0)})};
  if(D==='lado'&&curta&&seg.length>1&&cabeLado()){
    if(temPos)pilha('pos',M.pos||M.pre,seg[ki+1].ps);else pilha('pre',M.pre,seg[0].ps);
    if(ki>0&&temPos)poeApoio('pre',M.pre,seg[0].ps,R0);
    seg.slice(ki+2).forEach(s=>s.t==='key'?poeChave(s.ps):poeApoio('pos',M.pos||M.pre,s.ps,R))
  }else{
    if(ki>0)poeApoio('pre',M.pre,seg[0].ps,R0,!temPos);
    seg.slice(ki+1).forEach(s=>s.t==='key'?poeChave(s.ps):poeApoio('pos',M.pos||M.pre,s.ps,R,true))
  }
  // sombra de contato: quem está por cima faz sombra em quem está embaixo
  if(!M.claro)Ls.forEach(L=>{if(L.camada>.05){const q=.35+.65*L.camada;L.sombra=`drop-shadow(0 ${K*.01}px ${K*.03}px rgba(0,0,0,${(.55*q).toFixed(2)})) drop-shadow(0 ${K*.035}px ${K*.1}px rgba(0,0,0,${(.75*q).toFixed(2)}))`}});
}
function monta(b){
  const M=b.m,raiz=document.createElement('div');raiz.className='bloco';document.getElementById('palco').appendChild(raiz);
  const K=100,ctx={claro:M.claro,sombra:b.sombra??.55,separa:M.separa},Ls=[];
  const poe=(papel,est,ps,x,base,anc,z)=>{const L=criaLinha(raiz,papel,est,ps,K,ctx);L.x=anc==='dir'?x-L.w:anc==='centro'?x-L.w/2:x;L.y=base-L.base;L.b=base;L.el.style.zIndex=z||1;Ls.push(L);return L};
  const D=b.diag||'encaixe';
  if(M.frase&&D==='simples'){ // a frase inteira num papel só, em até 3 linhas
    const ls=quebra(b.p,M.frase.max||16);let y=0;ls.forEach((ps,n)=>{const L=poe('key',M.key,ps,0,y,'centro',n+1);y+=K*(M.frase.lh||1)})
  }else diagrama(b,M,K,poe,Ls,D);
  // enquadra: mede a tinta, escala para caber e centraliza
  let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;Ls.forEach(L=>{const p=L.perfil;x0=Math.min(x0,L.x+p.x0);x1=Math.max(x1,L.x+p.x1);y0=Math.min(y0,L.b+p.topo);y1=Math.max(y1,L.b+p.pe)});
  const e=J.W/1080,s=Math.min((M.kmax||190)/K*(b.tam||1),J.W/e*(b.larg||.84)/(x1-x0),(J.H/e*.34)/(y1-y0))*e;
  if(J.hud&&!b.fixo)b.y=Math.min(b.y,J.hud-(y1-y0)/2*s/J.H); // nunca entra na área dos botões do Instagram
  raiz.style.transform=`translate(${(b.x??.5)*J.W-(x0+x1)/2*s}px,${b.y*J.H-(y0+y1)/2*s}px) scale(${s})`;raiz.style.transformOrigin='0 0';
  b.caixa=[(b.x??.5)*J.W-(x1-x0)/2*s,b.y*J.H-(y1-y0)/2*s,(x1-x0)*s,(y1-y0)*s];
  // tempo de cada linha: entra quando a 1ª palavra dela é dita
  Ls.forEach((L,n)=>{L.el.style.left=L.x+'px';L.el.style.top=L.y+'px';L.t0=Math.max(b.ini,Math.min(...L.palavras.map(p=>p.i))-(J.antes??.08))});
  const ord=[...Ls].sort((a,b)=>a.t0-b.t0);ord.forEach((L,n)=>{const prox=ord.find(o=>o.t0>L.t0+.02);const livre=(prox?prox.t0:b.fim)-L.t0,total=b.fim-L.t0;const e=L.est.ent||{};
    const d=Math.max(e.linha?.d||0,e.letra?(e.letra.d+(e.letra.passo||1)*L.txt.length):0)/Q;L.vel=d?Math.max(1,d/Math.max(.12,Math.min(total*.5,Math.max(livre,.3)*1.15))):1});
  b.raiz=raiz;b.Ls=Ls;return b}
function aplica(L,t){
  const e=L.est.ent||{},dt=(t-L.t0)*Q*L.vel;if(dt<0){L.el.style.visibility='hidden';return'-'}
  L.el.style.visibility='inherit';let sig='',tr='',fi='',op=1;const l=e.linha;
  if(l){const p=clamp((dt+.5)/l.d),k=1-EASE[l.ease||'out'](p),kb=1-EASE.suave(p);
    if(l.x||l.y)tr+=`translate(${(l.x||0)*k}em,${(l.y||0)*k}em) `;if(l.esc!=null)tr+=`scale(${l.esc+(1-l.esc)*(1-k)}) `;
    if(l.blur&&kb>.004)fi+=`blur(${l.blur*kb*L.T}px) `;if(L.fil){const v=Math.abs(l.bx*k*L.T);L.blurX.setAttribute('stdDeviation',`${v} 0`);if(v>.3)fi+=`url(#${L.fil}) `}
    if(l.op!==undefined)op=l.op+(1-l.op)*clamp((dt+1)/(l.dop||l.d));sig+=p>=1&&op>=1?'F':dt.toFixed(2)}
  if(l?.abre){const p=clamp((dt+.5)/l.d),k=EASE.out(p);L.el.style.clipPath=p<1?`inset(-60% ${100-k*115}% -60% -15%)`:'none'} // abre da esquerda para a direita
  if(L.est.giro)tr+=`rotate(${L.est.giro}deg) `;
  if(L.risco){const p=clamp((dt-(l?.d||8)*.55)/9);L.risco.setAttribute('stroke-dashoffset',1.02*(1-EASE.suave(p)));sig+='r'+(p>=1?'F':p.toFixed(2))}
  L.el.style.transform=tr;L.el.style.opacity=op;L.el.style.filter=(fi+L.sombra).trim();
  if(L.letras){const g=e.letra,N=L.letras.length;let fim=true;const conta={};
    L.letras.forEach((q,i)=>{const o=g.ordem==='volta'?N-1-i:i;let ini=o*(g.passo??1);
      if(g.ordem!=='volta'&&!g.junto){conta[q.w]??=i;ini=Math.max(ini,(L.palavras[q.w].i-(J.antes??.08)-L.t0)*Q*L.vel+(i-conta[q.w])*(g.passo??1))}
      const d=dt-ini,p=clamp((d+.5)/g.d),k=1-EASE[g.ease||'out'](p),s=q.el.style;if(p<1)fim=false;
      s.opacity=d<0?0:clamp((d+1)/(g.dop||g.d));s.transform=`translate(${(g.x||0)*k}em,${(g.y||0)*k}em) scale(${g.esc!=null?g.esc+(1-g.esc)*(1-k):1})`;
      s.filter=g.blur&&p<1?`blur(${g.blur*(1-p)*L.T}px)`:''});sig+=fim?'F':dt.toFixed(2)}
  return sig}
async function montar(job){J=job;const p=document.getElementById('palco');p.style.width=J.W+'px';p.style.height=J.H+'px';
  const fs=[];for(const f of J.fontes){const ff=new FontFace(f.fam,`url("${f.url}")`,{weight:String(f.w||400),style:f.it?'italic':'normal'});fs.push(ff.load());document.fonts.add(ff)}
  await Promise.all(fs);BL=J.blocos.map(monta);return BL.map(b=>b.caixa)}
function ir(t){let sig='';for(const b of BL){const on=t>=b.ini-1e-6&&t<b.fim-1e-6;b.raiz.style.visibility=on?'visible':'hidden';b.raiz.style.display=on?'':'none';if(!on)continue;sig+=b.n+':'+b.Ls.map(L=>aplica(L,t)).join(',');
    const s=b.fim-t;b.raiz.style.opacity=b.some&&s<.13?clamp(s/.13):1;if(b.some&&s<.13)sig+='s'+s.toFixed(3)}return sig}
