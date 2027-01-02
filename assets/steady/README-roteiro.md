# Como escrever o roteiro do Steady (`steady.json`)

Gerador: `python3 tools/steady.py posts/AAAA-MM-DD-slug/steady.json posts/AAAA-MM-DD-slug/video.mp4`
(rode antes com `--check` e abra cada `video-check*.jpg` com Read). Exemplos: `assets/steady/piloto.json`
(piloto aprovado) e `posts/_teste-steady-5-perguntas/steady.json`.

## Estrutura
- `destaques`: palavras da legenda que ficam em dourado (sem pontuação; minúsculas ou não, tanto faz).
- `cenas`: lista em ordem. Cada cena:
  - `dur` (s): ~3,5 a 5,5. Vídeo total entre 35 e 50 s.
  - `legenda`: trechos curtos (2 a 4 palavras, no máx. ~22 caracteres), aparecem um por vez.
  - `pill` (opcional): etiqueta no topo, ex. "PASSO 1", "PERGUNTA 3".
  - `personagem`: `img`, `x` (centro, padrão 540), `h` (altura, padrão 1000; use ~880 quando divide a tela com objeto), `anim`: `bob` (padrão), `shake` (susto), `jump`, `grow`, `still`.
  - `objetos`: lista de `{img, x, w, y (base, padrão 1430), delay, pulse (instante do pulo), brilho (true = estrelinhas no pulse), chao}`.
  - `efeitos`: `interrogacao {x,y}`, `coracoes` (cena do "curte o vídeo"), `chuva {img}` (objeto voando), `poeira {de:[x,y] na imagem original]}`, `envelopes`, `cofrinho`.
  - `narracao` (opcional): fala da cena (voz Lucas, ElevenLabs). A cena dura pelo menos a fala. Ver regras em `TIKTOK.md`.
  - `placa` (só com P16 ou P35): texto escrito na placa. O gerador centraliza e gira junto com a inclinação da placa. Confira no check.
- Uma cena final de 0,5 s igual à primeira é adicionada sozinha (loop).

## Banco (assets/steady, fundo verde)
Poses: P01 frente, P03 pensativo, P04 confuso (coçando a cabeça), P05 assustado, P07 comemorando (pulando),
P08 apontando pra direita, P09 ideia (dedo pra cima), P10 joinha (piscando), P11 braços cruzados (suave),
P12 lendo papel, P13 carteira vazia, P14 celular (surpreso), P16 placa em branco, P18 relaxado na poltrona, P19 recibo comprido, P20 triste (ombros caídos), P21 bravo (punhos fechados, fumacinha), P22 correndo pra direita (sem linhas de movimento; original com linhas em P22-v1.png), P23 apontando pra esquerda (par do P08 nos confrontos), P24 detetive com lupa (lente sem verde; original em P24-v1.png), P25 escudo azul (proteção), P26 bola de ferro presa no pé (dívida), P27 regando planta de moedas (investir, juros compostos), P28 na mesa com calculadora (fazendo conta), P29 dando de ombros ("sei lá"), P30 dando tchau (fechamento; original com tracinhos em P30-v1.png), P31 mãos pra cima "pare" (alerta), P32 olhando o celular desconfiado (tela branca, inclinada), P33 equilibrista na corda (pontas da corda esmaecidas; original em P33-v1.png), P34 dormindo em pé (balão de sono; tranquilo, dinheiro rendendo), P35 placa reta acima da cabeça (aceita `placa`, cabe 2 linhas), P36 chocado com as mãos no rosto (números assustadores), P37 sentado com cofrinho no colo (reserva, poupar). P38 ao telefone desconfiado (golpe por ligação), P39 apresentando com a mão aberta pro lado direito da tela (mostrar card/número ao lado; Steady em x≈300), P40 segurando moeda grande (rendimento, dividendo), P41 preocupado roendo as unhas (risco, medo de perder), P42 joinha pra baixo (erro, mito, "não faça"), P43 andando pra direita (começo de história, passagem de tempo; ciclo de caminhada: P43, P43c, P43b, P43c trocando a cada ~0,14 s, mesmo enquadramento, cabeça alinhada), P44 contando notas (aporte, salário), P45 no notebook sentado à mesa (tela branca; app, investir online), P46 assinando papel na prancheta (contrato, letra miúda), P47 rindo alto (promessa absurda, ironia). P48 abraçando saco de dinheiro na frente do corpo (resgate, lucro, patrimônio). Pulo de alegria: P47 agachando (achatar ~12%) → P07 no ar (alinhar pela cabeça, escala ≈1,06) → P47 aterrissando.
Objetos: O01 moeda, O02 pilha de moedas, O03 nota, O06 cofrinho, O07/O08/O09 envelopes (casa/cadeado/estrela),
O11 sacola de compras, O12 calendário, O13 cartão de crédito, O14 cofrinho quebrado (moedas saindo), O15 gráfico subindo (seta amarela), O16 gráfico caindo (seta vermelha; par do O15), O17 cadeado dourado (segurança), O18 anzol com envelope (phishing; linha sai do topo, posicionar encostado no alto da tela), O19 bola de neve com moedas (rolando pra esquerda, entrar pela direita; dívida que cresce), O20 ampulheta com areia dourada (tempo, prazo), O21 casinha (imóvel, aluguel, financiamento), O22 carrinho vermelho de lado (virado pra esquerda), O23 carrinho de supermercado cheio (inflação, mercado do mês), O24 calculadora (visor aceita `"texto"` no objeto, ex. "R$ 6.200"), O25 placa de alerta amarela com exclamação (golpe, cuidado), O26 nota pegando fogo (dinheiro queimado; traço mais detalhado que o resto), O27 baú do tesouro aberto com moedas (patrimônio, meta alcançada). O28 celular com alerta vermelho (golpe, aviso), O30 árvore de dinheiro no vaso (renda passiva, juros compostos), O31 balança dourada equilibrada (toda comparação), O32 prédio de empresa com bandeira dourada (ações, dividendos, JCP). O33 ratoeira com moeda (pegadinha, armadilha), O34 porcentagem dourada 3D (taxa, juros, imposto), O35 fachada de banco com colunas (banco, conta, FGC), O36 torta com uma fatia separada (uma parte do todo: ação, carteira), O37 escada de moedas com bandeira (meta, aporte mensal, evolução), O38 nota de dinheiro dormindo (dinheiro parado; bolhas de sono removidas, animar à parte), O39 alvo com flecha no centro (meta, objetivo).

