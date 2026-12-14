// Roteiro visual (tempos em segundos na linha do tempo do decupado) — v3
// Gramática (estilo-carol): ver MANUAL.md da skill.
//  cap   = legenda pequena branca minúscula, FIXA na composição ao lado do rosto
//  hl    = destaque BRANCO em CAIXA ALTA (Creato Medium), fixo; linhas entram palavra a palavra (stack / stair)
//  ig    = destaque "estilo Ingrid" (Creato ExtraBold + Garamond Bold Italic, linhas coladas, sombra 3D) abaixo dela
//  split = tela dividida: foto(s) em cima, quem fala embaixo, rótulo branco na emenda
//  trans = troca de take: entrada rápida (escala + desfoque) com whoosh
//  zoom  = suave: punch seco ~1.15 e empurrão lento 1.0→1.06; o texto vive dentro da camada do zoom
//  SEM telas cheias com escrita e SEM cards (a cliente não usa no perfil dela)

export const FPS = 30;
export const END = 63.07; // fim da fala
export const DUR = 64.4;   // fim do vídeo: respiro REAL do take (sem congelar)
export const TAIL = +(DUR - END).toFixed(3);

export type Side = "L" | "R";
export type Cap = { t0: number; t1: number; text: string; side?: Side };
export type HL = { t0: number; t1: number; lines: { text: string; t: number }[]; mode?: "stack" | "stair"; side?: Side };
export type IG = { t0: number; t1: number; lines: { text: string; t: number; f: "C" | "G" }[] };
export type Split = { t0: number; t1: number; imgs: { src: string; t: number; tag?: string }[]; labels: { text: string; t: number }[] };
export type Z = { t0: number; t1: number; from: number; to: number };

export const SEGS: { o0: number; o1: number; face: [number, number, number, number] }[] = [
  { o0: 0, o1: 5.4, face: [434, 518, 224, 224] },
  { o0: 5.4, o1: 13.267, face: [474, 788, 148, 148] },
  { o0: 13.267, o1: 21.333, face: [458, 868, 162, 162] },
  { o0: 21.333, o1: 30.433, face: [486, 808, 164, 164] },
  { o0: 30.433, o1: 31.533, face: [505, 801, 168, 168] },
  { o0: 31.533, o1: 35.033, face: [450, 612, 190, 190] },
  { o0: 35.033, o1: 36.7, face: [438, 638, 171, 171] },
  { o0: 36.7, o1: 37.467, face: [422, 645, 212, 212] },
  { o0: 37.467, o1: 39.267, face: [518, 732, 222, 222] },
  { o0: 39.267, o1: 45.267, face: [486, 719, 138, 138] },
  { o0: 45.267, o1: 46.8, face: [480, 642, 170, 170] },
  { o0: 46.8, o1: 51.1, face: [544, 628, 167, 167] },
  { o0: 51.1, o1: 56.267, face: [532, 670, 161, 161] },
  { o0: 56.267, o1: 59.567, face: [526, 719, 144, 144] },
  { o0: 59.567, o1: 60.9, face: [526, 728, 136, 136] },
  { o0: 60.9, o1: 64.433, face: [510, 674, 174, 174] },
];

// trocas de take (arquivo diferente): transição + whoosh
export const TRANS: number[] = [5.4, 31.533, 35.033, 39.267];

