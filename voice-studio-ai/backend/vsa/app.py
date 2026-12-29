import shutil
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from . import audio, banco, emocao, geracao, hardware, instalador, projetos, roteiro, texto
from .catalogo import MODELOS, TODOS, publico, tem
from .config import DIST, PROJETOS, REFERENCIAS, VERSAO
from .fila import fila
from .motores import gerente
from .recomendar import OBJETIVOS, recomendar


@asynccontextmanager
async def _vida(app):
    geracao.semear_vozes()
    yield
    for k in list(gerente.abertos):
        gerente.fechar(k)

app = FastAPI(title="Voice Studio AI", version=VERSAO, lifespan=_vida)
LOCAIS = {"127.0.0.1", "localhost", "[::1]", "::1", "testserver"}


@app.middleware("http")
async def so_local(req: Request, seguir):
    """O estúdio não tem senha: aceita só esta máquina, e nenhum outro site aberto no navegador pode usar a API."""
    origem = req.headers.get("origin")
    if req.url.hostname not in LOCAIS or (origem and urlparse(origem).hostname not in LOCAIS):
        return JSONResponse(dict(detail="acesso permitido só neste computador"), 403)
    return await seguir(req)


@app.exception_handler(ValueError)
async def _valor(_, e):
    return JSONResponse(dict(detail=str(e)), 400)


@app.exception_handler(KeyError)
async def _chave(_, e):
    return JSONResponse(dict(detail=str(e.args[0]) if e.args else "não encontrado"), 404)


def _ou404(d, nome="item"):
    if d is None:
        raise HTTPException(404, f"{nome} não encontrado")
    return d


# ---------- sistema e modelos
@app.get("/api/sistema")
def sistema():
    return dict(versao=VERSAO, hardware=hardware.diagnostico(), motores=gerente.estado())


@app.get("/api/modelos")
def modelos():
    hw = hardware.diagnostico()
    abertos = {m["modelo"]: m for m in gerente.estado()}
    lista = []
    for m in TODOS.values():
        comp = hardware.compatibilidade(m, hw)
        alt = [x["nome"] for x in MODELOS.values() if x["id"] != m["id"] and set(m["recursos"]) & set(x["recursos"]) - {"voz_padrao"}
               and hardware.compatibilidade(x, hw)["estado"] != "incompativel"][:3] if comp["estado"] == "incompativel" else []
        falta = instalador.faltando(m["id"])
        lista.append(dict(publico(m), compatibilidade=comp, alternativas=alt, instalado=instalador.instalado(m["id"]), ambiente_pronto=instalador.ambiente_ok(m["ambiente"]),
                          falta_mb=round(sum(a[3] for a in falta) / 1e6), aberto=abertos.get(m["id"])))
    return dict(modelos=lista, objetivos=[dict(id=k, nome=v[0], emocao=v[2]) for k, v in OBJETIVOS.items()], emocoes=emocao.lista())


def _modelo(id):
    if id not in TODOS:
        raise HTTPException(404, "modelo não encontrado")
    return TODOS[id]


@app.post("/api/modelos/{id}/instalar")
def instalar(id: str):
    m = _modelo(id)
    for t in fila.tarefas.values():
        if t.alvo == id and t.tipo == "instalacao" and not t.fim:
            return t.publico()
    return fila.por("instalacao", f"Instalar {m['nome']}", lambda t: instalador.instalar(id, t.avisar, t.cancelar), id).publico()


@app.delete("/api/modelos/{id}")
def desinstalar(id: str):
    _modelo(id)
    if gerente.em_uso == id:
        raise HTTPException(409, "o modelo está gerando agora")
    instalador.remover(id)
    return dict(ok=True)


@app.post("/api/modelos/{id}/fechar")
def fechar(id: str):
    _modelo(id)
    if gerente.em_uso == id:
        raise HTTPException(409, "o modelo está gerando agora; cancele a tarefa antes")
    return dict(ok=gerente.fechar(id))


class PedRec(BaseModel):
    objetivo: str
    comercial: bool = True
    permitir_online: bool = False
    precisa_clonar: bool = False


@app.post("/api/recomendar")
def rec(p: PedRec):
    if p.objetivo not in OBJETIVOS:
        raise HTTPException(400, "objetivo desconhecido")
    return recomendar(**p.model_dump())


# ---------- tarefas
@app.get("/api/tarefas")
def tarefas():
    return fila.listar()


