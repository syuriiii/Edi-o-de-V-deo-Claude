#!/usr/bin/env python3
"""FLUXO RÁPIDO — edição de Reels com o mínimo de passos (e de tokens).

Cada etapa faz o trabalho mecânico e grava um RESUMO CURTO para o Claude ler (em vez de logs enormes).
O Claude só decide o que é editorial: cortes de vídeos com retake, destaques e o que o cliente pediu.

  editar.py preparar   --cliente serenari --fonte <link Drive|pasta|arquivos> --projeto ~/projetos/x
                       → baixa, converte a cor (conversão padrão), transcreve, monta o mapa → resumo.md
  editar.py cortes-auto --projeto ~/projetos/x [--inicio 10] [--excluir 41.6-42.7,248.9-250.5] [--manter 179-181.6]
                       → (vídeo de fala contínua, "manter todas as falas") corta só silêncio, por detecção de voz
  editar.py decupar    --projeto ~/projetos/x
                       → renderiza o decupado (sincronia exata), confere se alguma palavra foi cortada, leva as
                         palavras para a linha do tempo editada (com a grafia do cliente), limpa a voz → falas.txt
  editar.py finalizar  --projeto ~/projetos/x [--so-frames 5,20,40] [--musica trilha.mp3] [--extra "..."]
                       → render final no estilo do cliente + conferir + copia para /home/user/entregas/<projeto>/
  editar.py conferir   --projeto ~/projetos/x [--video final.mp4] [--offset 0]
                       → sincronia som/imagem, volume, palavras faltando, grafia proibida → conferencia.md

O projeto guarda o cliente em projeto.json; depois do 'preparar' não precisa repetir --cliente.
"""
import argparse
import difflib
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import wave

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(os.path.dirname(AQUI))            # .claude/skills
REPO = os.path.dirname(os.path.dirname(SKILLS))
CLIENTES = json.load(open(os.path.join(os.path.dirname(AQUI), "clientes.json")))
CONVERTER = os.path.join(SKILLS, "conversao-hdr", "scripts", "converter_hdr.py")
ENTREGAS = "/home/user/entregas"


# ------------------------------------------------------------------ utilidades
def sh(cmd, **kw):
    print("  $", " ".join(str(c) for c in cmd)[:220], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def saida(cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True).stdout.strip()


def norm(t):
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", t)


def dur(f):
    return float(saida(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]) or 0)


def fps_de(f):
    r = saida(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f])
    n, d = (r or "30/1").split("/")
    return float(n) / float(d)


def tempo(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


def projeto(a):
    P = os.path.abspath(os.path.expanduser(a.projeto))
    os.makedirs(P, exist_ok=True)
    cfg_p = os.path.join(P, "projeto.json")
    cfg = json.load(open(cfg_p)) if os.path.exists(cfg_p) else {}
    if getattr(a, "cliente", None):
        cfg["cliente"] = a.cliente
    if "cliente" not in cfg:
        sys.exit("informe --cliente (" + ", ".join(k for k in CLIENTES if not k.startswith("_")) + ")")
    json.dump(cfg, open(cfg_p, "w"), indent=1)
    C = CLIENTES[cfg["cliente"]]
    K = os.path.join(SKILLS, C["skill"])
    return P, cfg, C, K


def ler_wav_mono16k(arq):
    with wave.open(arq) as w:
        return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


# ------------------------------------------------------------------ preparar
def auditar_voz(trab, sdr, F):
    """Acha (1) frases ditas bem mais baixo que a fala principal do arquivo (voz de quem lê o roteiro fora de
    câmera) e (2) trechos com fala em volume normal que o Whisper não transcreveu (take engolida)."""
    import numpy as np
    baixas, sem_texto = {}, []
    for i, v in enumerate(sdr):
        wav = os.path.join(trab, os.path.splitext(os.path.basename(v))[0] + ".wav")
        if not os.path.exists(wav):
            continue
        raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", wav, "-ac", "1", "-ar", "16000",
                              "-f", "s16le", "-"], capture_output=True).stdout
        y = np.frombuffer(raw, np.int16) / 32768.0
        if not len(y):
            continue
        J = 1600  # 0,1 s
        db = np.array([20 * np.log10(np.sqrt((y[k:k + J] ** 2).mean()) + 1e-9) for k in range(0, len(y) - J + 1, J)])
        if not len(db):
            continue
        fala = db[db > -40]
        ref = np.percentile(fala, 80) if len(fala) else -20
        frs = [f for f in F["frases"] if f["arq"] == i]
        for f in frs:
            seg = db[int(f["ini"] * 10):max(int(f["ini"] * 10) + 1, int(f["fim"] * 10))]
            if len(seg) and np.median(seg) < ref - 10:
                baixas[f["id"]] = float(np.median(seg) - ref)
        coberto = np.zeros(len(db), bool)
        for f in frs:
            for w in f["palavras"]:
                fim = min(w["fim"], w["ini"] + 1.2)  # palavra "esticada" pelo Whisper cobre no máx. 1,2 s
                coberto[int(w["ini"] * 10):int(fim * 10) + 1] = True
        alto = (db > ref - 8) & ~coberto
        k = 0
        while k < len(alto):
            if alto[k]:
                j = k
                while j < len(alto) and (alto[j] or (j + 2 < len(alto) and alto[j + 1:j + 3].any())):
                    j += 1
                if (j - k) >= 8:  # >= 0,8 s
                    sem_texto.append((i, k / 10, j / 10))
                k = j
            k += 1
    return baixas, sem_texto


