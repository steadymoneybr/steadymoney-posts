# Steady Money — rotina diária de posts

> **Tarefa da G5 Delay?** Siga `g5/G5.md` e ignore este arquivo (as regras abaixo são só da Steady Money).

Este repositório guarda as artes dos posts do Instagram/TikTok da Steady Money (@steadymoneybr).
As imagens ficam públicas via `https://raw.githubusercontent.com/steadymoneybr/steadymoney-posts/main/<caminho>` e o Metricool puxa por esse link.

## Fluxo diário (tarefa agendada das 11h20)

> **APROVAÇÃO PERMANENTE (Vini, 08/11/2026):** até o Vini avisar o contrário, todo conteúdo que passar na revisão independente (veredito APROVADO) está aprovado. Crie os posts (carrossel, story e TikTok, ver passo 6) já agendados (`draft: false`) no horário do dia, marque o tema como publicado, faça commit/push e mande ao Vini os slides, o vídeo e a legenda só para ciência ("✅ Revisado · já agendado para HH:MM"). Se a revisão não passar depois das rodadas, aí sim crie como rascunho e peça aprovação dizendo o que ficou pendente. Isso substitui os passos 6–8 (rascunho/esperar "aprovado") abaixo.

Formato (decidido pelo Vini em 29/10/2026): **Instagram recebe o carrossel; TikTok recebe o vídeo animado do mesmo conteúdo.**

**Horário (decidido pelo Vini em 01/11/2026):** dias úteis às **19:00**; **sábados, domingos e feriados nacionais às 14:00** (America/Sao_Paulo). Em todo este arquivo, "o horário do dia" é esse.
Feriados nacionais: 02/11/2026, 15/11/2026, 20/11/2026, 25/12/2026, 01/01/2027, 08/02/2027 e 09/02/2027 (Carnaval), 26/03/2027 (Sexta-feira Santa), 21/04/2027, 01/05/2027, 27/05/2027 (Corpus Christi), 07/09/2027, 12/10/2027, 02/11/2027, 15/11/2027, 20/11/2027, 25/12/2027. Atualize a lista no fim de 2027.

**Narração (15/11/2026):** voz de IA da ElevenLabs, voz **Lucas** (escolhida pelo Vini), gerada por `tools/narracao.py` a partir do campo `narracao` (ver `TIKTOK.md`). A chave fica na variável `ELEVENLABS_API_KEY`, passada pelas instruções privadas da tarefa agendada; **nunca** escreva a chave em arquivo do repositório (é público). Cache dos áudios em `.narracao/` (fora do git). Com narração, a trilha fica bem baixinha por baixo da voz.

Todos os vídeos do TikTok usam a trilha padrão aprovada pelo Vini (`assets/trilha-padrao.m4a`, instrumental leve, 110 BPM, volume baixo). O `tools/video.py` já aplica sozinho. Não trocar a música sem ele pedir.

1. Escolha o primeiro tema com status `pendente` em `temas.md`.
1b. **Reposição da fila (decidido pelo Vini em 19/11/2026):** depois de marcar o tema do dia como publicado, se restarem **5 ou menos** temas `pendente` em `temas.md`, crie **25 temas novos** para a fila voltar a 30. Seguindo a regra da ideia única e as proporções de "Público e linhas" do topo do `temas.md` (Vini, 29/12/2026), cada um já com curso-base, categoria e a marca da linha, sem repetir nem parecer com temas já publicados ou pendentes. Adicione no fim da tabela como `pendente`, no mesmo commit do dia, e avise o Vini em 1 linha com a lista dos 25. Antes de chegar em 5, não precisa avisar sobre a fila.
2. Escreva um carrossel de **6 slides** (decidido pelo Vini em 01/11/2026): capa + 5 slides internos com etiqueta "N DE 5 — TEMA", um ponto por slide, e o último interno fecha com a pergunta para comentar. Use o espaço extra para exemplos práticos, não para encher linguiça. Os PDFs dos cursos NÃO ficam aqui: este repositório é público, então nunca suba cursos ou material pago. Use conhecimento geral correto e confira fatos que mudam (taxas, regras de IR, limites do FGC) com uma busca na web antes de afirmar.
3. Crie `posts/AAAA-MM-DD-slug/spec.json` no mesmo formato de `posts/2026-10-29-ordem-mercado-limitada/spec.json` e gere carrossel e vídeo:
   `python3 tools/render.py posts/AAAA-MM-DD-slug/spec.json posts/AAAA-MM-DD-slug`
   `python3 tools/video.py posts/AAAA-MM-DD-slug/spec.json posts/AAAA-MM-DD-slug/video.mp4`
