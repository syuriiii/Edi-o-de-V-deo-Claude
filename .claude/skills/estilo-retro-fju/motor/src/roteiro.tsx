// ROTEIRO DA RETROSPECTIVA. Tudo em batidas (115 BPM; 1 batida = 0,52 s).
// Chegou a gravação? Preencha `src` da fala (public/fala/...) e ajuste `d` ao tamanho dela: som, passagens e cortes se refazem sozinhos.
import React from 'react';
import {AbsoluteFill,Audio,Sequence,staticFile,useCurrentFrame} from 'remotion';
import {C,b,it,passo,Acabamento,Passagem,MarcaDagua} from './lib';
import {Abertura,Jogador,Mapa,TelaArte,Cheia,Dividida,Retratos,Canais,Final,Canal,Fala} from './cenas';
type Som=[number,string,number];type Pas='tetris'|'mosaico'|'circulo'|'chiado';
type Cena={id:string;d:number;el:React.ReactNode;som:Som[];sai?:[Pas,string[]?];marca?:boolean;fala?:boolean};
const mix=(...c:string[])=>c;
const mapa=(id:string,de:number,ate:number):Cena=>({id,d:5,el:<Mapa de={de} ate={ate}/>,som:[...(de==ate?[]:[[1,'bloco',.5],[1.6,'bloco',.5],[2.3,'bloco',.5]] as Som[]),[3,'fase',.6]],sai:['circulo',[C.noite]]});
const arte=(id:string,p:Omit<React.ComponentProps<typeof TelaArte>,'sai'>):Cena=>({id,d:5,el:<TelaArte {...p} sai={b(5)}/>,som:[[0,'real_canal',.6],[.4,'impacto',.6],[1.1,'bloco',.4],...(p.arte.includes('|')?(p.trocaEm??[2.6]).map(t=>[t,'real_canal',.6] as Som):[]),[3.5,'zoom',.75]],sai:['chiado'],marca:true});
const cheia=(id:string,d:number,p:React.ComponentProps<typeof Cheia>,sai:Cena['sai']):Cena=>({id,d,el:<Cheia {...p}/>,som:[[.2,'chiado',.3],[1.5,'impacto',.75]],sai,marca:true});
const div=(id:string,d:number,p:React.ComponentProps<typeof Dividida>,sai:Cena['sai']):Cena=>({id,d,el:<Dividida {...p}/>,som:[[1,'passa',.5],[1.4,'escolhe',.4],[2.5,'escolhe',.4],...(p.jan.length>2?[[4,'escolhe',.4]] as Som[]:[]),[(p.t2??5)+.7,'encaixa',.65]],sai,marca:true,fala:true});
const retr=(id:string,d:number,p:React.ComponentProps<typeof Retratos>,sai:Cena['sai']):Cena=>({id,d,el:<Retratos {...p}/>,som:[[.2,'escolhe',.4],[1.2,'escolhe',.4],[1.1,'encaixa',.6]],sai,marca:true});
const jog=(id:string,d:number,p:React.ComponentProps<typeof Jogador>,sai:Cena['sai']):Cena=>({id,d,el:<Jogador {...p}/>,som:[[1,'encaixa',.6],[1.4,'escolhe',.5]],sai,marca:true,fala:true});
const F=(n:number,t:string,src?:string):Fala=>({rot:`FALA ${n} · ${t}`,src});
const CAN:Canal[]=[['arte/luau.jpg','CH 01','LUAU','FJU','ret_mar',C.ciano],['arte/esporte.jpg','CH 05','ESPORTE','JOVEM','ret_sol',C.violeta],['arte/dance.jpg','CH 07','MEGA','DANCE','ret_fogo',C.magenta],['arte/help.jpg','CH 09','MEGA','HELP','ret_help',C.lima],['arte/sunset.jpg','CH 10','FJU','SUNSET','ret_sol',C.laranja],['arte/heranca.jpg','CH 11','FJU','NIGHT','ret_fogo',C.verm]];
export const ROTEIRO:Cena[]=[
 {id:'abertura',d:11,el:<Abertura/>,som:[[.05,'real_ficha',.8],[1.95,'real_tv',.55],[7,'real_fita',.6],[.1,'ficha',.7],[2,'liga',.9],[2.9,'bloco',.5],[3.3,'bloco',.5],[3.8,'bloco',.5],[4.3,'bloco',.55],[4.8,'encaixa',.7],[7,'escolhe',.45]],sai:['tetris']},
 jog('fala1',12,{nome:'VIRGINIA',num:'1',longo:true,fala:F(1,'ABERTURA')},['mosaico',mix(C.magenta,'#A62378','#231C86')]),
 // JANEIRO
 mapa('mapa_luau',0,0),
 arte('arte_luau',{arte:'luau',fase:'FASE 01',nome:'LUAU|FJU',canal:'CH 01',todo:'#0E2A4A',cor:C.ciano,tex:'ret_mar',ext:'#1B4E9E',data:'Templo de Salomão · 10 de janeiro',ceu2:['#1B2A6B','#1F6FA8']}),
 cheia('cheia_luau',6,{srcs:['ev/luau1.jpg'],peq:'ONDAS',gra:'ETERNAS',tex:'ret_mar',ext:'#1B4E9E'},['mosaico',mix(C.ciano,'#1F6FA8',C.sol)]),
 div('fala2_luau',13,{fala:F(2,'LUAU'),longo:true,lug:'A',jan:[{src:'ev/vluau1.mp4',tit:'luau.avi',cor:C.ciano},{src:'ev/luau3.jpg',tit:'saída.jpg',cor:C.sol},{src:'ev/luau2.jpg',tit:'galera.jpg',cor:C.magenta,pos:'50% 62%'}],peq:'MAIS DE 160 MIL',gra:'JOVENS',tex:'ret_mar',ext:'#1B4E9E'},['tetris',mix(C.magenta,C.violeta,C.ciano)]),
 // FEVEREIRO
 mapa('mapa_encontro',0,1),
 arte('arte_encontro',{arte:'encontro|encontro2',pos:'50% 42%',trocaEm:[2.2],fase:'FASE 02',nome:'ENCONTRO|JOVEM',canal:'CH 02',cor:C.magenta,tex:'ret_creme',ext:'#7A1C5E',data:'Um tema novo a cada encontro',ceu2:['#2B0D2E','#7A1F5E']}),
 cheia('cheia_encontro',6,{srcs:['ev/encontro6.jpg'],peq:'ENCONTRO',gra:'JOVEM',tex:'ret_fogo',ext:'#7A1C5E'},['tetris',mix(C.magenta,C.laranja,C.sol)]),
 div('fala3_encontro',12,{fala:F(3,'ENCONTRO JOVEM'),lado:'dir',lug:'B',jan:[{src:'ev/encontro3.jpg',tit:'tribos.jpg',cor:C.lima,pos:'50% 80%'},{src:'ev/encontro2.jpg',tit:'mídia.jpg',cor:C.ciano},{src:'ev/encontro4.jpg',tit:'domingo.jpg',cor:C.magenta,pos:'50% 70%'}],peq:'NOSSA',gra:'FAMÍLIA',tex:'ret_fogo',ext:'#7A1C5E',cor:C.magenta},['chiado']),
 retr('algo',7,{lug:'B',jan:[{src:'ev/algo1.jpg',tit:'algo_1.jpg',cor:C.sol},{src:'ev/algo2.jpg',tit:'algo_2.jpg',cor:C.ciano}],peq:'SEMPRE TEM',gra:'ALGO|A MAIS',cor:C.laranja},['mosaico',mix(C.sol,C.laranja,C.violeta)]),
 // MAIO
 mapa('mapa_olimp',1,2),
 arte('arte_olimp',{arte:'esporte|esporte2',trocaEm:[2.2],fase:'FASE 03',nome:'OLIMPÍADAS|FJU',canal:'CH 05',cor:C.violeta,tex:'ret_creme',ext:C.roxo,data:'Centro Olímpico · maio e novembro',ceu2:['#24115C','#3A1D8A']}),
 cheia('cheia_olimp',7,{srcs:['ev/vol1.mp4','ev/vol2.mp4','ev/vol3.mp4'],peq:'VAI,',gra:'BLOCO NORTE',tex:'ret_fogo',ext:'#7A1030'},['mosaico',mix(C.verm,'#7A1030',C.creme)]),
 jog('fala4_olimp',11,{nome:'YURI',num:'2',fala:F(4,'OLIMPÍADAS')},['tetris',mix(C.laranja,C.violeta,C.sol)]),
 // JULHO
 mapa('mapa_dance',2,3),
 arte('arte_dance',{arte:'dance',fase:'FASE 04',nome:'MEGA|DANCE',canal:'CH 07',cor:C.magenta,tex:'ret_fogo',ext:'#7A1C5E',data:'Ginásio do Ibirapuera · 18 de julho',ceu2:['#2A1466','#7A1F9E']}),
 cheia('cheia_dance',7,{srcs:['ev/vdance2.mp4','ev/vdance.mp4','ev/vdance3.mp4'],peq:'15 MIL JOVENS NO',gra:'IBIRAPUERA',tex:'ret_fogo',ext:'#7A1C5E'},['mosaico',mix(C.magenta,C.violeta,C.laranja)]),
 div('fala5_dance',13,{fala:F(5,'MEGA DANCE'),longo:true,lug:'B',jan:[{src:'ev/dance1.jpg',tit:'chegada.jpg',cor:C.magenta},{src:'ev/dance2.jpg',tit:'torcida.jpg',cor:C.sol},{src:'ev/dance3.jpg',tit:'palco.jpg',cor:C.violeta}],peq:'LUZ, SOM E',gra:'MISSÃO',tex:'ret_fogo',ext:'#7A1C5E',cor:C.magenta},['tetris',mix(C.ciano,'#1F6FA8',C.creme)]),
 // SETEMBRO
 arte('arte_batismo',{arte:'batismo',fase:'FASE 05',nome:'BATISMO|NAS ÁGUAS',canal:'CH 08',cor:C.ciano,tex:'ret_mar',ext:'#1B4E9E',data:'O dia da decisão',ceu2:['#1B2A6B','#1F6FA8']}),
 retr('batismos',8,{lug:'C',jan:[{src:'ev/batismo1.jpg',tit:'dia_1.jpg',cor:C.ciano},{src:'ev/batismo2.jpg',tit:'dia_2.jpg',cor:C.creme}],peq:'O DIA DE UMA',gra:'NOVA|VIDA',tex:'ret_mar',ext:'#1B4E9E',cor:C.ciano},['mosaico',mix(C.ciano,C.creme,C.violeta)]),
 mapa('mapa_help',4,5),
 arte('arte_help',{arte:'help',fase:'FASE 06',nome:'MEGA|HELP',canal:'CH 09',cor:C.lima,tex:'ret_help',data:'Distrito Anhembi · 19 de setembro'}),
 cheia('cheia_help',7,{srcs:['ev/vbus2.mp4','ev/vhelp.mp4','ev/vpalco.mp4'],peq:'NÃO TE JULGO,',gra:'TE AJUDO'},['mosaico',mix(C.lima,'#1F5A3A',C.sol)]),
 div('fala6_help',14,{fala:F(6,'MEGA HELP'),lug:'A',jan:[{src:'ev/vbus.mp4',tit:'ônibus.avi',cor:C.sol},{src:'ev/help1.jpg',tit:'chegada.jpg',cor:C.magenta},{src:'ev/help3.jpg',tit:'100_igual.jpg',cor:C.ciano,pos:'50% 60%'}],peq:'MAIS DE 300 MIL',gra:'PESSOAS',tex:'ret_help',ext:'#1F5A3A',cor:C.lima},['tetris',mix(C.laranja,C.sol,C.magenta)]),
 // OUTUBRO
 mapa('mapa_sunset',5,6),
 arte('arte_sunset',{arte:'sunset',fase:'FASE 07',nome:'FJU|SUNSET',canal:'CH 10',cor:C.laranja,tex:'ret_creme',ext:C.violeta,data:'Parque Villa-Lobos · 24 de outubro',ceu2:['#3A1466','#B02A7A']}),
 div('fala7_sunset',13,{fala:F(7,'SUNSET'),longo:true,lado:'dir',lug:'B',jan:[{src:'ev/sunset2.jpg',tit:'parque.jpg',cor:C.lima},{src:'ev/sunset3.jpg',tit:'piquenique.jpg',cor:C.laranja},{src:'ev/sunset1.jpg',tit:'fim_de_tarde.jpg',cor:C.magenta}],peq:'A PRIMEIRA',gra:'EDIÇÃO',cor:C.laranja},['mosaico',mix(C.laranja,C.verm,C.noite)]),
 // NOVEMBRO
 mapa('mapa_vigilia',6,7),
 arte('arte_vigilia',{arte:'heranca',fase:'FASE 08',nome:'NOITE DA|HERANÇA',canal:'CH 11',cor:'#C2283E',tex:'ret_creme',ext:'#7A1030',data:'FJU Night · 13 de novembro',ceu2:['#2B0D2E','#6B1433']}),
 cheia('cheia_vigilia',7,{srcs:['ev/vvig3.mp4','ev/vvig1.mp4','ev/vvig2.mp4'],peq:'VIROU A',gra:'MADRUGADA',tex:'ret_fogo',ext:'#7A1030'},['tetris',mix(C.verm,'#7A1030',C.laranja)]),
 div('fala8_vigilia',13,{fala:F(8,'VIGÍLIA'),lug:'B',jan:[{src:'ev/vigilia1.jpg',tit:'meninas.jpg',cor:C.sol,pos:'50% 60%'},{src:'ev/vigilia4.jpg',tit:'cheio.jpg',cor:C.ciano},{src:'ev/vigilia3.jpg',tit:'união.jpg',cor:C.magenta}],peq:'NINGUÉM QUIS',gra:'DORMIR',tex:'ret_fogo',ext:'#7A1030',cor:C.verm},['mosaico',mix(C.sol,C.navy,C.verm)]),
 // DEZEMBRO
 mapa('mapa_bairro',7,8),
 cheia('cheia_bairro',7,{srcs:['ev/vb2.mp4','ev/vb1.mp4','ev/vb3.mp4'],peq:'PÉ NO',gra:'BAIRRO',tex:'ret_sol',ext:'#C2380F'},['tetris',mix(C.sol,C.navy,C.laranja)]),
 div('fala9_bairro',13,{fala:F(9,'PÉ NO BAIRRO'),longo:true,lado:'dir',lug:'A',jan:[{src:'ev/bairro1.jpg',tit:'viela.jpg',cor:C.lima},{src:'ev/bairro2.jpg',tit:'rua.jpg',cor:C.sol},{src:'ev/bairro3.jpg',tit:'doação.jpg',cor:C.ciano}],peq:'DE PORTA',gra:'EM PORTA',cor:C.sol},['chiado']),
 // FECHAMENTO
 {id:'recap',d:9,el:<Canais L={CAN} cada={1.5}/>,som:CAN.flatMap((_,i)=>[[i*1.5,'chiado',.45],[i*1.5,'real_canal',.55]] as Som[]),sai:['mosaico',mix(C.magenta,C.violeta,C.sol)],marca:true},
 jog('fala10_final',11,{nome:'E VOCÊ?',num:'3',cargo:'O PRÓXIMO INTEGRANTE',longo:true,fala:F(10,'CONVITE FINAL')},['tetris',mix(C.laranja,C.sol,C.magenta)]),
 {id:'final',d:12,el:<Final/>,som:[[0,'tecla',.6],[1,'tecla',.7],[2,'tecla',.8],[3.5,'escolhe',.7],[5,'impacto',.8],[5.5,'fase',.55],[10.3,'desliga',.8]]}];
