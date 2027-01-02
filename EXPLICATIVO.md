# Vídeo EXPLICATIVO ANIMADO (um dos formatos de vídeo desde 19/12/2026)

> **Desde 19/12/2026 o formato do vídeo de cada dia vem do `PLANO.md` / `FORMATOS.md`** (episodio, explicativo ou lista). Para o formato **explicativo**, vale a estrutura deste arquivo (40 a 60 s). Para **episodio**, a narrativa é a do `EPISODIO.md` (50 a 75 s); para **lista**, a seção 2 do `FORMATOS.md` (30 a 50 s). Em todos, este arquivo continua valendo para a parte técnica (campos do `roteiro.json`, elementos, movimento, sincronia) e para a legenda. Os elementos de história (`personagem`, `balao`, `celular`, `dinheiro`) estão na seção 6 do `EPISODIO.md` e podem ser usados em qualquer formato. Aprendizados que valem para todos (FORMATOS.md seção 1): conflito com número nos 3 primeiros segundos, uma pegadinha, regra salvável, pergunta de experiência, `ficha` e `comentario.txt`.

**Decidido pelo Vini em 13/12/2026.** Referência: o Reel "Pré-fixado 15% ou IPCA+ 7,7%: qual rende mais até 2032?" do @ciclosdabolsa, que passou de 270 mil views (os outros vídeos do mesmo perfil ficam entre 2 e 22 mil). O que fez ele explodir, e que todo vídeo nosso tem que repetir:

1. **Dúvida real de quem tem dinheiro pra aplicar ou pra pagar**, com **dois números na capa** que se entendem sem abrir ("15% ou 7,7%?", "100% ou 90%?").
2. **A resposta é "depende", com o porquê** mostrado em desenho (velocímetro, colunas, linha no gráfico), não em texto.
3. **Uma conta concreta em reais** ("R$ 10 mil por 2 anos") com o resultado dos dois lados.
4. **Uma regra de bolso no fim** (o ponto de empate, "acima disso, X ganha") e **um cuidado** (a pegadinha).
5. **Uma frase por cena**, 2 a 4 palavras de legenda na tela de cada vez, palavra-chave em dourado, algo novo entrando a cada 2–4 s.
6. **Legenda longa organizada** (mini-artigo) que a pessoa salva. Ver "Legenda" abaixo.

Não copiamos o visual deles (papel com fita adesiva). O nosso é a identidade da Steady Money: papel creme, azul-marinho, dourado, adesivos com sombra chapada, o mascote Steady e a marca no fim.

## Gerador

```
python3 tools/explicativo.py posts/AAAA-MM-DD-slug/roteiro.json posts/AAAA-MM-DD-slug/video.mp4 --check
python3 tools/explicativo.py posts/AAAA-MM-DD-slug/roteiro.json posts/AAAA-MM-DD-slug/video.mp4
python3 tools/capa_inicio.py posts/AAAA-MM-DD-slug/capa-video.jpg posts/AAAA-MM-DD-slug/video.mp4
```
- `--check` salva `video-check<N>.jpg` (o fim de cada cena, com tudo que entrou) e `capa-video.jpg`. Abra todos com Read antes de gerar o vídeo.
- Com `ELEVENLABS_API_KEY` no mesmo comando, cada cena sai com a voz Lucas e a legenda sincronizada palavra a palavra (endpoint with-timestamps). Sem a chave, o vídeo sai mudo (só trilha) com o tempo estimado.
- `capa-video.jpg` = o gancho montado (faixa + cartões da 1ª cena) com a etiqueta da categoria e "STEADY MONEY", dentro da zona segura do TikTok. É a capa do Reel e do TikTok (`videoThumbnailUrl`) e vai como 1º quadro via `capa_inicio.py`.
- Piloto de referência: `posts/_piloto-explicativo/` (CDB 100% x LCI 90%).

## Movimento (Vini, 13/12/2026: "não pode parecer imagem atrás de imagem")
O `explicativo.py` já deixa o vídeo contínuo, sem nada para configurar: câmera sempre andando (zoom e deriva lentos) com um "soco" de zoom em cada cena nova, fundo com pontinhos descendo, todo elemento "respirando" (flutua de leve; o Steady balança; o selo pulsa), entradas com movimento (faixa cai do topo, Steady entra pelo lado, carimbo bate, lista desliza da esquerda, gráficos sobem e crescem) e saída animada de tudo que não continua na cena seguinte.
O que depende do roteiro: **nunca deixe a tela parada esperando a fala**. Toda cena tem pelo menos uma coisa nova entrando (use `em` para escalonar 2 ou 3 entradas na mesma cena) e nenhuma cena fica só com a faixa. Cena com mais de ~4 s sem nada novo → divida em duas.

