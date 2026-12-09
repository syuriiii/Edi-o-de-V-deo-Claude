import React from "react";
import { C, R, Ink, Txt, Pop, Cross, Check, Arrow, Stick, Coin, Scene } from "./lib";

type P = { cues: number[] };
const cue = (p: P, i: number, def: number) => (p.cues && p.cues[i] !== undefined ? p.cues[i] : def);

// ---- icons local to scenes ----
const BoxIcon = ({ x, y, at }: { x: number; y: number; at: number }) => (
  <g>
    <Ink d={R.rect(x - 80, y - 40, 160, 120, 31)} at={at} dur={12} />
    <Ink d={R.poly([[x - 80, y - 40], [x - 40, y - 90], [x + 120, y - 90], [x + 80, y - 40]], 32)} at={at + 6} dur={10} />
    <Ink d={R.poly([[x + 120, y - 90], [x + 120, y + 30], [x + 80, y + 80]], 33)} at={at + 10} dur={8} />
  </g>
);
const CameraIcon = ({ x, y, at }: { x: number; y: number; at: number }) => (
  <g>
    <Ink d={R.rect(x - 100, y - 55, 200, 130, 41)} at={at} dur={12} />
    <Ink d={R.ellipse(x, y + 10, 90, 90, 42)} at={at + 6} dur={10} color={C.violet} />
    <Ink d={R.rect(x - 40, y - 85, 80, 30, 43)} at={at + 10} dur={8} />
  </g>
);
const MegaIcon = ({ x, y, at }: { x: number; y: number; at: number }) => (
  <g>
    <Ink d={R.poly([[x - 90, y - 25], [x + 40, y - 85], [x + 40, y + 85], [x - 90, y + 25], [x - 90, y - 25]], 51)} at={at} dur={12} />
    <Ink d={R.rect(x - 70, y + 25, 34, 60, 52)} at={at + 8} dur={8} />
    <Ink d={R.curve([[x + 70, y - 40], [x + 95, y], [x + 70, y + 40]], 53)} at={at + 12} dur={8} color={C.violet} />
    <Ink d={R.curve([[x + 100, y - 70], [x + 135, y], [x + 100, y + 70]], 54)} at={at + 15} dur={8} color={C.violet} />
  </g>
);

// 1) "não precisa criar produto / produzir conteúdo / gastar com anúncio"
export const NoBarriers: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 22), c = cue(p, 2, 42);
  return (
    <Scene>
      <BoxIcon x={200} y={430} at={a} /><Txt x={210} y={640} at={a + 8} size={50}>produto</Txt><Cross cx={210} cy={420} r={95} at={a + 16} />
      <CameraIcon x={540} y={420} at={b} /><Txt x={540} y={640} at={b + 8} size={50}>conteúdo</Txt><Cross cx={540} cy={420} r={95} at={b + 14} seed={17} />
      <MegaIcon x={860} y={420} at={c} /><Txt x={870} y={640} at={c + 8} size={50}>anúncio</Txt><Cross cx={870} cy={420} r={95} at={c + 14} seed={27} />
    </Scene>
  );
};

// 2) "processos que já funcionam… copiar e colar"
const Flow = ({ x, at, seed, color = C.ink }: { x: number; at: number; seed: number; color?: string }) => (
  <g>
    {[0, 1, 2].map((i) => (
      <g key={i}>
        <Ink d={R.rect(x - 110, 220 + i * 190, 220, 110, seed + i)} at={at + i * 6} dur={10} color={color} />
        {i < 2 && <Ink d={R.line(x, 330 + i * 190, x, 410 + i * 190, seed + 10 + i)} at={at + i * 6 + 6} dur={6} color={color} />}
      </g>
    ))}
  </g>
);
export const CopyPaste: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 30);
  return (
    <Scene>
      <Flow x={250} at={a} seed={60} />
      <Txt x={250} y={190} at={a + 4} size={42} color={C.dim}>processo que funciona</Txt>
      <Arrow x1={400} y1={480} x2={660} y2={480} at={b - 10} color={C.violet} />
      <Txt x={530} y={440} at={b - 8} size={40} weight="X" color={C.violet}>CTRL+C</Txt>
      <Flow x={830} at={b} seed={80} color={C.fire} />
      <Txt x={830} y={190} at={b + 4} size={42} weight="X" color={C.fire}>CTRL+V</Txt>
      <Check x={830} y={880} s={1.4} at={b + 20} />
    </Scene>
  );
};