@app.get("/api/tarefas/{id}")
def tarefa(id: str):
    return _ou404(fila.tarefas.get(id), "tarefa").publico()


@app.post("/api/tarefas/{id}/cancelar")
def cancelar(id: str):
    return dict(ok=fila.cancelar(id))


# ---------- texto e emoção
class PedTexto(BaseModel):
    texto: str = Field(max_length=200000)


@app.post("/api/texto/preparar")
def preparar(p: PedTexto):
    return texto.preparar(p.texto, geracao.dicionario())


@app.get("/api/texto/dicionario")
def ver_dic():
    return geracao.dicionario()


@app.put("/api/texto/dicionario")
def por_dic(termos: dict[str, str]):
    termos = {k.strip(): v.strip() for k, v in termos.items() if k.strip() and v.strip()}
    banco.salvar("config", dict(id="dicionario", termos=termos))
    return termos


class PedEmocao(BaseModel):
    texto: str = Field(max_length=200000)
    modelo: str | None = None


@app.post("/api/emocao/analisar")
def analisar(p: PedEmocao):
    m, saida = MODELOS.get(p.modelo or ""), []
    for c in roteiro.ler(p.texto):
        for t in c["trechos"]:
            a = emocao.analisar(t["texto"])
            saida.append(dict(a, texto=t["texto"], cena=c["titulo"], falante=t["falante"], direcao=emocao.dirigir(m, a["emocao"], a["intensidade"]) if m else None))
    return saida


@app.get("/api/emocao/dirigir")
def dirigir(modelo: str, emocao_id: str, intensidade: float = 0.6):
    if modelo not in MODELOS:
        raise HTTPException(404, "modelo não encontrado")
    return emocao.dirigir(MODELOS[modelo], emocao_id, intensidade)


# ---------- vozes
CAMPOS_VOZ = {"nome", "genero", "idade", "timbre", "personalidade", "sotaque", "idioma", "estilo", "controles", "favorito", "descricao", "texto_referencia", "modelo"}


@app.get("/api/vozes")
def vozes():
    lista = banco.listar("voz")
    for v in lista:
        v["modelos"] = [m for m in MODELOS if geracao.compativel(m, v) is None]
        v["disponivel"] = any(instalador.instalado(m) for m in v["modelos"])
    return sorted(lista, key=lambda v: (not v["favorito"], v["origem"] == "pronta", not v["disponivel"], v["nome"]))


@app.patch("/api/vozes/{id}")
def mudar_voz(id: str, d: dict):
    def f(v):
        for k, x in d.items():
            if k in CAMPOS_VOZ and not (v["origem"] == "pronta" and k in ("modelo", "descricao")):
                v[k] = x
    return _ou404(banco.mudar("voz", id, f), "voz")


@app.delete("/api/vozes/{id}")
def apagar_voz(id: str):
    v = _ou404(banco.ler("voz", id), "voz")
    if v["origem"] == "pronta":
        raise HTTPException(400, "as vozes que vêm nos modelos não podem ser apagadas")
    if v.get("referencia"):
        (REFERENCIAS / v["referencia"]).unlink(missing_ok=True)
    banco.apagar("voz", id)
    return dict(ok=True)


def _perfil(d, **fixo):
    base = dict(nome="Voz sem nome", genero="Não informado", idade="", timbre="", personalidade="", sotaque="", idioma="Português do Brasil", modelo=None, voz=None,
                descricao="", estilo="", referencia=None, texto_referencia=None, controles={}, favorito=False, amostra=None)
    base.update({k: v for k, v in d.items() if k in CAMPOS_VOZ and v not in (None, "")})
    return dict(base, **fixo)


