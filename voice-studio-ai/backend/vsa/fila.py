"""Filas de tarefas: uma de geração (um modelo por vez, para não disputar memória) e uma de instalação."""
import json
import queue
import threading
import time
import traceback

from .banco import novo_id
from .config import LOGS
from .motores import Cancelado


class Tarefa:
    def __init__(self, tipo, titulo, funcao, alvo=None):
        self.id, self.tipo, self.titulo, self.funcao, self.alvo = novo_id(), tipo, titulo, funcao, alvo
        self.estado, self.pct, self.fase, self.erro, self.resultado = "na fila", 0.0, "Esperando a vez", None, None
        self.criada, self.inicio, self.fim, self.cancelar = time.time(), None, None, threading.Event()
        self.extra = {}

    def avisar(self, fase=None, pct=None, **extra):
        if fase is not None:
            self.fase = fase
        if pct is not None:
            self.pct = round(min(100.0, max(self.pct if self.tipo == "geracao" else 0, pct)), 1)
        self.extra.update(extra)

    def publico(self):
        return dict(id=self.id, tipo=self.tipo, titulo=self.titulo, alvo=self.alvo, estado=self.estado, pct=self.pct, fase=self.fase, erro=self.erro,
                    resultado=self.resultado, criada=self.criada, inicio=self.inicio, fim=self.fim,
                    segundos=round((self.fim or time.time()) - self.inicio, 1) if self.inicio else 0, **self.extra)


class Fila:
    def __init__(self):
        self.tarefas, self.filas, self.trava = {}, {"geracao": queue.Queue(), "instalacao": queue.Queue()}, threading.Lock()
        for nome in self.filas:
            threading.Thread(target=self._rodar, args=(nome,), daemon=True, name=f"fila-{nome}").start()

    def por(self, tipo, titulo, funcao, alvo=None):
        t = Tarefa(tipo, titulo, funcao, alvo)
        with self.trava:
            self.tarefas[t.id] = t
            prontas = [k for k, v in self.tarefas.items() if v.fim]
            for k in prontas[:-150]:
                del self.tarefas[k]
        self.filas[tipo].put(t)
        return t

    def _rodar(self, nome):
        while True:
            t = self.filas[nome].get()
            if t.cancelar.is_set():
                t.estado, t.fase, t.fim = "cancelada", "Cancelada", time.time()
                continue
            t.estado, t.inicio = "rodando", time.time()
            try:
                t.resultado = t.funcao(t)
                t.estado, t.pct, t.fase = "pronta", 100.0, "Pronto"
            except Cancelado:
                t.estado, t.fase = "cancelada", "Cancelada"
            except Exception as e:
                t.estado, t.fase, t.erro = "erro", "Falhou", str(e) or type(e).__name__
                with open(LOGS / "erros.log", "a", encoding="utf-8") as f:
                    f.write(f"\n== {time.strftime('%F %T')} {t.titulo}\n{traceback.format_exc()}")
            t.fim = time.time()
            with open(LOGS / "tarefas.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(t.publico(), ensure_ascii=False) + "\n")

    def listar(self):
        return [t.publico() for t in sorted(self.tarefas.values(), key=lambda t: -t.criada)]

    def cancelar(self, id):
        t = self.tarefas.get(id)
        if not t or t.fim:
            return False
        t.cancelar.set()
        if t.estado == "na fila":
            t.estado, t.fase, t.fim = "cancelada", "Cancelada", time.time()
        else:
            t.fase = "Cancelando"
        return True


fila = Fila()