3b. **Agente de TikTok (decidido pelo Vini em 14/11/2026):** antes de gerar o vídeo, chame um agente separado (ferramenta Agent, `subagent_type: general-purpose`, ou `tiktok-steady` se existir) com: "Siga TIKTOK.md e prepare o vídeo do TikTok do post em posts/AAAA-MM-DD-slug/ (repositório em <caminho do clone>). Hoje o vídeo é de <slides|Steady>." Ele grava o bloco `"tiktok"` no `spec.json` (gancho de texto + ritmo) ou ajusta a 1ª cena do `steady.json` e sugere o `tiktokData.title`. Gere o vídeo depois disso. Se houver cena de IA (`hook`), ela tem prioridade sobre o gancho de texto.
4. Abra cada PNG e cada `video-check*.jpg` com Read e confira: nada cortado ou sobreposto, bullets idealmente em 1 linha (no máximo 2), sem erro de português. Não suba os `video-check*.jpg` (apague antes do commit).
4b. **Revisão independente (obrigatória):** escreva a legenda em `posts/AAAA-MM-DD-slug/legenda.txt` e chame um agente separado (ferramenta Agent, `subagent_type: general-purpose`) que NÃO viu a criação, passando só: "Siga as instruções de REVISAO.md e revise o post em posts/AAAA-MM-DD-slug/ (repositório em <caminho do clone>)." Se o veredito for AJUSTAR ou REPROVADO, corrija, gere de novo e rode a revisão outra vez (no máximo 10 rodadas, decidido pelo Vini em 27/12/2026). Se depois de 10 rodadas ainda houver problema, siga em frente e avise o Vini do que ficou pendente. Na mensagem de aprovação, inclua uma linha "✅ Revisado" (ou o que o revisor apontou e não foi resolvido). Se a ferramenta Agent não existir na sessão, faça você mesmo a revisão do REVISAO.md item por item antes de enviar.
5. Faça commit e push dos `.jpg` dos slides e do `video.mp4` (git user: `Claude <noreply@anthropic.com>`), confirme que os links raw respondem 200. **No Metricool use sempre os `.jpg`** para imagens: o TikTok recusa PNG.
6. Crie DOIS posts no Metricool (blogId `7725288`), ambos como **rascunho** (`draft: true`) para HOJE no **horário do dia** (19:00 em dia útil, 14:00 em fim de semana/feriado, America/Sao_Paulo):
   - Instagram: providers `instagram`, media = os 6 `.jpg` na ordem, `instagramData.type = POST`.
   - TikTok: providers `tiktok`, media = o `video.mp4`, `tiktokData` com `title` curto, `privacyOption PUBLIC_TO_EVERYONE`.
   A legenda é a mesma nos dois.
   - **Story-resumo (decidido pelo Vini em 16/11/2026, substitui o story só com a capa de 13/11):** todo dia (dia de Reel e dia de carrossel), no mesmo horário do post do Instagram, crie um post extra: providers `instagram`, `instagramData.type = STORY`, sem `text`, media = `story.jpg`. É uma imagem 9:16 com etiqueta da categoria + título, 3 pontos-chave e o botão "Veja o vídeo completo no feed" (dia de Reel) ou "Veja o post completo no feed" (dia de carrossel), para a pessoa ir ver a publicação no feed (a API não aceita figurinha de link; o Vini compartilha o post no story manualmente quando quiser). Escreva no `spec.json` `"story": {"pontos": ["...", "...", "..."]}` (3 frases de até ~32 caracteres, 1 linha cada, mesmo conteúdo do post) e gere `python3 tools/story.py <pasta>/spec.json <pasta>/story.jpg --tipo reel|carrossel`. Confira com Read (nada cortado, pontos em 1 linha), mande junto para o revisor, suba e confirme o link raw 200 (se o `main` der 404 logo após o push, use o link com o hash do commit). **NUNCA use o `slide1.jpg` no story** (4:5, fora de formato). Se o Metricool recusar o story, siga sem ele e avise o Vini em 1 linha. O story vai depois para o destaque da categoria (o Vini faz isso no app).
