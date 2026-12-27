// RETROSPECTIVA FJU 2026: montagem v2. Tempos em SEGUNDOS da própria fala; o resto se calcula.
// Ordem de cada evento: viagem no mapa -> mini história 3D -> arte oficial (nasce da própria história) -> telão e bonequinho que vira a pessoa -> material.
import * as SO from './society';import {Placar,Item} from './socui';import React from 'react';
import {AbsoluteFill,Audio,Freeze,Img,Sequence,staticFile,useCurrentFrame} from 'remotion';
import {C,it,passo,quica,Pix,Cenario,Acabamento,Px,Janela,TV,Midia,Passagem,Chiado,MarcaDagua} from './lib';
import {Abertura} from './cenas';import {Mundo,dentro,geral} from './mundo';import F from './falas.json';
import {s,Bl,Fr,Quadro,Pessoa,Chao,Frase,Placa,Janelas,Fase,Cheia,Mural,Fim} from './pecas';
import {Cena3D,Hist} from './motor';import * as H from './historias';import {Historia,Palco,Legenda,Balao,tC} from './historia';
import {LIBRAS} from './libras';import {Arte,Virada,dArte} from './viradas';import {Viagem} from './mapa';
// ---------- mini história com lugar, data e balão
type Bal=[number,number,number,number,string,boolean?];
const Hst:React.FC<{h:Hist;leg?:[number,number,string,string?,number?][];bal?:Bal[];entra?:boolean;children?:React.ReactNode}>=({h,leg=[],bal=[],entra,children})=><AbsoluteFill><Cena3D h={h} entra={entra}/>{leg.map(([t,ate,l1,l2,y])=><Legenda key={t} t={t} ate={ate} l1={l1} l2={l2} y={y}/>)}{bal.map(([t,ate,x,y,txt,dir])=><Balao key={t} t={t} ate={ate} x={x} y={y} txt={txt} dir={dir}/>)}{children}</AbsoluteFill>;
// Yuri chama a Virgínia: a janela dela tenta conectar
const Chama:React.FC<{b:Bl;t0:number}>=({b,t0})=>{const f=useCurrentFrame();return <AbsoluteFill><Mundo f={f} e={dentro(f+40,0)}/><AbsoluteFill style={{background:C.noite,opacity:.35}}/><Chao/><Pessoa b={b} t0={t0} cx={600}/>
 <Janela x={1090} y={250} w={730} h={560} titulo="virgínia.avi" cor={C.magenta} rot={2} ini={6}><Chiado op={1}/><AbsoluteFill style={{alignItems:'center',justifyContent:'center'}}><Px tam={84} cor={C.sol} style={{background:C.noite,padding:'8px 24px 16px'}}>{'CONECTANDO'+'.'.repeat(Math.floor(f/7)%4)}</Px></AbsoluteFill></Janela></AbsoluteFill>};
// ele preso dentro da TV; no fim a câmera entra na tela
const NaTV:React.FC<{b:Bl;t0:number;D:number;fr:Fr[]}>=({b,t0,D,fr})=>{const f=useCurrentFrame(),k=Math.pow(it(f,[D-15,D],[0,1]),2);return <AbsoluteFill><Cenario cores={[C.noite,'#1B1140','#2A1466',C.violeta]} linhaCor={C.violeta}/><AbsoluteFill style={{transform:`scale(${1+k*1.9})`,transformOrigin:'636px 622px'}}><TV x={-130} y={-75} esc={.78+f*.0004} rot={-1.5*(1-k)} canal={f<26?'CH 26':undefined}><AbsoluteFill style={{background:'#4A1D9A'}}><Pix w={120} h={92} esc={8} draw={c=>{for(let i=0;i<14;i++){c.fillStyle=['#F0298B','#6B2BD9','#22D3E6','#3A1D8A'][i%4];c.save();c.translate(60,50);c.rotate(i*.449+passo(f)*.008);c.fillRect(0,-6,130,12);c.restore()}}}/><Quadro b={b} t0={t0} style={{position:'absolute',height:725,width:1289,left:-140,top:0,filter:'drop-shadow(8px 8px 0 rgba(20,11,51,.85))'}}/></AbsoluteFill></TV></AbsoluteFill>{f<D-12&&fr.map((x,i)=><Frase key={i} {...x}/>)}</AbsoluteFill>};
const AnoTodo:React.FC<{b:Bl;t0:number}>=({b,t0})=>{const f=useCurrentFrame();return <AbsoluteFill><Mundo f={f} e={geral(40+f*1.6,420)}/><Pessoa b={b} t0={t0} cx={460} ent={8}/></AbsoluteFill>};
// ================= MONTAGEM
type Som=[number,string,number];type P3='cubo'|'cuboV'|'carta'|'livro'|'cai'|'portas';type Pas='tetris'|'mosaico'|'circulo'|'chiado'|P3;
const E3:string[]=['cubo','cuboV','carta','livro','cai','portas'],d3=12;
type Cena={id:string;ini:number;fim:number;el:React.ReactNode;som:Som[];sai?:[Pas,string[]?];marca:boolean};
type Voz={b:Bl;de:number;ate:number;em:number};
export const CENAS:Cena[]=[],VOZ:Voz[]=[],MUS:{m:string;em:number;g?:number}[]=[];let cur=0;
const cena=(id:string,q:number,el:React.ReactNode,som:Som[]=[],sai?:Cena['sai'],marca=true)=>{CENAS.push({id,ini:cur,fim:cur+q,el,som,sai,marca});cur+=q};
const musica=(m:string,g?:number)=>MUS.push({m,em:cur,g});
const fim=(b:Bl)=>F[b].n/30;
const fala=(b:Bl,t0:number,t1:number,L:[string,number,(t:number,D:number)=>React.ReactNode,Som[]?,Cena['sai']?,boolean?][],mais=0)=>{VOZ.push({b,de:s(t0),ate:s(t1),em:cur});let a=s(t0);L.forEach(([id,z,el,som,sai,mk],i)=>{const q=i==L.length-1?s(t1)+s(mais):s(z);cena(id,q-a,el(a/30,q-a),som,sai,mk);a=q})};
const mix=(...c:string[])=>c;const q=(n:number)=>n/30;
const S_MAPA=(D:number,...m:Som[]):Som[]=>[[0,'subida',.4],[D/30-.62,'mergulhao',.55],...m];
const arte=(id:string,p:React.ComponentProps<typeof Arte>,som:Som[],D=dArte,sai?:Cena['sai'])=>cena('arte_'+id,D,<Arte {...p}/>,som,sai);
// 0. ABERTURA: a TV antiga volta o tempo e puxa o Yuri (a pergunta dele vem por cima)
musica('m0',1.05);VOZ.push({b:'y1',de:0,ate:187,em:22});
cena('quarto',H.dQuarto,<Hst h={H.quarto} entra={false}/>,[[0,'real_tv',.45],[.13,'chiado',.35],[.28,'real_fita',.35],[1.05,'tecla',.3],[1.6,'tecla',.4],[2.1,'tecla',.4],[2.6,'tecla',.45],[3.1,'tecla',.5],[3.45,'vortice',.75]],undefined,false);
cena('tunel',H.dTunel,<Hst h={H.tunel} entra={false}><Frase centro y={735} w={1500} tam={170} t={.62} ate={2.45} peq="QUAL DIA" gra="VOCÊ ESCOLHERIA?"/></Hst>,[[0,'vortice',.45],[.7,'encaixa',.55],[2.35,'subida',.5]],undefined,false);
cena('abertura',126,<Sequence from={-31} layout="none"><Abertura/></Sequence>,[[0,'impacto',.7],[.45,'bloco',.5],[.7,'bloco',.5],[.95,'bloco',.5],[1.25,'bloco',.55],[1.5,'encaixa',.7],[2.65,'escolhe',.45]],['cuboV'],false);
fala('y1',187/30,fim('y1'),[
 ['y1_queda',9.5,t=><Virada n={0} b="y1" t0={t} tipo="queda" T={42} cx={600}><Placa nome="YURI" tag="JOGADOR 1" x={1120} y={300} t={1.75}/><Item t={66} x={1120} y={790}/></Virada>,[[0,'queda',.38],[.68,'impacto',.5],[1.4,'fase',.4],[1.9,'encaixa',.55],[2.1,'bloco',.5],[2.22,'bloco',.5],[2.34,'bloco',.5],[2.5,'fase',.5]],['carta']],
 ['y1_chama',99,t=><Chama b="y1" t0={t}/>,[[.2,'escolhe',.4],[.3,'real_canal',.4]],['chiado']]]);
