// Roteiro visual (tempos em segundos na linha do tempo do decupado) — v2
// Gramática (estilo-carol): ver MANUAL.md da skill.
//  cap  = legenda pequena branca minúscula, FIXA na composição ao lado do rosto
//  hl   = destaque BRANCO em CAIXA ALTA, fixo; linhas entram palavra a palavra (stack / stair)
//  full = tela branca com palavras vermelhas empilhadas
//  card = tela branca com foto(s) + rótulo vermelho (tela dividida ANTES × AGORA)
//  zoom = suave: punch seco ~1.15 e empurrão lento 1.0→1.06; o texto vive dentro da camada do zoom

export const FPS = 30;
export const END = 62.1; // fim da fala
export const TAIL = 1.0; // respiro final
export const DUR = END + TAIL;

export type Side = "L" | "R";
export type Cap = { t0: number; t1: number; text: string; side?: Side };
export type HL = { t0: number; t1: number; lines: { text: string; t: number }[]; mode?: "stack" | "stair"; side?: Side };
export type Full = { t0: number; t1: number; lines: { text: string; t: number }[] };
export type Card = { t0: number; t1: number; layout: "split" | "single"; img?: string; labels: { text: string; t: number }[]; tags?: boolean; shutter: number[] };
export type Z = { t0: number; t1: number; from: number; to: number };

export const SEGS: { o0: number; o1: number; face: [number, number, number, number] }[] = [
  { o0: 0, o1: 5.233, face: [440, 524, 222, 222] },
  { o0: 5.233, o1: 7.367, face: [480, 787, 122, 122] },
  { o0: 7.367, o1: 13.1, face: [461, 795, 153, 153] },
  { o0: 13.1, o1: 14.7, face: [426, 897, 166, 166] },
  { o0: 14.7, o1: 21.167, face: [466, 866, 164, 164] },
  { o0: 21.167, o1: 30.2, face: [486, 810, 166, 166] },
  { o0: 30.2, o1: 31.133, face: [504, 796, 168, 168] },
  { o0: 31.133, o1: 34.467, face: [452, 604, 186, 186] },
  { o0: 34.467, o1: 36.033, face: [437, 636, 170, 170] },
  { o0: 36.033, o1: 36.733, face: [427, 587, 206, 206] },
  { o0: 36.733, o1: 38.467, face: [533, 729, 219, 219] },
  { o0: 38.467, o1: 42.9, face: [480, 750, 134, 134] },
  { o0: 42.9, o1: 44.467, face: [484, 652, 166, 166] },
  { o0: 44.467, o1: 45.833, face: [482, 642, 172, 172] },
  { o0: 45.833, o1: 50.067, face: [545, 629, 168, 168] },
  { o0: 50.067, o1: 55.2, face: [534, 670, 161, 161] },
  { o0: 55.2, o1: 58.433, face: [526, 720, 148, 148] },
  { o0: 58.433, o1: 59.767, face: [522, 726, 138, 138] },
  { o0: 59.767, o1: 62.1, face: [505, 669, 174, 174] },
];