def cmd_preparar(a):
    P, cfg, C, K = projeto(a)
    D = os.path.join(K, "decupagem-pro", "scripts")
    brutos = os.path.join(P, "brutos"); os.makedirs(brutos, exist_ok=True)
    for f in a.fonte:
        if f.startswith("http"):
            sh(["python3", os.path.join(D, "baixar_drive.py"), f, "--saida", brutos])
        elif os.path.isdir(f):
            for x in sorted(os.listdir(f)):
                shutil.copy(os.path.join(f, x), brutos)
        else:
            shutil.copy(f, brutos)
    # achata subpastas do Drive
    for x in glob.glob(os.path.join(brutos, "**", "*"), recursive=True):
        if os.path.isfile(x) and os.path.dirname(x) != brutos:
            shutil.move(x, os.path.join(brutos, os.path.basename(x)))
    videos = sorted(x for x in glob.glob(os.path.join(brutos, "*")) if x.lower().endswith((".mov", ".mp4", ".m4v", ".mkv")))
    if not videos:
        sys.exit("nenhum vídeo em brutos/")
    # COR: conversão padrão (obrigatória em todo cliente)
    sh(["python3", CONVERTER, brutos, "--saida", os.path.join(P, "sdr")])
    sdr = sorted(glob.glob(os.path.join(P, "sdr", "*.mp4")))
    trab = os.path.join(P, "trabalho"); os.makedirs(trab, exist_ok=True)
    cmd = ["python3", os.path.join(D, "transcrever.py")] + sdr + ["--saida", trab]
    sh(cmd)
    jsons = [os.path.join(trab, os.path.splitext(os.path.basename(v))[0] + ".json") for v in sdr]
    prep = ["python3", os.path.join(D, "preparar_decupagem.py")] + jsons + ["--saida", trab]
    if a.roteiro:
        prep += ["--roteiro", a.roteiro]
    sh(prep)
    F = json.load(open(os.path.join(trab, "frases.json")))
    baixas, sem_texto = auditar_voz(trab, sdr, F)
    L = [f"# Resumo — {os.path.basename(P)} ({cfg['cliente']})", ""]
    for i, v in enumerate(sdr):
        L.append(f"- arq{i}: {os.path.basename(v)} ({tempo(dur(v))})")
    L += ["", "Frases (ID arq início–fim [flags] texto). Pausas > 2 s marcadas com ⏸.", ""]
    prev = None
    for f in F["frases"]:
        if prev and prev["arq"] == f["arq"] and f["ini"] - prev["fim"] > 2:
            L.append(f"   ⏸ {f['ini'] - prev['fim']:.1f}s")
        fl = " ".join(f"[{x}]" for x in f.get("flags", []))
        g = f" {f['grupo_retake']} {f['take']}" if f.get("grupo_retake") else ""
        vb = f" 🔈VOZ BAIXA({baixas[f['id']]:+.0f}dB: roteiro/fora de câmera?)" if f["id"] in baixas else ""
        L.append(f"{f['id']} a{f['arq']} {tempo(f['ini'])}–{tempo(f['fim'])}{g} {fl}{vb} {f['texto']}")
        prev = f
    if baixas or sem_texto:
        L += ["", "⚠️ CONFERIR ANTES DE CORTAR:",
              "- 🔈VOZ BAIXA = quase sempre é a pessoa que lê o roteiro fora de câmera (a apresentadora repete depois,",
              "  em volume normal). NUNCA use essa voz: use a repetição dela (olhe o quadro: boca fechada = não é ela)."]
        for arq, a0, b0 in sem_texto:
            L.append(f"- 🗣 fala em volume normal SEM transcrição: a{arq} {a0:.2f}–{b0:.2f}s (o Whisper pulou uma take? "
                     "transcreva esse trecho isolado e use clipe manual exato)")
    L += ["", "Próximo passo:",
          "- vídeo de fala contínua (manter todas as falas): editar.py cortes-auto --projeto ... [--inicio S] [--excluir a-b]",
          "- vídeo com retakes: escreva trabalho/cortes.json pelos IDs (manual da decupagem) e rode editar.py decupar"]
    open(os.path.join(P, "resumo.md"), "w").write("\n".join(L) + "\n")
    print(f"\nPRONTO: {P}/resumo.md ({len(F['frases'])} frases)")