// 1. LUAU
fala('v2',0,3.78,[
 ['v2_placa',2.35,t=><Virada n={0} b="v2" t0={t} tipo="tv" T={15} cx={560} esc={1.42} lado={-1}><Placa nome="VIRGÍNIA" tag="JOGADOR 2" x={985} y={380} t={.62}/></Virada>,[[.3,'chiado',.5],[.5,'real_canal',.4],[.7,'encaixa',.6]],['cai']],
 ['mapa_luau',3.78,(t,D)=><Viagem D={D} de={null} ate={0}/>,S_MAPA(100,[0,'mar',.4],[.4,'passos',.35])]],1.9);MUS.push({m:'m1',em:CENAS[CENAS.length-1].ini,g:1});
cena('luau',H.dLuau,<Hst h={H.luau} leg={[[6,48,'TEMPLO DE SALOMÃO','LUAU FJU · 10 DE JANEIRO']]} bal={[[80,109,620,36,'Vem com a gente!',true]]}/>,[[0,'mar',.45],[.2,'encaixa',.45],[1.9,'passos',.35],[2.7,'escolhe',.45],[3.8,'risos',.5],[4.35,'onda',.75]]);
arte('luau',{n:'luau',tipo:'onda',pos:'50% 38%'},[[0,'agua',.5],[.45,'encaixa',.5]]);
fala('v2',3.78,fim('v2'),[
 ['luau_galera',6.0,t=><Fase n={0} b="v2" t0={t} cx={520} ent={8} jan={[{src:'ev/vluau1.mp4',tit:'música.avi',cor:C.ciano,t:0,x:1010,y:70,w:400,h:690,r:-2},{src:'ev/luau2.jpg',tit:'galera.jpg',cor:C.sol,t:.75,x:1400,y:240,w:430,h:620,r:2,pos:'50% 40%'}]} fr={[{t:1.15,gra:'GALERA REUNIDA',x:1010,y:850,w:775,tex:'ret_mar',ext:'#1B4E9E',tam:110}]}/>,[[.05,'escolhe',.4],[.8,'escolhe',.4],[1.15,'encaixa',.5]],['cubo']],
 ['luau_cheia',8.5,()=><Cheia srcs={['ev/luau3.jpg','ev/luau1.jpg']} pos={['50% 60%','50% 60%']} fr={[{t:0,ate:.95,rap:true,gra:'NOVAS AMIZADES',tex:'ret_mar',ext:'#1B4E9E'},{t:.95,peq:'E MUITA',gra:'ENERGIA',tex:'ret_sol'}]}/>,[[1.05,'impacto',.6]],['livro']],
 ['mapa_olimp',99,(t,D)=>{musica('m2',.95);return <Viagem D={D} de={0} ate={1} b="v2" t0={t} some={s(fim('v2'))-s(t)}/>},S_MAPA(113,[2.2,'passos',.4])]],1.55);
