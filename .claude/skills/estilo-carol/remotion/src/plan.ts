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
export const END = 63.136; // fim da fala
export const DUR = 64.45;   // fim do vídeo: respiro REAL do take (sem congelar)
export const TAIL = +(DUR - END).toFixed(3);

export type Side = "L" | "R";
export type Cap = { t0: number; t1: number; text: string; side?: Side };
export type HL = { t0: number; t1: number; lines: { text: string; t: number }[]; mode?: "stack" | "stair"; side?: Side };
export type IG = { t0: number; t1: number; lines: { text: string; t: number; f: "C" | "G" }[] };
export type Split = { t0: number; t1: number; imgs: { src: string; t: number; tag?: string }[]; labels: { text: string; t: number }[] };
export type Z = { t0: number; t1: number; from: number; to: number };

export const SEGS: { o0: number; o1: number; face: [number, number, number, number] }[] = [
{ o0: 0, o1: 5.033, face: [438, 518, 220, 220] },
  { o0: 5.033, o1: 12.9, face: [472, 788, 149, 149] },
  { o0: 12.9, o1: 20.967, face: [449, 870, 162, 162] },
  { o0: 20.967, o1: 30.067, face: [487, 812, 166, 166] },
  { o0: 30.067, o1: 31.167, face: [500, 798, 166, 166] },
  { o0: 31.167, o1: 34.667, face: [451, 660, 175, 175] },
  { o0: 34.667, o1: 36.333, face: [433, 630, 172, 172] },
  { o0: 36.333, o1: 37.1, face: [422, 616, 218, 218] },
  { o0: 37.1, o1: 39.333, face: [504, 708, 222, 222] },
  { o0: 39.333, o1: 45.333, face: [486, 748, 136, 136] },
  { o0: 45.333, o1: 46.867, face: [480, 642, 174, 174] },
  { o0: 46.867, o1: 51.167, face: [550, 630, 168, 168] },
  { o0: 51.167, o1: 56.333, face: [532, 670, 158, 158] },
  { o0: 56.333, o1: 59.633, face: [526, 712, 146, 146] },
  { o0: 59.633, o1: 60.967, face: [524, 726, 136, 136] },
  { o0: 60.967, o1: 64.5, face: [512, 681, 167, 167] },
];

// trocas de take (arquivo diferente): transição + whoosh
export const TRANS: number[] = [5.033, 31.167, 34.667, 39.333];

export const ZOOM: Z[] = [
  { t0: 0, t1: 1.333, from: 1.0, to: 1.06 },
  { t0: 5.033, t1: 6.283, from: 1.0, to: 1.0 },
  { t0: 6.283, t1: 7.033, from: 1.15, to: 1.15 },
  { t0: 7.033, t1: 9.283, from: 1.0, to: 1.04 },
  { t0: 9.283, t1: 11.123, from: 1.15, to: 1.17 },
  { t0: 11.123, t1: 11.643, from: 1.0, to: 1.0 },
  { t0: 11.643, t1: 12.9, from: 1.2, to: 1.22 },
  { t0: 12.9, t1: 14.483, from: 1.0, to: 1.05 },
  { t0: 14.483, t1: 15.343, from: 1.0, to: 1.0 },
  { t0: 15.343, t1: 16.383, from: 1.15, to: 1.17 },
  { t0: 16.383, t1: 19.033, from: 1.0, to: 1.05 },
  { t0: 19.033, t1: 20.966, from: 1.1, to: 1.13 },
  { t0: 20.966, t1: 22.323, from: 1.0, to: 1.0 },
  { t0: 22.323, t1: 24.043, from: 1.15, to: 1.15 },
  { t0: 24.043, t1: 27.143, from: 1.0, to: 1.07 },
  { t0: 27.143, t1: 30.066, from: 1.1, to: 1.15 },
  { t0: 30.066, t1: 31.166, from: 1.0, to: 1.04 },
  { t0: 31.166, t1: 33.103, from: 1.0, to: 1.04 },
  { t0: 34.666, t1: 36.333, from: 1.0, to: 1.06 },
  { t0: 36.333, t1: 38.073, from: 1.0, to: 1.0 },
  { t0: 38.073, t1: 39.333, from: 1.15, to: 1.15 },
  { t0: 39.333, t1: 43.796, from: 1.0, to: 1.08 },
  { t0: 43.796, t1: 45.333, from: 1.0, to: 1.04 },
  { t0: 45.333, t1: 46.866, from: 1.08, to: 1.1 },
  { t0: 46.866, t1: 47.856, from: 1.0, to: 1.0 },
  { t0: 47.856, t1: 49.576, from: 1.14, to: 1.16 },
  { t0: 49.576, t1: 51.166, from: 1.0, to: 1.0 },
  { t0: 51.166, t1: 53.966, from: 1.0, to: 1.05 },
  { t0: 53.966, t1: 56.333, from: 1.04, to: 1.08 },
  { t0: 56.333, t1: 56.946, from: 1.0, to: 1.0 },
  { t0: 56.946, t1: 58.566, from: 1.15, to: 1.15 },
  { t0: 58.566, t1: 59.633, from: 1.0, to: 1.04 },
  { t0: 59.633, t1: 60.966, from: 1.0, to: 1.05 },
  { t0: 60.966, t1: 62.496, from: 1.15, to: 1.15 },
  { t0: 62.496, t1: DUR + 1, from: 1.0, to: 1.04 },
];