export const ZOOM: Z[] = [
  { t0: 0, t1: 1.5, from: 1.0, to: 1.06 },
  { t0: 5.233, t1: 6.48, from: 1.0, to: 1.0 },
  { t0: 6.48, t1: 7.367, from: 1.15, to: 1.15 },
  { t0: 7.367, t1: 9.46, from: 1.0, to: 1.04 },
  { t0: 9.46, t1: 11.7, from: 1.15, to: 1.17 },
  { t0: 11.7, t1: 13.1, from: 1.0, to: 1.05 },
  { t0: 14.7, t1: 15.44, from: 1.0, to: 1.0 },
  { t0: 15.44, t1: 16.7, from: 1.15, to: 1.17 },
  { t0: 19.2, t1: 20.12, from: 1.0, to: 1.0 },
  { t0: 20.12, t1: 21.167, from: 1.16, to: 1.16 },
  { t0: 21.167, t1: 22.48, from: 1.0, to: 1.0 },
  { t0: 22.48, t1: 24.2, from: 1.15, to: 1.15 },
  { t0: 24.2, t1: 27.3, from: 1.0, to: 1.07 },
  { t0: 27.3, t1: 30.2, from: 1.1, to: 1.15 },
  { t0: 31.133, t1: 33.04, from: 1.0, to: 1.04 },
  { t0: 33.04, t1: 34.467, from: 1.15, to: 1.15 },
  { t0: 34.467, t1: 36.733, from: 1.0, to: 1.06 },
  { t0: 36.733, t1: 37.82, from: 1.0, to: 1.0 },
  { t0: 37.82, t1: 38.467, from: 1.15, to: 1.15 },
  { t0: 38.467, t1: 42.9, from: 1.0, to: 1.08 },
  { t0: 45.833, t1: 46.74, from: 1.0, to: 1.0 },
  { t0: 46.74, t1: 48.54, from: 1.14, to: 1.16 },
  { t0: 48.54, t1: 50.067, from: 1.0, to: 1.0 },
  { t0: 50.067, t1: 51.5, from: 1.0, to: 1.05 },
  { t0: 55.2, t1: 55.8, from: 1.0, to: 1.0 },
  { t0: 55.8, t1: 57.3, from: 1.15, to: 1.15 },
  { t0: 57.3, t1: 58.433, from: 1.0, to: 1.04 },
  { t0: 58.433, t1: 59.767, from: 1.0, to: 1.05 },
  { t0: 59.767, t1: 61.2, from: 1.15, to: 1.15 },
  { t0: 61.2, t1: DUR, from: 1.0, to: 1.04 },
];

export const CAPS: Cap[] = [
  { t0: 5.3, t1: 6.06, text: "e diante disso" },
  { t0: 6.06, t1: 6.48, text: "eu quero trazer" },
  { t0: 7.42, t1: 8.0, text: "sabe quando você" },
  { t0: 8.0, t1: 8.54, text: "faz aquela" },
  { t0: 9.14, t1: 9.46, text: "na sua" },
  { t0: 14.7, t1: 15.44, text: "quando você tem" },
  { t0: 19.2, t1: 20.12, text: "é muito mais" },
  { t0: 21.167, t1: 21.8, text: "afinal" },
  { t0: 21.8, t1: 22.48, text: "nós podemos sim" },
  { t0: 24.2, t1: 25.0, text: "mas você ter" },
  { t0: 25.66, t1: 27.3, text: "ao qual te direcionará" },
  { t0: 27.3, t1: 29.06, text: "referente às mudanças" },
  { t0: 29.06, t1: 30.2, text: "aquelas alterações" },
  { t0: 31.133, t1: 31.86, text: "aliás" },
  { t0: 31.86, t1: 33.04, text: "e quem fez" },
  { t0: 34.467, t1: 35.14, text: "e se a virgínia" },
  { t0: 36.733, t1: 37.82, text: "você deixa a opinião" },
  { t0: 38.467, t1: 39.3, text: "olha" },
  { t0: 39.3, t1: 40.44, text: "deixa eu te contar, viu?" },
  { t0: 40.44, t1: 41.56, text: "a virgínia não faz" },
  { t0: 45.833, t1: 46.74, text: "se você ainda não fez" },
  { t0: 47.56, t1: 48.54, text: "da sua empresa" },
  { t0: 50.067, t1: 50.88, text: "e como dito" },
  { t0: 55.2, t1: 55.8, text: "realize o" },
  { t0: 57.3, t1: 58.433, text: "da sua empresa" },
  { t0: 58.433, t1: 59.767, text: "você não sabe como?" },
  { t0: 61.2, t1: DUR, text: "que eu vou te ajudar" },
];

