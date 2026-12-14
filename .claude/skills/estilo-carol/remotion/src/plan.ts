// Roteiro visual do vídeo (tempos em segundos na linha do tempo do decupado).
// Gramática reconstruída da REFERÊNCIA (reverse-edit):
//  cap   = legenda pequena branca, minúscula, ao lado do rosto na altura dos olhos (Creato Medium)
//  hl    = destaque vermelho CAIXA ALTA ao lado do rosto; linhas entram palavra a palavra
//          (stack = empilhado alinhado / stair = escada 3/MIL/CLIENTES)
//  full  = tela branca cheia com palavras vermelhas empilhadas no centro
//  card  = tela branca com foto(s) em card + rótulo vermelho que troca por trecho falado
//  zoom  = punch-in seco (corte) e empurrão contínuo (continuidade) no rosto

export const FPS = 30;
export const END = 62.23; // fim da fala
export const TAIL = 1.0; // respiro final
export const DUR = END + TAIL;

export type Side = "L" | "R";
export type Cap = { t0: number; t1: number; text: string; side?: Side };
export type HL = { t0: number; t1: number; lines: { text: string; t: number }[]; mode?: "stack" | "stair"; side?: Side; sfx?: string };
export type Full = { t0: number; t1: number; lines: { text: string; t: number }[] };
export type Card = { t0: number; t1: number; layout: "split" | "single"; img?: string; labels: { text: string; t: number }[]; tags?: boolean; shutter: number[] };
export type Z = { t0: number; t1: number; from: number; to: number };

// segmentos do decupado (cortes de take) + rosto mediano (x,y,w,h em 1080x1920)
export const SEGS: { o0: number; o1: number; face: [number, number, number, number] }[] = [
  { o0: 0, o1: 5.233, face: [437, 526, 222, 222] },
  { o0: 5.233, o1: 7.367, face: [484, 787, 122, 122] },
  { o0: 7.367, o1: 13.1, face: [461, 795, 152, 152] },
  { o0: 13.1, o1: 14.7, face: [426, 897, 165, 165] },
  { o0: 14.7, o1: 19.033, face: [456, 869, 159, 159] },
  { o0: 19.033, o1: 20.867, face: [484, 822, 166, 166] },
  { o0: 20.867, o1: 29.9, face: [485, 808, 166, 166] },
  { o0: 29.9, o1: 30.833, face: [504, 800, 168, 168] },
  { o0: 30.833, o1: 33.9, face: [450, 656, 188, 188] },
  { o0: 33.9, o1: 34.233, face: [444, 628, 172, 172] },
  { o0: 34.233, o1: 36.867, face: [444, 628, 172, 172] },
  { o0: 36.867, o1: 38.6, face: [513, 747, 219, 219] },
  { o0: 38.6, o1: 43.033, face: [483, 749, 136, 136] },
  { o0: 43.033, o1: 44.6, face: [486, 653, 166, 166] },
  { o0: 44.6, o1: 45.967, face: [478, 642, 172, 172] },
  { o0: 45.967, o1: 50.2, face: [556, 628, 168, 168] },
  { o0: 50.2, o1: 55.333, face: [516, 672, 164, 164] },
  { o0: 55.333, o1: 58.567, face: [523, 711, 145, 145] },
  { o0: 58.567, o1: 59.9, face: [526, 726, 136, 136] },
  { o0: 59.9, o1: 62.233, face: [506, 670, 174, 174] },
];