// 3) "dobrar o salário trabalhando algumas horas extras"
export const DoubleSalary: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 22);
  return (
    <Scene>
      <Ink d={R.line(170, 800, 910, 800, 90)} at={a} dur={10} />
      <Ink d={R.rect(260, 560, 180, 240, 91)} at={a + 6} dur={12} />
      <Txt x={350} y={860} at={a + 10} size={46}>hoje</Txt>
      <Ink d={R.rect(620, 320, 180, 480, 92, { fill: C.fire, fillStyle: "hachure", hachureGap: 14 })} at={b} dur={18} color={C.fire} />
      <Txt x={710} y={860} at={b + 4} size={46} color={C.fire}>depois</Txt>
      <Pop x={710} y={260} at={b + 16}><text x={710} y={280} textAnchor="middle" fontFamily="CreatoX" fontSize={110} fill={C.gold}>2x</text></Pop>
      <Ink d={R.ellipse(350, 380, 120, 120, 93)} at={a + 14} dur={10} color={C.violet} />
      <Ink d={R.poly([[350, 345], [350, 382], [378, 398]], 94)} at={a + 20} dur={6} color={C.violet} />
      <Txt x={350} y={490} at={a + 22} size={38} color={C.violet}>+ algumas horas</Txt>
    </Scene>
  );
};

// 4) checklist "plano personalizado": tempo / recurso / conhecimento (labels via props)
export const Checklist: React.FC<P & { labels?: string[]; title?: string }> = (p) => {
  const labels = p.labels || ["tempo", "recurso", "conhecimento"];
  const a = cue(p, 0, 2);
  return (
    <Scene>
      <Ink d={R.rect(250, 150, 580, 720, 101)} at={a} dur={14} />
      <Ink d={R.rect(440, 120, 200, 60, 102, { fill: C.violet, fillStyle: "solid" })} at={a + 8} dur={8} color={C.violet} fill={C.violet} />
      <Txt x={540} y={270} at={a + 10} size={52} weight="X">{p.title || "plano de ação"}</Txt>
      {labels.map((l, i) => {
        const t = cue(p, i + 1, 18 + i * 14);
        return (
          <g key={i}>
            <Ink d={R.rect(320, 360 + i * 150, 70, 70, 110 + i)} at={t - 6} dur={8} />
            <Check x={355} y={395 + i * 150} s={1.2} at={t} />
            <Txt x={430} y={415 + i * 150} at={t} size={56} anchor="start">{l}</Txt>
          </g>
        );
      })}
    </Scene>
  );
};

// 5) "tentou por meses e nunca conseguiu nada"
export const FlatZero: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 26);
  return (
    <Scene>
      <Ink d={R.poly([[180, 200], [180, 760], [920, 760]], 120)} at={a} dur={14} />
      <Ink d={R.curve([[190, 735], [320, 742], [450, 728], [580, 740], [720, 731], [900, 738]], 121, { roughness: 2.2 })} at={a + 10} dur={22} color={C.dim} width={7} />
      {["mês 1", "mês 2", "mês 3", "mês 4"].map((m, i) => <Txt key={i} x={290 + i * 175} y={830} at={a + 12 + i * 5} size={36} color={C.dim}>{m}</Txt>)}
      <Pop x={560} y={470} at={b}><text x={560} y={520} textAnchor="middle" fontFamily="CreatoX" fontSize={170} fill={C.fire}>R$ 0</text></Pop>
    </Scene>
  );
};