// 2. OLIMPÍADAS
cena('olimp',H.dOlimp,<Hst h={H.olimp} leg={[[6,44,'CENTRO OLÍMPICO','OLIMPÍADAS FJU · MAIO E NOVEMBRO']]} bal={[[52,86,60,90,'É a sua vez!',true]]}/>,[[0,'galera',.5],[.2,'encaixa',.45],[1.75,'escolhe',.45],[3.1,'passos',.5],[3.5,'impacto',.6],[3.85,'gol',.75]]);
arte('olimp',{n:'esporte',n2:'esporte2',tipo:'bola',troca:24},[[0,'zoom',.4],[.4,'encaixa',.5],[.75,'real_canal',.5]],46);
fala('y3',0,fim('y3'),[
 ['y3_bola',2.42,t=><Virada n={1} b="y3" t0={t} tipo="bola" T={26} cx={640} arte="esporte2" fr={[{t:1.15,peq:'TEVE SIM:',gra:'DUAS|OLIMPÍADAS',x:1115,y:400,w:680,tam:150,rap:true}]}/>,[[.2,'galera',.35],[.62,'impacto',.55],[1.2,'encaixa',.5]],['cubo']],
 ['olimp_modal',6.2,()=><Cheia srcs={['ev/vol1.mp4','ev/vol2c.mp4','ev/vol3.mp4']} fr={[{t:.11,ate:.84,rap:true,gra:'FUTEBOL',tex:'ret_sol'},{t:.84,ate:1.54,rap:true,gra:'BASQUETE',tex:'ret_fogo',ext:'#7A1030'},{t:1.54,ate:2.41,rap:true,gra:'NATAÇÃO',tex:'ret_mar',ext:'#1B4E9E'},{t:2.41,ate:3.06,rap:true,gra:'CORRIDA',tex:'ret_help',ext:'#1F5A3A'},{t:3.06,rap:true,peq:'TEVE',gra:'DE TUDO',tex:'ret_sol'}]}/>,[[0,'galera',.35],[.11,'tecla',.9],[.84,'encaixa',.5],[1.54,'encaixa',.5],[2.41,'encaixa',.5],[3.16,'impacto',.6]],['portas']],
 ['olimp_amigo',10.05,t=><Fase n={1} b="y3" t0={t} jan={[{src:'ev/olimp1.jpg',tit:'torcida.jpg',cor:C.verm,t:.3,x:1010,y:60,w:640,h:480,r:-2},{src:'ev/vmasc.mp4',tit:'mascote.avi',cor:C.sol,t:1.1,x:1210,y:350,w:640,h:390,r:2}]} fr={[{t:2.5,peq:'FINAL DE',gra:'COPA DO MUNDO',x:1025,y:750,w:780,tex:'ret_sol',tam:128}]}/>,[[.3,'escolhe',.4],[1.1,'escolhe',.4],[2.6,'impacto',.6]],['mosaico',mix(C.verm,C.violeta,C.sol)]],
 ['mapa_dance',99,(t,D)=>{musica('m3',.95);return <Viagem D={D} de={1} ate={2} b="y3" t0={t} some={s(fim('y3'))-s(t)}/>},S_MAPA(166,[1.2,'passa',.3],[2.9,'passa',.3])]],1.5);
// 3. MEGA DANCE
cena('dance',H.dDance,<Hst h={H.dance} leg={[[4,50,'O ENSAIO','MESES DE PREPARAÇÃO'],[58,80,'MEGA DANCE','JULHO DE 2026']]}/>,[[0,'passos',.4],[.6,'tecla',.4],[1.2,'tecla',.4],[1.8,'subida',.45],[2.73,'impacto',.6],[2.75,'galera',.6],[4.35,'luz',.35],[5.2,'cortina',.75]]);
arte('dance',{n:'dance',tipo:'cortina'},[[0,'cortina',.5],[.4,'galera',.4],[.45,'encaixa',.5]]);
fala('v4',0,fim('v4'),[
 ['v4_cortina',4.55,t=><Virada n={2} b="v4" t0={t} tipo="cortina" T={28} cx={560} esc={1.42} arte="dance" esc3={.3} jan={[{src:'ev/dance2.jpg',tit:'no_palco.jpg',cor:C.magenta,t:1.9,x:1010,y:120,w:800,h:560,r:-1.5}]} fr={[{t:2.75,peq:'NO PALCO DO',gra:'IBIRAPUERA',x:990,y:735,w:795,tex:'ret_fogo',ext:'#7A1C5E',tam:135}]}/>,[[.65,'cortina',.45],[1.9,'escolhe',.4],[2.85,'encaixa',.5]],['cuboV']],
 ['dance_ensaio',6.9,t=><Fase n={2} b="v4" t0={t} lado={-1} cx={1360} jan={[{src:'ev/dance1.jpg',tit:'chegada.jpg',cor:C.magenta,t:.25,x:80,y:80,w:720,h:510,r:-2},{src:'ev/dance3.jpg',tit:'palco.jpg',cor:C.sol,t:.95,x:240,y:530,w:730,h:460,r:2}]}/>,[[.25,'escolhe',.4],[.95,'escolhe',.4]],['mosaico',mix(C.magenta,C.violeta,C.sol)]],
 ['dance_cheia',9.24,()=><Cheia srcs={['ev/vdance2.mp4','ev/vdance.mp4','ev/vdance3.mp4']} fr={[{t:.75,peq:'EMOCIONARAM',gra:'MILHARES',tex:'ret_fogo',ext:'#7A1C5E'}]}/>,[[0,'galera',.55],[.85,'impacto',.6]],['cai']],
 ['mapa_help',99,(t,D)=>{musica('m4',.95);return <Viagem D={D} de={2} ate={3} b="v4" t0={t} some={s(fim('v4'))-s(t)}/>},S_MAPA(107,[1.6,'galera',.3])]],2);
