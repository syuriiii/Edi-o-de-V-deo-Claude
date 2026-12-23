import React from 'react';
import {AbsoluteFill, Img, interpolate, random, staticFile, useCurrentFrame, useVideoConfig, Easing, spring} from 'remotion';
import {loadFont} from '@remotion/fonts';

// PADRÃO VISUAL ÚNICO DO TESTEMUNHO: "a galeria da vida dele".
// - Passado (tom "trevas"): parede escura de museu, lambris de madeira, uma luminária de quadro.
//   A foto da vez está pendurada sob a luz, em foco; as outras ficam nas laterais, fora de foco (Vox).
// - Mudança/depois (tom "luz"): parede branca com sol da janela, fotos em cor, moldura clara com passe-partout.
// - Tela de frase (modo "frase"): a MESMA parede, a frase datilografada na luz da luminária
//   (fonte de máquina de escrever da referência), linha pequena colada sobre a grande com sombra;
//   nas trevas, o traço vermelho à mão em volta (referência). Nada de barra, nada de fonte extra.
// TEMPO é usado também pela trilha (som de máquina de escrever em cada letra).

loadFont({family: 'Cutive', url: staticFile('fontes/Cutive-Regular.ttf')});

export type GaleriaProps = {
  modo: 'foto' | 'frase'; tom: 'trevas' | 'luz'; fundo: string;
  foto?: string; palavra?: string; cima?: string; baixo?: string;
  vizinhas: string[]; traco?: boolean; dur: number; fps: number; largura: number; altura: number; semente: number;
};

export const TEMPO = {inicio: 0.35, letraCima: 0.05, pausa: 0.22, letraBaixo: 0.07, traco: 0.7, palavra: 0.9, letraPalavra: 0.06};

const ease = Easing.bezier(0.22, 1, 0.36, 1);
const cl = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const Datilo: React.FC<{texto: string; t0: number; passo: number; t: number}> = ({texto, t0, passo, t}) => {
  let k = 0;
  return (
    <>
      {[...texto].map((c, i) => {
        const ti = t0 + k * passo;
        if (c !== ' ') k += 1;
        // cada letra: entra no ritmo da máquina, vem desfocada e sobe um tiquinho até assentar nítida
        const a = interpolate(t, [ti, ti + 0.05], [0, 1], cl);
        const e = interpolate(t, [ti, ti + 0.28], [0, 1], {...cl, easing: ease});
        return <span key={i} style={{opacity: a, display: 'inline-block', whiteSpace: 'pre',
          transform: `translateY(${(1 - e) * 0.12}em) scale(${1.06 - 0.06 * e})`, filter: `blur(${(1 - e) * 0.06}em)`}}>{c}</span>;
      })}
    </>
  );
};

const elipse = (w: number, h: number) => {
  const pts: string[] = [];
  for (let k = 0; k <= 96; k++) {
    const a = (k / 96) * Math.PI * 2.15 - 2.6;
    const tremor = 1 + 0.008 * Math.sin(k * 1.3) + 0.022 * Math.sin(k * 0.45);
    const rx = (w / 2) * tremor * (1 + 0.04 * (k / 96));
    const ry = (h / 2) * tremor * (1 - 0.05 * (k / 96));
    pts.push(`${(w / 2 + Math.cos(a) * rx).toFixed(1)},${(h / 2 + Math.sin(a) * ry - 0.04 * h * Math.cos(a)).toFixed(1)}`);
  }
  return 'M' + pts.join(' L');
};

// quadro pendurado: moldura + (passe-partout no claro) + foto
const Quadro: React.FC<{src: string; alt: number; tom: string; foco: boolean}> = ({src, alt, tom, foco}) => {
  const escuro = tom === 'trevas';
  const moldura = escuro ? alt * 0.03 : alt * 0.018;
  const passe = escuro ? 0 : alt * 0.06;
  return (
    <div style={{
      height: alt, aspectRatio: '4 / 5', boxSizing: 'border-box', padding: moldura,
      background: escuro ? 'linear-gradient(135deg, #6b4a2a, #2e1d0f 45%, #7a5530 70%, #3a2614)' : 'linear-gradient(135deg, #f4efe6, #d9d0c2)',
      boxShadow: escuro ? `0 ${alt * 0.05}px ${alt * 0.09}px rgba(0,0,0,0.75)` : `${alt * 0.03}px ${alt * 0.05}px ${alt * 0.08}px rgba(60,40,20,0.35)`,
    }}>
      <div style={{width: '100%', height: '100%', boxSizing: 'border-box', padding: passe, background: escuro ? '#000' : '#fbf8f2',
        boxShadow: 'inset 0 0 6px rgba(0,0,0,0.5)'}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block',
          filter: escuro ? 'grayscale(0.55) sepia(0.3) contrast(1.08) brightness(0.92)' : (foco ? 'saturate(1.05)' : 'none')}} />
      </div>
    </div>
  );
};