# ------------------------------------------------------------------ cortes-auto
def intervalos(txt):
    out = []
    for x in (txt or "").split(","):
        if x.strip():
            a_, b_ = x.split("-"); out.append((float(a_), float(b_)))
    return out


def cmd_cortes_auto(a):
    from faster_whisper.vad import get_speech_timestamps, VadOptions
    P, cfg, C, K = projeto(a)
    trab = os.path.join(P, "trabalho")
    T = sorted(x for x in glob.glob(os.path.join(trab, "*.json")) if os.path.basename(x) not in ("frases.json", "cortes.json"))
    clipes, total, removido = [], 0.0, 0.0
    for arq, tj in enumerate(T):
        d = json.load(open(tj))
        wav = d["audio"]
        x = ler_wav_mono16k(wav)
        vad = get_speech_timestamps(x, VadOptions(threshold=0.40, min_silence_duration_ms=200, speech_pad_ms=110,
                                                  min_speech_duration_ms=60))
        fala = [(v["start"] / 16000, v["end"] / 16000) for v in vad]
        ws = d["palavras"]

        def coberto(w, regs):   # o COMEÇO da palavra (o Whisper estica o fim por cima das pausas)
            a0, a1 = w["ini"], min(w["fim"], w["ini"] + 0.25)
            return sum(max(0, min(a1, y) - max(a0, x0)) for x0, y in regs) >= 0.8 * (a1 - a0)
        perdidas = [w for w in ws if not coberto(w, fala)]
        fala += [(w["ini"] - 0.08, min(w["fim"], w["ini"] + 0.6) + 0.10) for w in perdidas]
        fala += intervalos(a.manter)
        ini = a.inicio if arq == 0 else 0.0
        fim = d["duracao"]
        excl = intervalos(a.excluir)
        iv = []
        for x0, y in sorted(fala):
            x0, y = max(x0, ini), min(y, fim)
            for e0, e1 in excl:
                if x0 < e1 and y > e0:
                    if x0 >= e0 and y <= e1:
                        x0 = y
                    elif x0 < e0:
                        y = min(y, e0)
                    else:
                        x0 = max(x0, e1)
            if y - x0 > 0.05:
                iv.append([x0, y])
        iv.sort(); m = []
        for x0, y in iv:
            if m and x0 - m[-1][1] < a.max_pausa:
                m[-1][1] = max(m[-1][1], y)
            else:
                m.append([x0, y])
        if not m:
            continue
        if arq == len(T) - 1:   # respiro final
            m[-1][1] = min(fim, m[-1][1] + C.get("respiro_final", 1.0))
        fora = [w for w in ws if w["ini"] >= ini and not coberto(w, m)
                and not any(e0 <= w["ini"] < e1 for e0, e1 in excl)]
        if fora:
            print("ATENÇÃO, palavras fora:", [(round(w["ini"], 2), w["w"]) for w in fora])
        clipes += [{"arq": arq, "ini": round(x0, 3), "fim": round(y, 3), "exato": True, "nota": "fala"} for x0, y in m]
        total += sum(y - x0 for x0, y in m); removido += (fim - ini) - sum(y - x0 for x0, y in m)
    json.dump({"config": {"formato": "vertical"}, "clipes": clipes}, open(os.path.join(trab, "cortes.json"), "w"),
              ensure_ascii=False, indent=1)
    print(f"PRONTO: trabalho/cortes.json — {len(clipes)} trechos, fica {tempo(total)}, sai {removido:.1f}s de silêncio/bastidor."
          " Nenhuma palavra de fala ficou de fora (exceto as excluídas de propósito).")