export const HLS: HL[] = [
  { t0: 0.0, t1: 1.5, mode: "stair", lines: [{ text: "VIRGÍNIA", t: 0.02 }, { text: "FONSECA", t: 0.86 }] },
  { t0: 6.48, t1: 7.367, lines: [{ text: "UMA REFLEXÃO", t: 6.48 }] },
  { t0: 8.54, t1: 9.14, lines: [{ text: "MUDANÇA", t: 8.56 }] },
  { t0: 9.46, t1: 11.7, mode: "stair", lines: [{ text: "EMPRESA", t: 9.46 }, { text: "CAMPANHA", t: 10.32 }] },
  { t0: 11.7, t1: 13.1, side: "R", mode: "stack", lines: [{ text: "IDENTIDADE", t: 11.84 }, { text: "VISUAL", t: 12.34 }] },
  { t0: 15.44, t1: 16.7, mode: "stack", lines: [{ text: "UM PROFISSIONAL", t: 15.46 }, { text: "DE MARKETING", t: 15.96 }] },
  { t0: 20.12, t1: 21.167, lines: [{ text: "ASSERTIVO", t: 20.12 }] },
  { t0: 22.48, t1: 24.2, side: "R", mode: "stack", lines: [{ text: "DIVIDIR", t: 22.48 }, { text: "AS OPINIÕES", t: 23.06 }] },
  { t0: 25.0, t1: 25.66, lines: [{ text: "UM PROFISSIONAL", t: 25.02 }] },
  { t0: 33.04, t1: 34.467, mode: "stack", lines: [{ text: "O LOIRO", t: 33.06 }, { text: "VIRGÍNIA?", t: 33.72 }] },
  { t0: 35.14, t1: 36.733, lines: [{ text: "ACERTOU", t: 35.16 }] },
  { t0: 36.033, t1: 36.733, side: "R", lines: [{ text: "OU ERROU?", t: 36.04 }] },
  { t0: 37.82, t1: 38.467, lines: [{ text: "NOS COMENTÁRIOS", t: 37.84 }] },
  { t0: 41.56, t1: 42.9, side: "R", mode: "stack", lines: [{ text: "NADA SEM", t: 41.58 }, { text: "PLANEJAMENTO", t: 42.06 }] },
  { t0: 46.74, t1: 47.56, lines: [{ text: "O PLANEJAMENTO", t: 46.74 }] },
  { t0: 48.54, t1: 50.067, side: "R", lines: [{ text: "TÁ ATRASADO", t: 48.56 }] },
  { t0: 50.88, t1: 51.5, lines: [{ text: "VIRGÍNIA", t: 50.9 }] },
  { t0: 55.8, t1: 57.3, mode: "stair", lines: [{ text: "PLANEJAMENTO", t: 55.82 }, { text: "DE 2027", t: 56.46 }] },
  { t0: 59.767, t1: 61.2, mode: "stack", lines: [{ text: "COMENTE AQUI", t: 59.77 }, { text: "PLANEJAMENTO", t: 60.34 }] },
];

export const FULLS: Full[] = [
  { t0: 13.1, t1: 14.7, lines: [{ text: "E DIVIDE", t: 13.1 }, { text: "OPINIÕES?", t: 13.88 }] },
  { t0: 30.2, t1: 31.133, lines: [{ text: "FAZ TODA", t: 30.2 }, { text: "A DIFERENÇA", t: 30.6 }] },
  { t0: 42.9, t1: 45.833, lines: [{ text: "2027", t: 43.2 }, { text: "TÁ BATENDO", t: 44.16 }, { text: "NA PORTA", t: 44.98 }] },
];

export const CARDS: Card[] = [
  { t0: 1.5, t1: 5.233, layout: "split", tags: true, shutter: [1.52, 2.28],
    labels: [{ text: "MUDOU SEU CABELO", t: 1.5 }, { text: "NOS ÚLTIMOS DIAS", t: 2.66 }, { text: "E DIVIDIU OPINIÕES", t: 3.72 }] },
  { t0: 16.7, t1: 19.2, layout: "single", img: "agora.jpg", shutter: [16.7],
    labels: [{ text: "NÃO QUE A VIRGÍNIA", t: 16.7 }, { text: "NÃO TENHA", t: 17.46 }, { text: "OBVIAMENTE", t: 18.2 }] },
  { t0: 51.5, t1: 55.2, layout: "split", tags: true, shutter: [51.52],
    labels: [{ text: "TODAS AS MUDANÇAS", t: 51.5 }, { text: "TODOS OS LANÇAMENTOS", t: 52.82 }, { text: "SÃO PLANEJADOS", t: 53.72 }] },
];
