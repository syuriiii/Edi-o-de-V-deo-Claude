"""Funções pequenas usadas por todos os módulos. Fonte ÚNICA: nenhum outro arquivo reimplementa isto."""
import json
import os
import subprocess
import wave

import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, "assets")
SR = 16000          # taxa da análise (fala)
SR_MIX = 48000      # taxa da mixagem/entrega


def sh(cmd, quieto=True):
    """Roda um comando (lista). Erro → exceção com o fim do stderr (nada de falha silenciosa)."""
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{cmd[0]} falhou: {r.stderr.strip()[-800:]}")
    if not quieto:
        print(r.stdout)
    return r.stdout


def sonda(arq):
    """Dados do vídeo: dur, fps, w, h (já girado), rotação, transferência de cor."""
    j = json.loads(sh(["ffprobe", "-v", "error", "-show_entries",
                       "format=duration:stream=codec_type,width,height,r_frame_rate,color_transfer,color_primaries"
                       ":stream_side_data=rotation", "-of", "json", arq]))
    v = next((s for s in j["streams"] if s.get("codec_type") == "video"), {})
    n, d = (v.get("r_frame_rate") or "30/1").split("/")
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        rot = int(sd.get("rotation", 0) or 0)
    w, h = v.get("width", 0), v.get("height", 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    trc = v.get("color_transfer", "")
    return {"dur": float(j["format"]["duration"]), "fps": float(n) / float(d or 1), "w": w, "h": h, "rot": rot,
            "hdr": "HLG" if trc == "arib-std-b67" else "PQ" if trc == "smpte2084" else "",
            "prim": v.get("color_primaries", "")}


def filtro_cor(info):
    """Conversão padrão (aprovada): HDR → SDR Rec.709 com hable desat=0. Sem LUT, sem look."""
    if info["hdr"] == "HLG":
        return ("zscale=t=linear:npl=100:tin=arib-std-b67,format=gbrpf32le,zscale=p=bt709,"
                "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    if info["hdr"] == "PQ":
        return ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
    if info["prim"] == "bt2020":
        return "zscale=primaries=709:transfer=709:matrix=709,format=yuv420p"
    return "format=yuv420p"


def extrair_wav(arq, destino, sr=SR, canais=1):
    if not os.path.exists(destino):
        sh(["ffmpeg", "-y", "-v", "error", "-i", arq, "-vn", "-ac", str(canais), "-ar", str(sr),
            "-c:a", "pcm_s16le", destino])
    return destino


def ler_wav(arq):
    with wave.open(arq) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() > 1:
            x = x.reshape(-1, w.getnchannels()).mean(1)
        return x, w.getframerate()


def gravar_wav(arq, x, sr, canais=1):
    x = np.clip(x, -1, 1)
    with wave.open(arq, "wb") as w:
        w.setnchannels(canais)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def db(x, eps=1e-9):
    return 20 * np.log10(np.maximum(np.abs(x), eps))


def rms_quadros(x, sr, janela=0.03):
    n = int(sr * janela)
    m = len(x) // n
    return np.sqrt((x[: m * n].reshape(m, n) ** 2).mean(1) + 1e-12), n


def ler_json(arq, padrao=None):
    if not os.path.exists(arq):
        return padrao
    with open(arq) as f:
        return json.load(f)


def gravar_json(arq, obj):
    os.makedirs(os.path.dirname(os.path.abspath(arq)), exist_ok=True)
    with open(arq, "w") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def perfil(nome):
    """Perfil = padrao.json + perfis/<nome>.json (o específico sobrescreve). Regras ficam em UM lugar."""
    base = ler_json(os.path.join(RAIZ, "perfis", "padrao.json"), {})
    esp = ler_json(os.path.join(RAIZ, "perfis", f"{nome}.json"), {})

    def junta(a, b):
        for k, v in b.items():
            a[k] = junta(dict(a.get(k, {})), v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
        return a
    return junta(base, esp)


def tc(t):
    """Segundos → m:ss.d (curto, para os resumos)."""
    s = "-" if t < 0 else ""
    t = round(abs(t), 1)
    return f"{s}{int(t // 60)}:{t % 60:04.1f}"


def curva_exposicao(k=1.0):
    """Mais exposição sem lavar: sobe os meios-tons, prende o preto e o branco (k=1: moderado, ~+1/2 stop no rosto)."""
    pts = [(0, 0), (0.10, 0.03), (0.30, 0.12), (0.55, 0.15), (0.80, 0.10), (1, 0)]
    return "curves=all='" + " ".join(f"{x:g}/{min(1, x + k * d):.3f}" for x, d in pts) + "'"
