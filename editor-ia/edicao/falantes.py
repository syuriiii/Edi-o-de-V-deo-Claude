"""Quem está falando e O QUE é cada fala — a parte "inteligente" da decupagem de testemunho.

Duas camadas, para gastar poucos tokens:
1. Acústica (aqui, automática): cada fala recebe a "voz" (protagonista P / outra O / dúvida ?) comparando
   tom (F0) e nível com o perfil do protagonista, que é aprendido dos trechos longos de monólogo.
2. Texto (aqui, automática): marca bastidor ("calma aí", "já vamos", "deu certo?"), ditado (alguém lê o
   roteiro e ele repete), retake (ele repete a mesma frase) e pergunta do entrevistador.
O Claude lê só `falas.md` (uma linha por fala, com a sugestão) e decide a história em `historia.json`.
"""
import re
import unicodedata

import numpy as np

from .util import SR, tc

BASTIDOR = [
    "calma ai", "calma la", "to falando com", "tou falando com", "ja vamos", "ja vai", "ta tao cedo", "deu certo",
    "oi tudo bem", "tudo bem dona", "pode comecar", "pode falar", "posso falar", "posso comecar", "ta gravando",
    "ja ta gravando", "comecou", "de novo", "vou de novo", "vou repetir", "repete", "fala de novo", "pera ai",
    "espera ai", "peraí", "o que eu falo", "como e que eu falo", "falo o que", "corta", "ficou bom", "ta bom assim",
    "olha pra camera", "olha pra ca", "mais alto", "nao escutei", "silencio", "gente silencio", "ta pronto",
    "vamo la", "vamos la entao", "um dois tres", "ja foi", "acabou", "pode parar", "errei", "me perdi",
    "esqueci", "qual e a proxima", "o que mais", "e agora", "tchau", "obrigado gente",
]
HESITACAO = {"e", "eh", "ah", "ahn", "hum", "hm", "tipo", "ne", "entao", "aham"}


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t).strip()


def segmentar(palavras, gap=0.55, max_dur=14.0):
    """Agrupa palavras em falas: quebra em pausa > gap, em fim de frase (. ? !) ou se ficar longa demais."""
    falas, cur = [], []
    for i, w in enumerate(palavras):
        if cur and (w["ini"] - cur[-1]["fim"] > gap or w["fim"] - cur[0]["ini"] > max_dur
                    or (cur[-1]["w"][-1:] in ".?!" and w["ini"] - cur[-1]["fim"] > 0.25)):
            falas.append(cur)
            cur = []
        cur.append(dict(w, i=i))
    if cur:
        falas.append(cur)
    return [{"id": f"S{n:03d}", "ini": f[0]["ini"], "fim": f[-1]["fim"], "p0": f[0]["i"], "p1": f[-1]["i"],
             "texto": " ".join(w["w"] for w in f), "prob": round(float(np.mean([w["prob"] for w in f])), 2)}
            for n, f in enumerate(falas)]


def _f0(x, sr=SR):
    """F0 mediana (Hz) por autocorrelação em quadros de 40 ms com voz. 0 se não achar."""
    n = int(0.04 * sr)
    out = []
    for k in range(0, len(x) - n, n):
        q = x[k:k + n] - x[k:k + n].mean()
        if np.sqrt((q ** 2).mean()) < 0.01:
            continue
        ac = np.correlate(q, q, "full")[n - 1:]
        lo, hi = sr // 400, sr // 70
        j = lo + int(np.argmax(ac[lo:hi]))
        if ac[j] > 0.35 * ac[0]:
            out.append(sr / j)
    return float(np.median(out)) if len(out) >= 3 else 0.0


def medir(falas, x, sr=SR):
    for f in falas:
        q = x[int(f["ini"] * sr): int(f["fim"] * sr)]
        f["db"] = round(float(20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9)), 1) if len(q) else -90.0
        f["f0"] = round(_f0(q, sr), 1) if len(q) > sr * 0.3 else 0.0
    return falas


