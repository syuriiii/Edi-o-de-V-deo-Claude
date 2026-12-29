import pytest

from vsa import roteiro
from vsa.texto import partir_pausas, preparar


def lido(t):
    return preparar(t)["preparado"]


@pytest.mark.parametrize("de,para", [
    ("Comprei 2 casas.", "Comprei duas casas."),
    ("São R$ 2 milhões.", "São dois milhões de reais."),
    ("Custa R$ 1.250,50.", "Custa mil duzentos e cinquenta reais e cinquenta centavos."),
    ("Às 12h e às 19h30.", "Ao meio-dia e às dezenove e trinta."),
    ("Das 0h às 8h05.", "Da meia-noite às oito horas e cinco minutos."),
    ("Saiu 14:30.", "Saiu quatorze e trinta."),
    ("Leia João 3:16.", "Leia João, capítulo três, versículo dezesseis."),
    ("Em 25/12/2026 nasceu.", "Em vinte e cinco de dezembro de dois mil e vinte e seis nasceu."),
    ("Subiu 10%.", "Subiu dez por cento."),
    ("O 1º lugar.", "O primeiro lugar."),
])
def test_leitura(de, para):
    assert lido(de) == para


def test_sem_numero_nada_muda():
    t = "Hoje eu decidi voltar. E, pela primeira vez, não tive medo do caminho."
    r = preparar(t)
    assert r["preparado"] == t and r["mudancas"] == []


def test_dicionario_do_usuario():
    assert "Taque" in preparar("A TAC cuida de você.", {"TAC": "Taque"})["preparado"]


def test_pausas():
    partes = partir_pausas("Um. [pausa longa] Dois.")
    assert len(partes) >= 2


def test_srt_guarda_tempos_e_cenas_md():
    r = roteiro.ler("1\n00:00:01,000 --> 00:00:03,500\nOlá, mundo.\n\n2\n00:00:04,000 --> 00:00:05,000\nTudo bem?\n", "srt")
    assert "3.5" in repr(r) and "Tudo bem?" in repr(r)
    c = roteiro.ler("# Abertura\nUma frase. Outra frase.\n\n# Fim\nAcabou.", "md")
    assert [x["titulo"] for x in c] == ["Abertura", "Fim"]


def test_nenhuma_palavra_some_na_divisao():
    t = "Ele parou. Olhou para trás! Será que valia a pena? O Dr. Paulo disse que sim, e todos riram."
    assert " ".join(roteiro.frases(t)).split() == t.split()
