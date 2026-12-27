# EPISÓDIO ANIMADO — skill de criação de vídeo da Steady Money (desde 19/12/2026)

**Decidido pelo Vini em 19/12/2026.** O **episódio** é um dos formatos de vídeo da página (os outros são explicativo e lista; o formato de cada dia vem do `PLANO.md` e as regras do mix estão no `FORMATOS.md` — a página não pode virar um formato só). Episódio = **vídeo curto com história**: um personagem com dinheiro em jogo, uma decisão que parece óbvia, a pegadinha revelada, a conta mostrada com o dinheiro mudando de lugar na tela e uma regra prática no fim. Mantém a assinatura da página (pergunta com número → conta → pegadinha → resumo → comentário) e o gerador de sempre (`tools/explicativo.py`); o que muda é a forma de contar.

Este arquivo **manda na narrativa** (estrutura, gancho, personagens, pegadinha, final). O `EXPLICATIVO.md` continua mandando na **parte técnica** (campos do `roteiro.json`, tipos de elemento, sincronia, legenda do post). Se os dois discordarem sobre estrutura ou duração, vale este arquivo.

## 1. Por que mudamos (dados reais, MUSE.md, 19/12/2026)

- 85,8% de taxa de pulo nos 3 primeiros segundos (mediana) e 2 a 3 s assistidos em média: o começo não segura.
- Quase zero salvamento e compartilhamento de gente de fora (o "1 compartilhamento" de quase todo post é o repost do Vini no story pessoal).
- O que funcionou: custo concreto e alto, golpe reconhecível, promessa absurda que a conta desmonta, comparação de imposto em reais.
- O que falhou: benefício abstrato que exige pensar (restituição), sonho distante (viver de renda), tema de dívida que não conversa com quem investe.
- Referências de mecanismo (nunca copiar personagem, bordão, roteiro, paleta ou identidade): **@financeirodicas** (personagem + situação concreta virando conta + uma pegadinha + regra prática; o golpe do Pix devolvido passou de 500 mil views) e **@financasnoesquema** (mistério cotidiano no 1º segundo, antagonista recorrente, caso real ou lei como prova, pergunta de experiência no fim).

## 2. Público e temas

- **Público principal: quem já começou a investir.** Orçamento, salário e dívida só entram quando competem com uma decisão de investimento ou são a própria pegadinha.
- As dores que viram episódio: taxa que ninguém vê, rentabilidade comparada do jeito errado, imposto, liquidez, garantia (FGC) e risco, dividendo confundido com lucro, promessa de retorno alto, golpe bancário, pirâmide e falsa central, decisão boa no produto ou prazo errado.
- Temas fortes: renda fixa (Tesouro, CDB, LCI/LCA), FGC, fundos e taxas, FIIs, ações, ETFs, previdência, IR, golpes contra investidor.

## 3. Estrutura do episódio (50 a 75 s, 11 a 15 cenas)

| Tempo | Bloco | O que acontece | Na tela |
|---|---|---|---|
| 0–3 s | **Conflito com número** | 1ª fala = perigo, perda, contradição ou promessa absurda, com o número. Nada de "você sabia", contexto, definição ou nome de produto antes do problema. | Faixa + o número grande (cards/celular/numero) + personagem já em risco (`anim: treme` ou pose de susto). Essa tela vira a capa. |
| 3–10 s | **Situação reconhecível** | Quem é o personagem, quanto dinheiro tem em jogo, qual decisão precisa tomar. | Personagem + valor (balão, numero ou cards). |
| 10–25 s | **Decisão aparentemente óbvia** | Ele faz o que muita gente faria. A "voz da tentação" (antagonista, anúncio, ligação, amigo) reforça a escolha errada com uma lógica sedutora. | `celular` (anúncio/ligação/notificação), `balao` vermelho do antagonista, `dinheiro` indo pro lado errado. |
| 25–40 s | **A pegadinha** | Revela a taxa, o imposto, o prazo, a garantia, o risco ou a regra escondida. Pausa visual curta antes (`min` na cena). | `selo` PEGADINHA, personagem detetive/assustado, tela nova. |
| 40–55 s | **Conta visual** | Mesmo valor e mesmo prazo nos dois lados, com premissa falada (taxa, prazo, bruto ou líquido). O dinheiro entra, sai, é taxado, fica preso ou é devolvido. | `barras` com coroa, `numero` correndo, `dinheiro` mudando de lugar, cards "arrisca x ganha". |
| 55–68 s | **Regra prática** | Uma frase que dá pra lembrar e salvar + checklist de até 3 itens. | `lista` (✓) + personagem com P09 (ideia). |
| 68–75 s | **Conversa + marca** | Pergunta de experiência real de quem investe, respondida com 1 palavra, voltando à tela do gancho (loop). Depois `marca`. | Mesma tela da cena 1 (loop), depois `marca` + personagem acenando. |

