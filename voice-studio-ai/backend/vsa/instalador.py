"""Instala cada modelo separado: ambiente Python próprio + pesos, com retomada e conferência de tamanho."""
import hashlib
import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request

from . import hardware
from .catalogo import AMBIENTES as SPECS, TODOS
from .config import AMBIENTES, LOGS, MODELOS as PASTA
from .motores import Cancelado, gerente, python_do


def _marca(amb):
    return hashlib.sha256(json.dumps(SPECS[amb]["pacotes"]).encode()).hexdigest()[:16]


def ambiente_ok(amb):
    f = AMBIENTES / amb / ".vsa-ok"
    return python_do(amb).exists() and f.exists() and f.read_text().strip() == _marca(amb)


def faltando(modelo):
    return [a for a in TODOS[modelo]["arquivos"] if not (PASTA / modelo / a[2]).is_file() or (PASTA / modelo / a[2]).stat().st_size != a[3]]


def instalado(modelo):
    return ambiente_ok(TODOS[modelo]["ambiente"]) and not faltando(modelo)


def _criar_ambiente(amb, avisar, cancelar):
    esp, py, uv = SPECS[amb], python_do(amb), hardware.uv()
    if not uv:
        raise RuntimeError("o gerenciador de pacotes 'uv' não foi encontrado; rode o iniciar de novo")
    log = LOGS / f"instalar-{amb}.log"
    avisar(fase="Preparando o ambiente Python", pct=1)
    if (AMBIENTES / amb).exists() and not ambiente_ok(amb):
        shutil.rmtree(AMBIENTES / amb)
    extra = [] if esp.get("sem_torch") else ["--torch-backend", "auto"]
    if esp.get("trocas"):
        (LOGS / f"trocas-{amb}.txt").write_text("\n".join(esp["trocas"]) + "\n")
        extra += ["--override", str(LOGS / f"trocas-{amb}.txt")]
    env = dict(os.environ, UV_HTTP_TIMEOUT="300")
    with open(log, "w", encoding="utf-8") as f:
        for args in ([uv, "venv", str(AMBIENTES / amb), "--python", esp["python"]],
                     [uv, "pip", "install", "--python", str(py), *extra, *esp["pacotes"]]):
            p = subprocess.Popen(args, stdout=f, stderr=subprocess.STDOUT, env=env)
            while p.poll() is None:
                if cancelar.is_set():
                    p.kill()
                    p.wait()
                    raise Cancelado()
                time.sleep(0.4)
                avisar(fase="Instalando as bibliotecas do motor", pct=3)
            if p.returncode:
                f.flush()
                fim = " ".join(log.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-4:])
                raise RuntimeError(f"a instalação das bibliotecas falhou: {fim[-500:]}")
    (AMBIENTES / amb / ".vsa-ok").write_text(_marca(amb))


def _baixar(arq, destino, ao_receber, cancelar, tentativas=8):
    repo, rev, nome, total = arq
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_name(destino.name + ".parcial")
    url = f"https://huggingface.co/{repo}/resolve/{rev}/{nome}"
    for n in range(tentativas):
        feito = parcial.stat().st_size if parcial.exists() else 0
        if feito > total:
            parcial.unlink()
            feito = 0
        try:
            if feito < total:
                req = urllib.request.Request(url, headers={"User-Agent": "voice-studio-ai", **({"Range": f"bytes={feito}-"} if feito else {})})
                with urllib.request.urlopen(req, timeout=60) as r:
                    if feito and r.status != 206:
                        feito = 0
                    with open(parcial, "ab" if feito else "wb") as f:
                        while bloco := r.read(1 << 20):
                            if cancelar.is_set():
                                raise Cancelado()
                            f.write(bloco)
                            feito += len(bloco)
                            ao_receber(feito)
            if parcial.stat().st_size == total:
                parcial.replace(destino)
                return
            if parcial.stat().st_size > total:
                parcial.unlink()
        except urllib.error.HTTPError as e:
            if e.code not in (408, 416, 429, 500, 502, 503, 504):
                raise RuntimeError(f"o Hugging Face recusou {nome} (erro {e.code})")
            if e.code == 416:
                parcial.unlink(missing_ok=True)
            espera = e.headers.get("Retry-After") or ""
            _dormir(min(300, int(espera)) if espera.isdigit() else min(120, 5 * 2 ** n), cancelar)
            continue
        except (OSError, TimeoutError):
            pass
        _dormir(min(60, 2 ** n), cancelar)
    raise RuntimeError(f"não consegui baixar {nome} por completo; tente de novo, o download continua de onde parou")


def _dormir(s, cancelar):
    if cancelar.wait(s):
        raise Cancelado()


def instalar(modelo, avisar, cancelar):
    m = TODOS[modelo]
    comp = hardware.compatibilidade(m, hardware.diagnostico())
    if comp["estado"] == "incompativel":
        raise RuntimeError(" ".join(comp["motivos"]))
    pend = faltando(modelo)
    precisa = sum(a[3] for a in pend) / 1e9 + (0 if ambiente_ok(m["ambiente"]) else m["ambiente_mb"] / 1000)
    livre = shutil.disk_usage(PASTA).free / 1e9
    if livre < precisa + 1:
        raise RuntimeError(f"faltam {precisa + 1 - livre:.1f} GB de espaço em disco")
    if not ambiente_ok(m["ambiente"]):
        _criar_ambiente(m["ambiente"], avisar, cancelar)
    total, antes = sum(a[3] for a in m["arquivos"]) or 1, sum(a[3] for a in m["arquivos"]) - sum(a[3] for a in pend)
    for a in pend:
        _baixar(a, PASTA / modelo / a[2], lambda b, base=antes: avisar(
            fase=f"Baixando {(base + b) / 1e9:.2f} de {total / 1e9:.2f} GB", pct=5 + 95 * (base + b) / total), cancelar)
        antes += a[3]
    (PASTA / modelo).mkdir(exist_ok=True)
    avisar(fase="Pronto", pct=100)
    return dict(modelo=modelo)


def remover(modelo):
    gerente.fechar(modelo)
    shutil.rmtree(PASTA / modelo, ignore_errors=True)
    amb = TODOS[modelo]["ambiente"]
    if not any(k != modelo and v["ambiente"] == amb and (PASTA / k).exists() for k, v in TODOS.items()):
        shutil.rmtree(AMBIENTES / amb, ignore_errors=True)
