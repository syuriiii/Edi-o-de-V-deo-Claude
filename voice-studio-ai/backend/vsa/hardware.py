"""Diagnóstico real da máquina e compatibilidade de cada modelo."""
import os
import platform
import shutil
import subprocess
import sys
from functools import lru_cache

import psutil

from .config import CASA


def _cmd(*args, limite=8):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=limite)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def _processador():
    if sys.platform.startswith("linux"):
        try:
            with open("/proc/cpuinfo") as f:
                for l in f:
                    if l.startswith("model name"):
                        return l.split(":", 1)[1].strip()
        except OSError:
            pass
    if sys.platform == "darwin":
        return _cmd("sysctl", "-n", "machdep.cpu.brand_string") or platform.processor()
    return platform.processor() or platform.machine()


def uv():
    pasta = os.path.dirname(sys.executable)
    return shutil.which("uv", path=pasta) or shutil.which("uv")


@lru_cache(maxsize=1)
def _fixo():
    ff = _cmd("ffmpeg", "-version")
    return dict(
        sistema=f"{platform.system()} {platform.release()}", distribuicao=_distro(), arquitetura=platform.machine(),
        processador=_processador(), nucleos=psutil.cpu_count(logical=False) or psutil.cpu_count(), threads=psutil.cpu_count(),
        ram_total_gb=round(psutil.virtual_memory().total / 1e9, 1), python=platform.python_version(),
        ffmpeg=ff.split()[2] if ff else None, uv=(_cmd(uv(), "--version") or "").split(" ")[1:2] if uv() else None,
        apple_silicon=sys.platform == "darwin" and platform.machine() == "arm64")


def _distro():
    try:
        return platform.freedesktop_os_release().get("PRETTY_NAME")
    except (OSError, AttributeError):
        return platform.platform(terse=True)


def gpus():
    saida = _cmd("nvidia-smi", "--query-gpu=name,memory.total,memory.free,driver_version", "--format=csv,noheader,nounits")
    lista = []
    for l in (saida or "").splitlines():
        p = [x.strip() for x in l.split(",")]
        if len(p) == 4 and p[1].isdigit():
            lista.append(dict(nome=p[0], vram_gb=round(int(p[1]) / 1024, 1), vram_livre_gb=round(int(p[2]) / 1024, 1), driver=p[3]))
    return lista


def _cuda():
    import re
    m = re.search(r"CUDA Version:\s*([\d.]+)", _cmd("nvidia-smi") or "")
    return m.group(1) if m else None


def diagnostico():
    mem, disco, g = psutil.virtual_memory(), shutil.disk_usage(CASA), gpus()
    d = dict(_fixo(), ram_livre_gb=round(mem.available / 1e9, 1), disco_livre_gb=round(disco.free / 1e9, 1),
             disco_total_gb=round(disco.total / 1e9, 1), gpus=g, cuda=_cuda() if g else None, pasta=str(CASA))
    if isinstance(d["uv"], list):
        d["uv"] = d["uv"][0] if d["uv"] else None
    return d


def compatibilidade(m, hw):
    """estado: ideal (GPU ou modelo leve) | lento (roda na CPU) | incompativel."""
    motivos = []
    vram = max([g["vram_gb"] for g in hw["gpus"]], default=0)
    falta = (m["download_mb"] + m["ambiente_mb"]) / 1000
    if not hw["ffmpeg"]:
        motivos.append("Falta o FFmpeg neste computador.")
    if m.get("exige_vram") and vram < m["vram_gb"]:
        motivos.append(f"Precisa de {m['vram_gb']} GB de memória de vídeo; esta máquina tem {vram:g} GB." if vram else
                       f"Precisa de placa NVIDIA com {m['vram_gb']} GB; esta máquina não tem placa de vídeo NVIDIA.")
    na_gpu = vram >= m["vram_gb"] > 0
    if not na_gpu and hw["ram_total_gb"] < m["ram_gb"] + 1.5:
        motivos.append(f"Precisa de cerca de {m['ram_gb'] + 1.5:g} GB de RAM; esta máquina tem {hw['ram_total_gb']:g} GB.")
    if motivos:
        return dict(estado="incompativel", dispositivo=None, motivos=motivos)
    avisos = [f"Espaço livre no disco ({hw['disco_livre_gb']:g} GB) menor que o necessário ({falta:.1f} GB)."] if hw["disco_livre_gb"] < falta + 1 else []
    if m.get("online"):
        return dict(estado="ideal", dispositivo="online", motivos=avisos + ["Precisa de internet a cada geração."])
    if na_gpu or m.get("leve"):
        return dict(estado="ideal", dispositivo="cuda" if na_gpu else "cpu", motivos=avisos)
    return dict(estado="lento", dispositivo="mps" if hw.get("apple_silicon") else "cpu",
                motivos=avisos + ["Sem placa de vídeo compatível: funciona no processador, mais devagar que o tempo real."])