export const Galeria: React.FC<GaleriaProps> = (p) => {
  const frame = useCurrentFrame();
  const {fps, width: W, height: H} = useVideoConfig();
  const t = frame / fps;
  const {dur, tom} = p;
  const escuro = tom === 'trevas';
  const prog = interpolate(t, [0, dur], [0, 1]);
  const lado = random(`lado-${p.semente}`) > 0.5 ? 1 : -1;
  // câmera: entra de lado e avança devagar até a parede (dolly + arco)
  // sem parar no fim (câmera parada no final da foto parecia "travada"): avanço contínuo
  const zoom = interpolate(prog, [0, 1], [1.0, 1.13], {easing: Easing.in(Easing.sin)}) ;
  const giro = interpolate(prog, [0, 1], [7 * lado, -1.5 * lado], {easing: Easing.out(Easing.quad)});
  const pan = interpolate(prog, [0, 1], [-0.035 * lado * W, 0.01 * lado * W]);
  const sai = interpolate(t, [dur - 0.4, dur], [1, 0], cl);

  // texto
  const C = (p.cima || '').toUpperCase();
  const B = (p.baixo || '').toUpperCase();
  const nC = C.replace(/ /g, '').length;
  const nB = B.replace(/ /g, '').length;
  const tB = TEMPO.inicio + nC * TEMPO.letraCima + (nC ? TEMPO.pausa : 0);
  const fimB = tB + nB * TEMPO.letraBaixo;
  const tamB = Math.min(H * 0.09, (W * 0.56) / Math.max(6, B.length * 0.71));
  const tamC = tamB * 0.44;
  const traco = interpolate(t, [fimB + 0.1, fimB + 0.1 + TEMPO.traco], [0, 1], {...cl, easing: ease});
  const alturaTraco = tamB * 2.5 + (C ? tamC * 2.0 : 0);
  const larguraTexto = Math.max(B.length * tamB * 0.71, C.length * tamC * 0.88, (alturaTraco * 1.9) / 1.3);
  const corTexto = escuro ? '#f3ede0' : '#2b2520';

  // quadro principal balança ao "assentar" na parede
  const assenta = spring({frame, fps, config: {damping: 9, stiffness: 60, mass: 0.9}});
  const balanco = interpolate(assenta, [0, 1], [5 * lado, 0]);
  const altQ = H * 0.5;
  const yLuz = H * 0.42;              // centro do cone de luz da luminária
  const viz = p.vizinhas.slice(0, 6);

  return (
    <AbsoluteFill style={{background: '#000', overflow: 'hidden', perspective: 1600}}>
      <AbsoluteFill style={{transformStyle: 'preserve-3d', transform: `translateX(${pan}px) rotateY(${giro}deg) scale(${zoom})`}}>
        <Img src={staticFile(p.fundo)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover'}} />
        {/* vizinhas: penduradas nas laterais, fora de foco e na sombra */}
        {viz.map((v, i) => {
          // mural em volta (Vox): fotos fora de foco em profundidades diferentes, a da vez fica nítida na luz
          const pos = (p.modo === 'frase'
            ? [[0.08, 0.30, 0], [0.92, 0.66, 1], [0.12, 0.86, 2], [0.88, 0.12, 2], [0.03, 0.62, 3], [0.97, 0.36, 3]]
            : [[0.20, 0.42, 0], [0.80, 0.45, 0], [0.05, 0.80, 2], [0.95, 0.14, 2], [0.32, 0.88, 3], [0.68, 0.08, 3]])[i % 6];
          const zz = 0;
          return (
            <div key={i} style={{position: 'absolute', left: W * pos[0], top: H * pos[1],
              transform: `translate(-50%, -50%) translateZ(${zz}px) rotateZ(${(random(`g${i}${p.semente}`) - 0.5) * 6}deg)`,
              filter: `blur(${H * (0.006 + pos[2] * 0.003)}px) brightness(${escuro ? 0.85 : 0.95})`}}>
              <Quadro src={v} alt={altQ * (p.modo === 'frase' ? 0.62 : 0.78) * (1 - pos[2] * 0.08)} tom={tom} foco={false} />
            </div>
          );
        })}
        {p.modo === 'foto' && p.foto ? (
          <div style={{position: 'absolute', left: W / 2, top: yLuz, transformOrigin: '50% 0%',
            transform: `translate(-50%, -50%) rotateZ(${balanco}deg)`}}>
            <Quadro src={p.foto} alt={altQ} tom={tom} foco />
          </div>
        ) : null}
        {/* a luz da luminária / do sol por cima de tudo que está na parede */}
        <AbsoluteFill style={{pointerEvents: 'none', mixBlendMode: escuro ? 'multiply' : 'soft-light',
          background: escuro
            ? `radial-gradient(ellipse 30% 48% at 50% ${(yLuz / H) * 100 - 8}%, rgba(255,235,200,1) 0%, rgba(150,115,85,1) 45%, rgba(85,70,60,1) 100%)`
            : 'linear-gradient(115deg, rgba(255,220,170,0.9) 0%, rgba(255,255,255,0.4) 50%, rgba(255,230,190,0.7) 100%)'}} />
        {p.modo === 'frase' ? (
          <div style={{position: 'absolute', left: W / 2, top: yLuz, transform: 'translate(-50%, -50%)', textAlign: 'center',
            fontFamily: 'Cutive', whiteSpace: 'nowrap'}}>
            <div style={{position: 'relative', display: 'inline-block'}}>
            {C ? (
              <div style={{fontSize: tamC, letterSpacing: '0.18em', color: corTexto, position: 'relative', zIndex: 2,
                marginBottom: tamB * 0.02,
                textShadow: escuro ? '0 3px 6px rgba(0,0,0,0.95), 0 0 16px rgba(0,0,0,0.6)' : '0 2px 5px rgba(255,255,255,0.9)'}}>
                <Datilo texto={C} t0={TEMPO.inicio} passo={TEMPO.letraCima} t={t} />
              </div>
            ) : null}
            <div style={{fontSize: tamB, letterSpacing: '0.03em', color: escuro ? '#ffffff' : '#1f1a16', lineHeight: 1.05,
              position: 'relative', zIndex: 1, textShadow: escuro ? '0 8px 26px rgba(0,0,0,0.85)' : '0 6px 18px rgba(120,90,50,0.25)'}}>
              <Datilo texto={B} t0={tB} passo={TEMPO.letraBaixo} t={t} />
            </div>
            {escuro && p.traco !== false ? (
              <svg width={larguraTexto * 1.3} height={alturaTraco}
                style={{position: 'absolute', left: '50%', top: '50%', transform: 'translate(-50%, -50%) rotate(-3deg)', overflow: 'visible',
                  filter: 'drop-shadow(0 0 5px rgba(200,20,20,0.4))'}}>
                <path d={elipse(larguraTexto * 1.3, alturaTraco)} fill="none" stroke="#c2141c" strokeWidth={tamB * 0.065}
                  strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - traco} opacity={0.92} />
              </svg>
            ) : null}
            </div>
          </div>
        ) : null}
      </AbsoluteFill>
      {/* faixa escura suave embaixo: a legenda branca da fala sempre lê, até na parede clara */}
      <AbsoluteFill style={{pointerEvents: 'none', background: `linear-gradient(180deg, rgba(0,0,0,0) 80%, rgba(0,0,0,${escuro ? 0.35 : 0.5}) 100%)`}} />
      {/* rótulo da foto: plaquinha de museu embaixo do quadro, FORA da câmera (margem de segurança de 5%) e com fundo
          suave para ter contraste em qualquer parede */}
      {p.modo === 'foto' && p.palavra ? (() => {
        const txt = p.palavra.toUpperCase();
        const tam = Math.min(H * 0.036, (W * 0.9) / Math.max(4, txt.length * 0.86));
        const apar = interpolate(t, [TEMPO.palavra - 0.2, TEMPO.palavra + 0.2], [0, 1], cl);
        return (
          <div style={{position: 'absolute', left: W / 2, top: H * 0.775, transform: 'translate(-50%, -50%)', maxWidth: W * 0.9,
            whiteSpace: 'nowrap', fontFamily: 'Cutive', fontSize: tam, letterSpacing: '0.16em', color: corTexto,
            padding: `${tam * 0.55}px ${tam * 1.6}px`, opacity: apar,
            background: escuro ? 'radial-gradient(ellipse 50% 50% at 50% 50%, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.38) 55%, rgba(0,0,0,0) 100%)'
                               : 'radial-gradient(ellipse 50% 50% at 50% 50%, rgba(255,255,255,0.88) 0%, rgba(255,255,255,0.6) 55%, rgba(255,255,255,0) 100%)',
            textShadow: escuro ? '0 2px 8px rgba(0,0,0,0.9)' : '0 1px 3px rgba(255,255,255,0.9)'}}>
            <Datilo texto={txt} t0={TEMPO.palavra} passo={TEMPO.letraPalavra} t={t} />
          </div>
        );
      })() : null}
      {/* grão de filme + vinheta + fade de saída */}
      <AbsoluteFill style={{opacity: 0.13, mixBlendMode: 'overlay'}}>
        <svg width={W} height={H}>
          <filter id="g"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={frame % 9} /></filter>
          <rect width={W} height={H} filter="url(#g)" />
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{background: `radial-gradient(ellipse 80% 75% at 50% 50%, transparent 55%, rgba(0,0,0,${escuro ? 0.8 : 0.35}) 100%)`}} />
      <AbsoluteFill style={{background: '#000', opacity: p.modo === 'frase' ? 1 - Math.min(1, t / 0.3, 0.3 + 0.7 * sai) : 0}} />
    </AbsoluteFill>
  );
};
