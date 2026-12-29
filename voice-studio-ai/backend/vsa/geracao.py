"""Gera fala com qualquer motor, com cache, conferência básica do resultado e registro no histórico."""
import hashlib
import json
import random
import time

import numpy as np

from . import audio, banco, emocao as emo, instalador
from .catalogo import MODELOS, TODOS, tem
from .config import CACHE, DADOS, REFERENCIAS, TAXA
from .legenda import comparar_fala
from .motores import gerente
from .roteiro import partir_longo
from .texto import DICIONARIO_PADRAO, RE_PAUSA, partir_pausas, preparar


def dicionario():
    d = banco.ler("config", "dicionario")
    return d["termos"] if d else dict(DICIONARIO_PADRAO)


def compativel(modelo, perfil):
    """None se o perfil fala neste modelo; senão, o motivo."""
    m = MODELOS[modelo]
    if perfil.get("referencia"):
        return None if tem(modelo, "clonagem") else f"{m['nome']} não clona voz; use um modelo com clonagem."
    if perfil.get("voz"):
        return None if perfil["modelo"] == modelo else f"Esta voz só existe no {MODELOS[perfil['modelo']]['nome']}."
    return None if tem(modelo, "desenho") else f"{m['nome']} não cria voz por descrição."


def _hash(*xs):
    return hashlib.sha256(json.dumps(xs, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:24]


def montar_pedido(p):
    """Resolve perfil, emoção e controles. Recusa controle que o modelo não tem, em vez de ignorar calado."""
    modelo = p["modelo"]
    if modelo not in MODELOS:
        raise ValueError(f"modelo desconhecido: {modelo}")
    m = MODELOS[modelo]
    if not instalador.instalado(modelo):
        raise ValueError(f"{m['nome']} não está instalado.")
    validos = {c["chave"]: c for c in m["controles"]}
    pos = float(p.get("velocidade_pos") or 1.0)
    if not 0.7 <= pos <= 1.4:
        raise ValueError("a velocidade no tratamento vai de 0,7 a 1,4")
    dirigido = emo.dirigir(m, p.get("emocao"), p.get("intensidade", 0.6)) if p.get("emocao") else dict(controles={}, instrucao="", marcacao="")
    controles = {k: c["padrao"] for k, c in validos.items()}
    perfil = banco.ler("voz", p["voz_id"]) if p.get("voz_id") else None
    if p.get("voz_id") and not perfil:
        raise ValueError("voz não encontrada na biblioteca")
    if perfil and perfil.get("modelo") == modelo:
        controles.update({k: v for k, v in (perfil.get("controles") or {}).items() if k in validos})
    controles.update(dirigido["controles"])
    for k, v in (p.get("controles") or {}).items():
        if k not in validos:
            raise ValueError(f"{m['nome']} não tem o controle “{k}”")
        if v is not None:
            controles[k] = min(validos[k]["max"], max(validos[k]["min"], float(v)))
    ped = dict(cmd="gerar", controles=controles, voz=p.get("voz"), referencia=None, texto_referencia=None, descricao=(p.get("descricao") or "").strip(),
               instrucao="; ".join(x for x in [(p.get("instrucao") or "").strip(), dirigido["instrucao"]] if x))
    if perfil:
        motivo = compativel(modelo, perfil)
        if motivo:
            raise ValueError(motivo)
        if perfil.get("referencia"):
            ped.update(referencia=str(REFERENCIAS / perfil["referencia"]), texto_referencia=perfil.get("texto_referencia") or None)
        elif perfil.get("voz"):
            ped["voz"] = perfil["voz"]
        else:
            ped["descricao"] = ped["descricao"] or perfil.get("descricao") or ""
        if perfil.get("estilo") and tem(modelo, "instrucao"):
            ped["instrucao"] = "; ".join(x for x in [perfil["estilo"], ped["instrucao"]] if x)
    if ped["instrucao"] and not tem(modelo, "instrucao"):
        if (p.get("instrucao") or "").strip():
            raise ValueError(f"{m['nome']} não aceita direção em texto")
        ped["instrucao"] = ""
    if ped["descricao"] and not tem(modelo, "desenho"):
        raise ValueError(f"{m['nome']} não cria voz por descrição")
    if modelo.startswith("qwen") and tem(modelo, "clonagem") and not ped["referencia"]:
        raise ValueError(f"{m['nome']} precisa de um perfil com amostra de voz")
    if tem(modelo, "desenho") and not (ped["descricao"] or ped["referencia"]):
        raise ValueError(f"Descreva a voz ou escolha um perfil com amostra para usar o {m['nome']}")
    return m, ped, dirigido["marcacao"], pos, perfil


def _plausivel(onda, taxa, letras):
    """Barra falha evidente de modelo: silêncio, fala cortada ou áudio que não acaba."""
    voz, n = audio.fala(onda, taxa)
    s = voz.sum() * n / taxa
    if np.abs(onda).max() < 0.003 or s < 0.12:
        return "saiu mudo"
    if letras >= 12 and s < letras / 38:
        return "a fala saiu cortada"
    if s > letras / 4.2 + 3:
        return "a fala saiu longa demais para o texto"
    return None


def gerar(p, tarefa, faixa=(0, 100), sem_cache=False):
    """p: modelo, texto (já preparado) e opções. Devolve o registro salvo no histórico."""
    m, ped, marcacao, pos, perfil = montar_pedido(p)
    pedacos = []
    for t, pausa in partir_pausas(p["texto"]):
        subs = partir_longo(t, m["max_chars"]) if t else []
        for i, s in enumerate(subs):
            pedacos.append((s, pausa if i == len(subs) - 1 else 0.12))
        if not subs and pedacos:
            pedacos[-1] = (pedacos[-1][0], pedacos[-1][1] + pausa)
    if not pedacos:
        raise ValueError("escreva um texto para gerar")
    total = sum(len(t) for t, _ in pedacos)
    if total > 20000:
        raise ValueError("texto longo demais para uma geração só; crie um projeto")
    semente, usa_semente = p.get("semente"), m["id"] not in ("kokoro", "edge")
    if usa_semente and semente is None:
        semente = random.randint(1, 2**31 - 1)
    ref = _hash(hashlib.sha256(open(ped["referencia"], "rb").read()).hexdigest()) if ped["referencia"] else None
    feito, arquivos, custo, mem, disp, doCache, usada = 0, [], 0.0, {}, None, 0, semente
    tarefa.avisar(motor=m["nome"])
    for i, (t, _) in enumerate(pedacos):
        falado = f"{marcacao} {t}".strip() if marcacao else t
        # sem uma letra ou número, não há o que falar
        if not any(c.isalnum() for c in t):
            continue
        for tent in range(3):
            sem = None if not usa_semente else semente + tent * 7919
            chave = _hash(m["id"], m["arquivos"][0][1] if m["arquivos"] else m["ambiente"], falado, ped["controles"], ped["voz"], ped["descricao"],
                          ped["instrucao"], ref, ped["texto_referencia"], sem)
            arq = CACHE / f"{chave}.wav"
            pct = lambda x: faixa[0] + (faixa[1] - faixa[0]) * x
            if arq.exists() and not sem_cache:
                doCache += 1
            else:
                nome = f"trecho {i + 1} de {len(pedacos)}" if len(pedacos) > 1 else "fala"
                tarefa.avisar(fase=f"Gerando {nome}", pct=pct(feito / total))
                tmp = arq.with_suffix(".tmp.wav")
                r = gerente.executar(m["id"], dict(ped, texto=falado, semente=sem, saida=str(tmp)), cancelar=tarefa.cancelar,
                                     progresso=lambda r: tarefa.avisar(audio_gerado=r.get("audio_gerado")),
                                     ao_carregar=lambda: tarefa.avisar(fase=f"Abrindo {m['nome']}"))
                custo += r["segundos"]
                mem, disp = r.get("memoria") or {}, r.get("dispositivo")
                tmp.replace(arq)
            problema = _plausivel(*_cru(arq), len(t))
            if not problema:
                break
            arq.unlink(missing_ok=True)
            if not usa_semente:
                raise RuntimeError(f"{m['nome']}: {problema}")
            tarefa.avisar(fase=f"Refazendo: {problema}")
        else:
            raise RuntimeError(f"{m['nome']}: {problema} em três tentativas. Mude o texto, a voz ou o modelo.")
        if tent:
            usada = sem
        arquivos.append((arq, pedacos[i][1]))
        feito += len(t)
        tarefa.avisar(pct=faixa[0] + (faixa[1] - faixa[0]) * feito / total)
    if not arquivos:
        raise ValueError("escreva um texto para gerar")
    if len(arquivos) == 1 and not arquivos[0][1]:
        final = arquivos[0][0]
    else:
        final = CACHE / f"{_hash([(a.name, s) for a, s in arquivos])}.wav"
        if not final.exists():
            partes = []
            for a, s in arquivos:
                partes.append(audio.aparar(audio.ler(a), 0.04, 0.10))
                partes.append(audio.silencio(s))
            import soundfile as sf
            sf.write(str(final), np.concatenate(partes), TAXA, subtype="FLOAT")
    dur = audio.duracao(final)
    med = audio.medir(audio.ler(final))
    palavras = len(RE_PAUSA.sub(" ", p["texto"]).split())
    return banco.salvar("geracao", dict(
        modelo=m["id"], modelo_nome=m["nome"], voz_id=p.get("voz_id"), voz_nome=(perfil or {}).get("nome") or ped["voz"] or ("Voz por descrição" if ped["descricao"] else "Voz padrão"),
        texto=p.get("original") or p["texto"], preparado=p["texto"], emocao=p.get("emocao"), intensidade=p.get("intensidade"), controles=ped["controles"],
        instrucao=ped["instrucao"], descricao=ped["descricao"], marcacao=marcacao, semente=usada, velocidade_pos=pos, arquivo=final.name, duracao=round(dur, 3),
        segundos=round(custo, 2), do_cache=doCache == len(arquivos), fator=round(custo / dur, 2) if custo and doCache == 0 else None, memoria=mem, dispositivo=disp,
        lufs=round(med["lufs"], 1) if np.isfinite(med["lufs"]) else None, pico=round(med["pico"], 1) if np.isfinite(med["pico"]) else None,
        ppm=round(palavras / dur * 60) if dur else None, origem=p.get("origem") or dict(tipo="estudio"), favorito=False, avaliacao={}))


def _cru(arq):
    import soundfile as sf
    o, taxa = sf.read(str(arq), dtype="float32")
    return o, taxa


def arquivo(g):
    return CACHE / g["arquivo"]


def transcrever(caminho, tarefa):
    if not instalador.instalado("whisper"):
        raise ValueError("Instale o Whisper em Modelos para usar a transcrição.")
    return gerente.executar("whisper", dict(cmd="transcrever", audio=str(caminho)), cancelar=tarefa.cancelar)


def conferir(gid, tarefa):
    """Ouve o áudio com o Whisper e compara com o texto pedido."""
    g = banco.ler("geracao", gid)
    r = transcrever(arquivo(g), tarefa)
    c = dict(comparar_fala(g["preparado"], r["texto"]), ouvido=r["texto"])
    banco.mudar("geracao", gid, lambda d: d.update(conferencia=c))
    return c


def conferir_se_der(gid, tarefa):
    """A conferência é um extra: se ela falhar, o áudio já gerado continua valendo."""
    try:
        return conferir(gid, tarefa)
    except (RuntimeError, ValueError) as e:
        tarefa.avisar(aviso=f"Não consegui conferir a fala: {e}")
        return None


def limpar_cache():
    """Apaga só áudio que nenhuma geração do histórico usa."""
    usados = {g["arquivo"] for g in banco.listar("geracao", 100000)}
    n = 0
    for f in CACHE.glob("*.wav"):
        if f.name not in usados and time.time() - f.stat().st_mtime > 600:
            n += f.stat().st_size
            f.unlink()
    return n


def semear_vozes():
    """Cadastra as vozes que já vêm nos modelos."""
    for m in MODELOS.values():
        for v in m["vozes"]:
            vid = f"{m['id']}.{v['id']}"
            if not banco.ler("voz", vid):
                banco.salvar("voz", dict(id=vid, nome=v["nome"], genero=v["genero"], idade=v["idade"], timbre=v["timbre"], personalidade="", sotaque=v["sotaque"],
                                         idioma="Português do Brasil", modelo=m["id"], voz=v["id"], descricao="", estilo="", referencia=None, texto_referencia=None,
                                         controles={}, favorito=False, origem="pronta", amostra=None))


assert DADOS.exists() and TODOS