export const CAPS: Cap[] = [
  { t0: 5.083, t1: 5.783, text: "e diante disso" },
  { t0: 5.783, t1: 6.283, text: "eu quero trazer" },
  { t0: 7.223, t1: 7.823, text: "sabe quando você" },
  { t0: 7.823, t1: 8.343, text: "faz aquela" },
  { t0: 8.943, t1: 9.283, text: "na sua" },
  { t0: 14.523, t1: 15.343, text: "quando você tem" },
  { t0: 16.383, t1: 17.163, text: "não que a virgínia" },
  { t0: 17.163, t1: 18.933, text: "não tenha, obviamente" },
  { t0: 21.023, t1: 21.663, text: "afinal" },
  { t0: 21.663, t1: 22.323, text: "nós podemos sim" },
  { t0: 24.043, t1: 24.843, text: "mas você ter" },
  { t0: 25.503, t1: 27.143, text: "ao qual te direcionará" },
  { t0: 27.143, t1: 28.883, text: "referente às mudanças" },
  { t0: 28.883, t1: 30.066, text: "aquelas alterações" },
  { t0: 31.193, t1: 31.923, text: "aliás" },
  { t0: 31.923, t1: 33.103, text: "e quem fez" },
  { t0: 34.693, t1: 35.413, text: "e se a virgínia" },
  { t0: 37.123, t1: 38.073, text: "você deixa a opinião" },
  { t0: 39.516, t1: 40.196, text: "olha" },
  { t0: 40.196, t1: 41.296, text: "deixa eu te contar, viu?" },
  { t0: 41.296, t1: 42.436, text: "a virgínia não faz" },
  { t0: 46.886, t1: 47.856, text: "se você ainda não fez" },
  { t0: 48.616, t1: 49.836, text: "da sua empresa" },
  { t0: 51.196, t1: 52.016, text: "e como dito" },
  { t0: 52.796, t1: 53.966, text: "todas as mudanças" },
  { t0: 56.356, t1: 56.946, text: "realize o" },
  { t0: 58.566, t1: 59.633, text: "da sua empresa" },
  { t0: 59.666, t1: 60.966, text: "você não sabe como?" },
  { t0: 62.496, t1: 63.566, text: "que eu vou te ajudar" },
];

