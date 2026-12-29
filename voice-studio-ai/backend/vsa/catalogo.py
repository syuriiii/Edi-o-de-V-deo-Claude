"""Fatos de cada motor, conferidos na documentação oficial e nos repositórios de pesos em 29/12/2026.

Nada aqui é nota de qualidade. `ram_gb` é o que foi medido nesta implementação quando `medido` é True;
senão é a exigência que o autor publica.
"""
from .hf_arquivos import ARQUIVOS

def _c(chave, nome, minimo, maximo, padrao, passo, ajuda):
    return dict(chave=chave, nome=nome, min=minimo, max=maximo, padrao=padrao, passo=passo, ajuda=ajuda)

_TEMP = lambda p: _c("temperatura", "Variação", 0.3, 1.2, p, 0.05, "Mais alto varia mais de um take para outro; baixo fica estável.")

AMBIENTES = {
    "kokoro": dict(python="3.12", pacotes=["kokoro==0.9.4", "torch==2.16.0", "soundfile", "psutil", "pip"], mb=1200),
    "edge": dict(python="3.12", pacotes=["edge-tts==7.4.3", "numpy", "soundfile", "psutil"], mb=90, sem_torch=True),
    "chatterbox": dict(python="3.11", mb=1500, pacotes=[
        "chatterbox-tts @ git+https://github.com/resemble-ai/chatterbox.git@cc812d31d4a9b05452a1b906b086f5417a4cbd4a",
        "setuptools<81", "psutil"]),
    # o voxcpm 2.0.3 usa torch.jit.script, que saiu do torch 2.16
    "voxcpm": dict(python="3.12", mb=1400, pacotes=[
        "voxcpm==2.0.3", "torch==2.11.0", "torchaudio==2.11.0", "torchcodec<0.12", "transformers<5.10", "psutil"]),
    "qwen": dict(python="3.12", pacotes=["qwen-tts==0.1.1", "torch==2.16.0", "psutil"], mb=1300),
    "whisper": dict(python="3.12", pacotes=["faster-whisper==1.2.1", "soundfile", "requests", "psutil"], mb=350, sem_torch=True),
    "fish": dict(python="3.12", mb=1800, pacotes=[
        "fish-speech @ git+https://github.com/fishaudio/fish-speech.git@0f8a12e8a651062fdee9c33a894bdccd3a8513f1",
        "numba>=0.61", "llvmlite>=0.44", "psutil"],
        # pyaudio só serve ao cliente de demonstração e exige biblioteca do sistema; protobuf segue o projeto oficial
        trocas=["protobuf>=3.20.0,<6.0.0", "pyaudio ; sys_platform == 'nenhum'"]),
}

LIVRE = dict(tipo="comercial", rotulo="Uso comercial liberado")
_QWEN_VOZES = [
    ("Vivian", "Feminina", "jovem", "brilhante, levemente incisiva", "Chinês"), ("Serena", "Feminina", "jovem", "calorosa, gentil", "Chinês"),
    ("Uncle_Fu", "Masculina", "maduro", "grave, aveludada", "Chinês"), ("Dylan", "Masculina", "jovem", "clara, natural", "Chinês (Pequim)"),
    ("Eric", "Masculina", "adulto", "viva, levemente rouca", "Chinês (Sichuan)"), ("Ryan", "Masculina", "adulto", "dinâmica, ritmo forte", "Inglês"),
    ("Aiden", "Masculina", "jovem", "ensolarada, médios claros", "Inglês"), ("Ono_Anna", "Feminina", "jovem", "brincalhona, leve", "Japonês"),
    ("Sohee", "Feminina", "adulto", "calorosa, emotiva", "Coreano")]

def _v(id, nome, genero, idade="adulto", timbre="", sotaque="Brasileiro"):
    return dict(id=id, nome=nome, genero=genero, idade=idade, timbre=timbre, sotaque=sotaque)

_QWEN = dict(ambiente="qwen", operario="qwen", motor="Qwen3-TTS", fonte="https://github.com/QwenLM/Qwen3-TTS", taxa=24000, max_chars=300,
             licenca=dict(LIVRE, nome="Apache 2.0"), idioma_pt="Português entre os 10 idiomas; sem variante brasileira declarada", pt=1)