// 4. MEGA HELP
cena('help',tC,<Historia/>,[[0,'galera',.5],[.25,'encaixa',.5],[3.33,'passos',.5],[5,'escolhe',.45],[6.6,'fase',.5],[7.55,'impacto',.6]]);
cena('arte_help',30,<Arte n="help" tipo="logo"/>,[[0,'subida',.5]]);
fala('y5',0,fim('y5'),[
 ['y5_palco',4.85,()=><Palco/>,[[0,'galera',.5],[.4,'mergulho',.5],[1.7,'bloco',.5],[1.85,'bloco',.5],[2,'encaixa',.6],[2.35,'encaixa',.5]],['cubo']],
 ['help_cheia',9.42,()=><Cheia srcs={['ev/vhelp.mp4','ev/help3.jpg','ev/vpalco.mp4']} pos={['50% 40%','40% 55%','50% 40%']} fr={[{t:.2,ate:.95,rap:true,gra:'MÚSICA',tex:'ret_help',ext:'#1F5A3A'},{t:.95,ate:2.35,rap:true,gra:'ATRAÇÕES',tex:'ret_sol'},{t:2.35,peq:'PEÇA TEATRAL',gra:'UM ARRASO',tex:'ret_fogo',ext:'#7A1C5E'}]}/>,[[0,'galera',.4],[.25,'encaixa',.5],[1,'encaixa',.5],[2.5,'impacto',.6]],['mosaico',mix('#1F5A3A',C.noite,C.lima)]],
 ['help_importa',12.62,t=><Fase n={3} b="y5" t0={t} cx={620} esc={1.62} esc3={.55} fr={[{t:1.75,peq:'O MAIS',gra:'IMPORTANTE',x:1040,y:470,w:745,tex:'ret_help',ext:'#1F5A3A',tam:135}]}/>,[[1.95,'encaixa',.5]],['carta']],
 ['help_apoio',15.65,t=><Fase n={3} b="y5" t0={t} lado={-1} cx={540} esc3={.5} jan={[{src:'ev/help2.jpg',tit:'apoio.jpg',cor:C.lima,t:.35,x:980,y:80,w:840,h:640,r:1.5}]} fr={[{t:.55,peq:'O APOIO QUE FOI',gra:'DADO A TODOS',x:1050,y:765,w:750,tex:'ret_help',ext:'#1F5A3A',tam:104}]}/>,[[.4,'escolhe',.4],[.75,'encaixa',.5]],['livro']],
 ['help_cartao',18.7,()=><Cheia srcs={['ev/help4.jpg']} pos={['50% 40%']} fr={[{t:.6,peq:'NÃO TE JULGO,',gra:'TE AJUDO',tex:'ret_help',ext:'#1F5A3A'}]}/>,[[.8,'impacto',.5]],['cai']],
 ['help_ajuda',99,t=><Fase n={3} b="y5" t0={t} cx={640} esc={1.5} esc3={.4} jan={[{src:'ev/help1.jpg',tit:'juntas.jpg',cor:C.magenta,t:.25,x:1130,y:200,w:700,h:560,r:2}]}/>,[[.25,'escolhe',.4]],['mosaico',mix(C.laranja,C.sol,C.lima)]]]);
musica('m5',1);fala('y5b',0,fim('y5b'),[['mapa_sunset',99,(t,D)=><Viagem D={D} de={3} ate={4} b="y5b" t0={t} some={s(fim('y5b'))}/>,S_MAPA(138)]],1.7);
// 5. SUNSET
cena('sunset',H.dSunset,<Hst h={H.sunset} leg={[[6,44,'PARQUE VILLA-LOBOS','FJU SUNSET · 24 DE OUTUBRO']]}/>,[[.2,'encaixa',.45],[1.55,'real_canal',.3],[2.8,'risos',.65],[4,'fase',.5],[4.1,'galera',.45],[5.3,'subida',.35]]);
arte('sunset',{n:'sunset',tipo:'sol'},[[0,'luz',.5],[.4,'encaixa',.5]]);
fala('v6',0,fim('v6'),[
 ['v6_giro',2.22,t=><Virada n={4} b="v6" t0={t} tipo="giro" T={26} cx={600} esc={1.42} arte="sunset" fr={[{t:1.25,peq:'PRIMEIRA VEZ:',gra:'FJU|SUNSET',x:1090,y:380,w:700,tam:180,rap:true}]}/>,[[.5,'passa',.3],[.9,'encaixa',.3],[1.35,'encaixa',.35]],['portas']],
 ['sunset_v',5.62,t=><Fase n={4} b="v6" t0={t} lado={-1} cx={1380} jan={[{src:'ev/sunset1.jpg',tit:'ao_ar_livre.jpg',cor:C.laranja,t:.3,x:70,y:70,w:620,h:470,r:-2,pos:'40% 50%'},{src:'ev/sunset2.jpg',tit:'parque.jpg',cor:C.lima,t:1.35,x:420,y:300,w:560,h:430,r:2},{src:'ev/sunset3.jpg',tit:'resenha.jpg',cor:C.magenta,t:2.35,x:90,y:470,w:560,h:420,r:-1}]} fr={[{t:1.4,ate:2.35,rap:true,gra:'KARAOKÊ',x:LIBRAS?370:90,y:880,w:LIBRAS?530:690,tam:125,tex:'ret_fogo',ext:'#7A1C5E'},{t:2.35,gra:'RESENHA',x:LIBRAS?370:90,y:880,w:LIBRAS?530:800,tam:125}]}/>,[[.3,'escolhe',.4],[1.4,'escolhe',.4],[2.4,'escolhe',.4]],['cubo']],
 ['sunset_amor',8.78,()=><Cheia srcs={['ev/sunset4.jpg']} pos={['50% 55%']} fr={[{t:1.7,peq:'APRENDIZADO SOBRE O',gra:'AMOR INTELIGENTE',tex:'ret_sol'}]}/>,[[1.9,'impacto',.55]],['livro']],
 ['mapa_night',99,(t,D)=>{musica('m6',.95);return <Viagem D={D} de={4} ate={5} b="v6" t0={t} some={s(fim('v6'))-s(t)}/>},S_MAPA(143,[2.6,'passos',.35])]],1.5);
// 6. FJU NIGHT
cena('night',H.dNight,<Hst h={H.night} leg={[[6,48,'A NOITE DA HERANÇA','FJU NIGHT · 13 DE NOVEMBRO']]}/>,[[0,'passos',.35],[.2,'encaixa',.45],[2.5,'luz',.55],[3.7,'luz',.35],[4.1,'subida',.45],[4.5,'galera',.4]]);
arte('night',{n:'heranca',tipo:'feixe'},[[0,'luz',.5],[.4,'encaixa',.5]]);
fala('y7',0,7.3,[
 ['y7_clarao',1.95,t=><Virada n={5} b="y7" t0={t} tipo="clarao" T={26} cx={640} arte="heranca" lado={-1}/>,[[.55,'luz',.5],[.9,'encaixa',.4]],['chiado']],
 ['night_cheia',3.95,()=><Cheia srcs={['ev/vvig3.mp4','ev/vvig1.mp4','ev/vvig2.mp4']} fr={[{t:.38,ate:1.28,rap:true,gra:'CANTOU',tex:'ret_fogo',ext:'#7A1030'},{t:1.28,peq:'BUSCOU',gra:'A DEUS',tex:'ret_sol'}]}/>,[[.43,'encaixa',.5],[1.43,'impacto',.6]],['cuboV']],
 ['night_y',7.3,t=><Fase n={5} b="y7" t0={t} cx={600} jan={[{src:'ev/vigilia4.jpg',tit:'casa_cheia.jpg',cor:C.verm,t:.3,x:1010,y:80,w:680,h:500,r:-2},{src:'ev/vigilia1.jpg',tit:'juntas.jpg',cor:C.sol,t:1,x:1240,y:390,w:590,h:430,r:2}]} fr={[{t:1.95,peq:'DECISÕES',gra:'PRA VIDA INTEIRA',x:1015,y:775,w:790,tex:'ret_sol',tam:120}]}/>,[[.3,'escolhe',.4],[1.05,'escolhe',.4],[2.1,'encaixa',.6]],['mosaico',mix(C.verm,C.magenta,C.sol)]]]);
