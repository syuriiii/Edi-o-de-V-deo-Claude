import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ONDA_DUR, ONDA_MEIO, Onda, clamp, prog } from "./Base";
import { ASSINATURA_DUR, Assinatura, Barras, CTA, Celular, Comparar, Lista, Numero, Passos, Predio, Protecao } from "./Cenas";
import { BRoll, Destaque, Filme, FILME, Fotos, Pill, Sombra, Split } from "./Sobre";
import { FPS } from "./tokens";
import roteiro from "./roteiro.json";

// Tudo vem do roteiro.json: tempos em SEGUNDOS da base decupada (os mesmos do palavras.json).
// Aqui eles viram quadros (item aparece 2 quadros antes da palavra) e cada peça ganha seu efeito sonoro.
const R = roteiro as any;
const fr = (s: number) => Math.round(s * FPS);
const BASE = fr(R.base_dur);
export const EDIT_FRAMES = BASE + ASSINATURA_DUR;
const CENAS: Record<string, React.FC<any>> = { lista: Lista, numero: Numero, comparar: Comparar, passos: Passos, protecao: Protecao, barras: Barras, predio: Predio, celular: Celular, cta: CTA, fotos: Fotos };
const ANIMS = ["sobe", "carimbo", "onda", "varre"];

// converte todo campo "at"/"...At" de segundos absolutos para quadros relativos à peça
const rel = (o: any, de: number): any => Array.isArray(o) ? o.map((x) => rel(x, de)) : o && typeof o === "object"
  ? Object.fromEntries(Object.entries(o).map(([k, v]) => [k, (k === "at" || k.endsWith("At")) ? Math.max(0, fr(v as number) - de - 2) : rel(v, de)])) : o;
const itens = R.itens.map((it: any) => { const de = fr(it.de), ate = Math.min(BASE, fr(it.ate)); return { ...rel(it, de), de, dur: ate - de }; });

const Base: React.FC = () => {
  const f = useCurrentFrame(); let z = 1;
  // "corte": disfarça a emenda da fala: aproxima até o corte e solta depois dele (o pulo de posição some no movimento)
  for (const i of itens) if (i.t === "corte") { const c = i.de, a = i.forca ?? 0.1;
    if (f >= c - 5 && f < c) z *= 1 + a * 0.6 * Math.pow((f - c + 6) / 6, 2);
    else if (f >= c && f < c + 14) z *= 1 + a * (1 - prog(f, c, 14)); }
  for (const i of itens) if (i.t === "zoom" && f >= i.de && f < i.de + i.dur)
    z *= i.modo === "seco" ? i.forca ?? 1.14 : interpolate(f - i.de, [0, i.dur], [1, i.forca ?? 1.12], clamp);
  const sp = itens.find((i: any) => i.t === "split" && f >= i.de && f < i.de + i.dur);
  const img = (
    <AbsoluteFill style={{ overflow: "hidden", background: "#16150F" }}>
      {R.base && <OffthreadVideo src={staticFile(R.base)} style={{ width: "100%", height: "100%", transform: `scale(${z})`, transformOrigin: `50% ${(R.rosto_y ?? 0.35) * 100}%` }} />}
    </AbsoluteFill>
  );
  return sp ? <Split dur={sp.dur} f={f - sp.de} {...sp}>{img}</Split> : img;
};
const S: React.FC<{ at: number; src: string; vol: number; len?: number }> = ({ at, src, vol, len = 60 }) => (
  <Sequence from={Math.max(0, at)} durationInFrames={len}><Audio src={staticFile(`sfx/${src}.mp3`)} volume={vol} /></Sequence>
);
const sons = (i: any, k: number): React.ReactNode => {
  const o: React.ReactNode[] = []; const ps = (l: any[] = []) => l.forEach((x) => o.push(<S key={"p" + o.length} at={i.de + x.at - 3} src="pop" vol={0.42} len={25} />));
  if (CENAS[i.t]) {
    o.push(<S key="e" at={i.de - 7} src="whoosh_spark" vol={0.55} />);
    ps(i.itens); ps(i.riscos); ps([i.esq, i.dir].filter(Boolean)); ps(i.esq?.itens); ps(i.dir?.itens);
    if (i.t === "celular") i.itens.forEach((x: any) => o.push(<S key={"k" + x.at} at={i.de + x.at + 11} src="click" vol={0.5} len={25} />));
    if (i.t === "numero") o.push(<S key="d" at={i.de + i.at + 14} src="ding" vol={0.26} />, <S key="c" at={i.de + i.caixaAt} src="click" vol={0.6} len={25} />);
    if (i.t === "protecao") o.push(<S key="f" at={i.de + i.fechaAt - 8} src="whoosh_ui" vol={0.45} />);
    if (i.t === "cta") o.push(<S key="b" at={i.de + i.botaoAt - 1} src="click" vol={0.6} len={25} />, <S key="d" at={i.de + i.botaoAt + 1} src="ding" vol={0.25} />);
    else o.push(<S key="s" at={i.de + i.dur - 9} src="swoosh_quick" vol={0.32} len={30} />);
  } else if (i.t === "destaque") i.linhas.forEach((l: any, n: number) => o.push(<S key={n} at={i.de + l.at - (n ? 1 : 2)} src={n ? "click" : k % 2 ? "pop" : "swoosh_quick"} vol={n ? 0.5 : 0.36} len={30} />));
  else if (i.t === "pill") o.push(<S key="p" at={i.de - 3} src="pop" vol={0.45} len={25} />);
  else if (i.t === "corte") { const n = i.filme; if (n) o.push(<S key="f" at={i.de - fr(FILME[n].antes)} src={`filme${n}`} vol={0.4} len={fr(FILME.dur)} />); }
  else if (i.t === "broll") o.push(<S key="b" at={i.de - (i.janela ? 9 : 2)} src={i.janela ? "whoosh_ui" : "swoosh_quick"} vol={i.janela ? 0.45 : 0.24} />);
  return o;
};

