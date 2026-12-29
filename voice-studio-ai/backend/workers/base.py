"""Protocolo comum dos motores: uma linha JSON por pedido no stdin, uma linha JSON por resposta no stdout.

Cada motor roda no próprio processo e no próprio ambiente Python. Encerrar o processo devolve 100% da RAM/VRAM.
As bibliotecas escrevem no stdout à vontade: ele é desviado para o log, e só o protocolo usa o canal original.
"""
import json
import os
import random
import sys
import time
import traceback

_canal = os.fdopen(os.dup(1), "w", encoding="utf-8", buffering=1)
os.dup2(2, 1)
sys.stdout = sys.stderr


def emitir(**dados):
    _canal.write(json.dumps(dados, ensure_ascii=False) + "\n")
    _canal.flush()


def escolher_dispositivo():
    import torch
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def semear(semente):
    import numpy as np
    import torch
    if semente is None:
        semente = random.randint(1, 2**31 - 1)
    random.seed(semente)
    np.random.seed(semente % (2**32))
    torch.manual_seed(semente)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(semente)
    return semente


def tipo_cpu():
    """bfloat16 só quando o processador tem instrução própria; senão float32 é mais rápido e seguro."""
    import torch
    try:
        with open("/proc/cpuinfo") as f:
            flags = f.read()
        if "avx512_bf16" in flags or "amx_bf16" in flags:
            return torch.bfloat16
    except OSError:
        pass
    return torch.float32


def tipo_gpu():
    import torch
    return torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float32


def memoria():
    dados = {}
    try:
        import psutil
        info = psutil.Process().memory_info()
        dados["ram_mb"] = round(info.rss / 1e6)
        dados["ram_pico_mb"] = round(getattr(info, "peak_wset", 0) / 1e6) or None
    except ImportError:
        pass
    try:
        import resource
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        dados["ram_pico_mb"] = round(r / 1e6) if sys.platform == "darwin" else round(r * 1024 / 1e6)
    except ImportError:
        pass
    t = sys.modules.get("torch")
    if t is not None and t.cuda.is_available():
        dados["vram_mb"] = round(t.cuda.memory_allocated() / 1e6)
        dados["vram_pico_mb"] = round(t.cuda.max_memory_allocated() / 1e6)
    return dados


def salvar(caminho, onda, taxa):
    import numpy as np
    import soundfile as sf
    onda = np.asarray(onda, dtype="float32").squeeze()
    if onda.ndim != 1 or onda.size == 0:
        raise RuntimeError("o modelo não devolveu áudio")
    if not np.isfinite(onda).all():
        raise RuntimeError("o modelo devolveu áudio corrompido (NaN/Inf)")
    # float preserva o que o modelo gerou, sem estourar em picos acima de 0 dB
    sf.write(caminho, onda, taxa, subtype="FLOAT")
    return onda.size / taxa


def servir(motor):
    """motor: objeto com carregar(pasta, opcoes) -> dict e gerar(pedido, progresso) -> (onda, taxa, dict)."""
    for linha in sys.stdin:
        linha = linha.strip()
        if not linha:
            continue
        ped = json.loads(linha)
        pid, inicio = ped.get("id"), time.time()
        try:
            if ped["cmd"] == "carregar":
                info = motor.carregar(ped["pasta"], ped.get("opcoes") or {}) or {}
                emitir(id=pid, ok=True, segundos=round(time.time() - inicio, 2), memoria=memoria(), **info)
            elif ped["cmd"] == "gerar":
                def progresso(**d):
                    emitir(id=pid, evento="progresso", **d)
                onda, taxa, extra = motor.gerar(ped, progresso)
                dur = salvar(ped["saida"], onda, taxa)
                emitir(id=pid, ok=True, segundos=round(time.time() - inicio, 2), duracao=dur, taxa=taxa,
                       memoria=memoria(), **(extra or {}))
            elif ped["cmd"] == "transcrever":
                r = motor.transcrever(ped)
                emitir(id=pid, ok=True, segundos=round(time.time() - inicio, 2), memoria=memoria(), **r)
            elif ped["cmd"] == "sair":
                return
            else:
                raise ValueError(f"comando desconhecido: {ped['cmd']}")
        except Exception as e:  # o processo segue vivo para o próximo pedido
            traceback.print_exc()
            emitir(id=pid, ok=False, erro=f"{type(e).__name__}: {e}")