// 6) "plano construído pra ela" vs "estratégia genérica pra todo mundo"
export const CustomVsGeneric: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 34);
  return (
    <Scene>
      <Stick x={170} y={760} s={0.9} at={a} />
      <Ink d={R.curve([[230, 700], [330, 560], [260, 430], [380, 330], [470, 300]], 130, { strokeLineDash: [16, 14] })} at={a + 10} dur={20} color={C.gold} width={6} />
      <Ink d={R.line(480, 160, 480, 320, 131)} at={a + 24} dur={6} />
      <Ink d={R.poly([[480, 160], [560, 190], [480, 220]], 132, { fill: C.fire, fillStyle: "solid" })} at={a + 28} dur={6} color={C.fire} fill={C.fire} />
      <Txt x={330} y={880} at={a + 12} size={46} color={C.gold}>sob medida</Txt>
      {/* generic: one target, scattered arrows missing */}
      {[0, 1, 2].map((i) => <Ink key={i} d={R.ellipse(830, 420, 220 - i * 70, 220 - i * 70, 140 + i)} at={b + i * 3} dur={8} color={C.dim} />)}
      {[[640, 760, 700, 300], [700, 800, 960, 640], [760, 820, 920, 260], [880, 820, 1010, 470]].map((q, i) =>
        <Arrow key={i} x1={q[0]} y1={q[1]} x2={q[2]} y2={q[3]} at={b + 10 + i * 4} color={C.dim} seed={150 + i * 3} />)}
      <Txt x={830} y={880} at={b + 12} size={46} color={C.dim}>genérico</Txt>
      <Cross cx={830} cy={420} r={70} at={b + 30} />
    </Scene>
  );
};

// 7) "médico receitar sem diagnóstico"
export const DoctorRx: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 30);
  return (
    <Scene>
      <Ink d={R.rect(300, 140, 480, 640, 160)} at={a} dur={14} />
      <Txt x={380} y={260} at={a + 8} size={90} weight="X" anchor="start" color={C.violet}>Rx</Txt>
      {[0, 1, 2, 3].map((i) => <Ink key={i} d={R.curve([[360, 360 + i * 80], [470, 350 + i * 80], [560, 372 + i * 80], [700, 355 + i * 80]], 161 + i)} at={a + 12 + i * 4} dur={10} color={C.dim} />)}
      <Pop x={790} y={300} at={b}><text x={790} y={360} textAnchor="middle" fontFamily="CreatoX" fontSize={220} fill={C.fire}>?</text></Pop>
      <Txt x={540} y={880} at={b + 6} size={52} color={C.fire}>sem diagnóstico</Txt>
    </Scene>
  );
};

// 8) "100 vendas pra ganhar 2 mil" vs "uma única venda"
export const CoinsVsOne: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 40);
  const coins = [] as React.ReactNode[];
  for (let i = 0; i < 100; i++) {
    const cx = 110 + (i % 10) * 38, cy = 260 + Math.floor(i / 10) * 38;
    coins.push(<Pop key={i} x={cx} y={cy} at={a + Math.floor(i / 4)}><circle cx={cx} cy={cy} r={14} fill={C.gold} opacity={0.9} /></Pop>);
  }
  return (
    <Scene>
      {coins}
      <Txt x={280} y={730} at={a + 10} size={52}>100 vendas</Txt>
      <Txt x={280} y={800} at={a + 16} size={46} color={C.dim}>= R$ 2 mil</Txt>
      <Ink d={R.line(540, 220, 540, 820, 170, { strokeLineDash: [12, 14] })} at={a + 4} dur={14} color={C.dim} width={3} />
      <Coin x={800} y={440} r={130} at={b} label="R$" seed={171} />
      <Txt x={800} y={730} at={b + 6} size={52} color={C.fire}>1 venda</Txt>
      <Txt x={800} y={800} at={b + 10} size={46} color={C.gold}>= R$ 2 mil</Txt>
    </Scene>
  );
};

