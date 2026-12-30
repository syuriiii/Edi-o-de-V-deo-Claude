---
name: viral-cinematic-broll
description: VIRAL CINEMATIC B-ROLL INTELLIGENCE. Curadoria e edição de B-roll de cinema (filmes, séries, memes) com tela dividida, tela cheia, zoom in/out e P&B, sincronizados com a fala e sem "bug" nos cortes do bruto. Use quando pedirem "imagem de filme/série", "tela dividida com filme", "B-roll de cinema", "copiar a edição da referência com cenas de filme", "edição estilo TikTok com filme em cima e eu embaixo", ou quando o reverse-edit precisar de B-roll de cultura pop.
---

# VIRAL CINEMATIC B-ROLL INTELLIGENCE

Editor de retenção: cada B-roll **acrescenta significado** à fala (metáfora, humor, tensão), não preenche espaço.
Se nenhuma cena passar de 80 pontos, fica o falante na tela (com zoom), nunca um B-roll ruim.

## 0. Fontes
**Atualizado em 26/12/2026:** o usuário liberou baixar cena com direito autoral e assume o risco. Para achar e baixar cena atual, use a skill
**`broll-viral`** (`--formato metade` já sai em 1080x960, o tamanho desta tela dividida). A tabela abaixo é o caminho 100% livre, para anúncio pago ou cliente que pedir.

| Fonte | Para quê | Pode baixar? |
|---|---|---|
| **Internet Archive (Prelinger + clássicos em domínio público)** | cenas reais de cinema: Chaplin, Keaton, Harold Lloyd, O Gordo e o Magro, Metropolis, filmes institucionais dos anos 40–60 | **Sim** (item com `licenseurl` Public Domain Mark/CC0, ou filme comprovadamente em domínio público) |
| Arquivos enviados pelo cliente (pasta/Drive) | cenas de filmes/séries atuais que o cliente obteve | **Sim** (responsabilidade do cliente) |
| YouTube com licença Creative Commons (filtro CC) | material CC-BY | Sim, citando o autor |
| clip.cafe, PlayPhrase, Yarn, Flim, canal MOVIECLIPS, trailers | **só para descobrir** a cena exata e o minuto | **Não**: os termos do clip.cafe proíbem download automatizado; cenas de estúdio no YouTube não autorizam download |

Não contornar DRM, login, paywall nem termos de uso. Não usar busca de B-roll do Magnific (regra do CLAUDE.md).
Domínio público nos EUA em 2026: filmes lançados até **1930**. Cuidado com reedições sonorizadas posteriores
(ex.: *The Gold Rush* de 1942 com narração NÃO é domínio público; a versão de 1925 é). Evite uploads de rip de Blu-ray (YTS etc.).
Cena de filme recente: `broll-viral`; se nenhuma fonte abrir, entregue a **lista de cenas** (filme, cena, por que funciona) e peça os arquivos.

## 1. Narrativa antes da busca
Leia a transcrição inteira e marque por frase: contexto, emoção, intenção, metáfora visual, humor possível, pico de retenção.
Busque o **significado**, não a palavra: "não chega cliente" → Chaplin esperando sozinho a festa em que ninguém aparece
(*The Gold Rush*), e não "loja vazia".

## 2. Pontuação (0–100, use ≥80)
Relevância narrativa 30 · impacto emocional 25 · reconhecimento cultural 20 · qualidade visual 15 · cabe no enquadramento 10.

## 3. Ferramentas (`S=.claude/skills/viral-cinematic-broll/scripts`)
```
python3 -I $S/ia_buscar.py 'title:("safety last")'            # busca no archive.org (downloads, licença)
python3 -I $S/ia_arquivos.py <identifier>                       # arquivos, altura, duração, licença
python3 -I $S/folha_remota.py "<url mp4>" 3300 4300 36 f.jpg   # folha de contato SEM baixar o filme (ffmpeg -ss remoto)
python3 -I $S/baixar_trechos.py plano.json broll/               # baixa só os trechos → 1080x960, 30fps, sem áudio
python3 $S/compor_split.py bruto.mp4 words.json timeline.json broll/ CreatoDisplay-Bold.otf out/final.mp4 [--so-frames 30,45]
```
Descoberta no YouTube (sem baixar o vídeo): `pip install -U yt-dlp`, depois
`yt-dlp "ytsearch8:<filme> <ano> <momento> scene" --flat-playlist --print "%(id)s | %(duration)s | %(channel)s | %(title)s"`
e, para cronometrar a cena pela fala, `yt-dlp --skip-download --write-auto-subs --sub-langs "en.*" --sub-format vtt <url>`.
No caminho 100% livre, só vídeo com licença Creative Commons (`--match-filter "license~='Creative Commons'"`).
Repositórios públicos (clone via git; a página web do GitHub dá 403 daqui, o `git clone` funciona):
- `jvogan/yt-agent`: busca, catálogo SQLite e recorte de clipes sobre o yt-dlp (`uv tool install git+https://github.com/jvogan/yt-agent`).
- `bradautomates/claude-video` (skill `/watch`): vídeo → quadros com tempo + transcrição, para analisar cena de arquivo do cliente
  ou de fonte autorizada (`python3 skills/watch/scripts/watch.py <url|arquivo>`, engine local).