MODELOS = {
    "kokoro": dict(
        nome="Kokoro 82M", motor="Kokoro", ambiente="kokoro", operario="kokoro", fonte="https://github.com/hexgrad/kokoro",
        resumo="Leve e rápido, roda em qualquer máquina. Três vozes brasileiras prontas, sem controle de emoção.",
        licenca=dict(LIVRE, nome="Apache 2.0"), taxa=24000, max_chars=350, ram_gb=2, vram_gb=1, medido=True,
        idioma_pt="Português do Brasil com três vozes próprias", pt=2,
        recursos=["vozes_prontas"], emocao=0, leve=True,
        vozes=[_v("pf_dora", "Dora", "Feminina"), _v("pm_alex", "Alex", "Masculina"), _v("pm_santa", "Santa", "Masculina", "maduro")],
        controles=[_c("velocidade", "Velocidade", 0.6, 1.5, 1.0, 0.05, "Controle nativo do modelo.")]),
    "edge": dict(
        nome="Edge TTS", motor="Edge TTS", ambiente="edge", operario="edge", fonte="https://github.com/rany2/edge-tts",
        resumo="Vozes neurais da Microsoft pela internet. Não é local: o texto é enviado ao serviço do navegador Edge.",
        licenca=dict(tipo="incerta", nome="Código LGPL-3.0; vozes da Microsoft",
                     rotulo="Uso comercial sem garantia",
                     nota="O pacote usa o serviço de leitura em voz alta do Edge sem contrato. A Microsoft não publica licença comercial para esse uso; para cliente ou anúncio, prefira um modelo local."),
        taxa=24000, max_chars=2500, ram_gb=0.2, vram_gb=0, medido=True, online=True,
        idioma_pt="Português do Brasil com vozes próprias", pt=2, recursos=["vozes_prontas"], emocao=0, leve=True,
        vozes=[_v("pt-BR-FranciscaNeural", "Francisca", "Feminina"), _v("pt-BR-AntonioNeural", "Antonio", "Masculina"),
               _v("en-US-AndrewMultilingualNeural", "Andrew (multilíngue)", "Masculina", sotaque="Americano falando português"),
               _v("en-US-AvaMultilingualNeural", "Ava (multilíngue)", "Feminina", sotaque="Americano falando português"),
               _v("en-US-BrianMultilingualNeural", "Brian (multilíngue)", "Masculina", sotaque="Americano falando português"),
               _v("en-US-EmmaMultilingualNeural", "Emma (multilíngue)", "Feminina", sotaque="Americano falando português")],
        controles=[_c("velocidade", "Velocidade", 0.6, 1.6, 1.0, 0.05, "Controle nativo do serviço."),
                   _c("tom_hz", "Tom (Hz)", -40, 40, 0, 1, "Sobe ou desce a altura da voz."),
                   _c("volume_pct", "Volume (%)", -50, 50, 0, 5, "Volume antes do tratamento de áudio.")]),
    "chatterbox-ptbr": dict(
        nome="Chatterbox V3 Brasil", motor="Chatterbox", ambiente="chatterbox", operario="chatterbox", fonte="https://github.com/resemble-ai/chatterbox",
        resumo="Versão do Chatterbox treinada só para português do Brasil. Clona voz e tem controle de dramaticidade.",
        licenca=dict(LIVRE, nome="MIT", nota="Todo áudio leva a marca d'água inaudível PerTh, do próprio modelo. A Resemble encerrou a manutenção do projeto em agosto de 2026; o código e os pesos seguem abertos."),
        taxa=24000, max_chars=280, ram_gb=7.1, vram_gb=6, medido=True,
        idioma_pt="Treino dedicado ao português do Brasil", pt=3, recursos=["clonagem", "voz_padrao"], emocao=1,
        opcoes=dict(t3="t3_pt_br.safetensors"),
        vozes=[_v("padrao", "Voz padrão do Chatterbox", "Não informado", sotaque="Não informado")],
        controles=[_c("exagero", "Expressividade", 0.25, 1.5, 0.5, 0.05, "Controle nativo (exaggeration). Alto também acelera a fala."),
                   _c("cfg", "Ritmo (cfg)", 0.0, 1.0, 0.5, 0.05, "Mais baixo deixa a fala mais pausada."), _TEMP(0.8)]),
    "chatterbox-v3": dict(
        nome="Chatterbox Multilingual V3", motor="Chatterbox", ambiente="chatterbox", operario="chatterbox", fonte="https://github.com/resemble-ai/chatterbox",
        resumo="A versão geral de 23 idiomas. Para português do Brasil, prefira a V3 Brasil.",
        licenca=dict(LIVRE, nome="MIT", nota="Áudio com marca d'água inaudível PerTh. Projeto sem manutenção desde agosto de 2026."),
        taxa=24000, max_chars=280, ram_gb=7.1, vram_gb=6, medido=False,
        idioma_pt="Português genérico entre 23 idiomas", pt=1, recursos=["clonagem", "voz_padrao"], emocao=1,
        opcoes=dict(t3="t3_mtl23ls_v3.safetensors"),
        vozes=[_v("padrao", "Voz padrão do Chatterbox", "Não informado", sotaque="Não informado")],
        controles=[_c("exagero", "Expressividade", 0.25, 1.5, 0.5, 0.05, "Controle nativo (exaggeration)."),
                   _c("cfg", "Ritmo (cfg)", 0.0, 1.0, 0.5, 0.05, "Mais baixo deixa a fala mais pausada."), _TEMP(0.8)]),
    "voxcpm2": dict(
        nome="VoxCPM2", motor="VoxCPM2", ambiente="voxcpm", operario="voxcpm", fonte="https://github.com/OpenBMB/VoxCPM",
        resumo="Cria vozes por descrição, clona e aceita direção de estilo em texto. Saída em 48 kHz.",
        licenca=dict(LIVRE, nome="Apache 2.0"), taxa=48000, max_chars=350, ram_gb=11.7, vram_gb=8, medido=True,
        idioma_pt="Português entre os 30 idiomas; sem variante brasileira declarada", pt=1,
        recursos=["clonagem", "desenho", "instrucao"], emocao=2, vozes=[],
        controles=[_c("cfg", "Fidelidade (cfg)", 1.0, 3.0, 2.0, 0.1, "Quanto o modelo segue a voz e a descrição."),
                   _c("passos", "Passos de refino", 4, 30, 10, 1, "Mais passos: mais detalhe e mais tempo.")]),
    "qwen-17-custom": dict(_QWEN, nome="Qwen3-TTS 1.7B Vozes", resumo="Nove vozes prontas com direção por texto. São vozes estrangeiras falando português.",
        ram_gb=5.8, vram_gb=6, medido=True, recursos=["vozes_prontas", "instrucao"], emocao=2, opcoes=dict(tipo="custom"),
        vozes=[_v(i, i.replace("_", " "), g, d, t, f"{s} falando português") for i, g, d, t, s in _QWEN_VOZES], controles=[_TEMP(0.9)]),
    "qwen-17-design": dict(_QWEN, nome="Qwen3-TTS 1.7B Criação", resumo="Cria uma voz nova a partir de uma descrição. Use para gerar a amostra e depois clone o perfil.",
        ram_gb=5.2, vram_gb=6, medido=True, recursos=["desenho", "instrucao"], emocao=2, opcoes=dict(tipo="desenho"), vozes=[], controles=[_TEMP(0.9)]),
    "qwen-06-base": dict(_QWEN, nome="Qwen3-TTS 0.6B Clonagem", resumo="Clonagem leve a partir de uma amostra curta. Sem direção de emoção.",
        ram_gb=3.4, vram_gb=3, medido=True, recursos=["clonagem"], emocao=0, opcoes=dict(tipo="clone"), vozes=[], controles=[_TEMP(0.9)]),
    "qwen-17-base": dict(_QWEN, nome="Qwen3-TTS 1.7B Clonagem", resumo="Clonagem na versão maior. Sem direção de emoção.",
        ram_gb=5.3, vram_gb=6, medido=False, recursos=["clonagem"], emocao=0, opcoes=dict(tipo="clone"), vozes=[], controles=[_TEMP(0.9)]),
    "fish-s2-pro": dict(
        nome="Fish Audio S2 Pro", motor="Fish Audio", ambiente="fish", operario="fish", fonte="https://github.com/fishaudio/fish-speech",
        resumo="Modelo de 4 bilhões de parâmetros com marcações de emoção dentro do texto. Exige placa de vídeo grande.",
        licenca=dict(tipo="pesquisa", nome="Fish Audio Research License", rotulo="Só uso pessoal ou pesquisa",
                     nota="Trabalho pago, anúncio ou vídeo de cliente exige licença paga da Fish Audio."),
        taxa=44100, max_chars=300, ram_gb=24, vram_gb=24, medido=False, exige_vram=True,
        idioma_pt="Português entre cerca de 80 idiomas", pt=1, recursos=["clonagem", "voz_padrao", "marcacoes"], emocao=2,
        vozes=[_v("padrao", "Voz sorteada pelo modelo", "Não informado", sotaque="Varia")], controles=[_TEMP(0.8)]),
}
AUXILIARES = {
    "whisper": dict(nome="Whisper small", motor="Whisper", ambiente="whisper", operario="whisper", fonte="https://github.com/SYSTRAN/faster-whisper",
        resumo="Ouve o áudio gerado: transcreve amostras, confere a pronúncia e marca o tempo de cada palavra na legenda.",
        licenca=dict(LIVRE, nome="MIT"), ram_gb=1.5, vram_gb=0, medido=False, auxiliar=True, recursos=["transcricao"], vozes=[], controles=[],
        idioma_pt="Português", pt=1, emocao=0, leve=True, taxa=16000, max_chars=0),
}
TODOS = {**MODELOS, **AUXILIARES}
for _k, _m in TODOS.items():
    _m["id"] = _k
    _m["arquivos"] = ARQUIVOS.get(_k, [])
    _m["download_mb"] = round(sum(a[3] for a in _m["arquivos"]) / 1e6)
    _m["ambiente_mb"] = AMBIENTES[_m["ambiente"]]["mb"]

def tem(modelo, recurso):
    return recurso in TODOS[modelo]["recursos"]

def publico(m):
    return {k: v for k, v in m.items() if k not in ("arquivos", "opcoes", "operario")}