export const ZOOM: Z[] = [
  { t0: 0, t1: 1.7, from: 1.0, to: 1.06 },
  { t0: 5.4, t1: 6.65, from: 1.0, to: 1.0 },
  { t0: 6.65, t1: 7.4, from: 1.15, to: 1.15 },
  { t0: 7.4, t1: 9.65, from: 1.0, to: 1.04 },
  { t0: 9.65, t1: 11.49, from: 1.15, to: 1.17 },
  { t0: 11.49, t1: 13.267, from: 1.0, to: 1.05 },
  { t0: 13.267, t1: 14.85, from: 1.0, to: 1.05 },
  { t0: 14.85, t1: 15.71, from: 1.0, to: 1.0 },
  { t0: 15.71, t1: 16.75, from: 1.15, to: 1.17 },
  { t0: 16.75, t1: 19.4, from: 1.0, to: 1.05 },
  { t0: 19.4, t1: 21.333, from: 1.1, to: 1.13 },
  { t0: 21.333, t1: 22.69, from: 1.0, to: 1.0 },
  { t0: 22.69, t1: 24.41, from: 1.15, to: 1.15 },
  { t0: 24.41, t1: 27.51, from: 1.0, to: 1.07 },
  { t0: 27.51, t1: 30.433, from: 1.1, to: 1.15 },
  { t0: 30.433, t1: 31.533, from: 1.0, to: 1.04 },
  { t0: 31.533, t1: 33.47, from: 1.0, to: 1.04 },
  { t0: 35.033, t1: 36.7, from: 1.0, to: 1.06 },
  { t0: 36.7, t1: 38.44, from: 1.0, to: 1.0 },
  { t0: 38.44, t1: 39.267, from: 1.15, to: 1.15 },
  { t0: 39.267, t1: 43.73, from: 1.0, to: 1.08 },
  { t0: 43.73, t1: 45.267, from: 1.0, to: 1.04 },
  { t0: 45.267, t1: 46.8, from: 1.08, to: 1.1 },
  { t0: 46.8, t1: 47.79, from: 1.0, to: 1.0 },
  { t0: 47.79, t1: 49.51, from: 1.14, to: 1.16 },
  { t0: 49.51, t1: 51.1, from: 1.0, to: 1.0 },
  { t0: 51.1, t1: 53.9, from: 1.0, to: 1.05 },
  { t0: 53.9, t1: 56.267, from: 1.04, to: 1.08 },
  { t0: 56.267, t1: 56.88, from: 1.0, to: 1.0 },
  { t0: 56.88, t1: 58.5, from: 1.15, to: 1.15 },
  { t0: 58.5, t1: 59.567, from: 1.0, to: 1.04 },
  { t0: 59.567, t1: 60.9, from: 1.0, to: 1.05 },
  { t0: 60.9, t1: 62.43, from: 1.15, to: 1.15 },
  { t0: 62.43, t1: DUR + 1, from: 1.0, to: 1.04 },
];

export const CAPS: Cap[] = [
  { t0: 5.45, t1: 6.15, text: "e diante disso" },
  { t0: 6.15, t1: 6.65, text: "eu quero trazer" },
  { t0: 7.59, t1: 8.19, text: "sabe quando você" },
  { t0: 8.19, t1: 8.71, text: "faz aquela" },
  { t0: 9.31, t1: 9.65, text: "na sua" },
  { t0: 14.89, t1: 15.71, text: "quando você tem" },
  { t0: 16.75, t1: 17.53, text: "não que a virgínia" },
  { t0: 17.53, t1: 19.3, text: "não tenha, obviamente" },
  { t0: 21.39, t1: 22.03, text: "afinal" },
  { t0: 22.03, t1: 22.69, text: "nós podemos sim" },
  { t0: 24.41, t1: 25.21, text: "mas você ter" },
  { t0: 25.87, t1: 27.51, text: "ao qual te direcionará" },
  { t0: 27.51, t1: 29.25, text: "referente às mudanças" },
  { t0: 29.25, t1: 30.433, text: "aquelas alterações" },
  { t0: 31.56, t1: 32.29, text: "aliás" },
  { t0: 32.29, t1: 33.47, text: "e quem fez" },
  { t0: 35.06, t1: 35.78, text: "e se a virgínia" },
  { t0: 37.49, t1: 38.44, text: "você deixa a opinião" },
  { t0: 39.45, t1: 40.13, text: "olha" },
  { t0: 40.13, t1: 41.23, text: "deixa eu te contar, viu?" },
  { t0: 41.23, t1: 42.37, text: "a virgínia não faz" },
  { t0: 46.82, t1: 47.79, text: "se você ainda não fez" },
  { t0: 48.55, t1: 49.77, text: "da sua empresa" },
  { t0: 51.13, t1: 51.95, text: "e como dito" },
  { t0: 52.73, t1: 53.9, text: "todas as mudanças" },
  { t0: 56.29, t1: 56.88, text: "realize o" },
  { t0: 58.5, t1: 59.567, text: "da sua empresa" },
  { t0: 59.6, t1: 60.9, text: "você não sabe como?" },
  { t0: 62.43, t1: 63.5, text: "que eu vou te ajudar" },
];