// 9) "produto de 5 mil… te dar 2, 3 mil pra ajudar a fechar"
export const CommissionSplit: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 30);
  return (
    <Scene>
      <Ink d={R.rect(350, 130, 380, 170, 180, { fill: C.violet, fillStyle: "hachure", hachureGap: 16 })} at={a} dur={14} color={C.violet} />
      <Txt x={540} y={238} at={a + 8} size={66} weight="X">R$ 5.000</Txt>
      <Txt x={540} y={355} at={a + 12} size={40} color={C.dim}>produto da empresa</Txt>
      <Arrow x1={470} y1={400} x2={290} y2={560} at={b} color={C.dim} seed={181} />
      <Arrow x1={610} y1={400} x2={790} y2={560} at={b + 4} color={C.fire} seed={185} />
      <Txt x={260} y={640} at={b + 10} size={58} weight="X" color={C.dim}>R$ 3 mil</Txt>
      <Txt x={260} y={700} at={b + 14} size={40} color={C.dim}>empresa</Txt>
      <Coin x={720} y={760} r={56} at={b + 16} seed={187} />
      <Txt x={850} y={640} at={b + 12} size={58} weight="X" color={C.fire}>R$ 2 mil</Txt>
      <Stick x={880} y={840} s={0.7} at={b + 14} arms="up" />
      <Txt x={850} y={700} at={b + 16} size={40} color={C.fire}>você</Txt>
    </Scene>
  );
};

// 11) "corrida do ouro… enriqueciam vendendo as pás"
const Miner = ({ x, at, seed }: { x: number; at: number; seed: number }) => (
  <g>
    <Stick x={x} y={720} s={0.75} at={at} seed={seed} arms="up" />
    <Ink d={R.line(x + 10, 610, x + 70, 540, seed + 5)} at={at + 14} dur={6} color={C.dim} width={6} />
    <Ink d={R.curve([[x + 40, 520], [x + 70, 540], [x + 100, 575]], seed + 6)} at={at + 16} dur={6} color={C.dim} width={6} />
  </g>
);
export const GoldRush: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 40);
  return (
    <Scene>
      <Ink d={R.poly([[40, 780], [230, 380], [360, 560], [470, 300], [620, 780]], 190)} at={a} dur={16} color={C.dim} />
      <Miner x={150} at={a + 8} seed={200} /><Miner x={320} at={a + 12} seed={210} /><Miner x={480} at={a + 16} seed={220} />
      <Txt x={320} y={870} at={a + 18} size={44} color={C.dim}>procurando ouro</Txt>
      {/* shovel shop */}
      <Ink d={R.rect(680, 430, 330, 330, 230)} at={b} dur={12} />
      <Ink d={R.poly([[650, 440], [845, 300], [1040, 440]], 231, { fill: C.fire, fillStyle: "hachure", hachureGap: 14 })} at={b + 6} dur={10} color={C.fire} />
      <Txt x={845} y={540} at={b + 10} size={74} weight="X" color={C.gold}>PÁS</Txt>
      <Stick x={845} y={740} s={0.6} at={b + 12} seed={232} arms="up" />
      <Coin x={720} y={300} r={34} at={b + 18} seed={233} /><Coin x={980} y={260} r={34} at={b + 22} seed={234} /><Coin x={850} y={210} r={34} at={b + 26} seed={235} />
      <Txt x={845} y={870} at={b + 14} size={44} color={C.gold}>quem vende as pás</Txt>
    </Scene>
  );
};

// 12) "drop, info, investimentos, cripto"
export const Markets: React.FC<P> = (p) => {
  const items = [
    { l: "drop", draw: (x: number, y: number, t: number) => <BoxIcon x={x - 20} y={y + 10} at={t} /> },
    { l: "info", draw: (x: number, y: number, t: number) => (<g><Ink d={R.rect(x - 110, y - 70, 220, 150, 241)} at={t} dur={10} /><Ink d={R.poly([[x - 25, y - 35], [x + 40, y + 5], [x - 25, y + 45], [x - 25, y - 35]], 242, { fill: C.fire, fillStyle: "solid" })} at={t + 6} dur={8} color={C.fire} fill={C.fire} /></g>) },
    { l: "investimentos", draw: (x: number, y: number, t: number) => (<g><Ink d={R.poly([[x - 110, y + 70], [x - 40, y], [x + 10, y + 30], [x + 110, y - 70]], 243)} at={t} dur={12} color={C.gold} width={7} /><Ink d={R.poly([[x + 70, y - 70], [x + 110, y - 70], [x + 110, y - 30]], 244)} at={t + 10} dur={6} color={C.gold} width={7} /></g>) },
    { l: "cripto", draw: (x: number, y: number, t: number) => (<g><Ink d={R.ellipse(x, y, 170, 170, 245)} at={t} dur={10} color={C.gold} /><Pop x={x} y={y} at={t + 6}><text x={x} y={y + 34} textAnchor="middle" fontFamily="CreatoX" fontSize={100} fill={C.gold}>₿</text></Pop></g>) },
  ];
  return (
    <Scene>
      {items.map((it, i) => {
        const t = cue(p, i, 2 + i * 10); const x = i % 2 === 0 ? 300 : 780; const y = i < 2 ? 300 : 650;
        return <g key={i}>{it.draw(x, y, t)}<Txt x={x} y={y + 150} at={t + 6} size={46}>{it.l}</Txt></g>;
      })}
    </Scene>
  );
};