**Desde 20/12/2026** o gerador também faz câmera que vai até o assunto, continuidade de objetos (`id`), cenários ilustrados, luz, tremor de impacto, legenda karaokê/palavra a palavra e 10 elementos novos (titulo, contador, etiqueta, destaque, setas, particulas, calculadora, topo, cartao, botao). Tudo documentado na seção 6b do `EPISODIO.md`, que vale para os três formatos.

## Roteiro (`roteiro.json`)

```json
{
  "titulo": "CDB 100% ou LCI 90%?",
  "category": "confronto",
  "tag": "Educação Financeira",
  "cenas": [
    {"fala": "CDB de *cem por cento* do CDI ou LCI de *noventa*?",
     "visual": [ {"tipo": "faixa", "texto": "Qual rende mais?"},
                 {"tipo": "cards", "meio": "?", "itens": [...]} ]}
  ]
}
```
Cada cena tem `fala` (o que o narrador diz; vira a legenda na tela) e `visual` (o que aparece). A cena dura o tempo da fala + 0,25 s (`pausa` muda isso; `min` força duração mínima).

**Fala**
- Linguagem falada, frases completas, **até ~18 palavras por cena**. Números **por extenso** ("doze mil, seiscentos e oito"), porque a legenda mostra exatamente o que é falado (como no vídeo de referência: "CUSTA DEZESSETE REAIS").
- `*asteriscos*` marcam a palavra-chave que fica **dourada** na legenda (1 ou 2 por cena; pode cobrir várias palavras: `*dez mil reais*`).
- Cada cena liga com a anterior ("Mas tem uma pegadinha.", "Na prática:", "Ou seja:", "Mas atenção:").

**Visual: tipos de elemento** (posições em pixels de uma tela 1080x1920; a legenda fica em y≈1300, não ponha nada importante entre 1220 e 1400)

| tipo | campos | uso |
|---|---|---|
| `faixa` | `texto`, `cor` (navy, gold, verde, vermelho), `y` (230) | título da cena, no topo. Toda cena tem uma |
| `cards` | `itens` [{`rotulo`, `valor`, `nota`, `cor`, `cor_valor`}], `meio` ("?", "x", "=", "≠"), `y` (600) | 2 a 4 opções lado a lado. Valor curto ("15%", "R$ 43", "ISENTA") |
| `barras` | `itens` [{`rotulo`, `valor`, `texto`, `cor`}], `coroa` [índices], `max`, `altura`, `y` (base, 1120), `largura` (980) | comparar resultados em reais; a coroa marca o vencedor |
| `medidor` | `de`, `ate`, `marcas`, `inicio`, `valor`, `zonas` [[a,b,cor]], `rotulo`, `y` (420) | "depende de quanto": ponto de empate, faixa boa/ruim |
| `linhas` | `series` [{`rotulo`, `valores`, `cor`}], `rotulos_x`, `zero`, `y` (400) | evolução no tempo (dívida crescendo, inflação comendo) |
| `numero` | `de`, `ate`, `prefixo`, `sufixo`, `casas`, `rotulo`, `y` (680) | valor que corre ("R$ 1.000 viram R$ 4.600") |
| `lista` | `itens` [{`texto`, `cor` (verde ✓ / vermelho ✗), `em`}], `y` (420) | tabelas curtas (IR por prazo, sinais de golpe), até 5 itens |
| `steady` | `pose` (ex. "P28"), `x`, `base`, `altura` | o mascote reagindo (poses em `assets/steady/README-roteiro.md`) |
| `selo` | `texto`, `cor`, `x`, `y` | carimbo inclinado ("PEGADINHA", "90% > 100%", "CARÊNCIA") |
| `texto` | `texto` (aceita `\n`), `tamanho`, `cor`, `y` | frase grande solta, quando nada acima serve |
| `marca` | `texto` (padrão "Segue @steadymoneybr"), `y` | fechamento (última cena) |

- `em`: índice da palavra da `fala` (0 = primeira) em que o elemento entra. Use para o elemento aparecer **junto com a palavra que fala dele**. Sem `em`, entra no começo da cena.
- **Continuidade:** um elemento repetido igualzinho na cena seguinte fica parado (não anima de novo). Use isso para "construir" a tela: mantenha a faixa e os cartões e acrescente um selo, troque só o que mudou.
- Ao mudar de assunto, troque a tela inteira (faixa nova + visual novo).

## Estrutura do vídeo — formato explicativo (40 a 60 s, 9 a 13 cenas)