Regras narrativas (todas obrigatórias):
1. **Um episódio, uma decisão, uma pegadinha.** Se tiver duas pegadinhas, é dois episódios.
2. **Nunca começar por definição.** O produto só é explicado depois que o problema apareceu.
3. **Toda ideia abstrata vira objeto, movimento ou número na tela.** "Imposto" é o dinheiro sendo mordido/saindo; "liquidez" é o dinheiro preso (cadeado, ampulheta); "garantia" é escudo; "risco" é nota pegando fogo.
4. **Alguém perde, quase perde ou deixa de ganhar algo concreto**, em reais.
5. **O antagonista vende uma lógica sedutora** ("mais é melhor, né?", "isenção é sempre vantagem"), não é só "o vilão".
6. **O final responde à pergunta do gancho.** Cliffhanger só depois de entregar a lição.
7. **Uma frase compartilhável** (a que alguém manda pro pai ou pro amigo: "Banco não liga pedindo pra você mover dinheiro") e **uma regra salvável** (checklist, número de corte, "acima de X, Y ganha").
8. **Funciona sem som** (legenda + números na tela contam a história) **e pra quem nunca viu a série**.
9. **Pergunta final pede experiência**, não opinião genérica: "Já colocou dinheiro em algo só pela taxa? Comenta SIM ou NÃO", "Você confere o FGC antes de investir? SIM ou NÃO".
10. **Comentário de 1 palavra** continua (facilita o algoritmo), mas sempre ligado à experiência.

## 4. Gancho (0–3 s)

Regra única desde 27/12/2026: skill `.claude/skills/gancho/SKILL.md`. Depois do gancho, a espinha do roteiro segue `.claude/skills/roteiro-retencao/SKILL.md`.

## 5. Elenco (bíblia visual)

O elenco oficial está em `ELENCO.md` (opção A aprovada em 19/12/2026: Steady + Atalho + Lupa). Enquanto as imagens do Atalho e da Lupa não estiverem em `assets/elenco/`, use **só o Steady** (`assets/steady/`, 37 poses + objetos) como protagonista/investidor comum, e represente o antagonista pela "voz da tentação": `celular` (anúncio, ligação, notificação, mensagem) e `balao` vermelho. Depois da aprovação, as poses novas entram em `assets/elenco/<quem>/` e passam a ser usadas com `{"tipo": "personagem", "quem": "<quem>", "pose": "..."}`.
- Nunca mude roupa, rosto, proporção, paleta ou cenário-base do elenco aprovado.
- Personagem nunca cobre número, faixa ou legenda; dois personagens na mesma cena: um em x≈250–300, outro em x≈780–820 (use `virar` para olharem um pro outro).
- Poses e objetos do Steady: `assets/steady/README-roteiro.md`. Objetos (O01–O27) também entram como `personagem` com `quem: "steady"` (ex.: O26 nota pegando fogo, O17 cadeado, O20 ampulheta, O24 calculadora).

## 6. Elementos de história do gerador (novos em 19/12/2026)

Além dos tipos do `EXPLICATIVO.md`:

| tipo | campos | uso |
|---|---|---|
| `personagem` | `quem` ("steady" ou pasta em `assets/elenco/`), `pose`, `x`, `base`, `altura`, `virar`, `anim` ("respira" padrão, "treme" susto, "pula" surpresa/alegria, "parado") | qualquer personagem ou objeto do banco de imagens; entra pelo lado mais próximo |
| `balao` | `texto` (aceita `\n`, até ~3 linhas curtas), `x`, `y` (centro), `ponta` ("esquerda", "direita", "baixo", "nenhuma"), `px`, `cor` ("branco" fala normal, "vermelho" antagonista/tentação, "navy", "gold"), `tamanho`, `largura` | fala de personagem ou pensamento |
| `celular` | `modo` ("anuncio", "notificacao", "ligacao", "extrato"), `titulo` (nome genérico inventado, nunca marca real), `destaque` (linha grande, ex. "120% DO CDI", "-R$ 10.000"), `cor_destaque`, `linhas` [até 3], `botao`, `x`, `y`, `altura` | a tentação chegando: anúncio, ligação da "central", Pix, extrato |
| `dinheiro` | `de` [x,y], `para` [x,y], `n` (padrão 7), `img` ("O03" nota, "O01" moeda, "O02" pilha), `tamanho`, `some` (true) | o dinheiro mudando de lugar: indo pro golpista, saindo pro imposto, voltando pelo FGC |

