export async function api(rota, corpo, metodo) {
  const form = corpo instanceof FormData;
  const r = await fetch("/api" + rota, {
    method: metodo || (corpo === undefined ? "GET" : "POST"),
    headers: corpo !== undefined && !form ? { "Content-Type": "application/json" } : undefined,
    body: corpo === undefined ? undefined : form ? corpo : JSON.stringify(corpo),
  }).catch(() => { throw new Error("O estúdio não respondeu. Confira se ele continua aberto no terminal."); });
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof d.detail === "string" ? d.detail : Array.isArray(d.detail) ? "Confira os campos: " + d.detail.map((x) => x.loc?.at(-1)).join(", ") : `Erro ${r.status}`);
  return d;
}
export const patch = (r, c) => api(r, c, "PATCH");
export const apagar = (r) => api(r, undefined, "DELETE");
export const num = (x, c = 1) => (x == null ? "" : Number(x).toLocaleString("pt-BR", { maximumFractionDigits: c, minimumFractionDigits: 0 }));
export const seg = (s) => (s == null ? "" : s < 60 ? num(s) + " s" : `${Math.floor(s / 60)} min ${Math.round(s % 60)} s`);
export const mb = (x) => (x >= 1000 ? num(x / 1000) + " GB" : Math.round(x) + " MB");
export const quando = (t) => new Date(t * 1000).toLocaleString("pt-BR", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" });
export const urlAudio = (id, op = {}) => `/api/geracoes/${id}/audio?` + new URLSearchParams(op);
