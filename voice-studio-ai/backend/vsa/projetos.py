"""Projetos audiovisuais: cenas, trechos, takes, montagem com tempo exato e pacote de entrega."""
import hashlib
import json
import re
import shutil
import unicodedata
import zipfile

import numpy as np

from . import audio, banco, emocao as emo, geracao, instalador, legenda, roteiro
from .catalogo import MODELOS
from .config import PROJETOS, TAXA, VERSAO
from .texto import preparar

CAMPOS = {"nome", "objetivo", "comercial", "modelo", "voz_id", "controles", "velocidade_pos", "usar_emocao", "elenco", "mestre", "pausa_padrao", "pausa_cena", "fps",
          "manter_tempos_srt", "descricao"}
CAMPOS_TRECHO = {"texto", "preparado", "falante", "emocao", "intensidade", "controles", "velocidade_pos", "pausa_depois", "modelo", "voz_id", "gen", "instrucao"}


def slug(s, n=40):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n] or "sem-nome"


def novo_trecho(t, dic, usar_emocao=True):
    e = emo.analisar(t["texto"]) if usar_emocao else dict(emocao="neutro", intensidade=0.5, pistas=[])
    p = preparar(t["texto"], dic)
    return dict(id=banco.novo_id(), texto=t["texto"], preparado=p["preparado"], mudancas=p["mudancas"], avisos=p["avisos"], editado=False, falante=t.get("falante"),
                direcao=t.get("direcao"), tempo_srt=t.get("tempo_srt"), emocao=e["emocao"], intensidade=e["intensidade"], pistas=e["pistas"], controles={},
                pausa_depois=None, gen=None, takes=[], estado="pendente", erro=None)


def criar(nome, texto, formato="txt", dialogo=None, **op):
    cenas, dic = roteiro.ler(texto, formato, dialogo), geracao.dicionario()
    p = dict(nome=(nome or "Projeto sem nome").strip()[:120], objetivo=None, comercial=True, modelo=None, voz_id=None, controles={}, velocidade_pos=1.0, usar_emocao=True,
             elenco={}, mestre=dict(audio.PADRAO), pausa_padrao=0.35, pausa_cena=0.9, fps=30, manter_tempos_srt=formato == "srt", montagem=None)
    p.update({k: v for k, v in op.items() if k in CAMPOS and v is not None})
    p["cenas"] = [dict(id=banco.novo_id(), titulo=c["titulo"], trechos=[novo_trecho(t, dic, p["usar_emocao"]) for t in c["trechos"]]) for c in cenas]
    for f in dict.fromkeys(t["falante"] for c in p["cenas"] for t in c["trechos"] if t["falante"]):
        p["elenco"].setdefault(f, dict(modelo=None, voz_id=None))
    return banco.salvar("projeto", p)


def trechos(p):
    for c in p["cenas"]:
        for t in c["trechos"]:
            yield c, t


def achar(p, tid):
    for c, t in trechos(p):
        if t["id"] == tid:
            return c, t
    raise KeyError("trecho não encontrado")


def pedido_do(p, t):
    papel = p["elenco"].get(t.get("falante") or "", {})
    modelo = t.get("modelo") or papel.get("modelo") or p["modelo"]
    voz = t.get("voz_id") or papel.get("voz_id") or p["voz_id"]
    if not modelo:
        raise ValueError("Escolha o modelo do projeto" + (f" ou do personagem {t['falante']}" if t.get("falante") else "") + ".")
    if p["comercial"] and MODELOS[modelo]["licenca"]["tipo"] == "pesquisa":
        raise ValueError(f"{MODELOS[modelo]['nome']} não pode ser usado em projeto comercial: {MODELOS[modelo]['licenca']['rotulo'].lower()}.")
    validos = {c["chave"] for c in MODELOS[modelo]["controles"]}
    r = dict(modelo=modelo, voz_id=voz, texto=t["preparado"], original=t["texto"], velocidade_pos=t.get("velocidade_pos") or p.get("velocidade_pos") or 1.0,
             controles={k: v for k, v in {**(p["controles"] if modelo == p["modelo"] else {}), **(papel.get("controles") or {}), **t["controles"]}.items() if k in validos})
    if p["usar_emocao"]:
        r.update(emocao=t["emocao"], intensidade=t["intensidade"])
    if t.get("instrucao"):
        r["instrucao"] = t["instrucao"]
    if not voz and not MODELOS[modelo]["vozes"]:
        raise ValueError(f"Escolha uma voz da biblioteca para o {MODELOS[modelo]['nome']}: sem isso, cada frase sairia com uma voz diferente.")
    return r


