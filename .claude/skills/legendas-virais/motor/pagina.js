// Motor determinístico: montar(job) desenha tudo; ir(t) leva a cena ao segundo t e devolve uma assinatura do quadro.
const FAM={G:'Virais Grotesk',P:'PoppinsV',C:'Coolvetica',S:'Melodrame',B:'HeyNovember'};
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
  if(grad){const topo=(L.base-L.asc)/T,fim=(L.base+L.desc)/T;Object.assign(el.style,{backgroundImage:`linear-gradient(180deg,${cor[0]} ${(topo+.35)*T}px,${cor[1]} ${(fim+.35)*T}px)`,webkitBackgroundClip:'text',backgroundClip:'text',color:'transparent',padding:'.35em .3em',margin:'-.35em -.3em'})}
  if(est.brilho){const b=typeof est.brilho==='string'?est.brilho:(grad?cor[0]:cor),f=est.forca||1;el.style.textShadow=`0 0 .05em ${rgba(b,.55*f)},0 0 .16em ${rgba(b,.5*f)},0 0 .38em ${rgba(b,.45*f)}`}
  const so=ctx.claro?'255,255,255':'0,0,0',s=Math.max(ctx.sombra,ctx.separa?1:0);L.sombra=est.brilho?`drop-shadow(0 0 ${K*.05}px rgba(${so},${(s*.7).toFixed(2)}))`:`drop-shadow(0 ${K*.012}px ${K*.022}px rgba(${so},${(s*.75).toFixed(2)})) drop-shadow(0 ${K*.03}px ${K*.11}px rgba(${so},${(s*.7).toFixed(2)}))`;
  if(est.ent&&est.ent.letra&&!grad)separa(L);
  if(est.ent&&est.ent.linha&&est.ent.linha.bx){const id='f'+Math.random().toString(36).slice(2);document.getElementById('defs').insertAdjacentHTML('beforeend',`<filter id="${id}" x="-20%" width="140%" y="-20%" height="140%"><feGaussianBlur stdDeviation="0 0"/></filter>`);L.fil=id;L.blurX=document.querySelector(`#${id} feGaussianBlur`)}
  return L}
function separa(L){ // cada letra vira uma peça, na posição exata que tinha (mantém kerning)
  const el=L.el,o=el.getBoundingClientRect(),its=[];
  const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;
  while(n=w.nextNode()){const sp=n.parentElement.closest('span[data-w]');if(!sp)continue;const cs=getComputedStyle(sp);
    for(let i=0;i<n.length;i++){const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();its.push({c:n.data[i],x:b.left-o.left,w:+sp.dataset.w,cor:cs.color,fw:cs.fontWeight,fs:cs.fontStyle})}}
  el.style.width=o.width+'px';el.style.height=o.height+'px';el.textContent='';L.letras=its.map(q=>{const s=document.createElement('span');s.className='letra';s.textContent=q.c;Object.assign(s.style,{left:q.x+'px',color:q.cor,fontWeight:q.fw,fontStyle:q.fs});el.appendChild(s);q.el=s;return q})}
function quebra(ps,max){const out=[];let l=[],n=0;for(const p of ps){if(l.length&&n+1+p.t.length>max){out.push(l);l=[];n=0}l.push(p);n+=p.t.length+1}if(l.length)out.push(l);
  if(out.length>1&&out.at(-1).length===1&&out.at(-1)[0].t.length<4&&out.at(-2).length>1)out.at(-1).unshift(out.at(-2).pop());return out}
