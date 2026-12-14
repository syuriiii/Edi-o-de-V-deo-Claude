# Manual — estilo Carol (v1, reconstruído da REFERÊNCIA do Drive)

Referência: Reel vertical 107 s (talking head + motion em tela branca). Medido com a skill reverse-edit
(contact sheets, strips, fontmatch, sfx_detect). Primeiro vídeo feito: "Virgínia mudou o cabelo" (62 s).

## 1. Fontes (fontmatch contra Creato Display, todos os pesos)
| Papel | Fonte | Peso | Tracking | Evidência |
|---|---|---|---|---|
| Destaque vermelho (lateral, tela cheia, rótulo de card) | Creato Display | **Medium 500** | −0.04 em | IoU 0.76 "COM", 0.72 "ANOS", 0.71 "INCERTEZA", 0.66 "AQUELA" (Bold 2º lugar) |
| Legenda pequena branca | Creato Display | **Medium 500** | −0.02 em | IoU 0.51 "foi essa frase" (Bold 0.52 empata; Regular < 0.46) — confiança média, texto de 18 px na ref |

Não usar Regular nem Bold nesses papéis. Tudo em CAIXA ALTA no vermelho; legenda branca sempre minúscula.

## 2. Tokens (1080×1920)
- Vermelho `#E31414` (medido 229,18,12) só em telas cheias brancas e rótulos de card. Destaques laterais = branco puro com sombra suave.
- Legenda branca 40 px, sombra `0 2px 10px rgba(0,0,0,.55)` (fundos claros de céu/parede).
- Destaque lateral 54 px, line-height 0.98, sombra leve `0 2px 12px rgba(0,0,0,.28)`.
- Tela cheia 138 px, line-height 0.88, halo `0 0 40px rgba(227,20,20,.14)`, centralizado.
- Rótulo de card 48 px; tags ANTES/AGORA 40 px.

## 3. Gramática
- **Posição FIXA** (aprovado na v2): cada texto fica parado numa composição que funcione do começo ao fim da sua
  duração — NÃO segue o rosto quadro a quadro. Fica ao lado do rosto, na altura dos olhos, sem cobrir o rosto.
  O texto é filho da camada de vídeo com zoom: acompanha o zoom junto com a pessoa, naturalmente.
  Motor `place()` do Edit.tsx: amostra a duração do item, une as caixas do rosto, testa lado → lado reduzido
  (até −15%) → acima/abaixo da cabeça → menor; tudo dentro das margens seguras (x 64 px, topo 170, base 330).
  Se não cabe de um lado, troca de lado — nunca sai da margem.
- **Linhas explícitas** no plan.ts (sem quebra automática), alinhadas pela borda que encosta no rosto.
- **Lados**: padrão à esquerda; trocar para a direita em pares/contrastes ("ACERTOU" esq. + "OU ERROU?" dir.,
  "NÃO PRA REELS" + "OU TIKTOK" na ref) e quando houver reflexo/objeto do lado esquerdo.
- **Legenda branca**: trechos de 2–4 palavras, trocam seco a cada trecho (não acumulam).
- **Destaque BRANCO** em caixa alta (cliente pediu na v2: tirar o vermelho dos destaques laterais): palavra-chave/número. Linhas entram uma a uma no tempo da fala:
  `stack` (empilhado) ou `stair` (escada, +56 px por linha — "3 / MIL / CLIENTES"). Prefira palavras curtas na escada.
- **Tela cheia branca** (~1 a cada 10–15 s): frase de impacto, palavras empilhadas entrando no tempo da fala,
  leve zoom 1→1.06 durante a cena. Corte seco entrando e saindo.
- **Card de foto** em fundo branco: foto com sombra, rótulo vermelho em cima à esquerda que TROCA a cada trecho
  falado. Material só do cliente. **Tela dividida ANTES × AGORA** (pedido da cliente): dois cards lado a lado,
  tags ANTES/AGORA embaixo, o vão abre quando chega a palavra de contraste ("dividiu opiniões").
- **Zoom SUAVE** (cliente pediu na v2): punch-in seco leve (~1.15) nas palavras de destaque e zoom de
  **continuidade** bem lento (1.0→1.04–1.08, easing sin) em falas mais longas e entradas (porta). Entrada de texto:
  pop de 3 quadros (0.9→1.03→1).
- Proporção usada: ~6 cenas de motion/cards em 62 s; resto talking head com legenda/destaque o tempo todo.

## 4. Som
- Referência tem trilha de fundo (nível nas pausas −10 dB vs fala, tonal) e nenhum SFX audível; a cliente pediu SFX:
  - 1ª linha de cada destaque = **câmera** (`assets/sons/camera.wav`, −9 dB); linhas seguintes = pop (−12 dB);
  - foto entrando em card = câmera (−6 dB); troca de rótulo = pop;
  - tela cheia = swoosh na entrada + impacto suave em cada palavra (−17 dB).
- Trilha começa cheia no 1º quadro, −17 dB, ducking leve (sidechain 3:1) sob a voz, fade de 1.2 s no respiro final.
  Banco usado: FreePD (domínio público, archive.org/details/freepd) — "Chill Beat" no 1º vídeo.
  (A chave do Magnific estava inválida em 12/2026.)
- Loudness final −14 LUFS, voz limpa (DeepFilterNet do fluxo-rápido).

## 5. Decupagem
- Sai: contagem "1, 2, 3", falso começo, erro de fala (cortar na retomada certa), mini-silêncios
  (`--max-pausa 0.25 --respiro 0.10`). Ordem = ordem de gravação, salvo roteiro.
- Conferir por energia (RMS) o FIM de cada trecho e a saída de cada motion: nenhuma palavra cortada no final
  (ex.: "Virgínia?" cortada na v1). Tirar pose parada/travada no início de take e pausas longas dentro da frase
  (a "travada" em "acertou" na v1).
- Pessoas convidadas (ex.: a moça loira dos takes "quem fez o loiro?") ficam no vídeo.

## 6. Lacunas
- Peso da legenda branca: confiança média (texto muito pequeno na ref).
- Animação de entrada da ref é praticamente seca; o pop de 3 quadros é escolha nossa para dar dinamismo.
- SFX não existem na referência (pedido da cliente).