// 6b. TORNEIO NO SOCIETY: história em 3D -> a final de verdade, contada por quem estava lá -> o troféu na mão de quem assiste
musica('m11',1);
cena('mapa_society',108,<Viagem D={108} de={5} ate={6}/>,S_MAPA(108,[.3,'passos',.4],[1.2,'galera',.3]));
{const u=(f:number)=>f/30,{A0,A1,A2,A3,A4,A5}=SO;
cena('society',SO.dSociety,<Hst h={SO.society} leg={[[26,A0-4,'TORNEIO NO SOCIETY','FJU · JUNHO DE 2026'],[A0+84,A1-1,'+1 NO TIME!'],[A1+4,A2-3,'A GRANDE FINAL','AZUL X VERMELHO'],[A5+54,SO.dSociety-3,'CAMPEÕES!','TORNEIO NO SOCIETY 2026']]} bal={[[A0+26,A0+64,640,56,'Falta um no time!']]}><Placar/><Frase centro y={650} w={1500} tam={260} t={u(A3+47)} ate={u(A4)} gra="GOOOOOL!"/></Hst>,
 [[u(6),'refletor',.8],[u(14),'refletor',.8],[u(22),'refletor',.9],[.9,'galera',.4],[u(26),'encaixa',.45],[u(A0+4),'passos',.35],[u(A0+26),'escolhe',.45],[u(A0+66),'zoom',.35],[u(A0+70),'bloco',.5],[u(A0+75),'bloco',.5],[u(A0+80),'encaixa',.6],[u(A0+84),'fase',.5],[u(A1),'impacto',.55],[u(A2-22),'apito',1],[u(A2),'galera',.45],[u(A2+10),'chute',.6],[u(A2+45),'chute',.65],[u(A2+66),'passos',.4],[u(A2+84),'passa',.35],[u(A3+2),'subida',.45],[u(A3+16),'chute',1],[u(A3+18),'mergulho',.45],[u(A3+46),'rede',.9],[u(A3+47),'gol',.85],[u(A3+48),'impacto',.55],[u(A4+6),'apito',1],[u(A4+20),'galera',.6],[u(A5+6),'escolhe',.4],[u(A5+48),'fase',.6],[u(A5+49),'gol',.7]],['chiado']);
MUS.push({m:'m12',em:cur-(SO.dSociety-A5),g:1});
const REP=(d:number,y=24)=><Sequence from={-d} layout="none"><Midia src="ev/so_rep.mp4" style={{objectPosition:`50% ${y}%`}}/></Sequence>;
const Fundo:React.FC<{children:React.ReactNode}>=({children})=>{const f=useCurrentFrame();return <AbsoluteFill><Mundo f={f} e={dentro(f,6)}/><AbsoluteFill style={{background:C.noite,opacity:.4}}/><Chao/>{children}</AbsoluteFill>};
fala('rep',0,340/30,[
 ['so_tv',2.54,()=><Fundo><TV x={-150} y={-85} esc={.8} rot={-1.5} canal="AO VIVO">{REP(0,8)}</TV><Frase t={.5} peq="DIRETO DA" gra="FINAL" x={1290} y={380} w={550} tam={200} tex="ret_help" ext="#1F5A3A"/></Fundo>,[[0,'real_canal',.45],[.5,'encaixa',.5]],['cubo']],
 ['so_lances',4.55,()=><Cheia srcs={['ev/so_dez.mp4','ev/so_falta.mp4','ev/so_gol.mp4']} fr={[{t:.5,peq:'TORNEIO NO',gra:'SOCIETY',tex:'ret_help',ext:'#1F5A3A'}]}/>,[[0,'chute',.5],[.6,'impacto',.5]],['portas']],
 ['so_trofeu',6.75,()=><Fundo><Janela x={840} y={50} w={840} h={950} titulo="troféu.avi" cor={C.lima} rot={1.5}>{REP(137)}</Janela><Frase t={.75} peq="DIVERSAS" gra="EQUIPES" x={90} y={LIBRAS?310:400} w={690} tam={200}/></Fundo>,[[0,'escolhe',.45],[.8,'encaixa',.5]],['livro']],
 ['so_semanas',8.47,()=><Cheia srcs={['ev/so_dois.mp4','ev/so_palma.mp4','ev/so_l1.mp4']} fr={[{t:.45,peq:'DUAS',gra:'SEMANAS',tex:'ret_mar',ext:'#1B4E9E'}]}/>,[[0,'galera',.35],[.55,'impacto',.5]],['cuboV']],
 ['so_juntos',9.85,()=><Fundo><Janelas L={[{src:'ev/so_resenha.mp4',tit:'joinha.avi',cor:C.sol,t:0,x:300,y:70,w:600,h:930,r:-2},{src:'ev/so_torc.mp4',tit:'galera.avi',cor:C.ciano,t:.2,x:1010,y:80,w:600,h:930,r:2}]}/></Fundo>,[[0,'escolhe',.4],[.2,'escolhe',.4]],['chiado']],
 ['so_esse',99,()=><Fundo><Janela x={150} y={60} w={840} h={950} titulo="a_final.avi" cor={C.magenta} rot={-1.5}>{REP(296)}</Janela><Frase t={.55} peq="VALENDO" gra="O TROFÉU" x={1070} y={400} w={750} tam={210} tex="ret_sol"/></Fundo>,[[0,'escolhe',.45],[.6,'encaixa',.55]],['cai']]],.3);
cena('so_campeao',88,<Cheia srcs={['ev/so_vem.mp4','ev/so_inva.mp4']} pos={['50% 45%','50% 55%']} fr={[{t:.4,gra:'É CAMPEÃO!',tex:'ret_sol',tam:230}]}/>,[[0,'gol',.8],[.5,'impacto',.6]],['mosaico',mix(C.lima,C.ciano,C.sol)]);
cena('proximo',SO.dProximo,<Hst h={SO.proximo}><Frase centro y={44} w={1500} tam={170} t={.35} ate={1.75} peq="TEM FUTEBOL" gra="NA FJU!" tex="ret_help" ext="#1F5A3A"/><Frase centro y={44} w={1500} tam={170} t={1.75} peq="O PRÓXIMO CAMPEÃO" gra="PODE SER VOCÊ"/></Hst>,[[0,'galera',.45],[.4,'encaixa',.5],[1.0,'subida',.4],[1.85,'fase',.6],[1.85,'impacto',.5]]);}
fala('y7',7.3,fim('y7'),[
 ['mapa_encontro',99,(t,D)=>{musica('m7',1);return <Viagem D={D} de={6} ate={7} b="y7" t0={t} some={s(fim('y7'))-s(t)}/>},S_MAPA(168,[2.4,'passos',.35])]],1.5);