7. Envie ao Vini (SendUserFile com os 6 slides e o vídeo + SendUserMessage com a legenda) e peça aprovação. Mensagem curta, sem resumo extra no final.
8. Quando ele responder "aprovado": `updateScheduledPost` com `draft: false` nos dois posts (mantendo todo o resto). Depois do horário de publicação, se tiver como, confira com `getScheduledPosts` se algum status ficou `ERROR` e avise o Vini se ficou. Se pedir ajuste: ajuste, gere de novo, suba e atualize os posts (continuam rascunho até aprovar).
9. Marque o tema como `publicado AAAA-MM-DD` em `temas.md` e faça commit/push.

## SKILLS DE CONTEÚDO (Vini, 27/12/2026 — prevalecem sobre qualquer outra regra de gancho, pauta ou roteiro neste repositório e nos prompts das tarefas)

Antes de escolher o tema, escrever o roteiro ou o gancho, leia com Read:
- `.claude/skills/pauta/SKILL.md` — do assunto ao ângulo; como escrever temas novos para a fila.
- `.claude/skills/gancho/SKILL.md` — **regra única de gancho** (0–3 s, capa, título): 10 ganchos em 5+ moldes, corte, nota, molde gravado na ficha. Substitui "escreva 3 ganchos" e "pergunta com dois números".
- `.claude/skills/roteiro-retencao/SKILL.md` — espinha do roteiro e recompras de atenção.
- `.claude/skills/teste-gancho/SKILL.md` — antes do gancho, veja em `.claude/skills/teste-gancho/testes.md` se hoje tem letra (A/B) no teste ativo; se tiver, faça aquela versão e grave `"teste"` na ficha.
Passe esses caminhos ao Thiago e ao Rafael junto com o pedido de cada um.
Outras skills (fora da rotina diária): `.claude/skills/engenharia-reversa/SKILL.md` (por que um vídeo estourou; casos em `casos.md`) e `.claude/skills/resposta-comentarios/SKILL.md` (respostas a comentários e DMs que o Vini colar).

**Final dos vídeos de conta (Vini, 02/01/2027):** se o vídeo tem uma conta em reais como conteúdo principal (a `ficha` tem `conta_visual`), a última cena (`marca`) fala **"Toda semana o Steady faz uma conta dessas. Segue pra ver a próxima."** no lugar de "Segue a Steady Money pra aprender mais." e a ficha ganha `"final_seguir": "conta-semanal"`. Nos outros vídeos, o final continua o de sempre e a ficha leva `"final_seguir": "padrao"`. A cena da pergunta de experiência (loop com o gancho) continua antes, igual. Motivo: o Reel da poupança (01/01) teve 862 views em ~17 h e nenhum seguidor; o Thiago compara seguidores por view entre os dois finais.

## MIX DE FORMATOS E VÍDEO DO DIA (Vini, 19/12/2026 — prevalece sobre tudo abaixo sobre formato e vídeo)