Efeitos sonoros (19/12/2026): o gerador sincroniza sozinho whoosh (faixa, celular), pop (balão, cards, selo, reação de personagem), tick (itens de lista, número, barras), moeda (dinheiro, fim do número) e impacto (selo PEGADINHA ou vermelho), sintetizados em `tools/sfx.py` (sem direitos autorais). Desligar só com `"sfx": false` no topo do roteiro.

## 6b. Confecção estilo desenho animado (Vini, 20/12/2026 — vale para episodio, explicativo e lista)

Estudo de 9 Reels de referência (animações com 20 a 200 mil curtidas: fazenda de patos, telhado por dentro, Pix de R$ 48 mil que "não era meu", "Quer ter paz financeira?" com calculadora, navio de aço). O que copiar é **como o vídeo é contado e montado**; o visual continua o da Steady Money (creme, azul-marinho, dourado, Steady).

**Narrativa**
- **Abre no meio da ação, falando com "você"**, com o número já na tela: "Caiu um Pix de R$ 4.800 na sua conta…", "Você roubou dez milhões…", "Se você cavar…". Nada de título, saudação ou contexto antes.
- **Cadeia de "só que…"**: problema → solução → novo problema (2 ou 3 voltas). Cada "só que" reabre a curiosidade; a pegadinha é o último "só que". Ex.: "Parece o certo a fazer. Só que essa outra chave é do golpista." → "E ele ainda pede o dinheiro de volta pelo banco."
- **Laço aberto na tela**: pergunta fixa no topo + lista numerada que vai se preenchendo (`topo`), ou contador que sobe/desce (`contador`). A pessoa vê o que falta e fica.
- **Interface como personagem**: botão de app que trava (`botao` com `trava_em`), saldo que muda (`contador`), cartão "CAIO, 24 ANOS" (`cartao`), carimbo ("NÃO ERA MEU", `selo`).
- **Série**: "Parte 1" na faixa quando o assunto rende mais de um vídeo.

**Montagem (o que deixa fluido)**
- **Algo muda a cada 1–2 s** (não 3–4): elemento entrando, câmera chegando perto, número correndo, objeto acendendo.
- **Câmera que vai até o assunto** (`camera` na cena): chega perto do celular, do número, do objeto, vindo suavemente de onde estava; troca de assunto com `corte` ("zoom" atravessa, "lateral" chicoteia com borrão).
- **Um objeto só, que muda de lugar/tamanho** entre cenas (mesmo `id`): o saldo sobe no canto, o celular encolhe pro lado. Não some e reaparece.
- **Objeto mencionado acende** (`destaque`) e ganha **etiqueta presa nele** (`etiqueta` com `alvo`), como "• 3 TONELADAS" e "• GOTEIRA".
- **Movimento secundário** sempre ligado: moedas caindo, brilhos, gotas, poeira (`particulas`), setas batendo (`setas`), personagem respirando com sombra no chão, achatando e esticando ao entrar.
- **Impacto tem tremor** de câmera + som (selo vermelho, botão travando, `"impacto": true` em qualquer elemento).
- **Cenário de verdade** quando é história (`cenario`: sala, noite, rua, escritorio) + `luz` (quente, noite, alerta pulsando vermelho na pegadinha). Explicação técnica/conta pode voltar ao papel creme.
- **Legenda curta**: `"legenda": {"estilo": "karaoke"}` (trecho inteiro com a palavra falada em dourado, como a fazenda) ou `{"palavras": 1}` (palavra por palavra, como o telhado). Termo técnico entre `*asteriscos*`.

**Elementos novos do gerador** (`tools/explicativo.py`)