export const Edit: React.FC = () => {
  let nd = 0;
  const pecas = itens.map((i: any, k: number) => {
    if (["zoom", "corte", "split"].includes(i.t)) return null;
    const C = CENAS[i.t]; const { t, de, dur, ate, ...p } = i;
    const el = C ? <C dur={dur} {...p} /> : t === "destaque" ? <Destaque dur={dur} {...p} anim={p.anim ?? ANIMS[nd++ % 4]} /> : t === "pill" ? <Pill dur={dur} {...p} /> : t === "broll" ? <BRoll dur={dur} {...p} /> : null;
    if (!el) throw new Error(`tipo desconhecido no roteiro.json: ${t}`);
    return <Sequence key={k} from={de} durationInFrames={dur} name={t}>{el}</Sequence>;
  });
  const ordem = (i: any) => (i.t === "broll" ? 0 : CENAS[i.t] ? 2 : 1); // B-roll embaixo, motions por cima
  const cenas = itens.filter((i: any) => CENAS[i.t]);
  const cortes = [...new Set<number>(cenas.flatMap((i: any) => [i.de, i.de + i.dur]).concat(BASE))].filter((c) => c - ONDA_MEIO >= 0);
  const m = R.musica;
  // sombra atrás dos destaques: uma só quando um destaque emenda no outro (senão a imagem pisca clara no corte)
  const sombras: any[] = [];   // começa um pouco antes e acaba um pouco depois do texto, para clarear e escurecer sem tranco
  itens.filter((i: any) => i.t === "destaque").sort((a: any, b: any) => a.de - b.de).forEach((i: any) => { const u = sombras[sombras.length - 1], y = i.y ?? 1330;
    const de = Math.max(0, i.de - fr(0.2)), fim = Math.min(BASE, i.de + i.dur + fr(0.25));
    if (u && de - (u.de + u.dur) < fr(0.5) && y === u.y) u.dur = fim - u.de; else sombras.push({ de, dur: fim - de, y }); });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence durationInFrames={BASE}><Base /></Sequence>
      {itens.filter((i: any) => i.t === "corte" && i.filme).map((i: any) => <Sequence key={"f" + i.de} from={Math.max(0, i.de - fr(FILME[i.filme].antes))} durationInFrames={fr(FILME.dur)}><Filme n={i.filme} /></Sequence>)}
      {sombras.map((s) => <Sequence key={"s" + s.de} from={s.de} durationInFrames={s.dur}><Sombra dur={s.dur} y={s.y} /></Sequence>)}
      {[0, 1, 2].map((n) => pecas.filter((_: any, k: number) => ordem(itens[k]) === n))}
      <Sequence from={BASE}><Assinatura frase={R.assinatura_frase} /></Sequence>
      {cortes.map((c, i) => <Sequence key={c} from={c - ONDA_MEIO} durationInFrames={ONDA_DUR}><Onda inverte={i % 2 === 1} /></Sequence>)}
      {m && <Audio loop src={staticFile(`sfx/${m.arq}`)} volume={(f) => (m.vol ?? 0.25) * interpolate(f, [BASE - 4, BASE + 10], [1, 1.8], clamp) * interpolate(f, [0, 3, EDIT_FRAMES - 30, EDIT_FRAMES], [0, 1, 1, 0], clamp)} />}
      {itens.map((i: any, k: number) => <React.Fragment key={k}>{sons(i, k)}</React.Fragment>)}
      <S at={BASE - 9} src="whoosh_ui" vol={0.45} /><S at={BASE + 20} src="ding" vol={0.3} len={75} />
    </AbsoluteFill>
  );
};