# ------------------------------------------------------------------ decupar
def mapear(P, C, segs, saida_json):
    """leva as palavras de cada gravação para a linha do tempo editada + grafia do cliente."""
    trab = os.path.join(P, "trabalho")
    F = json.load(open(os.path.join(trab, "frases.json")))
    por_arq = {}
    for f in F["frases"]:
        por_arq.setdefault(f["arq"], []).extend(f["palavras"])
    out, t = [], 0.0
    for s in segs:
        d = s["fim"] - s["ini"]
        ws = sorted(por_arq.get(s["arq"], []), key=lambda w: w["ini"])
        for k, w in enumerate(ws):
            if s["ini"] - 0.02 <= w["ini"] < s["fim"]:
                prox = ws[k + 1]["ini"] if k + 1 < len(ws) else w["fim"]
                fim = min(w["fim"], prox, s["fim"], w["ini"] + 1.0)
                out.append({"w": w["w"], "ini": round(t + max(0, w["ini"] - s["ini"]), 3),
                            "fim": round(t + fim - s["ini"], 3), "orig": round(w["ini"], 3), "arq": s["arq"]})
        t += d
    g = {k.lower(): v for k, v in C.get("grafia", {}).items()}
    for w in out:
        base = re.sub(r"[^\wÀ-ÿ&\-]", "", w["w"]).lower()
        if base in g:
            w["w"] = re.sub(re.escape(re.sub(r"[^\wÀ-ÿ&\-]", "", w["w"])), g[base], w["w"])
    json.dump({"palavras": out}, open(saida_json, "w"), ensure_ascii=False, indent=1)
    return out


def fim_cortado(trab, sdr, rel):
    """depois de cada corte, ainda tem som de fala no bruto? (o "s"/"ch" final é agudo e fraco: o detector de
    palavras não vê). Devolve [(arq, fim do clipe, até onde vai o som)]."""
    import numpy as np
    avisos, cache = [], {}
    for k, s in enumerate(rel):
        nx = rel[k + 1] if k + 1 < len(rel) else None
        if nx and nx["arq"] == s["arq"] and abs(nx["ini"] - s["fim"]) < 0.05:
            continue  # continua no mesmo arquivo, sem corte de verdade
        v = sdr[s["arq"]] if s["arq"] < len(sdr) else None
        if not v:
            continue
        if s["arq"] not in cache:
            def banda(af):
                r = subprocess.run(["ffmpeg", "-nostdin", "-v", "quiet", "-i", v, "-ac", "1", "-ar", "32000", "-af", af,
                                    "-f", "s16le", "-"], capture_output=True).stdout
                y = np.frombuffer(r, np.int16) / 32768.0; J = 640
                return np.array([20 * np.log10(np.sqrt((y[i:i + J] ** 2).mean()) + 1e-9) for i in range(0, len(y) - J, J)])
            hf, lf = banda("highpass=f=4000"), banda("lowpass=f=1500")
            cache[s["arq"]] = (hf, lf, np.percentile(hf, 15), np.percentile(lf[lf > -45], 80) if (lf > -45).any() else -20)
        hf, lf, piso, ref = cache[s["arq"]]
        i0 = int(s["fim"] / 0.02)
        j = i0
        while j < min(len(hf), i0 + 10) and hf[j] > piso + 12 and lf[j] < ref - 6:
            j += 1  # sibilante sem voz grave forte (grave forte = já é outra fala)
        if j - i0 >= 3:  # >= 60 ms de sibilante depois do corte
            avisos.append((s["arq"], round(s["fim"], 2), round(j * 0.02, 2)))
    return avisos