// 7. ENCONTRO JOVEM
cena('encontro',H.dEncontro,<Hst h={H.encontro} leg={[[6,42,'TODO DOMINGO','ENCONTRO JOVEM FJU',770]]} bal={[[82,112,900,36,'Só mais cinco minutinhos...']]}/>,[[0,'passos',.4],[.2,'encaixa',.45],[1.6,'risos',.5],[2.2,'tecla',.5],[2.4,'tecla',.5],[2.6,'tecla',.5],[2.75,'escolhe',.4],[3.9,'risos',.4],[4.67,'desliga',.4],[5.3,'subida',.35]]);
arte('encontro',{n:'encontro_t',n2:'encontro2',pos2:'50% 10%',tipo:'luz',troca:24},[[0,'luz',.35],[.4,'encaixa',.5],[.75,'real_canal',.5]],48);
fala('v8',0,fim('v8'),[
 ['v8_blocos',3.4,t=><Virada n={7} b="v8" t0={t} tipo="blocos" T={26} cx={560} esc={1.42} arte="encontro2" pos="50% 10%"><Logo t={1.35}/></Virada>,[[.9,'bloco',.5],[1.03,'bloco',.5],[1.16,'bloco',.5],[1.3,'encaixa',.55]],['cubo']],
 ['enc_jan',6.3,t=><Fase n={7} b="v8" t0={t} cx={520} jan={[{src:'ev/encontro2.jpg',tit:'risadas.jpg',cor:C.ciano,t:.3,x:980,y:70,w:600,h:470,r:-2},{src:'ev/encontro3.jpg',tit:'tribos.jpg',cor:C.lima,t:1.05,x:1240,y:330,w:600,h:450,r:2,pos:'50% 80%'},{src:'ev/encontro5.jpg',tit:'domingo.jpg',cor:C.magenta,t:1.65,x:990,y:560,w:580,h:440,r:-1}]}/>,[[.3,'escolhe',.4],[1.05,'escolhe',.4],[1.65,'escolhe',.4]],['carta']],
 ['enc_conversa',8.05,()=><Cheia srcs={['ev/encontro4.jpg','ev/encontro1.jpg']} pos={['50% 60%','50% 65%']} fr={[{t:.25,peq:'E AQUELAS',gra:'CONVERSAS',tex:'ret_sol'}]}/>,[[.45,'encaixa',.5]],['portas']],
 ['enc_cheia',99,()=><Cheia srcs={['ev/encontro6.jpg']} pos={['50% 70%']} fr={[{t:.95,peq:'SEM HORA PRA',gra:'ACABAR',tex:'ret_fogo',ext:'#7A1C5E'}]}/>,[[1.15,'impacto',.6]],['tetris',mix(C.sol,C.laranja,C.violeta)]]],.15);