A página varia formatos: o que sai em cada dia (Instagram Reel ou carrossel; vídeo episodio, explicativo ou lista) vem da linha de hoje no `PLANO.md`, com as regras do mix e o rodízio padrão no `FORMATOS.md` (revisão do mix toda semana e estratégia a cada 15 dias). Episódio = vídeo curto com história, conforme o `EPISODIO.md` (narrativa, gancho, elenco, checklist) e o `ELENCO.md` (bíblia visual); explicativo = `EXPLICATIVO.md`; lista = seção 2 do `FORMATOS.md`. O gerador continua o `tools/explicativo.py` (parte técnica no `EXPLICATIVO.md`). Pacote do dia: `roteiro.json` com `ficha`, `legenda.txt`, `comentario.txt` (primeiro comentário do Instagram, via `firstCommentText`), vídeo, capa, story e 1 linha na `SERIE.md`. Fila de temas: critérios no topo do `temas.md`. **Padrão de qualidade (Vini, 19/12/2026): todo post segue o `GATILHOS.md`** (gatilhos que mais convertem no nicho agora, gatilhos proibidos, padrão profissional de vídeo e o teste de 3 segundos); nível extremamente profissional, sem exceção.

## VÍDEO DO DIA: EXPLICATIVO ANIMADO (Vini, 13/12/2026 — técnica ainda válida; narrativa substituída pelo EPISODIO.md)

Todo vídeo do dia (TikTok e Reel) segue o `EXPLICATIVO.md`: `posts/AAAA-MM-DD-slug/roteiro.json` → `python3 tools/explicativo.py <roteiro.json> <pasta>/video.mp4 --check` (conferir os checks e a `capa-video.jpg`) → sem `--check` (com a `ELEVENLABS_API_KEY` no mesmo comando) → `python3 tools/capa_inicio.py <pasta>/capa-video.jpg <pasta>/video.mp4`. O `explicativo.py` já gera a `capa-video.jpg` (não rode o `video.py --capa`). Acabou a alternância slides/Steady; o `spec.json` continua existindo (carrossel do dia de carrossel e story). **A legenda de todo post do dia segue o padrão novo da seção "Legenda" do `EXPLICATIVO.md`**, que substitui o "Padrão da legenda" do fim deste arquivo e a regra de legenda curta.

## Vídeo do TikTok: formato aprovado pelo Vini em 02/11/2026 (histórico, substituído em 13/12/2026)

- **Vídeo de slides EXPLICATIVO (Vini, 07/12/2026, substitui os "slides enxutos" de 02/11):** o `tools/video.py` mostra palavra grande + subtítulo + os bullets do carrossel entrando um por um, sincronizados com a narração, e a frase final como conclusão. O vídeo tem que explicar o tema com lógica, do começo ao fim, para quem nunca viu o assunto entender sem o carrossel. Pode durar 45–75 s. Regras da narração em `TIKTOK.md` (seção "Vídeo de slides EXPLICATIVO"). Final: "Educação financeira sem enrolação." / "Segue a gente.".
- **Abertura com cena de IA (gancho de ~5s):** as cenas ficam em `assets/cenas/` (vídeos 9:16 gerados pelo Vini no PixVerse/Veo; o nome do arquivo diz o tema, ex.: `sm-piramide-desmoronando.mp4`). Se existir uma cena que combine com o tema do dia, adicione no `spec.json`:
  `"hook": {"clip": "assets/cenas/<arquivo>.mp4", "kicker": "<etiqueta curta, 2-3 palavras>", "l1": "<frase curta>", "l2": "<virada curta>"}`
  O `video.py` corta a marca d'água do topo, aplica degradê, etiqueta dourada, `l1` em Lora branco e `l2` em itálico dourado (aparece aos 2,5s). Padrão aprovado: kicker "Alerta de golpe", l1 "Parece ótimo.", l2 "Até desmoronar.". Cada linha precisa caber em 1 linha (máx. ~18 caracteres); tom de manchete, nada de texto amador ou caixa colorida. Confira o `video-check0.jpg` (a cena não pode brigar com o texto).
  Se nenhuma cena combinar, faça o vídeo sem `hook` e, na mensagem ao Vini, mande 1 prompt pronto para ele gerar a cena no PixVerse (inglês, assunto → ação → câmera → estilo "cute 3D animation", 9:16, 5s, negative prompt: `text, letters, words, logos, watermark, brand names, realistic human faces, blurry, distorted, low quality`) com o nome de arquivo sugerido `sm-<tema>.mp4`.

