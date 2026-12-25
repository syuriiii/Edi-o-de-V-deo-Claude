# Manual: motion de torneio

## 1. Kit do projeto (`assets/`)
| Pasta | O que vai |
|---|---|
| `00_Referencia/Arte_oficial_1080x1920.png` | a arte final, que fecha o vídeo |
| `01_Fundo/Quadra_limpa_recriada.png` | cenário sem jogador nem texto, 1080×1920 |
| `02_Recortes/` | `01_Jogador_visivel`, `02_Bola_visivel`, `03_Titulo_completo_3D`, `05_Domingo_as_16h`, `06_Apos_a_FJU`, `07_Endereco`, `08_Swoosh_amarelo` |
| `03_Letras/` | uma PNG por letra do título (nomes em `LETTERS_FEST` e `LETTERS_FJU` no `scenes.py`) |
| `04_Overlays/` | `Glow_dourado`, `Glow_roxo`, `Particulas_brancas`, `Particulas_douradas`, `Particulas_roxas` |
| `05_Instrucoes/Posicoes_e_camadas.json` | `{"layers":[{"file":"02_Recortes/01_Jogador_visivel.png","x":39,"y":127,"width":703,"height":636}, …]}` (canto superior esquerdo, px) |

Outro torneio: mantenha os nomes dos arquivos e troque o conteúdo; se o título mudar, ajuste a lista de letras.

## 2. As 3 versões
- **principal** (10 s): refletores acendem piscando → jogador entra com parallax → bola faz curva na frente da câmera e chuta em 1,25 s (flash + tremida)
  → título letra por letra, a cada 4 quadros, passando na frente e atrás da fumaça → três letras grandes: uma cai de cima, outra gira de trás, outra
  vem do fundo, com impacto → traço amarelo + brilho → data ganha luz dourada → apoio em wipe diagonal → endereço desliza → funde na arte oficial.
- **variacao_A_arena** (9 s): câmera começa no gramado e sobe; a bola revela o jogador; o título levanta do chão como placas.
- **variacao_B_impacto** (9 s): começa no escuro com as três letras batendo em planos separados; o resto se monta por trás.

## 3. Regras do estilo
- Profundidade: extrusão a partir do recorte, luz lateral, contorno de luz e sombra embaixo. Câmera equivalente a 45 mm.
- Motion blur real (4 a 6 subquadros nas ações). Mola com ~7% de passada. Tremida de 2 a 5 quadros, 4 a 10 px, só no ambiente.
- Durante a entrada só as letras soltas aparecem; o título completo entra num wipe curto depois que elas assentam (nunca duplicado).
- Jogador e bola não giram 360° (o recorte não tem o lado escondido); borda de baixo com fade.
- Som 100% sintetizado (`audio.py`): grave crescente, whoosh, chute, impactos, um tique por letra, brilho, batida a 120 bpm. Pico em −1,5 dB.
- Final: arte oficial parada por mais de 2 s, reduzida 6% para o endereço não ficar embaixo dos botões (`--no-safe` desliga).

## 4. Checklist
- [ ] Último quadro = arte oficial. - [ ] Sem título duplicado, letra quebrada ou borda de recorte. - [ ] 1080×1920, 30 fps, AAC 48 kHz.
- [ ] Data, hora e endereço conferidos letra por letra com a arte. - [ ] Primeiro quadro já tem movimento.