def perfil_protagonista(falas):
    """Aprende tom e nível da voz principal: falas longas (monólogo) ponderadas pela duração."""
    longas = [f for f in falas if f["fim"] - f["ini"] >= 4 and f["f0"] > 0] or [f for f in falas if f["f0"] > 0]
    if not longas:
        return {"f0": 0.0, "db": -20.0}
    w = np.array([f["fim"] - f["ini"] for f in longas])
    return {"f0": float(np.exp(np.average(np.log([f["f0"] for f in longas]), weights=w))),
            "db": float(np.average([f["db"] for f in longas], weights=w))}


def _semelhanca(a, b):
    from rapidfuzz import fuzz
    return fuzz.token_set_ratio(norm(a), norm(b))


def classificar(falas, prot):
    """Sugere a classe de cada fala. O Claude confirma/corrige só as marcadas com '?'."""
    for f in falas:
        dist = 0.0
        if f["f0"] > 0 and prot["f0"] > 0:
            dist += abs(12 * np.log2(f["f0"] / prot["f0"])) / 3.0      # 3 semitons = 1 unidade
        dist += max(0.0, prot["db"] - f["db"] - 3) / 6.0                 # mais baixo = mais longe do microfone
        f["voz"] = "P" if dist < 1.0 else "O" if dist > 2.0 else "?"
        f["dist"] = round(dist, 2)
        t = norm(f["texto"])
        marcas = []
        if any(b in t for b in BASTIDOR):
            marcas.append("BASTIDOR")
        if set(t.split()) <= HESITACAO:
            marcas.append("HESITACAO")
        if f["texto"].rstrip().endswith("?") and f["voz"] != "P":
            marcas.append("PERGUNTA")
        if f["prob"] < 0.55:
            marcas.append("BAIXA_CONF")
        f["marcas"] = marcas
    # ditado: outra voz fala e logo depois o protagonista repete o mesmo texto
    for i, f in enumerate(falas):
        if f["voz"] == "P":
            continue
        for g in falas[i + 1: i + 6]:
            if g["ini"] - f["fim"] > 20:
                break
            if g["voz"] == "P" and len(norm(f["texto"]).split()) >= 3 and _semelhanca(f["texto"], g["texto"]) >= 70:
                f["marcas"].append(f"DITADO>{g['id']}")
                g["marcas"].append(f"REPETE_DITADO<{f['id']}")
                break
    # retake: o protagonista diz de novo (quase) a mesma coisa pouco depois → fica a melhor/última
    for i, f in enumerate(falas):
        if f["voz"] == "O" or len(norm(f["texto"]).split()) < 4:
            continue
        for g in falas[i + 1: i + 8]:
            if g["ini"] - f["fim"] > 60:
                break
            if g["voz"] != "O" and _semelhanca(f["texto"], g["texto"]) >= 78:
                f["marcas"].append(f"RETAKE>{g['id']}")
                break
    for f in falas:
        m = f["marcas"]
        if f["voz"] == "O" or any(x.startswith(("DITADO", "RETAKE")) for x in m) or "BASTIDOR" in m or "HESITACAO" in m:
            f["sugestao"] = "sai"
        elif f["voz"] == "?" or "BAIXA_CONF" in m:
            f["sugestao"] = "ver"
        else:
            f["sugestao"] = "historia"
    return falas


def resumo_md(falas, prot):
    """Uma linha por fala. É o ÚNICO arquivo que o Claude precisa ler para decupar."""
    n = {k: sum(f["sugestao"] == k for f in falas) for k in ("historia", "ver", "sai")}
    lin = [f"# Falas — protagonista: F0 {prot['f0']:.0f} Hz, {prot['db']:.0f} dB",
           f"historia {n['historia']} · ver {n['ver']} · sai {n['sai']}  (voz P=protagonista O=outra ?=dúvida)",
           "Leia tudo. Decida a história em trabalho/historia.json (ver skill editar-testemunho).", ""]
    simb = {"historia": "✔", "ver": "?", "sai": "✗"}
    for f in falas:
        marc = (" [" + ",".join(f["marcas"]) + "]") if f["marcas"] else ""
        lin.append(f"{f['id']} {simb[f['sugestao']]} {f['voz']} {tc(f['ini'])}-{tc(f['fim'])}{marc} {f['texto']}")
    return "\n".join(lin) + "\n"