@app.post("/api/vozes/clonar")
def clonar(audio_ref: UploadFile = File(...), nome: str = Form(...), dono: str = Form(...), autorizado: bool = Form(...), texto_referencia: str = Form(""),
           modelo: str = Form(""), genero: str = Form(""), idade: str = Form(""), sotaque: str = Form(""), inicio: float = Form(0.0)):
    if not autorizado or not dono.strip():
        raise HTTPException(400, "Só clone a sua própria voz ou uma voz autorizada: confirme a autorização e diga de quem é a voz.")
    if not nome.strip():
        raise HTTPException(400, "Dê um nome para a voz.")
    id = banco.novo_id()
    destino = REFERENCIAS / f"{id}.wav"
    with tempfile.TemporaryDirectory() as tmp:
        bruto = Path(tmp) / "entrada"
        with open(bruto, "wb") as f:
            shutil.copyfileobj(audio_ref.file, f)
        if bruto.stat().st_size > 300e6:
            raise HTTPException(400, "arquivo grande demais (máximo 300 MB)")
        try:
            r = audio.preparar_referencia(bruto, destino, inicio)
        except RuntimeError:
            raise HTTPException(400, "não consegui abrir este arquivo de áudio")
    import time
    v = _perfil(dict(nome=nome.strip(), genero=genero, idade=idade, sotaque=sotaque, texto_referencia=texto_referencia.strip(), modelo=modelo or None), id=id, origem="clonada",
                referencia=destino.name, duracao_referencia=r["duracao"], avisos=r["avisos"], consentimento=dict(dono=dono.strip(), declarado_em=time.time()))
    banco.salvar("voz", v)
    t = None
    if not v["texto_referencia"] and instalador.instalado("whisper"):
        def ouvir(tf):
            tf.avisar(fase="Transcrevendo a amostra", pct=10)
            tx = geracao.transcrever(destino, tf)["texto"]
            banco.mudar("voz", id, lambda d: d.update(texto_referencia=d["texto_referencia"] or tx, transcricao_automatica=True))
            return dict(voz=id, texto=tx)
        t = fila.por("geracao", f"Transcrever a amostra de {v['nome']}", ouvir, id).publico()
    return dict(voz=v, tarefa=t)


class PedPerfil(BaseModel):
    geracao: str
    dados: dict


@app.post("/api/vozes/de-geracao")
def voz_de_geracao(p: PedPerfil):
    """Transforma uma voz criada por descrição em perfil fixo: a fala gerada vira a amostra."""
    g = _ou404(banco.ler("geracao", p.geracao), "geração")
    if not tem(g["modelo"], "desenho") or not g["descricao"]:
        raise HTTPException(400, "só uma voz criada por descrição pode virar perfil novo")
    id = banco.novo_id()
    destino = REFERENCIAS / f"{id}.wav"
    r = audio.preparar_referencia(geracao.arquivo(g), destino)
    alvo = p.dados.get("modelo") or (g["modelo"] if tem(g["modelo"], "clonagem") else None)
    v = _perfil(dict(p.dados, descricao=g["descricao"], texto_referencia=g["preparado"], modelo=alvo), id=id, origem="criada", referencia=destino.name,
                duracao_referencia=r["duracao"], avisos=r["avisos"], amostra=g["id"], criada_com=g["modelo"])
    return banco.salvar("voz", v)


@app.get("/api/vozes/{id}/referencia")
def ouvir_ref(id: str):
    v = _ou404(banco.ler("voz", id), "voz")
    if not v.get("referencia"):
        raise HTTPException(404, "esta voz não tem amostra gravada")
    return FileResponse(REFERENCIAS / v["referencia"], media_type="audio/wav")


AMOSTRA = "Olá! Esta é a minha voz. Hoje eu vou contar uma história que começa com uma decisão simples."


@app.post("/api/vozes/{id}/amostra")
def amostra(id: str, modelo: str | None = None):
    v = _ou404(banco.ler("voz", id), "voz")
    opcoes = [m for m in ([modelo] if modelo else [v["modelo"], *MODELOS]) if m and geracao.compativel(m, v) is None and instalador.instalado(m)]
    if not opcoes:
        raise HTTPException(400, "nenhum modelo instalado fala com esta voz")

    def f(t):
        g = geracao.gerar(dict(modelo=opcoes[0], voz_id=id, texto=AMOSTRA, origem=dict(tipo="amostra")), t)
        banco.mudar("voz", id, lambda d: d.update(amostra=g["id"]))
        return dict(geracao=g["id"], voz=id)
    return fila.por("geracao", f"Amostra de {v['nome']}", f, id).publico()


# ---------- geração
class PedGerar(BaseModel):
    modelo: str
    texto: str = Field(min_length=1, max_length=20000)
    original: str | None = None
    preparar: bool = False
    voz_id: str | None = None
    voz: str | None = None
    descricao: str | None = None
    instrucao: str | None = None
    emocao: str | None = None
    intensidade: float = Field(0.6, ge=0, le=1)
    controles: dict[str, float | None] = {}
    velocidade_pos: float = 1.0
    semente: int | None = None
    conferir: bool = False


def _pronto(p: PedGerar):
    d = p.model_dump(exclude={"preparar", "conferir"})
    if p.preparar:
        d["original"], d["texto"] = p.texto, texto.preparar(p.texto, geracao.dicionario())["preparado"]
    return d


