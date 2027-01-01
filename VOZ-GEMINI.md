# Narração: o usuário gera a voz no Gemini e manda o arquivo

Fluxo escolhido por ele em 29/12/2026 (Reels "Mais linda em 40 dias"): melhor voz e sem gastar crédito do Magnific. Vale para vídeo narrado sem gravação.

1. **Roteiro primeiro.** Escreva o texto final, frase por linha, com números por extenso.
2. **Entregue o prompt** (modelo abaixo) com a direção daquele roteiro e pare: a voz vem **antes** da animação, para não renderizar duas vezes. Enquanto isso, pode pesquisar e preparar as imagens.
   Onde gerar: https://aistudio.google.com/generate-speech, uma voz só. Pedir 2 ou 3 versões e o arquivo baixado (WAV ou MP3).
3. **Chegou o áudio:** transcreva e compare com o roteiro (palavra trocada, nome errado, frase faltando). Meça volume, distorção e ruído. Não acelere a fala.
4. **Monte as cenas nos tempos reais das palavras.** Vídeo já animado com outra voz: `estilo-vox/exemplos/mais_linda_40_dias/` (`ancora.py` → `roteiro2.py` → `som2.py` → `mixa2.py`).
5. **Som:** ambiência leve na voz, música e efeitos abrindo espaço na fala (voz ~8 a 10 dB à frente), sons da própria cena. O manual do cliente ganha.

## Modelo: Style instructions
```text
Fale em português do Brasil, com sotaque brasileiro natural de São Paulo. Nunca use sotaque de Portugal.
Voz de [mulher/homem, idade], [calorosa e próxima], como quem [conversa com uma amiga]. Tom de narração de Reels: realista, com emoção de verdade e respiração natural. Nada de voz de propaganda, de robô ou de leitura.
Ritmo fluido, cerca de [N] segundos no total. Pausa curta entre as frases.
Emoção: comece [..]; em "[trecho]" fique [..]; em "[trecho]" traga [..]; termine [..].
Pronuncie "[nome difícil]" com clareza.
Só a voz, sem música e sem efeitos. Leia exatamente o texto, sem acrescentar nada.
```
Vozes sugeridas (femininas): Sulafat (calorosa), Aoede (leve), Leda (jovem).
