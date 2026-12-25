# 03: Linguagem visual e sonora do testemunho (referência + melhorias)

Referência aprovada: testemunho documental "1 ano caminhando" (16:9, entrevista escura, 3 ângulos).

## Câmeras
- Ângulos: frente (médio) e lateral; zoom digital cria o 3º (aberto ↔ fechado).
- Planos longos no começo (4,5–7 s), encurtam na luta, **frente + push-in** na virada e no clímax, assentam na mensagem.
- Troca sempre numa respiração. Todo corte de decupagem = troca de ângulo (o corte some).

## Padrão visual único: "a galeria da vida dele" (v0.3)
Uma estética só no vídeo inteiro (o cliente: "não faz um Carnaval, pega o que tem de bom em cada estrutura").
Referências: testemunho documental "1 ano caminhando" (texto de máquina de escrever + traço vermelho à mão) e o
motion dos "pintores" (quadros pendurados sob a luminária, palavras soltas ao lado do quadro, parede de museu).
Feito no **Remotion** (`motion/src/Galeria.tsx`, renderizado por `edicao/motion.py`, cache por conteúdo).

### Fotos do cliente: todas no mesmo estilo (mural Vox)
| Fase | Parede | Quadro |
|---|---|---|
| antes / luta | parede escura de museu, lambris, **uma luminária** (fundo gerado, sem pessoas) | moldura de madeira, foto quase sem cor, sob a luz |
| virada / depois | parede **branca com sol da janela** | moldura clara com passe-partout, foto em cor |
- Paredes geradas no Magnific (16:9, 2 de cada): *"Empty dark gallery room wall with classic wood wainscoting panels in
  deep brown, a single brass picture lamp mounted at the top center casting a warm cone of light down onto an empty wall
  area, dark moody museum interior, film grain, cinematic, no paintings, no people, no text"* e *"Empty bright white
  gallery wall with soft warm morning sunlight coming from a window on the left, subtle light rays and gentle shadows on
  the textured white plaster, calm hopeful atmosphere, cinematic, no paintings, no people, no text"*.
- A foto da vez fica **nítida sob a luz**; as outras fotos da mesma fase ficam **em volta, fora de foco** (ambiência Vox).
- A câmera entra de lado e **avança sem parar até o fim** (parar no fim parece travada); o quadro balança e assenta.
  `"rotulo"`: palavra da fala datilografada numa plaquinha **embaixo do quadro**, centralizada, dentro da margem de 5%,
  com fundo suave (escuro na parede escura, branco na clara) para ter contraste.
- Foto que não mostra aquilo que ele fala sai, ou vai para a parte da transformação.
- Entra e sai com dissolve. **Depois de foto/B-roll a câmera segura ≥ 1,8 s** (troca logo depois parece travamento).
- 2,6–3,6 s por foto; ≥ 0,4 s de entrevista entre elas.

### B-roll curto (só quando falta imagem para explicar a fala)
- 2,5–3 s, poucos (3–4 por vídeo): banco grátis (Mixkit) ou do cliente. No passado: cor apagada e escura; depois: cor.
- Nunca: corpo exposto, conteúdo sensual, autolesão, símbolo religioso específico. Push-in lento.

## Textos (uma família só: Cutive, a máquina de escrever da referência)
- **Tela de frase** ("o vídeo para e mostra a frase"): a mesma parede da galeria; a frase datilografada letra a letra
  (desfoque → nítida) na luz da luminária; linha pequena com espaçamento largo **logo acima** da grande (respiro curto,
  sem encostar); nas trevas, **traço vermelho à mão** em volta (`"traco": false` para frases de passagem);
  na luz, texto escuro na parede clara. Nada de barra, nada de segunda fonte. 3–5 por vídeo, 3,2–5,4 s
  (tempo suficiente para a datilografia terminar e respirar ~1 s).
- **Destaque na fala** (viradas de chave e frases-tese): **letra por letra**, cada letra nasce **atrás dele** (recorte
  por IA, RVM) e vem para fora, desfocada e funda → nítida; o bloco assenta **colado ao lado do corpo dele** (na altura
  da cabeça), dentro da margem de 5%, levemente girado em 3D e respirando; quando completa, um brilho de luz passa pela
  frase. Whoosh de cinema com o pico quando a linha grande começa. Ele sempre na frente; nunca em cima do rosto, nunca
  longe dele, nunca cortado pela borda. Câmera não troca durante o destaque. Sem legenda de baixo, 10–14 por vídeo (cada frase forte); toda frase-tese entra
  (ex.: "eu entreguei meu tudo / pelo tudo de Deus").
- Nome e idade: datilografados no canto inferior esquerdo, discretos, sobre ele (não sobre foto).
- Legenda da fala: **desligada no testemunho** (o texto vem nos destaques). Se ligada (`"legenda_fala": true`):
  Montserrat Bold branca, sombra suave, sempre visível (some só no destaque).
- Abertura: frase forte (cold open) → tela-título → ele começa a história. **Nunca abrir com "Olá, meu nome é…"**.
- Vinheta suave + grão de filme leve no vídeo inteiro (mesma ambiência das telas).

## Transições (passagens)
- Nas passagens (entrada e saída de cada tela de frase, a virada) entra uma **transição do cliente** (luz vazada /
  filme queimado, pasta em `"transicoes"` do historia.json), somada em modo tela, com o clarão máximo exatamente no
  corte. Passado: fumaça azul / riscos de filme; abertura: filme; virada: clarão branco; depois: luz quente dourada.
- Som de toda passagem: o whoosh de cinema aprovado ("o efeito sonoro do final ficou lindo"), pico no clarão.

## Trilha (arco de clímax)
- Uma faixa por fase, escolhida pelo que está sendo falado: trevas = **tensão** orquestral que cresce (nunca melancólica e arrastada);
  virada → fim = **transformação**: orquestral clássica em tom maior que cresce e termina no acorde final dela
  (`"loop": false`). 2 faixas no arco inteiro. Nunca a mesma música o vídeo todo. Troca suave (4 s); na virada, troca dentro do respiro. Música pronta, nunca gerada.
- Volume por ato (perfil): antes −12, luta −11, **respiro −30 por 1,2 s antes da virada**, virada −8, clímax −6, mensagem −10.
- Efeitos **cinematográficos e discretos** (`assets/sons/cinema/`, créditos lá): tecla de máquina de escrever em cada
  letra datilografada; impacto grave nas telas de frase; rabisco no traço vermelho; papel na foto entrando; whoosh de
  cinema no destaque que sai de trás dele e no B-roll; swell até a virada + impacto grave; vento grave na abertura.
  **Proibido** pop, swoosh de interface, brilho/sparkle, "som de criança" (o cliente: "era melhor nem colocar").
  Troca de câmera sem som.
