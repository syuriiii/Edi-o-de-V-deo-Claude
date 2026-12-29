import re

import numpy as np
import pytest

from vsa import audio, emocao, legenda, recomendar
from vsa.catalogo import MODELOS

T = 48000


def tom(s, v=0.2, f=220):
    return (v * np.sin(2 * np.pi * f * np.arange(int(s * T)) / T)).astype("float32")


def test_mestre_chega_no_alvo():
    # sinal sintético só para medir o tratamento; não representa voz
    x = np.concatenate([tom(2, .05), tom(2, .1)])
    y, *_ = (lambda r: r if isinstance(r, tuple) else (r,))(audio.masterizar(x, dict(lufs=-16, pico=-1.5, equalizar=False, comprimir=False, fade_in=0, fade_out=0)))
    m = audio.medir(y)
    assert abs(m["lufs"] + 16) < 1 and m["pico"] <= -1.4
    assert abs(len(y) - len(x)) < T * 0.02


def test_aparar_tira_silencio_e_mantem_som():
    x = np.concatenate([np.zeros(T, "float32"), tom(1), np.zeros(T, "float32")])
    y = audio.aparar(x)
    y = y[0] if isinstance(y, tuple) else y
    assert 1.0 <= len(y) / T < 1.4


@pytest.mark.parametrize("f", ["wav", "mp3", "flac"])
def test_exporta(tmp_path, f):
    d = tmp_path / f"a.{f}"
    audio.gravar(d, tom(1), f)
    assert abs(audio.duracao(d) - 1) < 0.08


def test_comparar_fala():
    r = legenda.comparar_fala("ela voltou para casa", "ela voltou para casa")
    assert r["acerto"] == 1
    assert legenda.comparar_fala("ela voltou para casa", "ela voltou casa")["acerto"] < 1
    assert legenda.comparar_fala("o café tá quente", "O café está quente.")["acerto"] == 1


def test_legenda_em_ordem_e_sem_sobrepor():
    pal = legenda.alinhar("Uma frase comprida que precisa ser dividida em mais de um bloco de legenda na tela.", [], 1.0, 6.0)
    b = legenda.blocos(pal)
    assert len(b) >= 2 and all(x["fim"] <= y["inicio"] + 1e-6 for x, y in zip(b, b[1:]))
    assert re.search(r"\d\d:\d\d:\d\d,\d{3} --> ", legenda.srt(b))


def test_nunca_inventa_controle():
    for mid, m in MODELOS.items():
        existe = {c["chave"] for c in m["controles"]}
        for e in emocao.lista():
            d = emocao.dirigir(m, e["id"], 0.8)
            assert set(d["controles"]) <= existe, (mid, e["id"])
            assert not d.get("instrucao") or "instrucao" in m["recursos"], mid


def test_uso_comercial_descarta_licenca_de_pesquisa():
    r = recomendar.recomendar("filme", comercial=True) if any(o == "filme" for o in recomendar.OBJETIVOS) else recomendar.recomendar(next(iter(recomendar.OBJETIVOS)), comercial=True)
    assert "fish-s2-pro" not in [x["modelo"] for x in r["ordem"]]