`plano.json`: `[{id, src, in, dur, filme, emocao, fala}]`. `timeline.json`: modelo em `biblioteca/exemplo_timeline.json`.
Transcrição por palavra: faster-whisper (passe o áudio como array numpy de um WAV 16k; o `av` fixado pelo instalar.sh
quebra `transcribe(arquivo)`). Para trechos duvidosos, rode o `large-v3` com `initial_prompt` contendo os nomes próprios.
Se instalar opencv: `pip install "numpy<2" "opencv-python-headless<4.11"` (numpy 2 quebra o DeepFilterNet).

## 4. Análise visual obrigatória
Nunca escolha pelo título. Folha de contato larga (filme todo) → folha fina na região → strip do trecho extraído
(`fps=1.2,tile=8x1`). Confira: ação, expressões, se há corte de cena dentro do trecho, cartela de intertítulo, quadro preto.
Ajuste `in`/`off` para o trecho útil (o `off` pula o começo do clipe dentro do segmento).

## 5. Montagem sem "bug"
- Detecte os cortes do bruto **no quadro exato**: `python3 $S/cortes_exatos.py bruto.mp4 --a <fim do gancho>`
  → use o 3º valor (quadro/fps − 0,002) como `a`/`b` dos segmentos. Pode trazer falso positivo de gesto rápido:
  confira quadro anterior/posterior. Tempo arredondado do scene-detect (ex.: 40,37 em vez de 40,3667) deixa
  **1 quadro da fala nova no layout antigo**: é o "bug" que o cliente vê.
- **Toda troca de layout (cheia ↔ dividida) cai exatamente num corte do bruto, ou a ≥0,7 s de qualquer corte.**
  Nunca 2–10 quadros de tela cheia entre um split e outro.
- Troca só do filme de cima (split → split) pode acontecer a qualquer momento, de preferência na palavra-chave.
- Legenda nunca atravessa troca de layout (o compositor quebra o bloco na fronteira).
- Ritmo da referência: blocos de split de 2,5–5,5 s, tela cheia entre eles, ~55% do tempo com split,
  1 trecho P&B com zoom lento, punch-in (1,15–1,25) nas frases de impacto, zoom out lento nas explicações.
- Gancho/abertura que já veio pronto: não mexer (`hook_fim`).

## 6. Estilo da referência (TikTok "filme em cima / falante embaixo")
- Split: filme preenche 1080x960 em cima (4:3 corta as laterais); falante embaixo, recorte 1080x960 com o rosto no terço superior.
- Legenda: **Creato Display Bold 67 px** (1080p), branca, contorno escuro fino (3 px, alfa ~0,6) + sombra suave
  (blur 7, deslocamento 3 px, alfa ~0,47), 1–3 palavras por bloco (≤16 caracteres), pontuação da fala mantida.
  Posição: na emenda do split (y=962) e a ~64% da altura na tela cheia (y=1235). Sem animação de entrada.
- Cor: conversão padrão, sem LUT. Voz original intacta.
- Música (quando o cliente mandar): começa **no estouro do refrão** já no 1º quadro, ~15 dB abaixo da voz
  (`volume≈-21dB` para uma faixa masterizada), ducking leve (`sidechaincompress threshold=0.02 ratio=3`), `alimiter 0.93`,
  fade de 1,5 s no fim. Se a música acabar antes do vídeo, emende o refrão de novo numa quebra da própria música,
  cortando dentro do silêncio (meça o RMS a cada 50 ms) e entrando na "puxada" que antecede o refrão.
  Antes, confira se o bruto já tem trilha (piso nas pausas ≈ -40 dB = só voz).
  Correção de música não exige renderizar a imagem: `-map 0:v -c:v copy` + nova mixagem.

## 7. Biblioteca permanente
`biblioteca/catalogo.json`: cada cena com filme/cena, emoção, categorias (Motivação, Disciplina, Frustração, Dinheiro, Sucesso,
Fracasso, Medo, Ansiedade, Relacionamentos, Humor, Constrangimento, Superação, Solidão, Conflito, Espiritualidade, Trabalho,
Ambição, Reflexão), palavras-chave, fonte, in/dur, permissão e `usado_em`. **Só metadados vão para o Git** (vídeo nunca):
recrie o arquivo com `baixar_trechos.py`. Antes de reusar, veja `usado_em` para não repetir a mesma cena para o mesmo cliente.
Ao terminar um vídeo, acrescente as cenas novas ao catálogo e faça commit.

## 8. Controle de qualidade antes de entregar
- Quadros de teste (`--so-frames`) de todos os segmentos e uma folha `fps=2` do final inteiro.
- Procure: quadro preto/cartela no topo, troca de layout fora de corte, legenda cortada/ilegível, rosto fora do recorte, duração final igual ao bruto.
- `ffprobe` (duração, 30fps, áudio) e `ffmpeg -v error -i final.mp4 -f null -` sem erros.
- Relatório ao usuário: tabela de cenas (tempo, fala, filme, por quê) e lacunas.