// 8. PÉ NO BAIRRO
musica('m8',1);cena('mapa_bairro',78,<Viagem D={78} de={7} ate={8}/>,S_MAPA(78,[.3,'passos',.4]));
cena('bairro',H.dBairro,<Hst h={H.bairro} leg={[[6,46,'PÉ NO BAIRRO','DE PORTA EM PORTA']]} bal={[[102,132,60,60,'A gente veio te ver!']]}/>,[[0,'passos',.4],[.2,'encaixa',.45],[1.95,'bloco',.6],[2.15,'bloco',.6],[2.38,'bloco',.6],[2.85,'porta',.7],[3.9,'fase',.5],[4.6,'subida',.35]]);
arte('bairro',{n:'bairro',tipo:'porta',pos:'50% 72%'},[[0,'zoom',.4],[.4,'encaixa',.5]],42,['livro']);
cena('bairro_cheia',s(2.4),<Cheia srcs={['ev/vb2.mp4','ev/vb1.mp4','ev/vb3.mp4']} fr={[{t:.25,peq:'A FJU VAI',gra:'ATÉ VOCÊ',tex:'ret_sol'}]}/>,[[.45,'impacto',.6]],['cubo']);
cena('bairro_jan',s(2.3),<AbsoluteFill><Mundo f={0} e={dentro(0,8)}/><AbsoluteFill style={{background:C.noite,opacity:.35}}/><Janelas L={[{src:'ev/bairro1.jpg',tit:'viela.jpg',cor:C.lima,t:.2,x:130,y:130,w:480,h:800,r:-2},{src:'ev/bairro2.jpg',tit:'rua.jpg',cor:C.sol,t:.5,x:640,y:90,w:760,h:560,r:1},{src:'ev/bairro3.jpg',tit:'entrega.jpg',cor:C.ciano,t:.85,x:1050,y:395,w:740,h:530,r:-1}]}/></AbsoluteFill>,[[.2,'escolhe',.4],[.5,'escolhe',.4],[.85,'escolhe',.4]],['tetris',mix(C.sol,C.ciano,C.creme)]);
// 9. BATISMOS
musica('m9',.95);cena('mapa_batismo',84,<Viagem D={84} de={8} ate={9}/>,S_MAPA(84,[0,'mar',.5]));
cena('batismo',H.dBatismo,<Hst h={H.batismo} leg={[[6,42,'BATISMO NAS ÁGUAS','O DIA DA DECISÃO']]}/>,[[0,'agua',.3],[.2,'encaixa',.4],[2.6,'mergulhao',.7],[4.1,'agua',.7],[4.2,'galera',.6],[5.1,'onda',.7]]);
arte('batismo',{n:'batismo',tipo:'onda'},[[0,'agua',.4],[.45,'encaixa',.4]],40);
cena('batismos',s(3),<AbsoluteFill><Mundo f={0} e={dentro(0,9)}/><AbsoluteFill style={{background:C.noite,opacity:.35}}/><Chao/><Janelas L={[{src:'ev/batismo1.jpg',tit:'dia_1.jpg',cor:C.ciano,t:0,x:950,y:110,w:430,h:760,r:-2,pos:'50% 60%'},{src:'ev/batismo2.jpg',tit:'dia_2.jpg',cor:C.creme,t:.5,x:1390,y:190,w:430,h:760,r:2,pos:'50% 60%'}]}/><Frase t={.3} peq="O DIA DE UMA" gra="NOVA|VIDA" x={LIBRAS?370:110} y={350} w={LIBRAS?550:720} tam={190} tex="ret_mar" ext="#1B4E9E"/></AbsoluteFill>,[[0,'escolhe',.35],[.5,'escolhe',.35]],['mosaico',mix(C.ciano,C.creme,C.violeta)]);
// 10. O ANO INTEIRO e quem se perdeu no caminho
fala('v8b',0,fim('v8b'),[['tudo_isso',99,t=><AnoTodo b="v8b" t0={t}/>,[[0,'subida',.4]],['livro']]],.1);
fala('y9',0,fim('y9'),[
 ['y9_mural',2.85,()=><Mural cor="#1F3FA8" fr={[{t:.5,peq:'ESSAS LEMBRANÇAS',gra:'SÃO SUAS?',tex:'ret_sol'}]}/>,[[.7,'encaixa',.5]],['cuboV']],
 ['y9_scan',8.95,t=><Virada n={5} b="y9" t0={t} tipo="scan" T={30} cx={640} esc={1.5} esc3={.5} jan={[{src:'ev/vigilia3.jpg',tit:'lembrança_01.jpg',cor:C.ciano,t:2.0,x:1080,y:120,w:720,h:540,r:2}]}/>,[[1,'real_canal',.35],[2,'escolhe',.35]],['circulo',[C.noite]]],
 ['perdido',14.0,()=><Hst h={H.perdido}><Frase centro y={800} w={1400} tam={120} t={1.55} ate={3.1} peq="E VOCÊ SE PERDEU" gra="NO CAMINHO" tex="ret_creme" ext="#3A1D8A"/><Frase centro y={800} w={1500} tam={130} t={4.0} peq="A GENTE" gra="ESTÁ AQUI"/></Hst>,[[0,'chuva',.6],[3.2,'passos',.45],[4.1,'encaixa',.5]],['mosaico',mix(C.laranja,C.sol,C.magenta)]],
 ['y9_lembrar',16.15,t=><Fase n={7} b="y9" t0={t} lado={-1} cx={800} esc3={.3} gf={40}/>,[],['tetris',mix(C.sol,C.laranja,C.magenta)]],
 ['recomeco',18.05,()=>{musica('m10',1);return <Hst h={H.recomeco}><Frase centro y={55} w={1500} tam={175} t={.12} peq="AINDA HÁ TEMPO DE" gra="RECOMEÇAR" tex="ret_fogo"/></Hst>},[[.25,'impacto',.7],[.5,'galera',.4]],['cubo']],
 ['y9_presente',22.62,t=><Fase n={4} b="y9" t0={t} cx={600} jan={[{src:'ev/encontro1.jpg',tit:'presente.jpg',cor:C.sol,t:.5,x:1060,y:80,w:680,h:480,r:2},{src:'ev/dance2.jpg',tit:'o_ano_inteiro.jpg',cor:C.magenta,t:1.6,x:1180,y:370,w:650,h:440,r:-1}]} fr={[{t:2.75,peq:'PRESENTE',gra:'O ANO INTEIRO',x:1065,y:775,w:740,tam:125}]}/>,[[.5,'escolhe',.4],[1.6,'escolhe',.4],[3.2,'encaixa',.55]],['carta']],
 ['y9_jesus',24.7,t=><Fase n={9} b="y9" t0={t} cx={640} esc={1.62} esc3={.4}/>,[],['portas']],
 ['jesus',99,()=><Cheia srcs={['ev/vj1.mp4','ev/vvig2.mp4']} pos={['50% 40%','50% 36%']} fr={[{t:.25,peq:'PRINCIPALMENTE',gra:'COM JESUS',tex:'ret_sol'}]}/>,[[0,'galera',.35],[.5,'impacto',.6]],['mosaico',mix(C.sol,C.creme,C.magenta)]]],.1);
// 11. 2027
fala('v10',0,fim('v10'),[
 ['mapa_2027',3.62,(t,D)=><Viagem D={D} de={9} ate={10}/>,S_MAPA(109,[.2,'passos',.45],[1.2,'galera',.35])],
 ['v10_novas',5.55,t=><Fase n={10} b="v10" t0={t} cx={520} esc3={.15} ent={8} jan={[{src:'arte/luau27.jpg',tit:'09_jan_2027.jpg',cor:C.sol,t:.1,x:970,y:180,w:860,h:600,r:2}]}/>,[[.1,'escolhe',.45]],['portas']],
 ['v10_deus',8.62,t=><Fase n={10} b="v10" t0={t} lado={-1} cx={1330} esc3={.15} fr={[{t:.25,ate:1.95,peq:'NOVAS',gra:'OPORTUNIDADES',x:70,y:LIBRAS?440:620,w:960,tam:140,tex:'ret_fogo',ext:'#7A1C5E'},{t:1.95,peq:'VIVENDO',gra:'COM DEUS',x:LIBRAS?370:90,y:600,w:LIBRAS?620:820,tam:150}]}/>,[[.3,'encaixa',.5],[2.1,'impacto',.55]],['cubo']],
 ['v10_voce',9.9,t=><Fase n={10} b="v10" t0={t} cx={620} esc={1.5} esc3={.15} gf={60}/>,[],['circulo',[C.magenta,C.sol]]],
 ['mao',99,()=><Hst h={H.mao} entra={false}><Frase centro y={800} w={1600} tam={135} t={.35} peq="QUEREMOS" gra="VOCÊ COM A GENTE"/></Hst>,[[.4,'impacto',.6],[.5,'galera',.35]],['chiado'],false]],.35);