// ZOOM: intervalos com escala inicial/final. Saltos entre intervalos = punch seco; from<to = continuidade.
export const ZOOM: Z[] = [
  { t0: 0, t1: 1.5, from: 1.0, to: 1.1 },          // gancho: empurra no rosto
  { t0: 5.233, t1: 6.5, from: 1.0, to: 1.0 },
  { t0: 6.5, t1: 7.367, from: 1.32, to: 1.32 },    // seco em "uma reflexão"
  { t0: 7.367, t1: 9.16, from: 1.0, to: 1.06 },
  { t0: 9.16, t1: 11.74, from: 1.3, to: 1.3 },     // seco
  { t0: 11.74, t1: 13.1, from: 1.12, to: 1.22 },
  { t0: 14.7, t1: 15.4, from: 1.0, to: 1.0 },
  { t0: 15.4, t1: 16.66, from: 1.3, to: 1.36 },
  { t0: 19.033, t1: 19.9, from: 1.0, to: 1.0 },
  { t0: 19.9, t1: 20.867, from: 1.34, to: 1.34 },  // seco em "ASSERTIVO"
  { t0: 20.867, t1: 22.2, from: 1.0, to: 1.0 },
  { t0: 22.2, t1: 23.94, from: 1.3, to: 1.3 },
  { t0: 23.94, t1: 27.02, from: 1.0, to: 1.14 },   // continuidade
  { t0: 27.02, t1: 29.9, from: 1.28, to: 1.38 },
  { t0: 30.833, t1: 32.76, from: 1.0, to: 1.05 },
  { t0: 32.76, t1: 33.9, from: 1.3, to: 1.3 },     // seco em "O LOIRO"
  { t0: 33.9, t1: 36.867, from: 1.0, to: 1.12 },
  { t0: 36.867, t1: 37.96, from: 1.0, to: 1.0 },
  { t0: 37.96, t1: 38.6, from: 1.28, to: 1.28 },
  { t0: 38.6, t1: 43.033, from: 1.0, to: 1.16 },   // entrada pela porta: continuidade
  { t0: 45.967, t1: 46.86, from: 1.0, to: 1.0 },
  { t0: 46.86, t1: 48.68, from: 1.25, to: 1.3 },
  { t0: 48.68, t1: 50.2, from: 1.0, to: 1.0 },
  { t0: 50.2, t1: 51.82, from: 1.0, to: 1.1 },
  { t0: 55.333, t1: 55.94, from: 1.0, to: 1.0 },
  { t0: 55.94, t1: 57.46, from: 1.3, to: 1.3 },
  { t0: 57.46, t1: 58.567, from: 1.0, to: 1.06 },
  { t0: 58.567, t1: 59.9, from: 1.0, to: 1.08 },
  { t0: 59.9, t1: 61.36, from: 1.3, to: 1.3 },
  { t0: 61.36, t1: DUR, from: 1.0, to: 1.06 },
];

export const CAPS: Cap[] = [
  { t0: 5.3, t1: 6.08, text: "e diante disso" },
  { t0: 6.08, t1: 6.5, text: "eu quero trazer" },
  { t0: 7.42, t1: 8.0, text: "sabe quando você" },
  { t0: 8.0, t1: 8.5, text: "faz aquela" },
  { t0: 9.14, t1: 9.46, text: "na sua" },
  { t0: 14.66, t1: 15.38, text: "quando você tem" },
  { t0: 19.02, t1: 19.88, text: "é muito mais" },
  { t0: 20.88, t1: 21.5, text: "afinal" },
  { t0: 21.5, t1: 22.18, text: "nós podemos sim" },
  { t0: 23.92, t1: 24.7, text: "mas você ter" },
  { t0: 25.36, t1: 26.98, text: "ao qual te direcionará" },
  { t0: 27.0, t1: 28.74, text: "referente às mudanças" },
  { t0: 28.76, t1: 29.9, text: "aquelas alterações" },
  { t0: 30.84, t1: 31.54, text: "aliás" },
  { t0: 31.54, t1: 32.74, text: "e quem fez" },
  { t0: 34.08, t1: 34.9, text: "e se a virgínia" },
  { t0: 36.7, t1: 37.94, text: "você deixa a opinião" },
  { t0: 38.6, t1: 39.44, text: "olha" },
  { t0: 39.44, t1: 40.46, text: "deixa eu te contar, viu?" },
  { t0: 40.46, t1: 41.7, text: "a virgínia não faz" },
  { t0: 45.97, t1: 46.84, text: "se você ainda não fez" },
  { t0: 47.7, t1: 48.66, text: "da sua empresa" },
  { t0: 50.2, t1: 51.02, text: "e como dito" },
  { t0: 55.34, t1: 55.92, text: "realize o" },
  { t0: 57.44, t1: 58.44, text: "da sua empresa" },
  { t0: 58.57, t1: 59.9, text: "você não sabe como?" },
  { t0: 61.34, t1: DUR, text: "que eu vou te ajudar" },
];