let ac=0;export const TEMPOS=ROTEIRO.map(c=>{const i=ac;ac+=c.d;return i});export const TOTAL=b(ac);const LOOP=224;
export const Retro:React.FC=()=>{const T=TOTAL;const vol=(x:number)=>it(x,[T-b(1.8),T-b(1)],[.62,0]);return <AbsoluteFill style={{background:C.noite}}>
 {ROTEIRO.map((c,i)=>{const a=b(TEMPOS[i]),z=b(TEMPOS[i]+c.d);return <Sequence key={c.id} name={c.id} from={a} durationInFrames={z-a}>{c.el}{c.marca&&<MarcaDagua/>}</Sequence>})}
 {ROTEIRO.map((c,i)=>c.sai&&<Passagem key={c.id} tipo={c.sai[0]} cores={c.sai[1]} meio={b(TEMPOS[i]+c.d)}/>)}
 <Acabamento/>
 {[0,1].filter(k=>k*LOOP<ac).map(k=><Sequence key={k} from={b(k*LOOP)}><Audio src={staticFile('musica.wav')} volume={x=>vol(x+b(k*LOOP))}/></Sequence>)}
 {ROTEIRO.map((c,i)=>[...c.som,...(c.sai&&c.sai[0]!='chiado'?[[c.d-.45,c.sai[0]=='circulo'?'escolhe':'passa',.6]] as Som[]:[])].map(([t,n,v],k)=><Sequence key={c.id+k} from={Math.max(0,b(TEMPOS[i]+t))}><Audio src={staticFile(`sfx/${n}.wav`)} volume={v}/></Sequence>))}
</AbsoluteFill>};