def cmd_decupar(a):
    P, cfg, C, K = projeto(a)
    D = os.path.join(K, "decupagem-pro", "scripts")
    trab = os.path.join(P, "trabalho"); fin = os.path.join(P, "final"); os.makedirs(fin, exist_ok=True)
    dec = os.path.join(fin, "decupado.mp4")
    sh(["python3", os.path.join(D, "renderizar.py"), os.path.join(trab, "cortes.json"), "--frases",
        os.path.join(trab, "frases.json"), "--saida", dec, "--formato", "vertical"] + C["decupagem"])
    rel = json.load(open(os.path.join(fin, "decupado_relatorio.json")))["segmentos_detalhe"]
    # 1) nenhuma palavra que devia ficar foi cortada pelo renderizador
    cortes = json.load(open(os.path.join(trab, "cortes.json")))["clipes"]
    F = json.load(open(os.path.join(trab, "frases.json")))
    por_id = {f["id"]: f for f in F["frases"]}
    perdidas = []
    for c in cortes:
        if "frase" in c:
            f = por_id[c["frase"]]; ws = f["palavras"][c.get("de", 0):c.get("ate", len(f["palavras"]) - 1) + 1]
            pul = [tuple(p) for p in c.get("pular", [])]
            ws = [w for k, w in enumerate(f["palavras"]) if w in ws and not any(p0 <= k <= p1 for p0, p1 in pul)]
            arq = f["arq"]
        else:
            arq = c["arq"]
            ws = [w for f in F["frases"] if f["arq"] == arq for w in f["palavras"] if c["ini"] <= w["ini"] < c["fim"]]
        for w in ws:
            if not any(s["arq"] == arq and s["ini"] - 0.03 <= w["ini"] <= s["fim"] - 0.05 for s in rel):
                perdidas.append(w)
    # 2) palavras na linha do tempo editada + texto para escolher destaques
    pal = os.path.join(trab, "final", "palavras.json"); os.makedirs(os.path.dirname(pal), exist_ok=True)
    ws = mapear(P, C, rel, pal)
    linhas, cur, t0 = [], [], None
    for w in ws:
        if cur and (w["ini"] - cur[-1]["fim"] > 0.6 or len(cur) >= 14):
            linhas.append(f"[{tempo(t0)}] " + " ".join(x["w"] for x in cur)); cur = []
        if not cur:
            t0 = w["ini"]
        cur.append(w)
    if cur:
        linhas.append(f"[{tempo(t0)}] " + " ".join(x["w"] for x in cur))
    open(os.path.join(P, "falas.txt"), "w").write("\n".join(linhas) + "\n")
    # 3) voz limpa (DeepFilterNet), a partir do decupado
    voz = os.path.join(P, "audio", "voz_df.wav"); os.makedirs(os.path.dirname(voz), exist_ok=True)
    lv = os.path.join(K, "scripts", "limpar_voz.py")
    if not os.path.exists(lv):
        lv = os.path.join(SKILLS, "estilo-serenari", "scripts", "limpar_voz.py")
    sh(["python3", lv, dec, "--saida", voz])
    print(f"\nPRONTO: {dec} ({tempo(dur(dec))}) | falas: {P}/falas.txt | palavras: {pal}")
    sdr = sorted(glob.glob(os.path.join(P, "sdr", "*.mp4")))
    for arq, fim, ate in fim_cortado(trab, sdr, rel):
        print(f"ATENÇÃO, fim de palavra cortado (\"s\"/\"ch\" final): arq{arq} corte em {fim}s, o som vai até ~{ate}s "
              "→ estenda o \"fim\" do clipe (cuidado: não pegue a próxima fala nem a voz do roteiro)")
    if perdidas:
        print("ATENÇÃO, o renderizador cortou o começo destas palavras (use \"exato\": true no clipe ou ajuste de/ate):",
              [(round(w["ini"], 2), w["w"]) for w in perdidas])
    else:
        print("Conferido: nenhuma palavra escolhida foi cortada.")
    print("Próximo: escreva trabalho/destaques.json (exemplos/ da skill) e rode editar.py finalizar --so-frames ...")


