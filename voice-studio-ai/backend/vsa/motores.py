"""Processos dos motores: abre sob demanda, conversa por JSON, encerra para devolver memória."""
import json
import os
import queue
import subprocess
import sys
import threading
import time

import psutil

from . import hardware
from .catalogo import TODOS
from .config import AMBIENTES, LOGS, MODELOS as PASTA_MODELOS, OCIOSO_MIN, OPERARIOS


class Cancelado(Exception):
    pass


class ErroMotor(RuntimeError):
    pass


def python_do(ambiente):
    base = AMBIENTES / ambiente
    return base / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


class Processo:
    def __init__(self, modelo):
        m = TODOS[modelo]
        self.modelo, self.info, self.usado, self.n = modelo, {}, time.time(), 0
        self.log = open(LOGS / f"motor-{modelo}.log", "a", encoding="utf-8")
        amb = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", TOKENIZERS_PARALLELISM="false")
        if not m.get("online"):
            amb.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")  # nenhum modelo local acessa a internet para gerar
        self.p = subprocess.Popen([str(python_do(m["ambiente"])), str(OPERARIOS / f"{m['operario']}_worker.py")],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=self.log, text=True, encoding="utf-8", env=amb)
        self.fila = queue.Queue()
        threading.Thread(target=self._ler, daemon=True).start()

    def _ler(self):
        for l in self.p.stdout:
            try:
                self.fila.put(json.loads(l))
            except ValueError:
                self.log.write(l)
        self.fila.put(None)

    def pedir(self, pedido, progresso=None, cancelar=None):
        self.n += 1
        pedido["id"] = self.n
        try:
            self.p.stdin.write(json.dumps(pedido, ensure_ascii=False) + "\n")
            self.p.stdin.flush()
        except OSError:
            raise ErroMotor(self._morte())
        while True:
            if cancelar is not None and cancelar.is_set():
                self.encerrar()  # interrompe de verdade: o modelo para de calcular agora
                raise Cancelado()
            try:
                r = self.fila.get(timeout=0.25)
            except queue.Empty:
                continue
            if r is None:
                raise ErroMotor(self._morte())
            if r.get("id") != self.n:
                continue
            if r.get("evento") == "progresso":
                if progresso:
                    progresso(r)
                continue
            self.usado = time.time()
            if not r["ok"]:
                raise ErroMotor(r["erro"])
            return r

    def _morte(self):
        cod = self.p.wait()
        if cod in (-9, 137):
            return "o sistema encerrou o motor por falta de memória"
        return f"o motor fechou sozinho (código {cod}); veja {LOGS / f'motor-{self.modelo}.log'}"

    def vivo(self):
        return self.p.poll() is None

    def encerrar(self):
        if self.vivo():
            self.p.kill()
            self.p.wait()
        self.log.close()


class Gerente:
    def __init__(self):
        self.abertos, self.trava, self.em_uso = {}, threading.RLock(), None
        threading.Thread(target=self._vigia, daemon=True).start()

    def _vigia(self):
        while True:
            time.sleep(20)
            with self.trava:
                for k, p in list(self.abertos.items()):
                    if k != self.em_uso and (not p.vivo() or time.time() - p.usado > OCIOSO_MIN * 60):
                        self.fechar(k)

    def fechar(self, modelo):
        with self.trava:
            p = self.abertos.pop(modelo, None)
            if p:
                p.encerrar()
        return p is not None

    def _abrir_espaco(self, modelo):
        """Fecha os motores parados há mais tempo até caber o próximo na VRAM (ou na RAM)."""
        m, hw_g = TODOS[modelo], hardware.gpus()
        na_gpu = bool(hw_g) and max(g["vram_gb"] for g in hw_g) >= m["vram_gb"] > 0

        def cabe():
            if na_gpu:
                return max(g["vram_livre_gb"] for g in hardware.gpus()) >= m["vram_gb"]
            mem = psutil.virtual_memory()
            # "disponível" conta os pesos mapeados dos modelos abertos como se fossem livres; por isso soma também o que cada um precisa
            abertos = sum(TODOS[k]["ram_gb"] for k in self.abertos if k != modelo)
            return mem.available / 1e9 >= m["ram_gb"] + 0.7 and abertos + m["ram_gb"] <= mem.total / 1e9 - 1.5
        while not cabe():
            parados = sorted((p.usado, k) for k, p in self.abertos.items() if k != modelo)
            if not parados:
                break
            self.fechar(parados[0][1])
            time.sleep(0.5)

    def carregar(self, modelo, cancelar=None):
        with self.trava:
            p = self.abertos.get(modelo)
            if p and p.vivo():
                self.em_uso = modelo
                return p
            self.fechar(modelo)
            self._abrir_espaco(modelo)
            p = self.abertos[modelo] = Processo(modelo)
            self.em_uso = modelo
        try:
            p.info = p.pedir(dict(cmd="carregar", pasta=str(PASTA_MODELOS / modelo), opcoes=TODOS[modelo].get("opcoes")), cancelar=cancelar)
        except Exception:
            self.fechar(modelo)
            raise
        return p

    def executar(self, modelo, pedido, progresso=None, cancelar=None, ao_carregar=None):
        try:
            if ao_carregar and not (modelo in self.abertos and self.abertos[modelo].vivo()):
                ao_carregar()
            p = self.carregar(modelo, cancelar)
            r = p.pedir(pedido, progresso, cancelar)
            p.info["memoria"] = r.get("memoria") or p.info.get("memoria")
            return dict(r, dispositivo=p.info.get("dispositivo"))
        finally:
            self.em_uso = None

    def estado(self):
        with self.trava:
            saida = []
            for k, p in self.abertos.items():
                if p.vivo():
                    try:
                        ram = round(psutil.Process(p.p.pid).memory_info().rss / 1e6)
                    except psutil.Error:
                        ram = None
                    saida.append(dict(modelo=k, dispositivo=p.info.get("dispositivo"), ram_mb=ram, ocupado=k == self.em_uso,
                                      vram_mb=(p.info.get("memoria") or {}).get("vram_mb"), parado_s=round(time.time() - p.usado)))
            return saida


gerente = Gerente()