// 13) "quem realmente ganha… a pessoa que ensina"
export const Teacher: React.FC<P> = (p) => {
  const a = cue(p, 0, 2);
  return (
    <Scene>
      <Ink d={R.rect(360, 140, 600, 380, 250)} at={a} dur={14} />
      <Ink d={R.poly([[420, 450], [540, 360], [640, 400], [760, 260], [900, 210]], 251)} at={a + 12} dur={14} color={C.gold} width={7} />
      <Stick x={240} y={560} s={0.9} at={a + 4} arms="side" seed={252} />
      {[0, 1, 2, 3, 4].map((i) => <Ink key={i} d={R.ellipse(300 + i * 130, 790, 80, 80, 260 + i)} at={a + 18 + i * 3} dur={8} color={C.dim} />)}
      <Txt x={750} y={600} at={a + 26} size={54} weight="X" color={C.fire}>quem ensina</Txt>
    </Scene>
  );
};

// 14) "margem muito maior… capacidade de escala"
export const ScaleChart: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 30);
  return (
    <Scene>
      <Ink d={R.poly([[160, 160], [160, 800], [940, 800]], 270)} at={a} dur={12} />
      <Ink d={R.curve([[170, 780], [400, 760], [560, 700], [700, 560], [820, 340], [900, 170]], 271)} at={a + 8} dur={26} color={C.fire} width={8} />
      <Txt x={420} y={420} at={a + 14} size={58} weight="X" color={C.gold}>margem</Txt>
      <Pop x={760} y={250} at={b}><text x={720} y={270} textAnchor="middle" fontFamily="CreatoX" fontSize={96} fill={C.fire}>escala</text></Pop>
    </Scene>
  );
};

// 15) "fiz parcerias com quem já tinha o conhecimento"
export const Partnership: React.FC<P> = (p) => {
  const a = cue(p, 0, 2);
  return (
    <Scene>
      <Stick x={330} y={720} s={1.1} at={a} seed={280} arms="side" />
      <Stick x={750} y={720} s={1.1} at={a + 4} seed={290} arms="side" />
      <Ink d={R.curve([[372, 655], [470, 640], [540, 640]], 300)} at={a + 16} dur={8} color={C.gold} width={7} />
      <Ink d={R.curve([[708, 655], [610, 640], [540, 640]], 301)} at={a + 18} dur={8} color={C.gold} width={7} />
      <Pop x={540} y={600} at={a + 24}><circle cx={540} cy={640} r={22} fill={C.fire} /></Pop>
      <Txt x={330} y={860} at={a + 10} size={46} color={C.violet}>especialista</Txt>
      <Txt x={750} y={860} at={a + 12} size={46} color={C.fire}>eu vendo</Txt>
      <Coin x={460} y={330} r={40} at={a + 28} seed={302} /><Coin x={620} y={260} r={40} at={a + 32} seed={303} />
      <Txt x={540} y={170} at={a + 26} size={56} weight="X">parceria</Txt>
    </Scene>
  );
};