1. **Gancho (cena 1):** a pergunta com os dois números, em laço aberto (sem resposta). Faixa + `cards` com `meio: "?"`. Essa cena vira a capa.
2. **Virada (cena 2):** "Parece óbvio... mas tem uma pegadinha" / "Depende de uma coisa". Mesma tela + `selo`.
3. **Explicação (2 a 4 cenas):** o que cada lado é e a diferença que importa, um conceito por cena.
4. **A conta (2 cenas):** "Na prática: R$ X por N anos" → `barras` com o resultado dos dois lados e a `coroa`. Toda conta feita em código (python), com a premissa falada (taxa usada, prazo, bruto ou líquido).
5. **A regra (1 cena):** o empate ou o critério ("acima de 86%, a LCI ganha") com `medidor`, `linhas` ou `numero`.
6. **O cuidado (1 cena):** a pegadinha (carência, marcação a mercado, IOF, FGC) com o Steady.
7. **Pergunta (1 cena):** volta para a tela do gancho (mesmos cartões = loop) e pede **um comentário de 1 palavra** ("Comenta CDB ou LCI").
8. **Fechamento:** `marca` + Steady P10, fala "Segue a Steady Money pra aprender mais." — em vídeo de conta, "Toda semana o Steady faz uma conta dessas. Segue pra ver a próxima." (ver "Final dos vídeos de conta" no CLAUDE.md).

**Melhores temas para esse formato:** confronto com números (A x B: qual rende/custa mais?), "vale a pena?" (à vista com desconto x parcelado, consórcio x financiamento, alugar x financiar), "quanto custa de verdade?" (rotativo, cheque especial, taxa de administração) e mito com conta. Golpe só quando dá para mostrar a conta (pirâmide prometendo X% ao mês).

## Legenda (padrão do vídeo de 270 mil views, vale para todo post do dia)

> **Limite de tamanho (27/12/2026): no máximo 2.150 caracteres**, contando emojis (meça com `python3 -c "import sys;t=open(sys.argv[1],encoding='utf-8').read().rstrip();print(len(t.encode('utf-16-le'))//2)" legenda.txt`). Instagram e TikTok recusam legenda acima de 2.200: o post falha na hora de publicar (Instagram: "Media container not created by unknown cause"; TikTok: erro 400 "request post info is empty or incorrect"). Foi isso que derrubou os posts de 20/12 e 26/12. Se passar, corte primeiro o parágrafo de contexto logo depois do gancho e as repetições do "📌 RESUMINDO"; nunca corte números, premissas ou avisos de risco.

```
📊 <Pergunta do gancho, igual à capa>? A resposta é: <virada curta, ex.: depende>. Neste vídeo eu te mostro <de quê>. 👇

<1 ou 2 frases sobre a confusão comum> 🧠

🟡 <LADO A EM CAIXA ALTA>
<2 a 3 linhas: o que é e como funciona, com o número do exemplo.>

🟢 <LADO B EM CAIXA ALTA>
<2 a 3 linhas.>

🧮 A CONTA (exemplo hipotético com R$ <valor>, por <prazo>, <premissas: taxa usada, líquido de IR etc.>):
• <cenário 1> → A: R$ <x> | B: R$ <y> ✅ <quem ganha>
• <cenário 2, se houver> → ...
• ⚖️ <o ponto de empate>

💡 A pergunta certa, então, não é "<pergunta errada>". É: <pergunta certa>.

⚠️ A PEGADINHA: <o cuidado>
<2 a 3 linhas.>

📌 RESUMINDO
🟡 <A>: <1 linha>
🟢 <B>: <1 linha>

💬 Comenta aqui: <pergunta de 1 palavra, ex.: CDB ou LCI?>

Salva esse post pra consultar quando for <situação> 📎

#EducaçãoFinanceira #<Tema> #<Tema> #FinançasPessoais #DicasFinanceiras
```
- Tudo que está na legenda está certo e bate com o vídeo (mesmos números). Premissas sempre ditas ("valores brutos", "antes do IR", "CDI de 13,65% ao ano").
- Use 🟡🟢🔴 para os lados (🔴 para um terceiro lado ou o que perde), sempre na mesma ordem dos cartões do vídeo.
- Sem recomendação: a legenda mostra quando cada lado faz sentido, nunca "compre X" ou "o melhor é Y".
- Exatamente 5 hashtags, sem disclaimer no fim. Sem "link na bio" e sem citar cursos até o Vini avisar que as vendas começaram.
- Num dia de carrossel, a legenda segue o mesmo padrão (os 🟡🟢 são os pontos do carrossel).