@app.post("/api/gerar")
def gerar(p: PedGerar):
    d = _pronto(p)
    geracao.montar_pedido(d)

    def f(t):
        g = geracao.gerar(d, t, (0, 90 if p.conferir else 100))
        if p.conferir:
            t.avisar(fase="Ouvindo o resultado")
            geracao.conferir_se_der(g["id"], t)
        return dict(geracao=g["id"])
    return fila.por("geracao", d["texto"][:60], f).publico()


class PedComparar(BaseModel):
    texto: str = Field(min_length=1, max_length=2000)
    preparar: bool = True
    itens: list[dict] = Field(min_length=1, max_length=10)
    conferir: bool = True
    emocao: str | None = None
    intensidade: float = 0.6


@app.post("/api/comparar")
def comparar(p: PedComparar):
    peds = [_pronto(PedGerar(**{**dict(emocao=p.emocao, intensidade=p.intensidade), **i, "texto": p.texto, "preparar": p.preparar})) for i in p.itens]
    for d in peds:
        geracao.montar_pedido(d)
    c = banco.salvar("comparacao", dict(texto=p.texto, itens=[dict(modelo=d["modelo"], voz_id=d["voz_id"], geracao=None, erro=None) for d in peds], favorito=None))

    def f(t):
        ouvir = p.conferir and instalador.instalado("whisper")
        for i, d in enumerate(peds):
            t.avisar(item=i + 1, itens=len(peds))
            try:
                g = geracao.gerar(dict(d, origem=dict(tipo="comparacao", comparacao=c["id"])), t, (100 * i / len(peds), 100 * (i + 0.95) / len(peds)))
                novo = dict(geracao=g["id"])
            except (RuntimeError, ValueError) as e:
                novo = dict(erro=str(e))
            banco.mudar("comparacao", c["id"], lambda x, i=i, n=novo: x["itens"][i].update(n))
            if ouvir and novo.get("geracao"):
                t.avisar(fase="Ouvindo o resultado")
                geracao.conferir_se_der(novo["geracao"], t)
        return dict(comparacao=c["id"])
    return dict(comparacao=c["id"], tarefa=fila.por("geracao", f"Comparar {len(peds)} versões", f, c["id"]).publico())


@app.get("/api/comparacoes")
def comparacoes():
    return [dict(id=c["id"], texto=c["texto"], criado=c["criado"], versoes=len(c["itens"])) for c in banco.listar("comparacao", 100)]


@app.get("/api/comparacoes/{id}")
def comparacao(id: str):
    c = _ou404(banco.ler("comparacao", id), "comparação")
    for i in c["itens"]:
        i["dados"] = banco.ler("geracao", i["geracao"]) if i["geracao"] else None
    return c


@app.patch("/api/comparacoes/{id}")
def fav_comparacao(id: str, d: dict):
    return _ou404(banco.mudar("comparacao", id, lambda c: c.update(favorito=d.get("favorito"))), "comparação")


@app.get("/api/geracoes")
def geracoes(limite: int = 200):
    return banco.listar("geracao", min(limite, 2000))


@app.get("/api/geracoes/{id}")
def uma(id: str):
    return _ou404(banco.ler("geracao", id), "geração")


NOTAS = {"naturalidade", "emocao", "pronuncia"}


@app.patch("/api/geracoes/{id}")
def mudar_ger(id: str, d: dict):
    def f(g):
        if "favorito" in d:
            g["favorito"] = bool(d["favorito"])
        for k, v in (d.get("avaliacao") or {}).items():
            if k in NOTAS and (v is None or v in (1, 2, 3, 4, 5)):
                g["avaliacao"][k] = v
    return _ou404(banco.mudar("geracao", id, f), "geração")


@app.delete("/api/geracoes/{id}")
def apagar_ger(id: str):
    g = _ou404(banco.ler("geracao", id), "geração")
    for p in banco.listar("projeto"):
        if any(id in t["takes"] for _, t in projetos.trechos(p)):
            raise HTTPException(409, f"este áudio é usado no projeto “{p['nome']}”")
    banco.apagar("geracao", id)
    if not any(x["arquivo"] == g["arquivo"] for x in banco.listar("geracao", 100000)):
        geracao.arquivo(g).unlink(missing_ok=True)
    return dict(ok=True)


