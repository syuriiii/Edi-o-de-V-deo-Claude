---
name: transicoes-gl
description: 499 transições prontas entre cenas (zoom com desfoque, chicote de câmera, queima de filme, rasgo e dobra de papel, tira de filme, tremida, vazamento de luz, glitch, 3D) aplicadas num vídeo já cortado sem mexer na fala, no áudio nem na duração. Use quando pedirem "transição", "passagem entre cenas", "troca mais suave", "transição de papel/filme/zoom", ou para variar as passagens de um vídeo sem cliente definido.
---

# Transições entre cenas

Catálogo: [gl-transitions](https://github.com/gl-transitions/gl-transitions) 2.x (499 MIT, 2 BSD; autor e licença de cada uma em
`dados/catalogo.json`; ficaram de fora as 2 que pedem textura extra). O aplicador (`scripts/`) é nosso e roda sem placa de vídeo.

```
T=<repo>/.claude/skills/transicoes-gl/scripts/transicao.py
python3 $T listar --tag film,paper                      # ou --busca glitch
python3 $T previa cenaA.png cenaB.png --nomes CrossZoom,WhipPan,FilmBurn --saida folha.jpg   # OLHE antes de escolher
python3 $T aplicar decupado.mp4 --cortes "3.2:CrossZoom:0.4,8.0:WhipPan:0.3" --saida com_transicao.mp4
```
Ele acha o quadro exato do corte (±4 quadros) e avisa se não houver corte ali. Áudio copiado sem recodificar.
Leva de 5 a 15 s por transição em 1080x1920.

## Ordem na edição
decupagem → zoom (`zoom-enfase`) → **transição** → legenda e destaques → som. Nunca aplique por cima de legenda: o texto borra junto.
Cada transição pede um som com o pico no corte (skill `efeitos-sonoros` ou o whoosh do estilo).

## Escolha pelo clima (conferidas em imagem)
| Clima | Transições |
|---|---|
| Fala dinâmica, Reels | `CrossZoom`, `WhipPan`, `LensPush`, `ZoomInOut` |
| Suave, elegante | `BokehDissolve`, `LightStreaks`, `DreamyZoom` (passa pelo branco) |
| Filme, memória | `FilmBurn`, `FilmStrip`, `EyeBlink`, `Faint` |
| Papel, colagem | `OutlineTear`, `PaperFold`, `Crumple`, `StopMotion` |
| Impacto, esporte | `CameraShake`, `KickSnare`, `SpeedLines`, `TangentMotionBlur` |

## Regras
- **Cliente com transição definida no manual usa a dele** (papel da RB, filme do Serenari e da Sin etc.). Esta skill é para quem não tem, ou quando o usuário pedir.
- Uma ou duas transições diferentes por vídeo, repetidas. Corte seco continua sendo o padrão dentro da mesma cena falada.
- 0,3 a 0,5 s. A cena segura o último quadro durante a passagem; mais longo que isso, a pessoa parece congelada falando.
- Em Remotion, dá para usar `@gl-transitions/remotion` direto no `TransitionSeries` (não testado aqui).