## Regras
- Mesmo conteúdo do carrossel do dia (os 5 pontos), linguagem falada e curta. Regras da marca valem igual.
- Personagem sozinho: centro. Com objeto: personagem em x≈260–300 (h 880) e objeto em x≈780.
- Nada sobreposto: objeto não pode cobrir mão/rosto do Steady; confira nos checks.
- Termine com a cena "Segue a Steady Money pra aprender isso de vez." e coloque uma cena de "curte o vídeo" no meio.
- Texto em superfície (placa/papel) sempre centrado e com a mesma inclinação da superfície.

## Campos novos (09/12/2026) — formatos Quiz, Contador e Mensagens
Pilotos em `posts/_piloto-quiz/`, `posts/_piloto-contador/`, `posts/_piloto-historia/` e `posts/_piloto-mensagens/`.
- `quiz` (cena): `{"modo": "pergunta"|"contagem"|"revela", "opcoes": ["R$ 100","R$ 50","R$ 48"], "correta": 2, "revela": 0.3}`.
  Cartões A/B/C à direita (personagem em x≈250, h 820). `pergunta`: os cartões entram um por um. `contagem`: cartões parados + círculo 3-2-1 (a cena inteira é a contagem). `revela`: no instante `revela` a certa fica dourada com ✓ e as erradas apagam. Use as 3 cenas em sequência. Opções curtas (até ~10 caracteres).
- `contador` (cena): `{"y": 540, "passos": [{"valor": 1000, "rotulo": "hoje"}, {"valor": 1080, "rotulo": "1 mês"}], "prefixo": "R$ ", "casas": 0, "vermelho_acima": 1500, "max": 2600}`.
  Número grande que corre de um passo ao outro ao longo da cena, com etiqueta dourada e barra (se `max`). Fica vermelho acima de `vermelho_acima`. Personagem sozinho com `h` 580 (centro). Valores sempre calculados e conferidos.
- `mensagens` (cena): `[{"de": "amigo", "nome": "Amigo", "texto": "...", "t": 0.2}, {"de": "steady", "texto": "...", "t": 1.2}]` + opcional `mensagens_cfg {x0, x1, y}`.
  Balões de conversa de celular à direita (amigo: branco à esquerda; Steady: azul à direita). Personagem em x≈240, h 780 (P14 no 1º balão). Para manter um balão da cena anterior, repita com `"t": -1`. No máximo 3 balões por cena.