def assinatura(p, t):
    try:
        r = dict(pedido_do(p, t))
    except (ValueError, KeyError):
        return None
    r.pop("original"), r.pop("velocidade_pos")
    return hashlib.sha256(json.dumps(r, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def atualizar_estados(p):
    for _, t in trechos(p):
        if t["gen"]:
            t["estado"] = "pronto" if t.get("assinatura") == assinatura(p, t) else "alterado"
        elif t["estado"] not in ("erro",):
            t["estado"] = "pendente"


def mudar(pid, dados):
    def f(p):
        for k, v in dados.items():
            if k in CAMPOS:
                p[k] = {**p[k], **v} if k in ("mestre", "elenco") and isinstance(v, dict) else v
        atualizar_estados(p)
    return banco.mudar("projeto", pid, f)


def mudar_trecho(pid, tid, dados):
    def f(p):
        _, t = achar(p, tid)
        if "texto" in dados and dados["texto"] != t["texto"]:
            if not dados["texto"].strip():
                raise ValueError("o trecho não pode ficar vazio")
            r = preparar(dados["texto"], geracao.dicionario())
            t.update(preparado=r["preparado"], mudancas=r["mudancas"], avisos=r["avisos"], editado=False)
        for k, v in dados.items():
            if k in CAMPOS_TRECHO:
                t[k] = v
        if "preparado" in dados:
            t["editado"] = True
        if "gen" in dados:
            if dados["gen"] not in t["takes"]:
                raise ValueError("este take não é deste trecho")
            t["assinatura"] = assinatura(p, t)  # escolher um take antigo é uma decisão: ele vale como pronto
        atualizar_estados(p)
    return banco.mudar("projeto", pid, f)


def estrutura(pid, acao, tid, texto=None):
    def f(p):
        c, t = achar(p, tid)
        i = c["trechos"].index(t)
        if acao == "apagar":
            c["trechos"].remove(t)
            p["cenas"] = [x for x in p["cenas"] if x["trechos"]] or p["cenas"][:1]
        elif acao == "inserir":
            n = novo_trecho(dict(texto=texto or "Novo trecho.", falante=t["falante"]), geracao.dicionario(), p["usar_emocao"])
            c["trechos"].insert(i + 1, n)
        elif acao in ("subir", "descer"):
            j = i + (-1 if acao == "subir" else 1)
            if 0 <= j < len(c["trechos"]):
                c["trechos"][i], c["trechos"][j] = c["trechos"][j], c["trechos"][i]
        else:
            raise ValueError("ação desconhecida")
        atualizar_estados(p)
    return banco.mudar("projeto", pid, f)


def gerar(pid, tarefa, ids=None, refazer=False, conferir=False, faixa=(0, 100)):
    """Gera só o que falta ou mudou. `ids` limita aos trechos pedidos; `refazer` cria outro take com nova semente."""
    p = banco.ler("projeto", pid)
    atualizar_estados(p)
    alvo = [t for _, t in trechos(p) if (t["id"] in ids if ids else t["estado"] != "pronto")]
    for t in alvo:
        pedido_do(p, t)  # erros de configuração aparecem antes de gastar tempo gerando
    total, feito, erros = sum(len(t["preparado"]) for t in alvo) or 1, 0, []
    ouvir = conferir and instalador.instalado("whisper")
    for i, t in enumerate(alvo):
        a, b = (faixa[0] + (faixa[1] - faixa[0]) * x / total for x in (feito, feito + len(t["preparado"])))
        ped = dict(pedido_do(p, t), origem=dict(tipo="projeto", projeto=pid, trecho=t["id"]))
        assin = assinatura(p, t)
        tarefa.avisar(item=i + 1, itens=len(alvo), trecho=t["id"])
        try:
            melhor = None
            # com conferência, até 3 takes: fica o que mais bate com o texto
            for tent in range(3 if ouvir and ped["modelo"] not in ("kokoro", "edge") else 1):
                g = geracao.gerar(ped, tarefa, (a, b), sem_cache=refazer)
                if ouvir:
                    tarefa.avisar(fase="Ouvindo o resultado")
                    g["conferencia"] = geracao.conferir_se_der(g["id"], tarefa)
                nota = (g.get("conferencia") or {}).get("acerto")
                if melhor is None or (nota is not None and nota > nota_melhor):
                    melhor, nota_melhor = g, nota if nota is not None else 1.0
                if nota is None or nota_melhor >= 0.88:
                    break
            novo = dict(gen=melhor["id"], erro=None, assinatura=assin)
        except Exception as e:
            if type(e).__name__ == "Cancelado":
                raise
            erros.append(f"“{t['texto'][:40]}”: {e}")
            novo = dict(erro=str(e))

        def gravar(d, novo=novo, tid=t["id"]):
            try:
                _, x = achar(d, tid)
            except KeyError:
                return
            x.update(novo)
            if novo.get("gen"):
                x["takes"] = [k for k in x["takes"] if k != novo["gen"]] + [novo["gen"]]
            else:
                x["estado"] = "erro"
            atualizar_estados(d)
        banco.mudar("projeto", pid, gravar)
        feito += len(t["preparado"])
    if erros:
        raise RuntimeError(f"{len(erros)} de {len(alvo)} trechos falharam. {erros[0]}")
    return dict(projeto=pid, gerados=len(alvo))


def _palavras(chave, onda, texto, tarefa, pasta):
    """Tempo real de cada palavra, ouvido pelo Whisper no áudio já tratado."""
    c = banco.ler("palavras", chave)
    if c:
        return c["palavras"]
    tmp = pasta / "_ouvir.wav"
    audio.gravar(tmp, audio.filtrar(onda, "anull"))
    try:
        ouvidas = geracao.transcrever(tmp, tarefa)["palavras"]
    finally:
        tmp.unlink(missing_ok=True)
    voz, n = audio.fala(onda)
    q = np.flatnonzero(voz)
    ini, fim = (q[0] * n / TAXA, (q[-1] + 1) * n / TAXA) if q.size else (0, onda.size / TAXA)
    ps = legenda.alinhar(texto, ouvidas, round(ini, 3), round(fim, 3))
    banco.salvar("palavras", dict(id=chave, palavras=ps))
    return ps


def montar(pid, tarefa, formatos=("wav", "mp3"), por_palavra=True, faixa=(0, 100)):
    p = banco.ler("projeto", pid)
    atualizar_estados(p)
    faltam = [t for _, t in trechos(p) if t["estado"] != "pronto"]
    if faltam:
        raise ValueError(f"{len(faltam)} trecho(s) sem áudio atualizado. Gere os pendentes antes de montar.")
    formatos = [f for f in ("wav", "mp3", "flac") if f in formatos] or ["wav"]
    por_palavra = por_palavra and instalador.instalado("whisper")
    pasta = PROJETOS / pid
    novo = pasta / "saida.nova"
    shutil.rmtree(novo, ignore_errors=True)
    (novo / "cenas").mkdir(parents=True)
    (novo / "trechos").mkdir()
    cfg, partes, cursor, itens, avisos, todos = {**audio.PADRAO, **p["mestre"]}, [], 0, [], [], list(trechos(p))
    pct = lambda x: faixa[0] + (faixa[1] - faixa[0]) * x
    for i, (c, t) in enumerate(todos):
        tarefa.avisar(fase=f"Tratando o trecho {i + 1} de {len(todos)}", pct=pct(0.7 * i / len(todos)))
        g = banco.ler("geracao", t["gen"])
        vel = t.get("velocidade_pos") or p.get("velocidade_pos") or 1.0
        onda = audio.tratar_trecho(geracao.arquivo(g), cfg, vel)
        if p["manter_tempos_srt"] and t.get("tempo_srt"):
            alvo = round(t["tempo_srt"][0] * TAXA)
            if alvo > cursor:
                partes.append(np.zeros(alvo - cursor, np.float32))
                cursor = alvo
            elif cursor - alvo > 0.25 * TAXA:
                avisos.append(f"O trecho {i + 1} entra {(cursor - alvo) / TAXA:.1f} s depois do tempo do SRT: a fala anterior é mais longa que o espaço.")
        ini = cursor
        partes.append(onda)
        cursor += onda.size
        chave = hashlib.sha256(json.dumps([g["arquivo"], vel, cfg["aparar"], cfg["silencio_max"], t["texto"]]).encode()).hexdigest()[:24]
        ps = _palavras(chave, onda, t["texto"], tarefa, novo) if por_palavra else []
        itens.append(dict(n=i + 1, cena=c["id"], id=t["id"], falante=t["falante"], texto=legenda.limpo(t["texto"]), ini=ini, fim=cursor, emocao=t["emocao"], g=g, palavras=ps))
        ultimo_da_cena = t is c["trechos"][-1]
        if i < len(todos) - 1 and not (p["manter_tempos_srt"] and todos[i + 1][1].get("tempo_srt")):
            s = t["pausa_depois"] if t["pausa_depois"] is not None else p["pausa_cena"] if ultimo_da_cena else p["pausa_padrao"]
            z = audio.silencio(s)
            partes.append(z)
            cursor += z.size
    tarefa.avisar(fase="Ajustando o volume final", pct=pct(0.75))
    tudo = audio.masterizar(np.concatenate(partes), cfg)
    assert tudo.size == cursor
    med = audio.medir(tudo)
    tarefa.avisar(fase="Gravando os arquivos", pct=pct(0.85))
    fps, nome = p["fps"], slug(p["nome"])
    seg = lambda x: round(x / TAXA, 4)
    qd = lambda x: round(x / TAXA * fps)
    for f in formatos:
        audio.gravar(novo / f"{nome}.{f}", tudo, f)
    cenas, legendas = [], []
    for k, c in enumerate(p["cenas"], 1):
        meus = [x for x in itens if x["cena"] == c["id"]]
        a, b = meus[0]["ini"], meus[-1]["fim"]
        arqs = {}
        for f in formatos:
            arqs[f] = f"cenas/{k:02d}-{slug(c['titulo'], 30)}.{f}"
            audio.gravar(novo / arqs[f], tudo[a:b], f)
        ts = []
        for x in meus:
            rel = f"trechos/{x['n']:03d}-{slug(x['texto'], 28)}.wav"
            audio.gravar(novo / rel, tudo[x["ini"]:x["fim"]])
            base = x["ini"] / TAXA
            ps = [dict(texto=w["texto"], inicio=round(base + w["inicio"], 3), fim=round(base + w["fim"], 3), medido=w["medido"]) for w in x["palavras"]]
            bl = legenda.blocos(ps) if ps else [dict(texto=x["texto"], inicio=base, fim=x["fim"] / TAXA)]
            legendas += bl
            ts.append(dict(numero=x["n"], id=x["id"], personagem=x["falante"], texto=x["texto"], inicio=seg(x["ini"]), fim=seg(x["fim"]), duracao=seg(x["fim"] - x["ini"]),
                           quadro_inicio=qd(x["ini"]), quadro_fim=qd(x["fim"]), arquivo=rel, emocao=x["emocao"], modelo=x["g"]["modelo"], voz=x["g"]["voz_nome"],
                           semente=x["g"]["semente"], palavras=ps))
        cenas.append(dict(numero=k, titulo=c["titulo"], inicio=seg(a), fim=seg(b), duracao=seg(b - a), quadro_inicio=qd(a), quadro_fim=qd(b), arquivos=arqs, trechos=ts))
    (novo / "legendas.srt").write_text(legenda.srt(legendas), encoding="utf-8")
    (novo / "legendas-por-frase.srt").write_text(legenda.srt([dict(texto=x["texto"], inicio=x["ini"] / TAXA, fim=x["fim"] / TAXA) for x in itens]), encoding="utf-8")
    (novo / "roteiro.txt").write_text("\n\n".join(f"{c['titulo']}\n" + "\n".join((f"{t['falante']}: " if t["falante"] else "") + t["texto"] for t in c["trechos"]) for c in p["cenas"]), encoding="utf-8")
    usados = sorted({x["g"]["modelo"] for x in itens})
    man = dict(formato="voice-studio-ai/1", versao=VERSAO, projeto=p["nome"], projeto_id=pid, duracao=seg(tudo.size), amostras=int(tudo.size), taxa=TAXA, fps=fps,
               quadros=qd(tudo.size), volume_lufs=round(med["lufs"], 1), pico_db=round(med["pico"], 1),
               tempos="medidos na amostra do áudio final; palavras com medido=false foram interpoladas entre as vizinhas" if por_palavra else "medidos na amostra do áudio final; sem tempo por palavra",
               arquivos={f: f"{nome}.{f}" for f in formatos}, legendas="legendas.srt", avisos=avisos,
               licencas=[dict(modelo=MODELOS[m]["nome"], licenca=MODELOS[m]["licenca"]["nome"], uso=MODELOS[m]["licenca"]["rotulo"]) for m in usados], cenas=cenas)
    (novo / "manifesto.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    zipf = novo / f"{nome}.zip"
    with zipfile.ZipFile(zipf, "w", zipfile.ZIP_STORED) as z:
        for f in sorted(novo.rglob("*")):
            if f.is_file() and f != zipf:
                z.write(f, f"{nome}/{f.relative_to(novo)}")
    saida = pasta / "saida"
    shutil.rmtree(saida, ignore_errors=True)
    novo.rename(saida)
    resumo = dict(duracao=man["duracao"], lufs=man["volume_lufs"], pico=man["pico_db"], arquivos=man["arquivos"], zip=zipf.name, avisos=avisos, por_palavra=por_palavra,
                  cenas=[{k: c[k] for k in ("numero", "titulo", "inicio", "fim", "duracao", "arquivos")} for c in cenas],
                  assinatura=assinatura_montagem(p))
    banco.mudar("projeto", pid, lambda d: d.update(montagem=resumo))
    return dict(projeto=pid, **{k: resumo[k] for k in ("duracao", "zip")})


def assinatura_montagem(p):
    d = [[(t["gen"], t["pausa_depois"], t.get("velocidade_pos"), t["texto"]) for t in c["trechos"]] for c in p["cenas"]]
    return hashlib.sha256(json.dumps([d, p["mestre"], p["pausa_padrao"], p["pausa_cena"], p.get("velocidade_pos"), p["fps"], p["nome"], p["manter_tempos_srt"]], sort_keys=True).encode()).hexdigest()[:16]


def publico(p):
    """Projeto com os dados de cada take, a duração estimada e o aviso de montagem antiga."""
    atualizar_estados(p)
    total, vazios = 0.0, 0
    lista = list(trechos(p))
    for i, (c, t) in enumerate(lista):
        t["audios"] = [{k: g.get(k) for k in ("id", "duracao", "modelo_nome", "voz_nome", "semente", "conferencia", "segundos", "do_cache")} for x in t["takes"] if (g := banco.ler("geracao", x))]
        atual = next((g for g in t["audios"] if g["id"] == t["gen"]), None)
        t["duracao"] = round(atual["duracao"] / (t.get("velocidade_pos") or p.get("velocidade_pos") or 1), 2) if atual else None
        if atual:
            total += t["duracao"]
        else:
            vazios += 1
        if i < len(lista) - 1:
            total += t["pausa_depois"] if t["pausa_depois"] is not None else p["pausa_cena"] if t is c["trechos"][-1] else p["pausa_padrao"]
    p["duracao_estimada"], p["pendentes"], p["total"] = round(total, 1), sum(t["estado"] != "pronto" for _, t in lista), len(lista)
    if p.get("montagem"):
        p["montagem"]["atual"] = p["montagem"]["assinatura"] == assinatura_montagem(p) and not p["pendentes"]
    return p


def resumo(p):
    ts = [t for _, t in trechos(p)]
    return dict(id=p["id"], nome=p["nome"], criado=p["criado"], alterado=p["alterado"], cenas=len(p["cenas"]), trechos=len(ts), prontos=sum(bool(t["gen"]) for t in ts),
                falantes=len(p["elenco"]), modelo=p["modelo"], duracao=(p.get("montagem") or {}).get("duracao"), montado=bool(p.get("montagem")))


def apagar(pid):
    shutil.rmtree(PROJETOS / pid, ignore_errors=True)
    return banco.apagar("projeto", pid)
