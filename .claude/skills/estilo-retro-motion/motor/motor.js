// Motor do estilo retrô. window.iniciar(cfg) monta as cenas; window.seek(t) desenha o instante t (determinístico).
const W=1080,FPS=30;let H=1920;const palco=document.getElementById('palco'),defs=document.getElementById('defs');
let CFG,cenas=[];const eventos=[];window.eventos=eventos;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,k)=>a+(b-a)*k;
const pr=(t,i,d)=>cl((t-i)/d),out=x=>x>=1?1:1-Math.pow(2,-9*x)*(1-x),io=x=>x<.5?16*x**5:1-(-2*x+2)**5/2;
const volta=x=>1+2.2*(x-1)**3+1.2*(x-1)**2;
const rnd=s=>{let a=s;return()=>{a=(a*16807)%2147483647;return a/2147483647}};
function mk(pai,cls='',css={}){const e=document.createElement('div');e.className=cls;Object.assign(e.style,css);pai.appendChild(e);return e}
function img(pai,src,css={}){const e=document.createElement('img');e.src=src;Object.assign(e.style,css);pai.appendChild(e);return e}
const ev=(t,som,vol=1)=>eventos.push({t:+t.toFixed(3),som,vol});
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'');
// tempo: número, "@palavra", "@palavra#2" (2ª vez depois do início da cena), com "+0.2"/"-0.1" no fim
function tm(v,base=0){
  if(v===undefined||typeof v==='number')return v;
  const m=v.match(/^@([^#+-]+)(?:#(\d+))?([+-][\d.]+)?$/);if(!m)throw Error('tempo inválido: '+v);
  const l=CFG.palavras.filter(p=>p.i>=base-.35&&norm(p.p)===norm(m[1])),p=l[(m[2]||1)-1];
  if(!p)throw Error(`palavra "${m[1]}" não achada depois de ${base}s`);
  return p.i+parseFloat(m[3]||0)}
let nf=0;
function borrao(el){ // motion blur direcional pela velocidade
  const id='b'+nf++,f=document.createElementNS('http://www.w3.org/2000/svg','filter');
  f.id=id;for(const[k,v]of[['x','-30%'],['y','-30%'],['width','160%'],['height','160%']])f.setAttribute(k,v);
  const g=document.createElementNS('http://www.w3.org/2000/svg','feGaussianBlur');f.appendChild(g);defs.appendChild(f);
  return(x,y,extra='')=>{x=Math.min(70,Math.abs(x));y=Math.min(70,Math.abs(y));
    if(x+y<1.2){el.style.filter=extra;return}g.setAttribute('stdDeviation',x.toFixed(1)+' '+y.toFixed(1));el.style.filter=`url(#${id}) ${extra}`}}

/* ---------- textos ---------- */
function texto(pai,d,c){
  const em=tm(d.em,c.ini),sai=d.sai!==undefined?tm(d.sai,em):1e9,e=mk(pai,'txt'),st=d.estilo||'serif',cor=d.cor||'#fff',tam=d.tam||90;
  Object.assign(e.style,{left:(d.x??540)+'px',top:(d.y??500)+'px',fontSize:tam+'px',color:cor});
  const letras=st==='bloco'||st==='ano'||st==='luau';
  if(letras)for(const ch of d.t){const s=document.createElement('span');s.textContent=ch;e.appendChild(s)}else e.textContent=d.t;
  if(st==='serif')Object.assign(e.style,{fontFamily:'SerifB',letterSpacing:'-.035em',textShadow:cor==='#fff'?'0 4px 18px rgba(0,0,0,.55)':`0 0 34px ${cor}66,0 4px 14px rgba(0,0,0,.45)`});
  if(st==='luau')Object.assign(e.style,{fontFamily:'Luau',fontWeight:850,letterSpacing:'-.01em',textShadow:`0 0 26px ${d.brilho||'#F500AD'},0 0 70px ${d.brilho||'#F500AD'}aa,0 5px 0 rgba(25,5,47,.55),0 10px 26px rgba(10,0,25,.7)`});
  if(st==='bloco'){let sh=[];const n=Math.round(tam*.12),esc=d.lado||'#6d0508';for(let i=1;i<=n;i++)sh.push(`${-i*.35}px ${i}px 0 ${esc}`);sh.push(`0 ${n+16}px 26px rgba(0,0,0,.85)`);
    Object.assign(e.style,{fontFamily:'Bloco',textShadow:sh.join()})}
  if(st==='ano')Object.assign(e.style,{fontFamily:'Ano',letterSpacing:'.01em',filter:'url(#rasgo)'});
  const b=borrao(e);ev(em,d.som||(st==='bloco')?(d.som||'impacto'):st==='ano'?'clique':'pop',st==='serif'?.5:1);
  const dl=(d.dur||.35)/Math.max(1,d.t.length);
  return t=>{const k=out(pr(t,em,.45)),s=pr(t,sai,.18);if(t<em||s>=1){e.style.visibility='hidden';return}e.style.visibility='visible';
    e.style.opacity=(1-s)*(letras?1:cl((t-em)/.12));
    const skew=st==='ano'?' skewX(-7deg)':'';
    e.style.transform=`translate(-50%,-50%) translate(${st==='serif'?(1-k)*70:0}px,${-s*60}px) scale(${st==='serif'?lerp(1.12,1,k):1}) rotate(${d.r||0}deg)${skew}`;
    if(letras){[...e.children].forEach((l,i)=>{const q=pr(t,em+i*dl,.16);l.style.opacity=q>0?1:0;l.style.transform=`translateY(${(1-volta(q))*-40}px) scale(${lerp(1.5,1,out(q))})`})
      if(st==='ano')document.getElementById('rt').setAttribute('seed',Math.floor(t*8)%5+1)}
    else b((1-k)*30,(1-k)*8+s*14)}}
function legenda(pai,c){ // uma palavra por vez
  const o=c.legenda===true?{}:c.legenda,e=mk(pai,'txt',{left:'540px',top:(o.y||H*.67)+'px',fontFamily:'SerifM',fontSize:(o.tam||64)+'px',color:o.cor||'#fff',textShadow:'0 3px 14px rgba(0,0,0,.6)'});
  const ps=CFG.palavras.filter(p=>p.i>=(o.de!==undefined?tm(o.de,c.ini):c.ini-.08)&&p.i<c.fim-.05),b=borrao(e);let ult;
  return t=>{let j=-1;ps.forEach((p,i)=>{if(t>=p.i-.02)j=i});if(j<0){e.style.opacity=0;return}
    if(ult!==j){e.textContent=ps[j].p;ult=j}const k=pr(t,ps[j].i-.02,.13);
    e.style.opacity=lerp(.35,1,k);e.style.transform='translate(-50%,-50%)';b((1-k)*9,0)}}

/* ---------- peças ---------- */
function polaroid(pai,foto,nome,L=520){
  const p=mk(pai,'',{width:L+'px',height:L*1.2+'px',background:'linear-gradient(160deg,#fbfbf8,#dcdcd6)',boxShadow:'0 2px 0 #aaa,-26px 40px 46px rgba(0,0,0,.5)',left:'0',top:'0'});
  const q=mk(p,'',{left:'7%',top:'6%',width:'86%',height:'74%',background:'#555 center/cover',overflow:'hidden'});
  const set=f=>{Object.assign(q.style,{backgroundImage:`linear-gradient(rgba(20,20,20,.1),rgba(0,0,0,.35)),url("${f.img}"),linear-gradient(#bbb,#555)`,backgroundSize:`100% 100%,${f.zoom||100}%,100% 100%`,backgroundPosition:`0 0,${f.pos||'50% 0%'},0 0`,backgroundRepeat:'no-repeat',filter:'grayscale(1) contrast(1.15)'})};
  set(foto);const n=mk(p,'txt',{left:'50%',top:'90%',transform:'translate(-50%,-50%)',fontFamily:'Ano',fontSize:L*.1+'px',color:'#141414'});n.textContent=nome;
  return{e:p,set:f=>{set(f);if(f.nome)n.textContent=f.nome},L}}
function rasgado(pai,cor,s,css){ // canto de papel rasgado
  const r=rnd(s),pts=['0% 0%','100% 0%'];for(let i=0;i<=46;i++)pts.push(`${(100-i*100/46).toFixed(1)}% ${(86+r()*3+4*Math.sin(i/5+s)).toFixed(1)}%`);
  const g=mk(pai,'',{...css,filter:'drop-shadow(0 0 40px rgba(0,0,0,.75))'});
  mk(g,'',{inset:'0',clipPath:`polygon(${pts.join()})`,background:`url("${CFG.tex}/risco.png"),${cor}`,backgroundBlendMode:'screen'});return g}

/* ---------- cenas ---------- */
const TIPOS={
 camadas(r,c){
  const cam=c.cam||{},de={x:0,y:380,z:.45,...cam.de},pa={x:0,y:0,z:0,...cam.para},dur=cam.dur||1.5,fs=[];
  const C=t=>{const k=out(pr(t,c.ini-.1,dur)),d=(t-c.ini)*(cam.deriva??-.012);return{x:lerp(de.x,pa.x,k),y:lerp(de.y,pa.y,k),z:lerp(de.z,pa.z,k)+d+.05}};
  const tr=(t,p)=>{const v=C(t);return[`translate(${v.x*p}px,${v.y*p}px) scale(${1+v.z*p})`,v.x*p,v.y*p]};
  const f=mk(r,'cheio');mk(f,'fundo',{backgroundImage:`url("${c.fundo}")`,filter:c.filtroFundo||''});fs.push(t=>f.style.transform=tr(t,.6)[0]);
  for(const l of c.camadas||[]){
   const cx=mk(r,'cheio'),e=img(cx,l.img,{width:l.w+'px',left:l.x+'px',top:l.y+'px'}),b=borrao(e),em=tm(l.em??c.ini,c.ini)-.08,p=l.prof??1;
   const D={baixo:[0,1500],cima:[0,-1500],esq:[-1200,0],dir:[1200,0],nada:[0,0]}[l.entra||'baixo'],base=`${l.filtro||''} drop-shadow(${l.sombra||'-14px 26px 26px rgba(0,0,0,.55)'})`;
   if(l.som)ev(em+(l.somEm||0),l.som,l.vol||1);else if(l.entra!=='nada')ev(em,'vento',.55);
   const pos=t=>{const k=1-out(pr(t,em,l.dur||.75));return[D[0]*k,D[1]*k]};
   fs.push(t=>{cx.style.transform=tr(t,p)[0];const a=pos(t),z=pos(t-1/FPS);cx.style.visibility=t<em?'hidden':'visible';
    const pul=l.pulsa?1+l.pulsa*Math.abs(Math.sin((t-em)*Math.PI*(l.bpm||120)/120)):1,bal=(l.roda||0)*(t-em)+(l.balanco??1)*Math.sin((t-em)*1.9)*1.1,g=l.gira?lerp(l.gira[0],l.gira[1],out(pr(t,em,l.giraDur||1.6)))+(t-em)*(l.giraVel||0):0;
    e.style.transform=`translate(-50%,-50%) translate(${a[0]}px,${a[1]}px) perspective(1600px) rotate(${(l.r||0)+bal}deg) rotateY(${g}deg) scale(${pul*(l.salta?lerp(l.salta,1,volta(pr(t,em,.4))):1)})`;if(l.op!==undefined||l.sai!==undefined)e.style.opacity=(l.op??1)*(1-pr(t,l.sai===undefined?1e9:tm(l.sai,em),.2));if(l.mescla)cx.style.mixBlendMode=l.mescla;
    b((a[0]-z[0])*.22,(a[1]-z[1])*.22,base)})}
  if(c.escuro!==0)mk(r,'cheio',{background:`linear-gradient(transparent 55%,rgba(0,0,0,${c.escuro??.6}))`});
  return fs},
 polaroid(r,c){
  const fs=[],g=mk(r,'cheio');mk(g,'fundo',{backgroundImage:`url("${CFG.tex}/${c.textura||'laranja'}.png")`});
  if(c.ano)fs.push(texto(r,{estilo:'ano',x:540,y:c.anoY||H*.47,tam:230,...c.ano},c));
  const em=tm(c.em,c.ini)-.05,P=polaroid(r,c.foto,c.nome,c.tam||560),b=borrao(P.e),vs=(c.vira||[]).map(v=>({...v,t:tm(v.em,c.ini)}));
  ev(em,'vento',.8);vs.forEach(v=>ev(v.t-.12,'gira',1));let atual=-1;
  const S=t=>{const k=out(pr(t,em,.8));let rot=lerp(38,-5,k)+Math.sin(t*1.5)*3;for(const v of vs)rot+=360*io(pr(t,v.t-.3,.6));return{y:(1-k)*1300,rot}};
  const luz=mk(r,'cheio',{background:'repeating-linear-gradient(158deg,rgba(40,12,0,.55) 0 120px,transparent 190px 420px,rgba(40,12,0,.55) 500px)',filter:'blur(26px)',mixBlendMode:'multiply',width:'1700px',height:'2700px',left:'-300px',top:'-400px'});
  fs.push(t=>{const a=S(t),z=S(t-1/FPS);let n=-1;vs.forEach((v,i)=>{if(t>=v.t)n=i});if(n!==atual){P.set(n<0?c.foto:vs[n].foto);atual=n}
   P.e.style.transform=`translate(${540-P.L/2}px,${(c.y||H*.45)-P.L*.6+a.y}px) rotate(${a.rot}deg) scale(${1+(t-em)*.012})`;P.e.style.visibility=t<em?'hidden':'visible';
   const w=Math.abs(a.rot-z.rot);b(w*.45,(a.y-z.y)*.2+w*.45);luz.style.transform=`translate(${(t-c.ini)*26}px,${Math.sin(t)*20}px)`;g.style.transform=`scale(${1.06-(t-c.ini)*.006})`});
  return fs},
 faixa(r,c){ // faixa de palavras + objetos correndo na horizontal
  const f=mk(r,'cheio');mk(f,'fundo',{backgroundImage:`url("${CFG.tex}/${c.textura||'caderno'}.png")`});
  const ps=CFG.palavras.filter(p=>p.i>=c.ini-.08&&p.i<c.fim-.05),mundo=mk(r,'cheio'),bm=borrao(mundo);
  const fx=mk(mundo,'',{left:'300px',top:(c.y||H*.17)+'px',height:'170px',background:c.cor||'#e8343f',borderRadius:'16px',boxShadow:`0 26px 40px ${c.cor||'#e8343f'}66,0 8px 14px rgba(0,0,0,.25)`,transform:'rotate(-1deg)'});
  let x=70;const sp=ps.map(p=>{const s=mk(fx,'txt',{left:x+'px',top:'52px',fontFamily:'SerifM',fontSize:'62px',color:'#140304'});s.textContent=p.p;const L=s.offsetWidth;x+=L+62;return{s,p,fim:x,b:borrao(s)}});
  fx.style.width=x+20+'px';
  const passo=c.passo||470,obs=c.objetos.map((o,i)=>{const e=img(mundo,o.img,{width:(o.w||400)+'px',left:480+i*passo+'px',top:(o.y||H*.52)+'px'}),em=tm(o.em,c.ini)-.08;ev(em,'vento',.6);return{e,o,em,b:borrao(e)}});
  ev(c.ini+.1,'desliza',.8);
  const xs=t=>{let a=0;for(const s of sp)a=lerp(a,Math.max(0,s.fim-560),io(pr(t,s.p.i-.3,.6)));let o=0;obs.forEach((q,i)=>o=lerp(o,Math.max(0,i-.45)*passo,io(pr(t,q.em-.2,.7))));return{f:-a+(1-out(pr(t,c.ini,.7)))*1100,o:-o}};
  return[t=>{const a=xs(t),z=xs(t-1/FPS);f.style.transform=`translateX(${a.o*.05}px) scale(1.04)`;fx.style.translate=a.f+'px 0';
   for(const s of sp){const k=pr(t,s.p.i-.08,.2);s.s.style.opacity=lerp(.12,1,k);s.b((1-k)*8,0)}
   for(const q of obs){const k=out(pr(t,q.em,.8));q.e.style.visibility=t<q.em?'hidden':'visible';q.e.style.transform=`translate(-50%,-50%) translate(${a.o}px,${(1-k)*-1300}px) rotate(${(q.o.r||0)+(1-k)*40+Math.sin(t*2+q.em)*1.2}deg)`;q.b((a.o-z.o)*.25,(1-k)*50,`${q.o.filtro||''} drop-shadow(-16px 30px 22px rgba(0,0,0,.45))`)}}]},
 neon(r,c){
  const f=mk(r,'cheio');mk(f,'fundo',{backgroundImage:`url("${CFG.tex}/preto.png")`});
  const g=mk(r,'cheio'),b=borrao(g),q=mk(g,'',{left:'130px',top:H*.12+'px',width:'820px',height:H*.745+'px',border:'7px dashed rgba(255,255,255,.72)',borderRadius:'90px',boxShadow:'0 0 60px rgba(0,0,0,.8),inset 0 0 90px rgba(0,0,0,.55)'});
  const alt=c.linhas.map(l=>l.tam||110),tot=alt.reduce((a,b)=>a+b*.98,0);let y=(c.y||H*.47)-tot/2;const ls=c.linhas.map((l,i)=>{
   const e=mk(g,'txt',{left:'540px',top:y+'px',fontFamily:'Bloco',fontSize:alt[i]+'px',color:l.cor||'#fff',textShadow:`0 0 26px ${l.cor||'#fff'}99,0 0 90px ${l.cor||'#fff'}66`,transform:'translateX(-50%)'});
   for(const ch of l.t){const s=document.createElement('span');s.textContent=ch;e.appendChild(s)}y+=alt[i]*.98;const em=tm(l.em,c.ini);for(let k=0;k<l.t.length;k+=2)ev(em+k*.045,'tecla',.7);return{e,em}});
  // mesma largura para todas as linhas
  ls.forEach((l,i)=>{const w=l.e.offsetWidth,m=c.largura||620;l.e.style.transform=`translateX(-50%) scaleX(${cl(m/w,.72,1.35)})`});
  const S=t=>{const k=out(pr(t,c.ini,1.1)),s=io(pr(t,c.fim-.45,.5));return{y:(1-k)*900,r:(1-k)*9-s*14,s:lerp(1.25,1,k)-(t-c.ini)*.015-s*.12}};
  return[t=>{const a=S(t),z=S(t-1/FPS);g.style.transform=`translateY(${a.y}px) rotate(${a.r}deg) scale(${a.s})`;b(Math.abs(a.r-z.r)*3,(a.y-z.y)*.2);
   for(const l of ls)[...l.e.children].forEach((s,i)=>{const d=t-l.em-i*.045;s.style.opacity=d<0?0:d<.07?.45:1})}]},
 dispersas(r,c){
  const f=mk(r,'cheio');mk(f,'fundo',{backgroundImage:`url("${CFG.tex}/noite.png")`});const g=mk(r,'cheio');
  const ws=c.palavras.map(p=>{const e=mk(g,'txt',{left:p.x+'px',top:p.y+'px',fontFamily:'SerifB',fontSize:(p.tam||110)+'px',color:'#fff',textShadow:'0 0 24px rgba(200,225,255,.75),0 0 80px rgba(140,190,255,.4)'});e.textContent=p.t;const em=tm(p.em,c.ini);ev(em,'pop',.7);return{e,p,em,b:borrao(e)}});
  return[t=>{const k=out(pr(t,c.ini,1.6));g.style.transform=`rotate(${lerp(12,0,k)}deg) scale(${lerp(1.7,1,k)-(t-c.ini)*.05})`;
   for(const w of ws){const q=out(pr(t,w.em-.05,.35));w.e.style.opacity=q;w.e.style.transform=`translate(-50%,-50%) rotate(${w.p.r||0}deg) scale(${lerp(1.6,1,q)})`;w.b((1-q)*22,(1-q)*22)}}]},
 papel(r,c){
  const g=mk(r,'cheio'),b=borrao(g),f=mk(g,'',{left:'-960px',top:H/2-1500+'px',width:'3000px',height:'3000px',background:`url("${CFG.tex}/papel.png") center/1400px 2400px`});
  const D=(540*.616+H/2*.788)*.54,A=rasgado(g,c.cor1||'#7c0d10',7,{left:'-1200px',top:H/2-D-1500+'px',width:'3500px',height:'1500px'}),B=rasgado(g,c.cor2||'#0a326b',19,{left:'-1200px',top:H/2+D+'px',width:'3500px',height:'1500px',rotate:'180deg'});
  const em=tm(c.em??c.ini,c.ini),P=c.foto&&polaroid(r,c.foto,c.nome,c.tam||580),bp=P&&borrao(P.e),v=c.vira!==undefined?tm(c.vira,c.ini):1e9;if(P)ev(em,'vento',.8);if(v<1e9)ev(v-.3,'desliza',1);
  const S=t=>-38-2*(t-c.ini)+(c.foto?76*io(pr(t,v-.4,.7)):76);
  const X=t=>(1-out(pr(t,em,.7)))*900-1300*io(pr(t,v-.4,.7));
  const esc=(c.escada||[]).map((p,i)=>{const e=mk(r,'txt',{left:(p.x??230+i*78)+'px',top:(p.y??H*.29+i*112)+'px',fontFamily:'SerifM',fontSize:(p.tam||82)+'px',color:'#0c0c0c'});e.textContent=p.t;const t0=tm(p.em,Math.min(v,1e8)<1e8?v:c.ini);ev(t0,'pop',.5);return{e,t0,b:borrao(e)}});
  if(c.flash!==0)ev(c.ini+.28,'clique',1);
  return[t=>{const a=S(t),z=S(t-1/FPS);g.style.transform=`rotate(${a}deg)`;const w=Math.abs(a-z);
   const q=Math.round((t-c.ini)*FPS),fl=c.flash===0?'':q===7?'invert(.92)':q===11?'brightness(1.9)':'';b(w*2,w*2,fl);
   if(P){P.e.style.transform=`translate(${540-P.L/2+X(t)}px,${H*.47-P.L*.6}px) rotate(${-3+Math.sin(t*1.4)*2}deg) scale(${1+(t-em)*.02})`;bp((X(t)-X(t-1/FPS))*.2,0)}
   for(const e of esc){const k=out(pr(t,e.t0-.05,.35));e.e.style.opacity=k;e.e.style.transform=`translate(${(1-k)*50}px,0)`;e.b((1-k)*18,0)}}]},
 busca(r,c){ // assinatura / CTA digitado
  mk(r,'fundo',{background:`linear-gradient(rgba(10,10,10,.5),rgba(10,10,10,.5)),url("${CFG.tex}/preto.png")`});
  const em=tm(c.em??c.ini+.3,c.ini),y=c.y||H*.47,b=mk(r,'',{left:'540px',top:y+'px',height:'132px',borderRadius:'66px',border:'3px solid rgba(255,255,255,.4)',background:'linear-gradient(#333,#1b1b1b)',boxShadow:'0 0 90px rgba(255,255,255,.14)',transform:'translate(-50%,-50%)',overflow:'hidden'});
  const x=mk(b,'txt',{left:'56px',top:'38px',fontFamily:'Fina',fontSize:'56px',color:'#fff'}),l=mk(b,'',{right:'16px',top:'13px',width:'100px',height:'100px',borderRadius:'50%',background:'#eee'});
  l.innerHTML='<svg viewBox="0 0 24 24" width="54" height="54" style="margin:23px" fill="none" stroke="#222" stroke-width="2.6" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg>';
  x.textContent=c.texto;const larg=Math.max(520,x.offsetWidth+230),v=.035;ev(em,'desliza',.7);[...c.texto].forEach((_,i)=>i%2||ev(em+.4+i*v,'tecla',.7));
  return[t=>{b.style.width=lerp(12,larg,out(pr(t,em,.5)))+'px';b.style.opacity=t<em?0:1;l.style.scale=out(pr(t,em+.15,.4));const n=cl(Math.floor((t-em-.4)/v),0,c.texto.length);x.textContent=c.texto.slice(0,n)+(Math.floor(t*3)%2||n<c.texto.length?'|':' ')}]}
};

/* ---------- transições (na entrada de cada cena) ---------- */
const TR={ // devolve estado da cena que entra (e) e da que sai (s) em função de k 0..1; antes = quanto começa antes do corte
 corte:{antes:0,dur:.001,f:k=>[{},{}]},
 sobe:{antes:.27,dur:.62,f:k=>{k=io(k);return[{y:(1-k)*H},{y:-k*H}]},som:'vento'},
 lado:{antes:.27,dur:.62,f:k=>{k=io(k);return[{x:(1-k)*W},{x:-k*W}]},som:'vento'},
 painel:{antes:.15,dur:.55,f:k=>[{y:(1-out(k))*H},{}],som:'desliza'},
 zoom:{antes:.16,dur:.6,f:k=>k<.27?[{oc:1},{s:1+.35*(k/.27)**2,bl:14*(k/.27)**2}]:[{s:lerp(1.4,1,out((k-.27)/.73)),bl:16*(1-out((k-.27)/.73))},{oc:1}],som:'vento'},
 fenda:{antes:.1,dur:.75,f:k=>[{fenda:out(k)},{}],som:'desliza'}};
window.iniciar=async cfg=>{
  CFG=cfg;H=cfg.altura||1920;document.documentElement.style.setProperty('--H',H+'px');for(const n in cfg.fontes||{}){const f=new FontFace(n,`url("${cfg.fontes[n]}")`,{weight:'100 900'});await f.load();document.fonts.add(f)}await Promise.all(['SerifB','SerifM','Bloco','Ano','Fina'].map(f=>document.fonts.load(`40px ${f}`)));
  let ant=0;cfg.cenas.forEach(c=>{c.ini=tm(c.ini,ant);ant=c.ini+.05});cfg.cenas.forEach((c,i)=>c.fim=cfg.cenas[i+1]?.ini??cfg.dur);
  cenas=cfg.cenas.map((c,i)=>{const r=mk(palco,'cheio',{overflow:'hidden',zIndex:i}),dentro=mk(r,'cheio');
   const fs=TIPOS[c.tipo](dentro,c);if(c.vinheta!==0)mk(dentro,'cheio vinheta');
   (c.textos||[]).forEach(d=>fs.push(texto(dentro,d,c)));if(c.legenda)fs.push(legenda(dentro,c));
   const T=i?TR[c.entra||'sobe']:null;if(c.entra&&!TR[c.entra])throw Error('transição desconhecida: '+c.entra);if(T?.som)ev(c.ini-T.antes+.1,T.som,1);
   return{c,r,fs,T,b:borrao(r)}});
  if(cfg.marca)img(palco,cfg.marca.img,{position:'absolute',zIndex:999,left:(cfg.marca.x??540)+'px',top:(cfg.marca.y??110)+'px',width:(cfg.marca.w||120)+'px',transform:'translate(-50%,-50%)',opacity:cfg.marca.op??.85,filter:'drop-shadow(0 2px 8px rgba(20,0,40,.6))'});
  await Promise.all([...document.images].map(i=>i.decode()));
  const urls=new Set;document.querySelectorAll('#palco *').forEach(e=>{for(const m of getComputedStyle(e).backgroundImage.matchAll(/url\("([^"]+)"\)/g))urls.add(m[1])});
  cfg.cenas.forEach(c=>(c.vira&&Array.isArray(c.vira)?c.vira:[]).forEach(v=>urls.add(v.foto.img)));
  window._cache=await Promise.all([...urls].map(async u=>{const i=new Image;i.src=u;await i.decode();return i}));
  eventos.sort((a,b)=>a.t-b.t);return eventos};
const est=(i,t)=>{const o={x:0,y:0,s:1,bl:0},n=cenas[i],p=cenas[i+1];
  if(n.T)Object.assign(o,n.T.f(pr(t,n.c.ini-n.T.antes,n.T.dur))[0]);
  if(p&&t>=p.c.ini-p.T.antes){const q=p.T.f(pr(t,p.c.ini-p.T.antes,p.T.dur))[1];for(const k in q)o[k]=k==='s'?o.s*q.s:q[k]}return o};
window.seek=t=>{cenas.forEach((n,i)=>{const p=cenas[i+1],a=n.T?n.c.ini-n.T.antes:-1,z=p?p.c.ini-p.T.antes+p.T.dur:1e9;
   const o=est(i,t);if(t<a||t>=z||o.oc){n.r.style.display='none';return}n.r.style.display='';
   for(const f of n.fs)f(t);const v=est(i,t-1/FPS);
   n.r.style.transform=`translate(${o.x}px,${o.y}px) scale(${o.s})`;n.r.style.clipPath=o.fenda!==undefined&&o.fenda<1?`inset(0 ${50-50*o.fenda}% round ${60*(1-o.fenda)}px)`:'';
   n.b((o.x-v.x)*.2+o.bl,(o.y-v.y)*.2+o.bl)})};
