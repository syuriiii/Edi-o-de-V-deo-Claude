"""Mapeia palavras para a base decupada e posiciona B-roll/motions encaixados nos cortes.
Regra anti-"travada": overlay termina NO corte seguinte se sobrar < 1,2 s da take; começa no corte anterior se sobrar < 0,8 s."""
import json, math, bisect, sys
P = "/tmp/claude-0/s/491504684702/scratchpad/proj1"
rel = json.load(open(f"{P}/final/base2_relatorio.json"))["segmentos_detalhe"]
names = [l.strip().split("/")[-1][:-4] for l in open(f"{P}/ordem.txt")]
FPS_SRC = 30000 / 1001
NFR = int(sys.argv[1])  # frames reais do base2.mp4
fix = {6: [("Em", 24.30, 24.68), ("2001,", 24.68, 25.34), ("eu", 25.90, 25.98), ("entrei", 25.98, 26.34), ("para", 26.34, 26.46), ("o", 26.46, 26.54),
           ("setor", 26.54, 26.82), ("de", 26.82, 26.92), ("cabeamento,", 26.92, 27.40), ("onde", 27.78, 28.20), ("eu", 28.30, 28.46), ("atuei", 28.46, 29.04),
           ("até", 29.04, 29.66), ("2010.", 29.66, 30.16)]}
fr = [round((s["fim"] - s["ini"]) * FPS_SRC) for s in rel]; k = NFR / sum(fr)
starts, c = [], 0
for f in fr: starts.append(c * k / FPS_SRC); c += f
END = NFR / FPS_SRC
words = []
by_arq = {}
for i, s in enumerate(rel): by_arq.setdefault(s["arq"], []).append(i)
for a, idxs in by_arq.items():
    if a in fix: ws = [{"w": w, "s": x, "e": y} for w, x, y in fix[a]]
    else:
        ws = [{"w": p["w"], "s": p["ini"], "e": p["fim"]} for p in json.load(open(f"{P}/trabalho/{names[a]}.json"))["palavras"]]
        if a == 7: ws = sorted([w for w in ws if w["s"] >= 6.0] + [{"w": "E", "s": 5.00, "e": 5.38}, {"w": "em", "s": 5.38, "e": 5.58}, {"w": "2010", "s": 5.58, "e": 6.10}], key=lambda w: w["s"])
    for w in ws:
        best = max(idxs, key=lambda i: min(w["e"], rel[i]["fim"]) - max(w["s"], rel[i]["ini"]))
        s = rel[best]; ov_ = min(w["e"], s["fim"]) - max(w["s"], s["ini"])
        if ov_ <= 0: continue
        st = starts[best]; d = s["fim"] - s["ini"]
        ini = st + max(0.0, w["s"] - s["ini"]); fim = st + min(d, w["e"] - s["ini"])
        words.append({"w": w["w"].replace("Taki", "TAC"), "ini": round(ini, 3), "fim": round(max(fim, ini + 0.08), 3)})
words.sort(key=lambda w: w["ini"])
json.dump(words, open(f"{P}/final/words2.json", "w"), ensure_ascii=False)
B = starts[1:] + [END]  # pontos de corte

def find(text, after=0.0):
    return next(w for w in words if w["w"] == text and w["ini"] >= after)

def win(first, last, after=0.0, lead=0.10, tail=0.12):
    a = find(first, after); b = find(last, a["ini"])
    s0 = a["ini"] - lead; e0 = b["fim"] + tail
    pb = max([x for x in [0.0] + B if x <= s0 + 0.15], default=0.0)
    s = pb if s0 - pb < 0.8 else s0
    nb = min([x for x in B if x >= e0 - 0.15], default=END)
    e = nb if nb - e0 < 1.2 else e0
    return round(s, 3), round(e, 3)

F = lambda t: int(round(t * 30))
tl = {}
def ov(name, first, last, after=0.0, events=()):
    s, e = win(first, last, after)
    ev = {n: F(find(w, af).get("ini") - s) for n, w, af in events}
    tl[name] = {"from": F(s), "dur": F(e) - F(s), "s": s, "e": e, **ev}
ov("M1", "minha", "anos.", 7.0, [("numAt", "18", 0), ("boxAt", "anos.", 0)])
ov("B1", "2001,", "2010.")
t15 = find("15")["ini"]
ov("B2", "fui", "anos,", 0, [])
tl["B2"] = {**tl["B2"]}; s, e = win("fui", "anos,", find("fui")["ini"] - 0.01); tl["B2"].update({"from": F(s), "dur": F(e) - F(s), "s": s, "e": e})
ov("M2", "decidi,", "corretor.", 0, [("n3", "planos", 0), ("badge", "corretor.", 0)])
ov("B3", "crianças,", "escolas,")
ov("B4", "eles", "saúde.", 55)
ov("M3", "ajudar", "família.", 0, [("r1", "indecisas", 0), ("r2", "decisão", 60), ("r3", "melhor", 0)])
tl["BASE_END"] = int(round(END * 30))
for k2, v in tl.items(): print(k2, v)
open(f"{P}/edit/src/timeline.ts", "w").write("export const TL = " + json.dumps(tl, indent=1) + " as const;\n")
json.dump(tl, open(f"{P}/final/timeline.json", "w"), indent=1)
print("cortes:", [round(x, 2) for x in B])
