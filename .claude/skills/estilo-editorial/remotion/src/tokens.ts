// ============================================================
// STYLE TOKENS — "editorial-serif-stack" (measured from reference)
// All sizes are for a 1080x1920 canvas. Every number here came from
// fontmatch.py / measure_stack.py / frame strips (see STYLE.md).
// ============================================================
export const W = 1080;
export const H = 1920;
export const FPS = 30;

export const fonts = {
  hero: "Playfair Display",       // italic 800 — fontmatch IoU 0.72 (destaca), 0.66 (individual), 0.70 (diretamente)
  small: "Radio Canada Big",      // 500 — fontmatch IoU 0.53 vs 0.43 runner-up
  heavy: "Schibsted Grotesk",     // 900 — fontmatch IoU 0.86 (PESSOAL)
  hand: "Kalam",              // "Aqui" — low-confidence match (thin marker; IoU 0.24, picked by A/q shapes)
  list: "Vollkorn",           // checklist — italic 500, tracking -0.05em (IoU 0.54; Merriweather/Crimson Pro tie)
  stamp: "Archivo Black",     // "no estúdio!" — IoU 0.51, dark brown
};

export const type = {
  heroWeight: 800,
  heroTracking: -0.075,     // em — measured -0.07..-0.10
  // hero ink width as fraction of W grows with char count (measured: foto 0.40, destaca 0.57, individual 0.66, diretamente 0.625)
  heroWidthBase: 0.18,
  heroWidthPerChar: 0.055,
  heroWidthMin: 0.36,
  heroWidthMax: 0.65,
  heroMaxSize: 420,
  heroMinSize: 150,
  smallSize: 62,            // ~constant across stacks (measured 58–67px @1080; render-vs-ref overlay)
  smallWeight: 500,
  smallTracking: -0.01,
  heavyTracking: -0.07,     // PESSOAL
  captionSize: 50,
  captionWeight: 600,
};

// geometry of the stack, as fractions of hero font size (calibrated by render-vs-reference overlay)
export const stack = {
  topIndent: 0.10,      // top small line starts this far right of hero ink left
  bottomIndent: 0.12,   // bottom small line ends this far left of hero ink right
  gapTop: 0.07,         // small baseline sits this far ABOVE hero x-height line (touching lowercase tops)
  gapBottom: -0.01,      // small cap-top sits this far BELOW hero baseline
  smallLineHeight: 1.0, // between stacked small lines (× smallSize)
  centerY: 0.54,         // block vertical center (fraction of H)
  dodgePad: 0.12,       // extra space around hero obstacles (× smallSize)
};

// corte das cenas/B-roll: seco (padrão, pedido do cliente: nada de "1 quadro do rosto" entre uma cena e outra)
// ou com fade curto. Edit.tsx liga/desliga pelo plano ("cortes_secos": false volta o fade).
export const corte = { seco: true };

export const motion = {
  lead: 2,              // frames: text appears this many frames BEFORE the word is spoken
  smallIn: 6,           // frames: small word fade/blur in
  smallBlur: 6,         // px
  smallRise: 10,        // px
  heroIn: 14,           // frames: hero blur -> sharp
  heroBlur: 22,         // px start blur
  heroScaleFrom: 1.05,
  sweepDelay: 16,       // frames after hero start
  sweepDur: 16,
  out: 6,               // frames: stack exit (blur+fade)
  scrambleSpan: 15,     // frames: random-letter reveal window
};

export const color = {
  dark: { bg: "#000000", text: "#FFFFFF", heroFrom: "#FFFFFF", heroTo: "#E4EAEC", glow: "rgba(255,255,255,0.16)", grid: "rgba(255,255,255,0.06)" },
  light: { bg: "#F6F6F4", text: "#111111", heroFrom: "#0E0E0E", heroTo: "#1E1E1E", glow: "rgba(0,0,0,0)", grid: "rgba(0,0,0,0.07)" },
  accentOrange: "#F2A766",
  red: "#E5242B",
};