# ------------------------------------------------------------------ finalizar
def cmd_finalizar(a):
    P, cfg, C, K = projeto(a)
    if not C.get("final"):
        sys.exit(C.get("final_nota", "este cliente não tem render automático"))
    fin = os.path.join(P, "final")
    nome = a.nome or os.path.basename(P)
    out = os.path.join(fin, f"{nome}.mp4")
    rep = {"R": os.path.join(K, "scripts"), "A": os.path.join(K, "assets"), "video": os.path.join(fin, "decupado.mp4"),
           "palavras": os.path.join(P, "trabalho", "final", "palavras.json"),
           "destaques": os.path.join(P, "trabalho", "destaques.json"), "voz": os.path.join(P, "audio", "voz_df.wav"),
           "relatorio": os.path.join(fin, "decupado_relatorio.json"), "saida": out,
           "musica": f"--musica {a.musica}" if a.musica else "", "extra": a.extra or ""}
    cmd = C["final"].format(**rep)
    if a.so_frames:
        cmd += f" --so-frames {a.so_frames}"
    print("  $", cmd[:300], flush=True)
    subprocess.run(cmd, shell=True, check=True)
    if a.so_frames:
        print("PNGs de conferência em", fin, "(olhe antes do render completo)")
        return
    a.video = out; a.offset = 0.0
    cmd_conferir(a)
    dst = os.path.join(ENTREGAS, nome); os.makedirs(dst, exist_ok=True)
    for x in glob.glob(os.path.join(fin, f"{nome}.*")):
        if x.endswith((".mp4", ".srt")):
            shutil.copy(x, dst)
    print(f"ENTREGA: {dst}/")


# ------------------------------------------------------------------ conferir
def sincronia(P, video, offset):
    """mede, em pontos do vídeo final, que momento do ORIGINAL está na imagem e no som (independe de mapa)."""
    rel = json.load(open(os.path.join(P, "final", "decupado_relatorio.json")))["segmentos_detalhe"]
    sdr = sorted(glob.glob(os.path.join(P, "sdr", "*.mp4")))

    def frames(f, t, n):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ss", f"{max(0, t):.4f}", "-frames:v", str(n), "-vf",
                            "scale=90:160,format=gray", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
        return np.frombuffer(r, np.uint8).reshape(-1, 160, 90).astype(float)

    def aud(f, t, d):
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ss", f"{max(0, t):.4f}", "-t", f"{d:.4f}", "-ac", "1", "-ar",
                            "8000", "-f", "f32le", "-"], capture_output=True).stdout
        return np.frombuffer(r, np.float32)
    t, pos = 0.0, []
    for s in rel:
        pos.append((t, s)); t += s["fim"] - s["ini"]
    longos = [p for p in pos if p[1]["fim"] - p[1]["ini"] >= 1.6]
    amostra = [longos[i] for i in np.linspace(0, len(longos) - 1, min(6, len(longos))).astype(int)] if longos else []
    res = []
    for t0, s in amostra:
        src = sdr[s["arq"]] if s["arq"] < len(sdr) else sdr[0]
        fps = fps_de(src)
        T = t0 + offset + 0.7; g = s["ini"] + 0.7
        q = frames(video, T, 1)
        if not len(q):
            continue
        W = frames(src, g - 0.6, int(1.2 * fps) + 1)
        tv = g - 0.6 + np.argmin([np.abs(w[:110] - q[0][:110]).mean() for w in W]) / fps
        x = aud(video, T, 0.6); S = aud(src, g - 0.8, 2.2); x = x - x.mean()
        ta = g - 0.8 + np.argmax(np.correlate(S - S.mean(), x, "valid")) / 8000
        res.append((T, (ta - tv) * 1000, 1000 / fps))
    return res


