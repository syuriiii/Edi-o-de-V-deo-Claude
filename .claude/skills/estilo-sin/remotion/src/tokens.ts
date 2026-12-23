// TOKENS — estilo Sin Seguros (preto + amarelo #EBD84D, cor enviada pelo cliente)
import roteiro from "./roteiro.json";
export const W = 1080, H = 1920;
export const FPS: number = (roteiro as any).fps ?? 30; // mesmo fps do bruto: câmera em movimento não engasga
export const Y = "#EBD84D";
export type Tema = {
  bg: string; onda: string; ondaOp: number; titulo: string; texto: string; suave: string; destaque: string; noDestaque: string;
  cartao: string; borda: string; linha: string; brilho: string;
};
export const TEMAS: Record<string, Tema> = {
  // fundo preto com ondas amarelas (padrão)
  escuro: { bg: "#0A0A09", onda: Y, ondaOp: 0.13, titulo: "#FFFFFF", texto: "#F6F4EA", suave: "rgba(246,244,234,0.62)", destaque: Y, noDestaque: "#0A0A09",
    cartao: "rgba(28,27,22,0.92)", borda: "rgba(235,216,77,0.22)", linha: "rgba(235,216,77,0.20)", brilho: "rgba(235,216,77,0.22)" },
  // fundo amarelo com ondas mais escuras (variação de impacto)
  amarelo: { bg: Y, onda: "#D2BD2C", ondaOp: 0.55, titulo: "#0A0A09", texto: "#0A0A09", suave: "rgba(10,10,9,0.70)", destaque: "#0A0A09", noDestaque: Y,
    cartao: "rgba(255,250,214,0.80)", borda: "rgba(10,10,9,0.12)", linha: "rgba(10,10,9,0.18)", brilho: "rgba(255,255,255,0.45)" },
};
export const font = { title: "Bebas Neue", small: "Inter" };