export const HLS: HL[] = [
  { t0: 0, t1: 1.333, mode: "stair", lines: [{ text: "VIRGÍNIA", t: 0.03 }, { text: "FONSECA", t: 0.633 }] },
  { t0: 6.283, t1: 7.033, lines: [{ text: "UMA REFLEXÃO", t: 6.283 }] },
  { t0: 8.343, t1: 8.943, lines: [{ text: "MUDANÇA", t: 8.343 }] },
  { t0: 9.283, t1: 11.123, mode: "stair", lines: [{ text: "EMPRESA", t: 9.283 }, { text: "CAMPANHA", t: 10.143 }] },
  { t0: 11.123, t1: 12.9, side: "R", mode: "stack", lines: [{ text: "IDENTIDADE", t: 11.643 }, { text: "VISUAL", t: 12.133 }] },
  { t0: 15.343, t1: 16.383, mode: "stack", lines: [{ text: "UM PROFISSIONAL", t: 15.323 }, { text: "DE MARKETING", t: 15.733 }] },
  { t0: 22.323, t1: 24.043, side: "R", mode: "stack", lines: [{ text: "DIVIDIR", t: 22.323 }, { text: "AS OPINIÕES", t: 22.903 }] },
  { t0: 24.843, t1: 25.503, lines: [{ text: "UM PROFISSIONAL", t: 24.843 }] },
  { t0: 35.413, t1: 36.933, lines: [{ text: "ACERTOU", t: 35.413 }] },
  { t0: 36.173, t1: 36.933, side: "R", lines: [{ text: "OU ERROU?", t: 36.173 }] },
  { t0: 38.073, t1: 39.333, lines: [{ text: "NOS COMENTÁRIOS", t: 38.193 }] },
  { t0: 42.436, t1: 43.796, side: "R", mode: "stack", lines: [{ text: "NADA SEM", t: 42.436 }, { text: "PLANEJAMENTO", t: 42.916 }] },
  { t0: 47.856, t1: 48.616, lines: [{ text: "O PLANEJAMENTO", t: 47.756 }] },
  { t0: 49.836, t1: 51.166, side: "R", lines: [{ text: "TÁ ATRASADO", t: 49.836 }] },
  { t0: 52.016, t1: 52.796, lines: [{ text: "VIRGÍNIA", t: 52.016 }] },
  { t0: 56.946, t1: 58.566, mode: "stair", lines: [{ text: "PLANEJAMENTO", t: 56.946 }, { text: "DE 2027", t: 57.606 }] },
  { t0: 60.966, t1: 62.496, mode: "stack", lines: [{ text: "COMENTE AQUI", t: 60.986 }, { text: "PLANEJAMENTO", t: 61.616 }] },
];

// destaque estilo Ingrid (abaixo dela), em alguns momentos no lugar do destaque branco
export const IGS: IG[] = [
  { t0: 12.883, t1: 14.483, lines: [{ text: "E divide", t: 12.883, f: "C" }, { text: "opiniões?", t: 13.633, f: "G" }] },
  { t0: 19.003, t1: 20.933, lines: [{ text: "É muito mais", t: 19.003, f: "C" }, { text: "assertivo", t: 19.883, f: "G" }] },
  { t0: 30.053, t1: 31.166, lines: [{ text: "Faz toda", t: 30.053, f: "C" }, { text: "a diferença", t: 30.463, f: "G" }] },
  { t0: 44.036, t1: 46.866, lines: [{ text: "2027", t: 44.036, f: "C" }, { text: "tá batendo na porta", t: 44.996, f: "G" }] },
  { t0: 53.936, t1: 56.333, lines: [{ text: "Todos os lançamentos", t: 53.936, f: "C" }, { text: "são planejados", t: 54.796, f: "G" }] },
];

// tela dividida: em cima a(s) foto(s) da Virgínia, embaixo quem está falando
export const SPLITS: Split[] = [
  { t0: 1.333, t1: 5.033, imgs: [{ src: "agora_hd.jpg", t: 1.333, tag: "ANTES" }, { src: "antes_hd.jpg", t: 1.473, tag: "AGORA" }],
    labels: [{ text: "MUDOU SEU CABELO", t: 1.333 }, { text: "NOS ÚLTIMOS DIAS", t: 2.453 }, { text: "E DIVIDIU OPINIÕES", t: 3.493 }] },
  { t0: 33.103, t1: 34.666, imgs: [{ src: "loiro_atual.jpg", t: 33.103 }],
    labels: [{ text: "O LOIRO", t: 33.103 }, { text: "O LOIRO VIRGÍNIA?", t: 33.763 }] },
];
