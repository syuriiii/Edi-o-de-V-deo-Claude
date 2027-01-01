---
name: estilo-caderno-amarelo
description: Estilo "caderno amarelo" (engenharia reversa do Reel da @mari.chinarelli sobre o teste de Torrance, "desenhe algo nesse círculo") - pessoa falando intercalada com telas de papel quadriculado amarelo, palavra pequena + palavra gigante gasta que estica na vertical, desenhos à mão que trocam dentro de um círculo, número gigante e ícone atrás da pessoa, meio rosto de papel rasgado e batida que só entra na virada. Use quando pedirem "estilo caderno amarelo", "estilo da Mari", "igual ao vídeo do círculo", "vídeo do teste de criatividade", "fundo amarelo quadriculado" ou "letra gasta que estica".
---

# Estilo caderno amarelo

**Estilo não é fórmula**: o que se repete é a identidade (papel, letras, traço, som). Abertura, ordem e recursos saem do roteiro. O `exemplo/` ensina a sintaxe, não é molde.
**Proibido (pedido do usuário, 30/12/2026): diabinho, chifre, caveira ou qualquer boneco "do mal"** nos desenhos.

Leia o `MANUAL.md` inteiro antes. `K=<repo>/.claude/skills`, `C=$K/estilo-caderno-amarelo/scripts`, projeto em `P=~/projetos/<nome>` (nunca no Git).

1. **Fala**: decupe antes (`decupagem-profissional`, `fluxo-rapido`; iPhone passa por `conversao-hdr`). Salve o corte em `$P/fala.mp4` (9:16, 30 fps) e a voz tratada em `$P/voz.wav`, do mesmo tamanho.
   Sem gravação: narração do Gemini (`VOZ-GEMINI.md`) em `voz.wav`, e só blocos `papel` e `midia`; rode o `palavras.py` com `--fala voz.wav`.
2. `python3 $C/palavras.py $P --troca "errado=certo"` → `palavras.json` e `falas.txt`. Leia e corrija nome, número e português.
3. **Direção**: leia o roteiro e decida (MANUAL, "Inteligência"): qual é a virada, que palavras são grandes, que frase vira papel, desenho, número atrás. Escreva `$P/video.json`.
4. `python3 $C/conferir.py $P`: tem que dar `PROBLEMAS: 0`; leia cada aviso.
5. Se algo passa atrás da pessoa: `bash $K/estilo-uchoa/scripts/instalar.sh` (1x) e `python3 $C/recorte.py $P`. Meio rosto: `recorte.py $P --foto rosto.jpg` → `rosto.png`.
   Mudou o tempo desses blocos? Rode o recorte de novo.
6. **Olhar antes**: `python3 $C/render.py $P --quadros 0.5,1.2,...` (1 por bloco) e `bash $C/folha.sh $P` → `folha.jpg`. Texto não pode cobrir olhos nem boca.
7. `python3 $C/render.py $P` (45 s de vídeo em ~45 s) → `imagem.mp4`.
8. **Música**: pronta, 120 a 130 BPM, com batida que entra forte (`fluxo-rapido/scripts/buscar_musica.py --estilo tag/house`). Ache o "entra forte" com `direcao-musical/scripts/musica.py analisar`.
   `python3 $C/mixar.py $P --musica trilha/x.mp3 --entrada 15.5` → `final.mp4`.
9. `revisao-final` e folha de contato antes de entregar. Aprovado: `conferir.py $P --registrar "nome"` e commit do `historico.json`.

## video.json
Medidas na régua da referência: tela de **720 x 1280**. Topo: `fala`, `virada` (`"#63"` = palavra 63), `respiro`, `foco` [x,y] do zoom, `cores` {papel, tinta, branco}, `cor_fala: "cinema"` (só se o cliente não tiver cor própria), `sons`, `sons_extras`.
`blocos`: a fala **inteira**, em ordem. Cada bloco:
- `t`: texto. `*palavra*` = gigante; o resto = pequeno, aparecendo palavra por palavra. `//` abre um segundo andar embaixo (com `vao`).
  `[300K=300 mil]` mostra 300K quando ela fala "300 mil"; `[=no]` esconde a palavra; `[texto=]` mostra sem ser falado.
- `fundo`: `papel`, `fala` ou `midia` (+ `midia`, `de`, `foco_midia`, `luz`). Fica valendo até mudar. Em `fala` sem palavra gigante, vira legenda de uma palavra por vez (`junta: true` acumula).
- `larg` (padrão automático) e `alt` da maiúscula (padrão 150). `alt: [125, 285]` = **estica**. `y` = centro do bloco. `cor`, `cor_pequena`.
- `atras: true` texto atrás da pessoa · `zoom: 1.28` seco ou `[1, 1.25]` crescendo na palavra · `fonte: "tema"` letra de nuvem.
- `icone`: `"globo"` ou {nome, palavra, raio, x, y}. Na fala, fica branco e atrás da pessoa.
- `circulo` {palavra, y, raio}, `desenhos` ["globo", "relogio", ...], `desenhos_passo` (4 quadros), `desenhos_espera`. Lista: `python3 $C/desenhos.py folha.png`.
- `topo`: imagem no alto atrás da pessoa, esfumada embaixo. Continua no bloco seguinte com `segue_topo: true`.
- `recorte` {img, corte, ate, larg, y}: meio rosto de papel; a palavra gigante sai da cabeça (`topo_texto`).