## Vídeo com o Steady (intercalado no TikTok, decidido pelo Vini em 05/11/2026)

**Status: SUBSTITUÍDO pelo explicativo animado em 13/12/2026** (antes: ATIVO; o Vini aprovou o vídeo de teste `posts/_teste-steady-5-perguntas/` em 06/11/2026; use-o como referência de estilo).
Quando ATIVO: o TikTok alterna os formatos. Olhe a pasta de post mais recente em `posts/` (ignorando as que começam com `_`): se ela tem `steady.json`, hoje é o formato de slides acima; se não tem, hoje é o Steady.
No dia do Steady: o carrossel do Instagram continua igual; para o TikTok escreva `posts/AAAA-MM-DD-slug/steady.json` com os mesmos 5 pontos, seguindo `assets/steady/README-roteiro.md`, e gere
`python3 tools/steady.py posts/AAAA-MM-DD-slug/steady.json posts/AAAA-MM-DD-slug/video.mp4 --check` (confira cada `video-check*.jpg`) e depois sem `--check`. Sem cena de IA (hook) e sem prompt de PixVerse nesses dias. O revisor confere os quadros do mesmo jeito. Narração: campo `narracao` em cada cena (ver `TIKTOK.md`); só sai com voz quando `ELEVENLABS_API_KEY` estiver definida.

## Regras da marca (obrigatórias)

- Conteúdo 100% educativo. Nunca recomendar ativo, corretora, fundo ou aposta. Nunca prometer lucro ou rendimento.
- **Nunca mencionar apostas esportivas** no feed, legenda ou hashtags.
- Linguagem simples, direta, tom informal ("pra", "você"). Tratar o leitor por "você".
- Não citar os cursos nem "link na bio" até o Vini avisar que as vendas na Eduzz começaram.

## Visual (o render.py já aplica)

- Fundo creme `#FBF9F4`, azul-marinho `#1B2A41`, dourado `#9C7A3C`, divisórias `#DED8C9`.
- Títulos em Lora Bold; textos em DejaVu Sans; frase de fechamento em Lora itálico cinza.
- Capa: etiqueta "EDUCAÇÃO FINANCEIRA", título serifado grande, subtítulo de 2 linhas, logo de barras, "Arraste para o lado →", "STEADY MONEY".
- **Títulos de comparação (decidido pelo Vini em 03/11/2026, vale sempre):** quando o título comparar duas coisas e couber inteiro em 1 linha, pode ficar tudo junto (ex.: `"Papel x Tijolo"`). Se precisar quebrar linha, o "x" fica sozinho na linha do meio, em 3 linhas simétricas (ex.: `"FII de tijolo<br>x<br>FII de papel"`). Nunca deixar o "x" colado numa das linhas quebradas (ex.: "FII de tijolo<br>x FII de papel"). Vale para a capa do carrossel e do vídeo.
- Slides internos: etiqueta "N DE 5 — TEMA", palavra/número grande, subtítulo em caixa alta, 3–4 bullets dourados, frase em itálico (slides 2 a 5) ou CTA "💬 Comenta aqui embaixo:" (slide 6).

## Categorias de capa (decidido pelo Vini em 12/11/2026, vale sempre)