@app.post("/api/geracoes/{id}/conferir")
def conferir(id: str):
    _ou404(banco.ler("geracao", id), "geração")
    return fila.por("geracao", "Conferir a fala", lambda t: geracao.conferir(id, t), id).publico()


def _audio_ger(id):
    g = _ou404(banco.ler("geracao", id), "geração")
    f = geracao.arquivo(g)
    if not f.exists():
        raise HTTPException(410, "o áudio desta geração foi apagado do cache")
    return g, f


@app.get("/api/geracoes/{id}/audio")
def audio_ger(id: str, formato: str = "wav", tratado: bool = False, baixar: bool = False):
    if formato not in audio.FORMATOS:
        raise HTTPException(400, "formato inválido")
    g, f = _audio_ger(id)
    nome = f"{projetos.slug(g['texto'], 30)}-{g['modelo']}.{formato}"
    vel = g.get("velocidade_pos") or 1.0
    if tratado or vel != 1.0 or formato != "wav" or baixar:
        destino = f.parent / f"{f.stem}-{'t' if tratado else 'c'}{vel:g}.{formato}"
        if not destino.exists():
            tmp = destino.with_name("tmp-" + destino.name)
            if tratado:
                audio.gravar(tmp, audio.masterizar(audio.tratar_trecho(f, audio.PADRAO, vel), {}), formato)
            elif vel != 1.0:
                audio.gravar(tmp, audio.filtrar(audio.ler(f), f"atempo={vel}"), formato)
            else:
                audio.converter(f, tmp, formato)
            tmp.replace(destino)
        f = destino
    return FileResponse(f, media_type=audio.MIME[formato], filename=nome if baixar else None)


@app.get("/api/geracoes/{id}/onda")
def onda(id: str, pontos: int = 240):
    return audio.picos(_audio_ger(id)[1], max(20, min(pontos, 2000)))


@app.post("/api/cache/limpar")
def limpar():
    return dict(liberado_mb=round(geracao.limpar_cache() / 1e6, 1))


# ---------- projetos
class PedProjeto(BaseModel):
    nome: str = ""
    texto: str = Field(min_length=1, max_length=400000)
    formato: str = "txt"
    dialogo: bool | None = None
    opcoes: dict = {}


@app.get("/api/projetos")
def lista_proj():
    return [projetos.resumo(p) for p in banco.listar("projeto")]


@app.post("/api/projetos")
def novo_proj(p: PedProjeto):
    return projetos.publico(projetos.criar(p.nome, p.texto, p.formato, p.dialogo, **{k: v for k, v in p.opcoes.items() if k in projetos.CAMPOS}))


def _texto_de(arq: UploadFile):
    b = arq.file.read(5_000_001)
    if len(b) > 5_000_000:
        raise HTTPException(400, f"{arq.filename}: roteiro grande demais")
    ext = Path(arq.filename or "").suffix.lower().lstrip(".")
    if ext not in ("txt", "md", "markdown", "srt"):
        raise HTTPException(400, f"{arq.filename}: use TXT, Markdown ou SRT")
    for cod in ("utf-8-sig", "cp1252"):
        try:
            return b.decode(cod), ext
        except UnicodeDecodeError:
            pass
    raise HTTPException(400, f"{arq.filename}: não reconheci a codificação do texto")


@app.post("/api/projetos/importar")
def importar(arquivo: UploadFile = File(...)):
    t, ext = _texto_de(arquivo)
    return projetos.publico(projetos.criar(Path(arquivo.filename).stem, t, ext))


@app.post("/api/lote")
def lote(arquivos: list[UploadFile] = File(...), modelo: str = Form(...), voz_id: str = Form(""), conferir: bool = Form(False), formatos: str = Form("wav,mp3")):
    """Vários roteiros de uma vez: cada arquivo vira um projeto gerado e montado."""
    if modelo not in MODELOS:
        raise HTTPException(400, "modelo desconhecido")
    lidos, saida = [(Path(a.filename).stem, *_texto_de(a)) for a in arquivos], []
    for nome, t, ext in lidos:
        p = projetos.criar(nome, t, ext, modelo=modelo, voz_id=voz_id or None)
        projetos.pedido_do(p, p["cenas"][0]["trechos"][0])
        saida.append(dict(projeto=p["id"], nome=p["nome"], tarefa=_completo(p, conferir, formatos.split(",")).publico()))
    return saida