export const HLS: HL[] = [
  { t0: 0.0, t1: 1.7, mode: "stair", lines: [{ text: "VIRGÍNIA", t: 0.18 }, { text: "FONSECA", t: 1.0 }] },
  { t0: 6.65, t1: 7.4, lines: [{ text: "UMA REFLEXÃO", t: 6.65 }] },
  { t0: 8.71, t1: 9.31, lines: [{ text: "MUDANÇA", t: 8.71 }] },
  { t0: 9.65, t1: 11.49, mode: "stair", lines: [{ text: "EMPRESA", t: 9.65 }, { text: "CAMPANHA", t: 10.51 }] },
  { t0: 11.49, t1: 13.267, side: "R", mode: "stack", lines: [{ text: "IDENTIDADE", t: 12.01 }, { text: "VISUAL", t: 12.5 }] },
  { t0: 15.71, t1: 16.75, mode: "stack", lines: [{ text: "UM PROFISSIONAL", t: 15.69 }, { text: "DE MARKETING", t: 16.1 }] },
  { t0: 22.69, t1: 24.41, side: "R", mode: "stack", lines: [{ text: "DIVIDIR", t: 22.69 }, { text: "AS OPINIÕES", t: 23.27 }] },
  { t0: 25.21, t1: 25.87, lines: [{ text: "UM PROFISSIONAL", t: 25.21 }] },
  { t0: 35.78, t1: 37.3, lines: [{ text: "ACERTOU", t: 35.78 }] },
  { t0: 36.54, t1: 37.3, side: "R", lines: [{ text: "OU ERROU?", t: 36.54 }] },
  { t0: 38.44, t1: 39.267, lines: [{ text: "NOS COMENTÁRIOS", t: 38.56 }] },
  { t0: 42.37, t1: 43.73, side: "R", mode: "stack", lines: [{ text: "NADA SEM", t: 42.37 }, { text: "PLANEJAMENTO", t: 42.85 }] },
  { t0: 47.79, t1: 48.55, lines: [{ text: "O PLANEJAMENTO", t: 47.69 }] },
  { t0: 49.77, t1: 51.1, side: "R", lines: [{ text: "TÁ ATRASADO", t: 49.77 }] },
  { t0: 51.95, t1: 52.73, lines: [{ text: "VIRGÍNIA", t: 51.95 }] },
  { t0: 56.88, t1: 58.5, mode: "stair", lines: [{ text: "PLANEJAMENTO", t: 56.88 }, { text: "DE 2027", t: 57.54 }] },
  { t0: 60.9, t1: 62.43, mode: "stack", lines: [{ text: "COMENTE AQUI", t: 60.92 }, { text: "PLANEJAMENTO", t: 61.55 }] },
];

// destaque estilo Ingrid (abaixo dela), em alguns momentos no lugar do destaque branco
export const IGS: IG[] = [
  { t0: 13.25, t1: 14.85, lines: [{ text: "E divide", t: 13.25, f: "C" }, { text: "opiniões?", t: 14.0, f: "G" }] },
  { t0: 19.37, t1: 21.3, lines: [{ text: "É muito mais", t: 19.37, f: "C" }, { text: "assertivo", t: 20.25, f: "G" }] },
  { t0: 30.42, t1: 31.533, lines: [{ text: "Faz toda", t: 30.42, f: "C" }, { text: "a diferença", t: 30.83, f: "G" }] },
  { t0: 43.97, t1: 46.8, lines: [{ text: "2027", t: 43.97, f: "C" }, { text: "tá batendo na porta", t: 44.93, f: "G" }] },
  { t0: 53.87, t1: 56.267, lines: [{ text: "Todos os lançamentos", t: 53.87, f: "C" }, { text: "são planejados", t: 54.73, f: "G" }] },
];

// tela dividida: em cima a(s) foto(s) da Virgínia, embaixo quem está falando
export const SPLITS: Split[] = [
  { t0: 1.7, t1: 5.4, imgs: [{ src: "antes_hd.jpg", t: 1.7, tag: "ANTES" }, { src: "agora_hd.jpg", t: 1.84, tag: "AGORA" }],
    labels: [{ text: "MUDOU SEU CABELO", t: 1.7 }, { text: "NOS ÚLTIMOS DIAS", t: 2.82 }, { text: "E DIVIDIU OPINIÕES", t: 3.86 }] },
  { t0: 33.47, t1: 35.033, imgs: [{ src: "loiro_atual.jpg", t: 33.47 }],
    labels: [{ text: "O LOIRO", t: 33.47 }, { text: "O LOIRO VIRGÍNIA?", t: 34.13 }] },
];