function monta(b){
  const M=b.m,raiz=document.createElement('div');raiz.className='bloco';document.getElementById('palco').appendChild(raiz);
  const K=100,ctx={claro:M.claro,sombra:b.sombra??.55,separa:M.separa},Ls=[];
  const poe=(papel,est,ps,x,base,anc,z)=>{const L=criaLinha(raiz,papel,est,ps,K,ctx);L.x=anc==='dir'?x-L.w:anc==='centro'?x-L.w/2:x;L.y=base-L.base;L.b=base;L.el.style.zIndex=z||1;Ls.push(L);return L};
  if(M.frase){ // a frase inteira num papel só, em até 3 linhas
    const ls=quebra(b.p,M.frase.max||16);let y=0;ls.forEach((ps,n)=>{const L=poe('key',M.key,ps,0,y,'centro',n+1);y+=K*(M.frase.lh||1)})
  }else{
    // segmentos: pre / key / pos, com mais de uma chave empilhando (key .. pos .. key)
    const seg=[];b.p.forEach(p=>{const t=p.k?'key':'x';if(seg.length&&seg.at(-1).t===t)seg.at(-1).ps.push(p);else seg.push({t,ps:[p]})});
    if(M.misto&&seg.some(s=>s.t==='key')){ // "sua LEGENDA aqui" na mesma linha, com o resto acima e abaixo
      const i=seg.findIndex(s=>s.t==='key'),k=seg[i];k.ps.forEach(p=>p.acento=1);const a=seg[i-1],d=seg[i+1];
      if(a&&a.ps.length)k.ps.unshift(a.ps.pop());if(d&&d.ps.length)k.ps.push(d.ps.shift());for(let q=seg.length-1;q>=0;q--)if(!seg[q].ps.length)seg.splice(q,1)}
    let ki=seg.findIndex(s=>s.t==='key');if(ki<0){seg.forEach(s=>s.t='key');ki=0}
    let ref=null,yk=0;
    // palavra-chave curta ("90", "fé", "nunca") cresce até dominar as linhas pequenas em volta
    const larg=(est,t)=>{const c=criaLinha.cx||(criaLinha.cx=document.createElement('canvas').getContext('2d')),T=(est.tam||1)*K;c.font=`${est.it?'italic ':''}${est.w||400} ${T}px "${FAM[est.f]}"`;t=caixa(t,est.caixa);return c.measureText(t).width+(est.esp||0)*T*(t.length-1)};
    const maxDe=est=>Math.max(9,Math.round((M.larg||16)/Math.max(.45,est.tam*(est.f==='S'?.72:1))));
    const junto=ps=>ps.map(p=>p.t).join(' ');let G=1;
    if(!M.misto){const kw=Math.max(...seg.filter(s=>s.t==='key').map(s=>larg(M.key,junto(s.ps)))),lw=Math.max(0,...seg.map((s,i)=>s.t==='key'?0:Math.max(...quebra(s.ps,maxDe(i<ki?M.pre:M.pos||M.pre)).map(l=>larg(i<ki?M.pre:M.pos||M.pre,junto(l))))));
      if(lw>kw*1.02)G=Math.min(M.cresce||2.1,lw/kw*.96)}
    const KE=G>1?{...M.key,tam:G}:M.key;
    const lado=(est,ps,papel,R)=>{ // linha pequena presa à chave R
      if(est.acento&&!ps.some(p=>p.acento)){const c=ps.filter(p=>!p.s).sort((a,b)=>b.t.length-a.t.length)[0];if(c&&ps.length>1)c.acento=1}
      const ls=quebra(ps,maxDe(est));const lh=est.tam*K*(est.lh||.98);
      const topo=papel==='pre',junta=ps.map(p=>caixa(p.t,est.caixa)).join(' ');
      // a linha de cima desce quando a chave não tem haste alta; a de baixo desce quando ela mesma tem haste (senão uma come a outra)
      const extra=topo?(semAscendente(caixa(R.txt,R.est.caixa))?K*G*(est.desce??.17):-K*G*(est.sobe||0)):(est.dy>.3&&est.caixa!=='MAI'&&!semAscendente(junta)?K*est.tam*(est.foge??.12):0);
      ls.forEach((l,n)=>{const by=R.b+(topo?est.dy*G+(G-1)*.06:est.dy)*K+extra+(topo?-(ls.length-1-n)*lh:n*lh);
        const x0=est.anc==='dir'?R.x+R.w+est.dx*K:est.anc==='centro'?R.x+R.w/2+est.dx*K:R.x+est.dx*K;const L=poe(papel,est,l,x0,by,est.anc,est.z??(topo?1:3));
        // linha mais larga que a chave: divide a sobra dos dois lados em vez de despencar para um só
        if(L.w>R.w*1.04){const s0=(R.w-L.w)/2;L.x=R.x+s0+(est.anc==='dir'?1:est.anc==='centro'?0:-1)*Math.min(-s0*.35,K*.18)}})};
    const chave=(ps,y)=>{const ls=M.key.quebra?quebra(ps,M.key.quebra):[ps];let L;ls.forEach((l,n)=>{L=poe('key',KE,l,ref?ref.x+(M.passoX??.25)*K*(n?0:1):0,y+n*K*G*.86,'esq',2)});return L};
    seg.forEach((s,i)=>{if(s.t==='key'){let y=yk;if(ref)y=ref.b+K*(seg[i-1].t==='key'?.9*G:(M.pilha||1.45)-1+G);ref=chave(s.ps,y);
        if(i===ki&&i>0)lado(M.pre,seg[0].ps,'pre',Ls.find(l=>l.papel==='key'))}
      else if(i>ki)lado(M.pos||M.pre,s.ps,'pos',ref)})
  }
  // enquadra: mede a tinta, escala para caber e centraliza
  let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9;Ls.forEach(L=>{x0=Math.min(x0,L.x);x1=Math.max(x1,L.x+L.w);y0=Math.min(y0,L.b-L.asc);y1=Math.max(y1,L.b+L.desc)});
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