// 12. O CONVITE
fala('y11',0,fim('y11'),[
 ['y11_tv',3.43,(t,D)=><NaTV b="y11" t0={t} D={D} fr={[{t:1.0,peq:'NÃO SÓ',gra:'ASSISTIR',x:1300,y:400,w:540,tex:'ret_creme',ext:C.violeta,tam:120}]}/>,[[0,'real_canal',.5],[1.1,'encaixa',.5],[2.9,'zoom',.6]],['chiado']],
 ['y11_parte',99,t=><Fase n={10} b="y11" t0={t} cx={620} esc={1.5} esc3={.15} gf={120} fr={[{t:.95,peq:'JOGADOR 3:',gra:'VOCÊ',x:1090,y:430,w:720,tam:210,tex:'ret_fogo',ext:'#7A1030'},{t:2.35,gra:'EM 2027',x:1090,y:800,w:720,tam:120}]}/>,[[0,'galera',.45],[1.15,'impacto',.65],[2.4,'encaixa',.5]],['cubo']]]);
fala('v12',0,fim('v12'),[['v12',99,t=><Fase n={10} b="v12" t0={t} cx={600} esc={1.5} esc3={.15} gf={200} fr={[{t:.12,gra:'FAÇA PARTE|DELA!',x:1010,y:470,w:800,tam:170}]}/>,[[.15,'impacto',.6]]]],.3);
cena('final',s(5.8),<Fim D={s(5.8)}/>,[[0,'galera',.5],[.1,'impacto',.7],[.4,'fase',.4],[5.35,'desliga',.8]],undefined,false);
export const TOTALF=cur;
function Logo({t}:{t:number}){const f=useCurrentFrame()-s(t);if(f<0)return null;return <div style={{position:'absolute',left:1000,top:420,width:830}}><Px tam={78} style={{display:'inline-block',background:C.magenta,padding:'8px 22px 15px',border:`5px solid ${C.noite}`,transform:`scaleX(${it(passo(f),[0,6],[0,1])})`,transformOrigin:'0 0'}}>TODO DOMINGO</Px><Img src={staticFile('logo/encontro_branco.png')} style={{width:820,marginTop:26,filter:`drop-shadow(0 6px 0 ${C.magenta}) drop-shadow(8px 8px 0 ${C.noite})`,clipPath:`inset(-30px ${100-it(passo(f),[4,16],[0,102])}% -30px 0)`}}/></div>}
// ---------- passagens em 3D: a cena que sai congela no último quadro e gira junto com a que entra
const e2=(x:number)=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
const G3=(t:P3,p:number,sai:boolean):React.CSSProperties=>{const k=e2(p),P='perspective(2300px)';
 if(t=='cubo')return{transform:`${P} translateZ(${-Math.sin(p*Math.PI)*420-960}px) rotateY(${sai?-90*k:90-90*k}deg) translateZ(960px)`};
 if(t=='cuboV')return{transform:`${P} translateZ(${-Math.sin(p*Math.PI)*320-540}px) rotateX(${sai?90*k:-90+90*k}deg) translateZ(540px)`};
 if(t=='carta')return sai?{transform:`${P} translateZ(${-Math.sin(p*Math.PI)*700}px) rotateY(${-180*k}deg)`,opacity:k<.5?1:0}:{transform:`${P} translateZ(${-Math.sin(p*Math.PI)*700}px) rotateY(${180-180*k}deg)`,opacity:k<.5?0:1};
 if(t=='livro')return sai?{transform:`${P} rotateY(${-115*p*p}deg)`,transformOrigin:'0 50%',zIndex:2,opacity:p>.92?0:1}:{transform:`scale(${.9+.1*k})`};
 if(t=='cai')return sai?{transform:`${P} rotateX(${-100*p*p}deg)`,transformOrigin:'50% 100%',zIndex:2,opacity:p>.92?0:1}:{transform:`scale(${.9+.1*k})`};
 return sai?{}:{transform:`scale(${1.25-.25*k})`}};
const Entra:React.FC<{t?:P3;children:React.ReactNode}>=({t,children})=>{const f=useCurrentFrame(),p=(f+1)/(d3+1);return <AbsoluteFill style={{isolation:'isolate',...(t&&f<d3?{...G3(t,p,false),backfaceVisibility:'hidden'}:{})}}>{children}</AbsoluteFill>};
const Sai:React.FC<{t:P3;D:number;children:React.ReactNode}>=({t,D,children})=>{const f=useCurrentFrame(),p=(f+1)/(d3+1),k=e2(p),X=<Freeze frame={D-1}>{children}</Freeze>;if(t=='portas')return <>{[0,1].map(i=><AbsoluteFill key={i} style={{zIndex:3,clipPath:i?'inset(0 0 0 50%)':'inset(0 50% 0 0)',transform:`perspective(2300px) rotateY(${(i?1:-1)*105*k*(i?1:1)}deg)`,transformOrigin:i?'100% 50%':'0 50%',opacity:p>.93?0:1}}>{X}</AbsoluteFill>)}</>;return <AbsoluteFill style={{...G3(t,p,true),backfaceVisibility:'hidden'}}>{X}</AbsoluteFill>};
export const Filme:React.FC=()=><AbsoluteFill style={{background:C.noite}}>
 {CENAS.map((c,i)=>{const a=CENAS[i-1],t=a?.sai&&E3.includes(a.sai[0])?a.sai[0] as P3:undefined;return <Sequence key={c.id} name={c.id} from={c.ini} durationInFrames={c.fim-c.ini}><Entra t={t}>{c.el}{c.marca&&<MarcaDagua alto={['sunset_v','v10_deus','dance_ensaio'].includes(c.id)}/>}</Entra></Sequence>})}
 {CENAS.map(c=>c.sai&&E3.includes(c.sai[0])&&<Sequence key={'s'+c.id} from={c.fim} durationInFrames={d3}><Sai t={c.sai[0] as P3} D={c.fim-c.ini}>{c.el}</Sai></Sequence>)}
 {CENAS.map(c=>c.sai&&!E3.includes(c.sai[0])&&<Passagem key={c.id} tipo={c.sai[0] as any} cores={c.sai[1]} meio={c.fim} meia={7}/>)}
 <Acabamento/>
</AbsoluteFill>;
