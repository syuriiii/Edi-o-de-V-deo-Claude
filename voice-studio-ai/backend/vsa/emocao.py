"""Diretor emocional: sugere a intenção de cada trecho e a traduz para o que CADA modelo aceita de verdade.

A análise é por vocabulário e pontuação (não é um modelo de IA) e mostra as palavras que a motivaram. É um ponto de partida para ajuste.
"""
import re

# chave: (nome, radicais, descrição em inglês para modelos com instrução, marcação do Fish, exagero, cfg, velocidade, tom em Hz)
E = {
    "tristeza": ("Tristeza", "trist chor lágrim lagrim saudad perd morte morr luto solid sozinh dor vazio despedid adeus sofr partiu abandon", "sad, heavy-hearted, soft and slow", "sad", 0.6, 0.35, 0.90, -6),
    "esperanca": ("Esperança", "esperan amanhã recome renasc sonh acredit milagre promess futuro ainda\\sdá luz voltar levant", "hopeful, warm, gently rising", "hopeful", 0.6, 0.45, 0.97, 4),
    "alegria": ("Alegria", "alegr feliz felic sorri riso festa celebr comemor divert maravilh gargalh", "joyful, bright, smiling", "happy", 0.75, 0.45, 1.05, 10),
    "medo": ("Medo", "medo pavor terror assust pânic panic trem(?:i|ia|endo)\\b apavor pesadel", "fearful, trembling, breathy", "scared", 0.8, 0.35, 1.02, 6),
    "tensao": ("Tensão", "perig corr(?:e|eu|ia)\\b fug risco ameaç urgent explos tiro grit limite última\\schance", "tense, urgent, tight voice", "tense", 0.8, 0.35, 1.05, 2),
    "indignacao": ("Indignação", "injusti absurd vergonh mentir corrup revolt indign chega\\b inaceit descaso", "indignant, firm, outraged", "angry", 0.9, 0.4, 1.04, 2),
    "autoridade": ("Autoridade", "decid(?:a|e)\\b precis dev(?:e|em)\\b regra lei\\b ordem obedec comand verdade garant respons", "authoritative, confident, measured, deep", "confident, authoritative tone", 0.5, 0.45, 0.95, -6),
    "acolhimento": ("Acolhimento", "abrac abraç cuid bem-vind acolh junt(?:os|as) família carinh aqui\\spara\\svocê calma conforto amor\\b", "warm, tender, welcoming, close to the listener", "warm, gentle tone", 0.5, 0.4, 0.94, 0),
    "reflexao": ("Reflexão", "pens(?:e|ar|ou)\\b reflet talvez será\\sque sentido vida\\b tempo\\b silêncio lembr porqu[eê]\\b perceb", "reflective, thoughtful, calm, with natural pauses", "thoughtful", 0.45, 0.35, 0.92, -3),
    "suspense": ("Suspense", "segred mistér mister ninguém\\ssabia de\\srepente sombra escur estranh desaparec escond algo\\s", "mysterious, low, suspenseful, holding back", "mysterious, low voice", 0.65, 0.3, 0.88, -8),
    "sussurro": ("Sussurro", "sussurr murmur baixinho cochich", "whispering, very soft, intimate", "whisper", 0.4, 0.3, 0.9, -4),
    "drama": ("Intensidade dramática", "nunca\\smais destin sangue guerr batalh jamais traiç alma\\b fim\\b impossível", "dramatic, intense, cinematic, emotionally powerful", "dramatic, intense", 1.0, 0.35, 0.95, -2),
    "entusiasmo": ("Entusiasmo", "incrível agora\\smesmo aproveit novidade lançamento garanta imperdível vem\\b bora\\b show\\b partiu\\b última[s]?\\svaga", "enthusiastic, energetic, upbeat", "excited", 0.9, 0.45, 1.08, 10),
    "conviccao": ("Convicção", "certeza creio acredito\\sque fé\\b determin firme vou\\b vencer venc(?:i|eu) decidi deus\\b jesus senhor\\b", "convinced, steady, heartfelt, resolute", "determined", 0.65, 0.45, 0.98, -2),
}
NEUTRO = ("Neutro", "", "natural, clear narration", "", 0.5, 0.5, 1.0, 0)
_RE = {k: [(r, re.compile(r"(?<!\w)" + r, re.I)) for r in v[1].split()] for k, v in E.items()}