// 16) "corretor ganha 20 mil vendendo casa que nem é dele… não comprou terreno, não construiu, sem dor de cabeça com obra"
export const HouseBroker: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 40), c = cue(p, 2, 60), d = cue(p, 3, 80);
  return (
    <Scene>
      <Ink d={R.rect(150, 330, 330, 260, 400)} at={a} dur={12} />
      <Ink d={R.poly([[120, 340], [315, 170], [510, 340]], 401, { fill: C.violet, fillStyle: "hachure", hachureGap: 16 })} at={a + 6} dur={10} color={C.violet} />
      <Ink d={R.rect(280, 470, 70, 120, 402)} at={a + 10} dur={8} />
      <Ink d={R.rect(190, 390, 60, 55, 403)} at={a + 12} dur={6} />
      <Stick x={600} y={590} s={0.85} at={a + 8} seed={404} arms="up" />
      <Coin x={700} y={250} r={70} at={a + 18} label="R$" seed={405} />
      <Txt x={820} y={270} at={a + 22} size={64} weight="X" color={C.gold} anchor="start">20 mil</Txt>
      {/* what he didn't need */}
      <Txt x={210} y={790} at={b} size={44}>terreno</Txt><Cross cx={210} cy={680} r={38} at={b + 6} seed={410} />
      <Txt x={540} y={790} at={c} size={44}>construir</Txt><Cross cx={540} cy={680} r={38} at={c + 6} seed={412} />
      <Txt x={860} y={790} at={d} size={44}>obra</Txt><Cross cx={860} cy={680} r={38} at={d + 6} seed={414} />
    </Scene>
  );
};

// 17) "eu já vendi calistenia, musculação, investimentos, como domar mulas, desenvolvimento pessoal, produtividade, sedução"
export const Niches: React.FC<P & { labels?: string[] }> = (p) => {
  const L = p.labels || ["calistenia", "musculação", "investimentos", "domar mulas", "desenv. pessoal", "produtividade", "sedução"];
  const pos: [number, number][] = [[290, 210], [790, 230], [300, 400], [780, 420], [300, 600], [790, 610], [540, 800]];
  const cols = [C.ink, C.gold, C.ink, C.fire, C.ink, C.gold, C.violet];
  return (
    <Scene>
      {L.map((l, i) => {
        const t = cue(p, i, 2 + i * 8); const [x, y] = pos[i]; const w = Math.max(250, l.length * 30 + 70);
        return (
          <Pop key={i} x={x} y={y} at={t}>
            <Ink d={R.rect(x - w / 2, y - 55, w, 100, 500 + i)} at={t} dur={8} color={cols[i]} />
            <text x={x} y={y + 14} textAnchor="middle" fontFamily="CreatoX" fontSize={46} fill={cols[i]}>{l}</text>
          </Pop>
        );
      })}
    </Scene>
  );
};

// 18) "a minha mentoria são 12 meses, só que a parte mais importante é a primeira reunião"
export const Months12: React.FC<P> = (p) => {
  const a = cue(p, 0, 2), b = cue(p, 1, 40);
  return (
    <Scene>
      <Txt x={540} y={150} at={a} size={60} weight="X">12 meses de mentoria</Txt>
      {Array.from({ length: 12 }).map((_, i) => {
        const x = 230 + (i % 4) * 207, y = 300 + Math.floor(i / 4) * 190, t = a + 4 + i * 2;
        return (
          <g key={i}>
            <Ink d={R.rect(x - 75, y - 70, 150, 140, 520 + i, i === 0 ? { fill: C.fire, fillStyle: "hachure", hachureGap: 12 } : {})} at={t} dur={8} color={i === 0 ? C.fire : C.dim} />
            <Txt x={x} y={y + 18} at={t + 2} size={54} weight="X" color={i === 0 ? C.ink : C.dim}>{String(i + 1)}</Txt>
          </g>
        );
      })}
      <Ink d={R.ellipse(230, 300, 230, 210, 540, { strokeWidth: 8 })} at={b} dur={12} color={"#ff3b30"} width={9} />
      <Txt x={540} y={900} at={b + 6} size={54} weight="X" color={C.gold}>1ª reunião = o plano</Txt>
    </Scene>
  );
};