Todo tema pertence a uma categoria (coluna "Categoria" do `temas.md`) e a capa do carrossel e do vídeo muda conforme ela. No `spec.json`, a capa leva `"category"` e `"tag": "Educação Financeira"` (o render troca a etiqueta pelo rótulo da categoria):

| category | Etiqueta | Visual | Quando usar |
|---|---|---|---|
| `confronto` | QUAL A DIFERENÇA? | título azul, "x" grande em dourado | X x Y, dois conceitos que o pessoal confunde |
| `mito` | MITO OU VERDADE? | título dourado | pergunta/curiosidade, crença comum ("Renda fixa pode dar prejuízo?") |
| `golpe` | ALERTA DE GOLPE | fundo azul-marinho, título creme | golpes, fraudes, sinais de alerta |
| `conceito` | ENTENDA | creme + azul (visual clássico) | explicar um conceito ou ferramenta |

- As cores ficam em `tools/categorias.py` (usado pelo `render.py` e pelo `video.py`). Nova categoria: adicione lá com rótulo e cores da paleta, e registre nesta tabela.
- Ao criar temas novos, já defina a categoria. Evite a mesma categoria dois dias seguidos quando der, mas a linha do tema (linhas de "Público e linhas" do `temas.md`, 29/12/2026) vem antes: a categoria nunca justifica escolher tema fora da linha certa.
- O `video.py` gera também `capa-video.jpg` (capa 9:16 com a categoria); no dia do Steady gere só a capa com `python3 tools/video.py <spec.json> <pasta>/capa-video.jpg --capa`. Suba essa capa e use como `videoThumbnailUrl` no Reel (e no TikTok), para o feed manter o padrão das categorias.
- **Capa no 1º quadro (obrigatório em todo vídeo, inclusive Steady):** depois do vídeo final pronto, rode `python3 tools/capa_inicio.py <pasta>/capa-video.jpg <pasta>/video.mp4`. Isso põe a capa da categoria como 1º quadro (0,1 s), para o Instagram e o TikTok nunca usarem um quadro vazio ou só o boneco como capa. Rode uma vez só por vídeo e confira o 1º quadro (`ffmpeg -i video.mp4 -frames:v 1 video-check-capa.jpg`).
- **Zona segura do TikTok (14/11/2026):** a grade do perfil no TikTok mostra só o miolo da capa 9:16 (~y 330 a 1590) e cortava a etiqueta da categoria. O `save_cover` do `video.py` já reduz e centraliza o bloco (etiqueta → STEADY MONEY) nessa faixa; não voltar ao layout antigo. Ao conferir a `capa-video.jpg`, confira também que a etiqueta e o "STEADY MONEY" ficam dentro dessa faixa.
- **TikTok segue o mesmo padrão do Instagram (Vini, 14/11/2026):** todo vídeo do TikTok (slides ou Steady) sai com a capa da categoria no 1º quadro (`capa_inicio.py`) e com `videoThumbnailUrl` = `capa-video.jpg` no post do TikTok no Metricool. Nunca publicar vídeo no TikTok sem a capa da categoria.
- O título da capa do carrossel tem largura máxima (o grid do Instagram corta as laterais do quadrado); confira se nada fica rente às bordas.

## Padrão da legenda ANTIGO (substituído em 13/12/2026 pela seção "Legenda" do EXPLICATIVO.md)

```
<Pergunta/tema do post> 👆

<1 linha de contexto>:

1️⃣ <ponto 1>

2️⃣ <ponto 2>

3️⃣ <ponto 3>

4️⃣ <ponto 4>

5️⃣ <ponto 5>

<Frase de fechamento com a ideia central>

💬 Comenta aí: <pergunta>?

Salva esse post pra <motivo> 📎

#EducaçãoFinanceira #<Tema> #<Tema> #FinançasPessoais #DicasFinanceiras
```

Sempre 5 hashtags em CamelCase com acento. Sem linha de aviso/disclaimer no final.