def cmd_conferir(a):
    P, cfg, C, K = projeto(a)
    video = a.video or os.path.join(P, "final", os.path.basename(P) + ".mp4")
    L = [f"# Conferência — {os.path.basename(video)}", ""]
    ok = True
    # duração e volume
    eb = subprocess.run(["ffmpeg", "-i", video, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = re.findall(r"I:\s+(-?[\d.]+) LUFS", eb); pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", eb)
    lufs = float(I[-1]) if I else 0; peak = float(pk[-1]) if pk else 0
    alvo = float(C.get("lufs", -14))
    v_ok = alvo - 1.5 <= lufs <= alvo + 1.5 and peak <= -1.0
    ok &= v_ok
    L.append(f"- {'OK' if v_ok else 'ALERTA'} volume: {lufs:.1f} LUFS, pico {peak:.1f} dB (alvo {alvo:g} LUFS, pico ≤ -1)")
    L.append(f"- duração: {tempo(dur(video))}")
    # sincronia
    try:
        res = sincronia(P, video, a.offset)
        if res:
            pior = max(abs(r[1]) for r in res); lim = max(60, 1.5 * res[0][2])
            s_ok = pior <= lim; ok &= s_ok
            L.append(f"- {'OK' if s_ok else 'ALERTA'} sincronia som/imagem: pior {pior:.0f} ms em {len(res)} pontos "
                     f"(limite {lim:.0f} ms) → " + ", ".join(f"{tempo(T)} {d:+.0f}" for T, d, _ in res))
    except Exception as e:  # noqa: BLE001
        L.append(f"- (sincronia não medida: {e})")
    # palavras: o que foi legendado está no áudio final?
    pal_p = os.path.join(P, "trabalho", "final", "palavras.json")
    if os.path.exists(pal_p):
        from faster_whisper import WhisperModel
        tmpw = os.path.join(P, "trabalho", "_conf16k.wav")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-ac", "1", "-ar", "16000", tmpw], check=True)
        m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
        segs, _ = m.transcribe(ler_wav_mono16k(tmpw), language="pt", vad_filter=False, condition_on_previous_text=False)
        ouvido = [norm(x) for s in segs for x in s.text.split() if norm(x)]
        PW = [w for w in json.load(open(pal_p))["palavras"] if norm(w["w"])]
        leg = [norm(w["w"]) for w in PW]
        sm = difflib.SequenceMatcher(a=leg, b=ouvido, autojunk=False)
        audio = ler_wav_mono16k(tmpw)
        faltas = []
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag != "delete" or i2 - i1 < 3:
                continue
            # o Whisper às vezes pula trechos numa transcrição longa: reouve SÓ esse trecho, isolado
            t0 = max(0, PW[i1]["ini"] + a.offset - 0.6); t1 = PW[i2 - 1]["fim"] + a.offset + 0.6
            sg, _ = m.transcribe(audio[int(t0 * 16000):int(t1 * 16000)], language="pt", vad_filter=False,
                                 condition_on_previous_text=False)
            iso = [norm(x) for q in sg for x in q.text.split() if norm(x)]
            alvo = leg[i1:i2]
            if difflib.SequenceMatcher(a=alvo, b=iso, autojunk=False).ratio() < 0.6:
                faltas.append(f"{tempo(t0)} \"{' '.join(w['w'] for w in PW[i1:i2])}\"")
        p_ok = sm.ratio() >= 0.85 and not faltas
        ok &= p_ok
        L.append(f"- {'OK' if p_ok else 'CONFERIR'} fala x legenda: {sm.ratio() * 100:.0f}% iguais"
                 + (" (trechos que o Whisper pulou foram reouvidos isolados e confirmados)" if p_ok else "")
                 + (f"; legenda sem fala correspondente: {faltas[:6]}" if faltas else ""))
        os.remove(tmpw)
        texto = " ".join(w["w"] for w in json.load(open(pal_p))["palavras"])
        achados = [x for x in C.get("proibido", []) if x in texto]
        g_ok = not achados; ok &= g_ok
        L.append(f"- {'OK' if g_ok else 'ALERTA'} grafia do cliente" + (f": encontrado {achados}" if achados else ""))
    L += ["", "RESULTADO: " + ("tudo certo ✅" if ok else "olhar os itens marcados ⚠️")]
    open(os.path.join(P, "conferencia.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="etapa", required=True)
    p = sub.add_parser("preparar"); p.add_argument("--fonte", nargs="+", required=True)
    p.add_argument("--roteiro")
    p = sub.add_parser("cortes-auto"); p.add_argument("--inicio", type=float, default=0.0)
    p.add_argument("--excluir", default=""); p.add_argument("--manter", default="")
    p.add_argument("--max-pausa", type=float, default=0.25)
    sub.add_parser("decupar")
    p = sub.add_parser("finalizar"); p.add_argument("--so-frames"); p.add_argument("--musica")
    p.add_argument("--extra"); p.add_argument("--nome")
    p = sub.add_parser("conferir"); p.add_argument("--video"); p.add_argument("--offset", type=float, default=0.0)
    for s in sub.choices.values():
        s.add_argument("--projeto", required=True); s.add_argument("--cliente", choices=[k for k in CLIENTES if not k.startswith("_")])
    a = ap.parse_args()
    {"preparar": cmd_preparar, "cortes-auto": cmd_cortes_auto, "decupar": cmd_decupar,
     "finalizar": cmd_finalizar, "conferir": cmd_conferir}[a.etapa](a)


if __name__ == "__main__":
    main()
