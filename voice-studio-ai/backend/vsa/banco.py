"""Banco local (SQLite) com documentos JSON por tipo."""
import json
import sqlite3
import threading
import time
import uuid

from .config import DADOS

_trava = threading.RLock()
_con = sqlite3.connect(DADOS / "estudio.db", check_same_thread=False)
_con.execute("PRAGMA journal_mode=WAL")
_con.execute("CREATE TABLE IF NOT EXISTS docs (tipo TEXT, id TEXT, criado REAL, alterado REAL, json TEXT, PRIMARY KEY (tipo, id))")
_con.execute("CREATE INDEX IF NOT EXISTS i_docs ON docs (tipo, criado DESC)")
_con.commit()


def novo_id():
    return uuid.uuid4().hex[:12]


def salvar(tipo, doc):
    agora = time.time()
    doc.setdefault("id", novo_id())
    doc.setdefault("criado", agora)
    doc["alterado"] = agora
    with _trava:
        _con.execute("INSERT INTO docs VALUES (?,?,?,?,?) ON CONFLICT(tipo,id) DO UPDATE SET alterado=excluded.alterado, json=excluded.json",
                     (tipo, doc["id"], doc["criado"], agora, json.dumps(doc, ensure_ascii=False)))
        _con.commit()
    return doc


def ler(tipo, id):
    with _trava:
        r = _con.execute("SELECT json FROM docs WHERE tipo=? AND id=?", (tipo, id)).fetchone()
    return json.loads(r[0]) if r else None


def listar(tipo, limite=1000):
    with _trava:
        rs = _con.execute("SELECT json FROM docs WHERE tipo=? ORDER BY criado DESC LIMIT ?", (tipo, limite)).fetchall()
    return [json.loads(r[0]) for r in rs]


def apagar(tipo, id):
    with _trava:
        n = _con.execute("DELETE FROM docs WHERE tipo=? AND id=?", (tipo, id)).rowcount
        _con.commit()
    return n > 0


def mudar(tipo, id, funcao):
    """Lê, altera e grava sem deixar outra escrita entrar no meio."""
    with _trava:
        d = ler(tipo, id)
        if d is None:
            return None
        funcao(d)
        return salvar(tipo, d)