| tipo | campos | uso |
|---|---|---|
| `titulo` | `texto` (aceita `\n`), `cor` (gold), `y`, `tamanho`, `inclina` | título-objeto grande, letras quicando ("PIX POR ENGANO?") |
| `contador` | `de`, `ate`, `prefixo`, `sufixo`, `rotulo`, `x`, `y`, `tamanho`, `caixa` (true = pílula verde de saldo) | saldo/valor subindo ou descendo; use `id` pra ele mudar entre cenas |
| `etiqueta` | `texto`, `x`, `y`, `cor` do ponto (vermelho), `alvo` [x,y] | pílula presa no objeto, com linha até ele |
| `destaque` | `x`, `y`, `largura`, `altura`, `cor`, `forma` ("retangulo"/"circulo") | contorno brilhando no que a fala menciona |
| `setas` | `n`, `direcao` (baixo/cima/esquerda/direita), `x0`, `x1`, `y`, `cor`, `tamanho` | peso, pressão, dinheiro escorrendo |
| `particulas` | `efeito` (brilho, moedas, gotas, poeira), `x`, `y`, `raio`, `n` | movimento secundário; ponha antes dos números na lista `visual` (fica atrás) |
| `calculadora` | `conta` ("3.000 x 93"), `resultado`, `resultado_em`, `x`, `y`, `altura` | a conta sendo digitada e o resultado em verde |
| `topo` | `pergunta`, `itens`, `total`, `em_itens`, `id` | pergunta fixa + lista 1..N que se preenche ao longo do vídeo |
| `cartao` | `nome`, `sub`, `x`, `y` | apresenta o personagem ("MARINA, 31 ANOS") |
| `botao` | `texto`, `cor`, `trava_em`, `x`, `y` | botão de app; com `trava_em` fica cinza com cadeado e X vermelho |

Campos novos da **cena**: `cenario`, `luz`, `camera` {`zoom`, `x`, `y`, `tempo`}, `corte` ("soco" padrão, "suave", "zoom", "lateral"), `legenda_y`. Campo novo do **roteiro**: `legenda` {`estilo`: "blocos" | "karaoke", `palavras`: 1–3}. Qualquer elemento aceita `id` (continuidade) e `impacto` (tremor).
Piloto de referência: `posts/_piloto-desenho/` (Pix por engano, 31 s; não publicar).

`{"tipo": "steady", "pose": ...}` continua funcionando (= personagem do Steady). Piloto de referência deste formato: `posts/_piloto-episodio/` (roteiro.json, legenda.txt, comentario.txt e video.mp4).

## 6c. Visual v2 — desenho mais vivo (Vini, 27/12/2026; sem cenas de IA, só desenho)

O Vini pediu vídeos bem melhores **sem IA**, com o desenho de sempre. O gerador ganhou:

- **Steady articulado** (`tools/steady_rig.py`): em vez de `pose`, use `"acao"` no personagem do Steady e ele mexe braços e pernas de verdade. `acao`: `parado`, `andar`, `acenar`, `apontar` (+ `alvo`: `direita`/`esquerda`), `comemorar`, `pensar`, `ombros`. `cabeca`: `feliz`, `triste`, `neutro`, `bravo`, `duvida`, `sorriso`, `piscada`. Troca de gesto no meio da fala: `"depois": "comemorar", "depois_em": 9` (índice da palavra). Ele **entra andando** pelo lado mais próximo (desligue com `"entra": "deslizando"`). Mesmo `id` em cenas seguidas = o mesmo Steady continua na tela.
  - Use `acao` sempre que o Steady **não segura objeto**; use `pose` (P01–P37) só quando a pose tem celular, calculadora, carteira etc. Pelo menos 3 cenas por vídeo com `acao`.
- **Profundidade**: em cena com `cenario`, o fundo fica levemente desfocado e anda metade do que a câmera anda (paralaxe), então personagem e números "saltam" na frente. Desligue com `"foco": false` ou `"paralaxe": false` na cena.
- **Cenário vivo**: estrelas piscando (sala/noite), poeira na luz do abajur (sala), nuvens andando (rua), ponto do gráfico pulsando (escritório). A sala tem rodapé, tapete, planta e prateleira.
- **Transição da marca**: quando o cenário muda de uma cena para a outra, uma faixa diagonal azul-marinho com borda dourada varre a tela (0,33 s). Na cena: `"transicao": "auto"` (padrão), `"cortina"` (sempre) ou `"corte"` (nunca). Cortes `lateral` e `zoom` continuam com o efeito deles.
- **Granulado de cinema** fino em todo quadro. Ajuste no topo do roteiro: `"acabamento": {"grao": 0.10}` (0 desliga).
- Piloto de referência: `posts/_piloto-desenho-v2/` (o Pix por engano refeito; não publicar).

## 7. Conta e precisão (obrigatório, junto com a seção 1 do REVISAO.md)