def lista():
    return [dict(id="neutro", nome="Neutro")] + [dict(id=k, nome=v[0]) for k, v in E.items()]


def analisar(texto):
    pontos, pistas = {}, {}
    for k, rs in _RE.items():
        for _, r in rs:
            for m in r.finditer(texto):
                fim = re.match(r"\w*", texto[m.end():]).end() + m.end()
                pontos[k] = pontos.get(k, 0) + 1
                pistas.setdefault(k, []).append(texto[m.start():fim].strip())
    exclam, inter, retic = texto.count("!"), texto.count("?"), len(re.findall(r"\.\.\.|…", texto))
    for k, n, sinal in (("entusiasmo", exclam, "!"), ("reflexao", inter * 0.7, "?"), ("suspense", retic * 0.8, "...")):
        if n and (k in pontos or not pontos):
            pontos[k] = pontos.get(k, 0) + n
            pistas.setdefault(k, []).append(sinal)
    if not pontos:
        return dict(emocao="neutro", intensidade=0.5, pistas=[], alternativas=[])
    ordem = sorted(pontos, key=lambda k: -pontos[k])
    inten = min(1.0, 0.45 + 0.12 * pontos[ordem[0]] + 0.1 * min(2, exclam))
    return dict(emocao=ordem[0], intensidade=round(inten, 2), pistas=list(dict.fromkeys(pistas[ordem[0]]))[:5], alternativas=ordem[1:3])


def _limitar(m, chave, valor):
    c = next(c for c in m["controles"] if c["chave"] == chave)
    v = min(c["max"], max(c["min"], valor))
    return round(round(v / c["passo"]) * c["passo"], 3)


def dirigir(m, emocao, intensidade=0.6):
    """Traduz para o modelo `m`. Devolve controles, instrução, marcação e o que NÃO é possível nele."""
    e = E.get(emocao, NEUTRO)
    f, saida = max(0.0, min(1.0, intensidade)) / 0.6, dict(controles={}, instrucao="", marcacao="", explicacao="")
    chaves = {c["chave"] for c in m["controles"]}
    if emocao not in E:
        saida["explicacao"] = "Leitura neutra, nos ajustes padrão do modelo."
        return saida
    if "instrucao" in m["recursos"]:
        grau = "slightly " if intensidade < 0.4 else "very " if intensidade > 0.8 else ""
        saida["instrucao"] = grau + e[2]
        saida["explicacao"] = f"O modelo recebe a direção em texto: “{saida['instrucao']}”."
    elif "marcacoes" in m["recursos"]:
        saida["marcacao"] = f"[{e[3]}]"
        saida["explicacao"] = f"O modelo recebe a marcação {saida['marcacao']} antes do texto."
    elif "exagero" in chaves:
        saida["controles"] = dict(exagero=_limitar(m, "exagero", 0.5 + (e[4] - 0.5) * f + 0.1 * (f - 1)), cfg=_limitar(m, "cfg", 0.5 + (e[5] - 0.5) * f))
        saida["explicacao"] = "Este modelo não recebe o nome da emoção. A direção vira expressividade e ritmo; o tom emocional vem do texto e da amostra de voz."
    elif "velocidade" in chaves:
        saida["controles"] = dict(velocidade=_limitar(m, "velocidade", 1 + (e[6] - 1) * f))
        if "tom_hz" in chaves:
            saida["controles"]["tom_hz"] = _limitar(m, "tom_hz", e[7] * f)
        saida["explicacao"] = "Este modelo não interpreta emoção. Só dá para mudar " + ("velocidade e tom." if "tom_hz" in chaves else "a velocidade.")
    else:
        saida["explicacao"] = "Este modelo não aceita direção de emoção: ele imita a interpretação da amostra de voz."
    return saida