export const HLS: HL[] = [
  { t0: 0.0, t1: 1.5, mode: "stair", lines: [{ text: "VIRGÍNIA", t: 0.02 }, { text: "FONSECA", t: 0.86 }] },
  { t0: 6.5, t1: 7.367, lines: [{ text: "UMA REFLEXÃO", t: 6.5 }] },
  { t0: 8.52, t1: 9.14, lines: [{ text: "MUDANÇA", t: 8.54 }] },
  { t0: 9.16, t1: 11.7, mode: "stair", lines: [{ text: "EMPRESA", t: 9.46 }, { text: "CAMPANHA", t: 10.34 }] },
  { t0: 11.7, t1: 13.1, side: "R", mode: "stack", lines: [{ text: "IDENTIDADE", t: 11.84 }, { text: "VISUAL", t: 12.34 }] },
  { t0: 15.4, t1: 16.66, mode: "stack", lines: [{ text: "UM PROFISSIONAL", t: 15.4 }, { text: "DE MARKETING", t: 15.92 }] },
  { t0: 19.9, t1: 20.867, lines: [{ text: "ASSERTIVO", t: 19.9 }] },
  { t0: 22.2, t1: 23.92, side: "R", mode: "stack", lines: [{ text: "DIVIDIR", t: 22.2 }, { text: "AS OPINIÕES", t: 22.78 }] },
  { t0: 24.7, t1: 25.36, lines: [{ text: "UM PROFISSIONAL", t: 24.72 }] },
  { t0: 32.76, t1: 33.9, mode: "stack", lines: [{ text: "O LOIRO", t: 32.76 }, { text: "VIRGÍNIA?", t: 33.42 }] },
  { t0: 34.9, t1: 36.7, lines: [{ text: "ACERTOU", t: 34.92 }] },
  { t0: 35.66, t1: 36.7, side: "R", lines: [{ text: "OU ERROU?", t: 35.68 }] },
  { t0: 37.94, t1: 38.6, lines: [{ text: "NOS COMENTÁRIOS", t: 37.96 }] },
  { t0: 41.7, t1: 43.033, side: "R", mode: "stair", lines: [{ text: "NADA SEM", t: 41.72 }, { text: "PLANEJAMENTO", t: 42.2 }] },
  { t0: 46.84, t1: 47.7, lines: [{ text: "O PLANEJAMENTO", t: 46.86 }] },
  { t0: 48.66, t1: 50.2, side: "R", lines: [{ text: "TÁ ATRASADO", t: 48.68 }] },
  { t0: 51.02, t1: 51.82, lines: [{ text: "VIRGÍNIA", t: 51.04 }] },
  { t0: 55.92, t1: 57.44, mode: "stair", lines: [{ text: "PLANEJAMENTO", t: 55.94 }, { text: "DE 2027", t: 56.6 }] },
  { t0: 59.9, t1: 61.34, mode: "stair", lines: [{ text: "COMENTE AQUI", t: 59.92 }, { text: "PLANEJAMENTO", t: 60.46 }] },
];

export const FULLS: Full[] = [
  { t0: 13.1, t1: 14.7, lines: [{ text: "E DIVIDE", t: 13.1 }, { text: "OPINIÕES?", t: 13.88 }] },
  { t0: 29.9, t1: 30.833, lines: [{ text: "FAZ TODA", t: 29.9 }, { text: "A DIFERENÇA", t: 30.3 }] },
  { t0: 43.033, t1: 45.967, lines: [{ text: "2027", t: 43.34 }, { text: "TÁ BATENDO", t: 44.3 }, { text: "NA PORTA", t: 45.12 }] },
];

export const CARDS: Card[] = [
  // tela dividida do início: antes x agora da Virgínia
  { t0: 1.5, t1: 5.233, layout: "split", tags: true, shutter: [1.52, 2.28],
    labels: [{ text: "MUDOU SEU CABELO", t: 1.5 }, { text: "NOS ÚLTIMOS DIAS", t: 2.66 }, { text: "E DIVIDIU OPINIÕES", t: 3.72 }] },
  { t0: 16.66, t1: 19.033, layout: "single", img: "agora.jpg", shutter: [16.66],
    labels: [{ text: "NÃO QUE A VIRGÍNIA", t: 16.66 }, { text: "NÃO TENHA", t: 17.42 }, { text: "OBVIAMENTE", t: 18.16 }] },
  { t0: 51.82, t1: 55.333, layout: "split", tags: true, shutter: [51.84],
    labels: [{ text: "TODAS AS MUDANÇAS", t: 51.82 }, { text: "TODOS OS LANÇAMENTOS", t: 52.82 }, { text: "SÃO PLANEJADOS", t: 53.88 }] },
];
