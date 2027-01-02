# FORMATOS — mix de conteúdo da Steady Money (Vini, 19/12/2026)

**Regra do Vini:** a página não pode virar um formato só. Variar carrossel, vídeo explicativo, episódio com história e lista rápida, aprender com os números e ajustar o mix de semana em semana (revisão mais profunda a cada 15 dias). Às vezes a semana vai ter mais carrossel, às vezes mais vídeo sem carrossel: quem decide são os dados, registrados aqui.

**Quem faz o quê:**
- O **Bruno** (post diário) segue a linha de HOJE no `PLANO.md`: formato do Instagram, formato do vídeo e, se tiver, o tema reservado. Sem linha para hoje, usa o rodízio padrão (seção 3).
- O **Thiago** (análise de segunda) preenche o `PLANO.md` da próxima semana (terça a segunda), registra o porquê, e a cada 15 dias faz a revisão de estratégia (seção 5).

## 1. Os formatos

| Formato | Onde | Duração | Quando usar | Estrutura |
|---|---|---|---|---|
| **episodio** — episódio com história | Reel + TikTok | 50–75 s (nunca mais que isso) | Golpe, promessa sedutora, decisão com armadilha, taxa/imposto escondido, caso real. É o formato que mais tende a viralizar e ser compartilhado. | `EPISODIO.md` (personagem, voz da tentação, uma pegadinha, conta visual, regra, pergunta de experiência) |
| **explicativo** — conta direta | Reel + TikTok | 40–60 s | Confronto A x B com dois números ("15% ou 7,7%?", "CDB ou LCI depois do IR?"), ponto de empate, "vale a pena?". Mais rápido e técnico. | `EXPLICATIVO.md` (gancho com dois números → virada → explicação → conta em reais → regra/empate → pegadinha → pergunta) |
| **lista** — lista rápida numerada | Reel + TikTok | 30–50 s | "3 ciladas da caixinha", "4 sinais de golpe no Pix", "3 taxas que você paga sem ver". Número fechado no gancho (formato forte de descoberta em dez/2026, MUSE.md). | Seção 2 abaixo |
| **carrossel** — 6 slides | Instagram (o vídeo do dia vai só pro TikTok) | — | Conteúdo pra salvar e consultar: checklist, tabela, comparação com vários números, passo a passo de conferência. | CLAUDE.md (capa + 5 slides) com a capa sendo o gancho com número e o slide 6 a regra salvável |

Gancho, pauta e espinha do roteiro de **todos** os formatos seguem as skills em `.claude/skills/` (gancho, pauta, roteiro-retencao; 27/12/2026), inclusive no explicativo (o gancho não precisa ter dois números). Valem também o padrão profissional e os gatilhos do `GATILHOS.md` (Vini, 19/12/2026: nível extremamente profissional) e estes aprendizados (19/12/2026, MUSE.md): conflito com número nos 3 primeiros segundos (ou na capa do carrossel), uma pegadinha clara, regra salvável no fim, pergunta de experiência com resposta de 1 palavra, `comentario.txt` como primeiro comentário do Instagram, conta em python com fontes, público de quem já investe e as regras da marca. A `ficha` no `roteiro.json` vale para todo vídeo (no carrossel, escreva a ficha no `spec.json`).

## 2. Formato "lista" (lista rápida numerada)

- Gancho com o número de itens e a perda: "3 ciladas da caixinha que fazem você ganhar menos", "4 sinais de que aquele investimento é golpe".
- 3 a 5 itens; cada item = 1 cena com `lista` (o item novo entrando com `em`) + um elemento visual do item (personagem, `celular`, `dinheiro`, numero). Uma conta rápida em pelo menos um item.
- Fechamento: "o item que mais pega gente" (a pegadinha) + regra salvável + pergunta de experiência ("Qual desses já pegou você? Comenta o número"). Se a lista tiver uma conta em reais como conteúdo principal, a `marca` usa o final dos vídeos de conta (CLAUDE.md).
- 30 a 50 s, mesmo gerador (`tools/explicativo.py`), legenda no padrão do EXPLICATIVO.md com os itens numerados em "📌 RESUMINDO".

## 3. Rodízio padrão (quando o PLANO.md não tiver linha para hoje)

- Instagram alterna **Reel** e **carrossel** pela paridade de dias desde 13/11/2026 (par = Reel 18:00; ímpar = carrossel 10:00). O TikTok recebe vídeo todo dia.
- Formato do vídeo: gire **episodio → explicativo → lista → episodio → explicativo…**, olhando a `SERIE.md` e as pastas recentes em `posts/` para saber qual foi o último.
- Nunca o mesmo formato de vídeo 3 dias seguidos; evite a mesma categoria de capa 2 dias seguidos quando houver opção boa, mas a linha do tema (linhas de "Público e linhas" do `temas.md`, 29/12/2026) vem antes da categoria.
- Escolha o tema que combina com o formato (história/golpe → episodio; A x B com dois números → explicativo; vários erros ou sinais → lista; checklist/tabela → carrossel).

## 4. Mix inicial (a partir de 20/12/2026) e por quê

Em uma semana típica: **3 episódios, 2 explicativos, 2 listas** no vídeo e Instagram **meio a meio entre Reel e carrossel**. Motivo: os episódios são a aposta para destravar os 3 primeiros segundos e os compartilhamentos (taxa de pulo de 85,8% no formato antigo), os explicativos seguem o modelo que já viralizou em outro perfil, as listas testam o formato que está em alta, e o carrossel mantém conteúdo salvável no feed. Nada disso é fixo: o Thiago ajusta conforme os números.

## 5. Revisão de estratégia (a cada 15 dias, pelo Thiago)

A cada 14 dias, nas segundas 04/01/2027, 18/01/2027, 01/02/2027 e assim por diante, além da análise semanal, o Thiago compara os formatos das últimas 2 semanas (por formato: mediana de views, taxa de pulo e tempo médio dos Reels, salvamentos, compartilhamentos, comentários e seguidores ganhos; carrossel x Reel no Instagram; TikTok por formato), decide o mix das próximas 2 semanas (pode aumentar o formato que ganhou, reduzir o que perdeu, trocar Reel por carrossel numa semana, testar 1 formato novo), registra a decisão no "Histórico de estratégia" abaixo com os números que a justificam, e manda ao Vini em 3 linhas. Uma semana ruim isolada não derruba um formato: compare medianas e repetição, e mantenha pelo menos 1 vídeo de cada formato por semana enquanto um não for claramente pior por 2 revisões seguidas.

## Histórico de estratégia

- 19/12/2026 — Mix inicial: 3 episódios, 2 explicativos, 2 listas por semana; Instagram meio a meio Reel/carrossel. Base: MUSE.md (85,8% de pulo, 3 salvamentos no mês, alcance vindo do repost do Vini) e pedido do Vini de variar formatos. Primeira revisão profunda: segunda, 04/01/2027 (depois, a cada 14 dias).