- Conferir na web a regra vigente antes de roteirizar (Selic, CDI, IPCA, IR, FGC, regras de previdência, isenções, pacotes fiscais). Fonte primária quando der: Banco Central, Receita, Tesouro, CVM, B3, FGC, lei.
- Toda conta em python, com premissas explícitas no vídeo e na legenda: valor inicial, prazo, taxa usada, imposto, taxas, bruto ou líquido. Nunca comparar bruto de um lado com líquido do outro sem avisar.
- CDI, Selic e inflação futuras não são certeza: diga "com o CDI de hoje" / "se a taxa ficar igual".
- Simulação é simulação: "exemplo hipotético" na legenda.
- Golpe: mostrar o mecanismo só até onde a vítima precisa para reconhecer e evitar; nunca o passo a passo para aplicar.
- Caso real: sem nomear empresa ou pessoa quando não for essencial; quando citar, diferenciar investigação, acusação, liquidação e condenação, com fonte.
- Nenhuma marca real em anúncio, celular, extrato ou balão (use nomes inventados e genéricos: "Rende Fácil", "Central do Banco").
- Regras da marca (CLAUDE.md) valem sem exceção: sem recomendar ativo/produto/instituição, sem promessa de rendimento, sem apostas, sem citar cursos ou "link na bio" até o Vini avisar.

## 8. Pacote do dia (o que o criador entrega na pasta do post)

1. `roteiro.json` no formato acima (o `titulo` é a pergunta do gancho).
2. **Ficha** no topo do `roteiro.json` (campo `"ficha"`): `decisao`, `pegadinha`, `valor_exemplo`, `quem_perde`, `conta_visual`, `regra`, `frase_compartilhavel`, `pergunta_final`, `fontes` (lista de URLs com data). O revisor confere tudo por ela.
3. `legenda.txt` no padrão da seção "Legenda" do `EXPLICATIVO.md` (o "💡 A pergunta certa" vira a regra prática; o "Salva esse post pra…" traz um motivo concreto ligado à regra, ex.: "Salva pra conferir antes de investir em taxa alta 📎").
4. `comentario.txt`: o primeiro comentário do Instagram (vai em `firstCommentText` no post do Reel/carrossel), com a pergunta de experiência reformulada + um detalhe extra que não coube no vídeo, em 1 ou 2 linhas. Ex.: "Você confere o FGC antes de investir? 👇 Dica: o limite é por CPF e por conglomerado, não por produto."
5. `tiktokData.title` curto (até ~60 caracteres) com o número do gancho.
6. Story-resumo (como hoje, `tools/story.py`), com o 1º ponto sendo a frase compartilhável.
7. Linha nova em `SERIE.md` (episódio, data, tema, personagem, valor em jogo, pegadinha, regra, gancho deixado). O desempenho é preenchido pela análise semanal.

## 9. Checklist do criador (antes de mandar pro revisor)

- [ ] O conflito e o número aparecem em até 3 s, no 1º quadro?
- [ ] A pegadinha é uma só e está explícita?
- [ ] A conta compara opções equivalentes (mesmo valor, mesmo prazo) com premissas ditas?
- [ ] Imposto, taxa, prazo, liquidez e garantia foram considerados?
- [ ] Alguma frase promete rendimento ou soa como recomendação? (tem que ser não)
- [ ] Toda ideia abstrata virou objeto/movimento/número?
- [ ] Tem frase compartilhável e regra salvável?
- [ ] A pergunta final pede experiência real com resposta de 1 palavra?
- [ ] Funciona sem som e pra quem nunca viu a série?
- [ ] Personagens consistentes com o `ELENCO.md`, sem cobrir número/legenda?
- [ ] 50 a 75 s, com áudio, capa da categoria no 1º quadro?

## 10. Série e continuidade

- Cada episódio fecha sua pegadinha; personagens e cenário criam reconhecimento.
- Arcos curtos numerados quando fizer sentido ("Pegadinha 1 de 5" na faixa da cena 1). A cada 5 episódios de um arco, um episódio de **consequência** (o personagem paga, recupera ou aprende com uma decisão anterior).
- `SERIE.md` é a planilha de continuidade.

## 11. Como revisar um vídeo pronto ("melhora esse vídeo")

Quando o Vini pedir para melhorar um roteiro ou vídeo, aponte e já entregue a versão corrigida: onde a atenção cai; frase a cortar; número que precisa vir antes; cena que só ilustra em vez de contar; conta que ficou abstrata; personagem inconsistente; legenda competindo com a imagem; qual é a frase compartilhável; qual é a regra salvável; qual pergunta final gera comentário de experiência.
