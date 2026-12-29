from fastapi.testclient import TestClient

from vsa.app import app

c = TestClient(app, base_url="http://127.0.0.1:8765", client=("127.0.0.1", 5000))


def test_projeto_nasce_edita_e_some():
    p = c.post("/api/projetos", json=dict(nome="Teste", texto="# Um\nPrimeira frase. Segunda frase.\n\n# Dois\nFim.")).json()
    assert [len(x["trechos"]) for x in p["cenas"]] == [2, 1]
    t = p["cenas"][0]["trechos"][0]["id"]
    p = c.patch(f"/api/projetos/{p['id']}/trechos/{t}", json=dict(texto="Agora são 3 horas.")).json()
    assert p["cenas"][0]["trechos"][0]["preparado"] == "Agora são três horas."
    p = c.post(f"/api/projetos/{p['id']}/trechos/{t}", json=dict(acao="descer")).json()
    assert p["cenas"][0]["trechos"][1]["id"] == t
    assert c.delete(f"/api/projetos/{p['id']}").status_code == 200
    assert c.get(f"/api/projetos/{p['id']}").status_code == 404


def test_modelo_nao_instalado_da_erro_claro():
    r = c.post("/api/gerar", json=dict(modelo="kokoro", voz_id="kokoro.pf_dora", texto="Oi."))
    assert r.status_code == 400 and "instal" in r.json()["detail"].lower()


def test_clonar_exige_autorizacao():
    r = c.post("/api/vozes/clonar", data=dict(nome="X", dono="Alguém", autorizado="false"), files=dict(audio_ref=("a.wav", b"RIFF", "audio/wav")))
    assert r.status_code == 400 and "autoriza" in r.json()["detail"].lower()


def test_nao_sai_da_pasta():
    p = c.post("/api/projetos", json=dict(nome="A", texto="Oi.")).json()
    assert c.get(f"/api/projetos/{p['id']}/arquivos/..%2F..%2F..%2Festudio.db").status_code == 404


def test_site_de_fora_e_barrado():
    assert c.get("/api/vozes", headers={"host": "malicioso.com"}).status_code in (400, 403)
    assert c.post("/api/cache/limpar", headers={"origin": "https://malicioso.com"}).status_code in (400, 403)