def _completo(p, conferir, formatos, por_palavra=True):
    def f(t):
        projetos.gerar(p["id"], t, conferir=conferir, faixa=(0, 85))
        return projetos.montar(p["id"], t, formatos, por_palavra, (85, 100))
    return fila.por("geracao", f"Gerar e montar {p['nome']}", f, p["id"])


def _proj(id):
    return _ou404(banco.ler("projeto", id), "projeto")


@app.get("/api/projetos/{id}")
def um_proj(id: str):
    return projetos.publico(_proj(id))


@app.patch("/api/projetos/{id}")
def mudar_proj(id: str, d: dict):
    _proj(id)
    if d.get("modelo") and d["modelo"] not in MODELOS:
        raise HTTPException(400, "modelo desconhecido")
    return projetos.publico(projetos.mudar(id, d))


@app.delete("/api/projetos/{id}")
def apagar_proj(id: str):
    _proj(id)
    if any(t.alvo == id and not t.fim for t in fila.tarefas.values()):
        raise HTTPException(409, "há uma tarefa deste projeto em andamento; cancele antes")
    return dict(ok=projetos.apagar(id))


@app.patch("/api/projetos/{id}/trechos/{tid}")
def mudar_tr(id: str, tid: str, d: dict):
    _proj(id)
    return projetos.publico(projetos.mudar_trecho(id, tid, d))


class PedEstrutura(BaseModel):
    acao: str
    texto: str | None = None


@app.post("/api/projetos/{id}/trechos/{tid}")
def estrutura(id: str, tid: str, p: PedEstrutura):
    _proj(id)
    return projetos.publico(projetos.estrutura(id, p.acao, tid, p.texto))


class PedGerarProj(BaseModel):
    trechos: list[str] | None = None
    refazer: bool = False
    conferir: bool = False
    montar: bool = False
    formatos: list[str] = ["wav", "mp3"]
    por_palavra: bool = True


@app.post("/api/projetos/{id}/gerar")
def gerar_proj(id: str, p: PedGerarProj):
    pr = _proj(id)
    for _, t in projetos.trechos(pr):
        if not p.trechos or t["id"] in p.trechos:
            geracao.montar_pedido(projetos.pedido_do(pr, t))
    if p.montar:
        return _completo(pr, p.conferir, p.formatos, p.por_palavra).publico()
    titulo = f"Gerar {len(p.trechos)} trecho(s)" if p.trechos else "Gerar pendentes"
    return fila.por("geracao", f"{titulo} de {pr['nome']}", lambda t: projetos.gerar(id, t, p.trechos, p.refazer, p.conferir), id).publico()


class PedMontar(BaseModel):
    formatos: list[str] = ["wav", "mp3"]
    por_palavra: bool = True


@app.post("/api/projetos/{id}/montar")
def montar(id: str, p: PedMontar):
    pr = _proj(id)
    return fila.por("geracao", f"Montar {pr['nome']}", lambda t: projetos.montar(id, t, p.formatos, p.por_palavra), id).publico()


@app.get("/api/projetos/{id}/arquivos/{caminho:path}")
def arquivo_proj(id: str, caminho: str, baixar: bool = False):
    _proj(id)
    base = (PROJETOS / id / "saida").resolve()
    f = (base / caminho).resolve()
    if not f.is_relative_to(base) or not f.is_file():
        raise HTTPException(404, "arquivo não encontrado; monte o projeto de novo")
    return FileResponse(f, filename=f.name if baixar or f.suffix == ".zip" else None)


@app.get("/api/projetos/{id}/onda")
def onda_proj(id: str, pontos: int = 900):
    p = _proj(id)
    if not p.get("montagem"):
        raise HTTPException(404, "projeto ainda não montado")
    return audio.picos(PROJETOS / id / "saida" / next(iter(p["montagem"]["arquivos"].values())), min(pontos, 3000))


@app.get("/{resto:path}", include_in_schema=False)
def pagina(resto: str):
    if resto.startswith("api/"):
        raise HTTPException(404, "rota não encontrada")
    if not (DIST / "index.html").exists():
        raise HTTPException(404, "interface não compilada: rode npm install e npm run build em frontend/")
    f = (DIST / resto).resolve()
    ok = resto and f.is_file() and f.is_relative_to(DIST.resolve())
    if resto.startswith("assets/") and not ok:
        raise HTTPException(404, "arquivo não encontrado")
    return FileResponse(f if ok else DIST / "index.html", headers={"Cache-Control": "max-age=31536000" if resto.startswith("assets/") else "no-cache"})
