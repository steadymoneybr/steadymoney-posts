# Gol no palito: o vídeo principal da G5 (Vini, 01/01/2027)

Dia sim, dia não sai **um gol recriado com bonecos de palito e narrado**, no Reel e no TikTok. Não existe vídeo de texto de reserva. Se ficar ruim, refaz até ficar bom. **Vídeo reprovado pelo Marcelo nunca é publicado.**
Este arquivo prevalece sobre o `G5.md` e o `REVISAO-G5.md` no que for diferente (pilares, duração, "beats", voz do Google, teste de ganchos). A Regra nº 1 (nada de apostas) vale igual.

## Calendário: dia sim, dia não (Vini, 01/01/2027)
Gol sai em dias alternados, contando de 02/01/2027: 02, 04, 06, 08, 10/01... A conta atravessa a virada do mês. Para saber se uma data é dia de gol:
`python3 -c "from datetime import date as d; print('GOL' if (d.fromisoformat('AAAA-MM-DD')-d(2027,1,2)).days%2==0 else 'INTERVALO')"`
- **Dia de intervalo:** sai "3 verdades e 1 mentira" (`g5/VERDADES.md`, desde 03/01/2027), nunca vídeo de texto.
- O estoque é reposto nas noites em que o post de amanhã já está agendado, ou depois dele pronto, se sobrar tempo (1 gol por noite, até ter 3).
- Já agendados: Pet (02/01), Carlos Alberto 1970 (04/01), Gabigol 2019 (06/01), Ronaldinho 2002 (08/01). O próximo gol novo é o de 10/01.

## Escolher o gol
- Prioridade: futebol brasileiro, Seleção e craques que todo brasileiro conhece. Jogo grande das últimas 24 h com golaço também vale (Flamengo primeiro).
- Não repetir gol: confira `curiosidades.md`, `posts/` e `estoque/`. Varie time, época e tipo de lance em relação aos 2 gols anteriores.
- Prefira lance simples de contar: 1 ou 2 passes, arrancada, falta, cabeçada, pênalti, bicicleta, por cobertura.
- **Cada fato dito ou escrito precisa de 2 fontes** (placar antes e depois, minuto, quem passou, quem fez, como foi, o que valia). Se as fontes divergem, não diga: troque por algo certo ("ACRÉSCIMOS" no lugar do minuto).
- O que o desenho obriga a escolher e tem 1 fonte ou nenhuma (lado, canto, número de jogadores na barreira) fica o mais neutro possível e **nunca** vai para texto, voz ou legenda.
- Uniforme: procure qual foi usado no jogo; sem fonte, use o tradicional. Nunca escudo, logo, patrocínio ou foto.

## Passo a passo
1. Uma vez por máquina: `bash g5/tools/gol/instalar.sh` (cerca de 2 minutos; voz Kokoro, grátis e sem chave).
2. Crie `g5/posts/AAAA-MM-DD-slug/spec.json`. Copie o de um gol parecido: falta em `posts/2027-01-02-gol-do-pet`, falta por cobertura em `posts/2027-01-08-ronaldinho-inglaterra-2002`, jogada com passes em `posts/2027-01-04-carlos-alberto-italia-1970`, lançamento e chute em `posts/2027-01-06-gabigol-river-2019`.
3. `~/.g5gol/venv/bin/python g5/tools/gol/gol.py <pasta>/spec.json --previa` e abra o `check.jpg` com Read. Ajuste até o lance se entender sem som.
4. O mesmo comando sem `--previa` gera `video.mp4`, `story.jpg`, `capa.jpg` (capa do Reel) e `check.jpg`.
5. Leia a saída: precisa dizer `NARRAÇÃO: sim`. Compare a `TRANSCRIÇÃO` com as falas. O transcritor erra nomes e troca palavras de som igual; mas se uma palavra comum sai trocada, a voz embolou: reescreva a frase.
6. Escreva a `legenda.txt`, rode o Marcelo e refaça até APROVADO.

## Spec
Campos: `formato: "gol"`, `pilar: "GOL NO PALITO"`, `gol`, `source`, `times.a` e `times.b`, `placar_antes`, `placar_depois`, `tempo` (ex.: `"43’ 2ºT"`), `pronuncia` (palavra → fonemas IPA, opcional) e `cenas`.
- **O time `a` é o que faz o gol** e ataca para cima (+y). Placar sempre na ordem [a, b].
- Time: `sigla`, `padrao` (`lisa`, `faixas_h`, `listras_v`, `faixa_diagonal`, `faixa_peito`, `gola`), `cores` (da camisa), `calcao`, `meiao`, `torcida` (2 cores), `arquibancada` (cor escura), e se precisar `manga`, `numero`, `borda_numero`, `goleiro` (cor, no time b).
- **Medidas em metros:** a linha do gol é y=0, o gol vai de x=-3,66 a 3,66, a área grande começa em y=-16,5, o pênalti é (0,-11), o meio-campo é y=-52,5. x positivo é a direita de quem ataca.
- Toda cena aceita `titulo` ([[texto, tamanho], ...], até 2 linhas), `fala`, `placar` e `tempo` (para mostrar outro momento do jogo). A duração vem da fala.

| tipo | para quê | campos |
|---|---|---|
| `corrida` | câmera de lado, jogador correndo com a bola | `fim`: `segue`, `falta` (derrubado) ou `drible`; `titulo2` e `fala2` para depois da falta ou do drible; `quem`: `a`/`b` |
| `cartaz` | situação do jogo em fundo liso | `grupo`, `humor` (`feliz`/`triste`), `frente` (jogador do outro time), `taca`, `fundo` |
| `passe` | passe, lançamento ou cruzamento | `de`, `para`, `altura` (0,2 rasteiro; 2 a 7 pelo alto), `corre` (metros que o recebedor corre), `num`, `num2` |
| `arrancada` | conduz driblando | `de`, `para`, `marcadores`, `num` |
| `chute` | **exatamente 1 por vídeo**, é o gol | `modo`: `falta`, `penalti`, `chute`, `cabeca`, `voleio`, `bicicleta`; `de`, `alvo` [x, altura], `curva` (+ abre para a direita), `altura` (arco), `pe`: `esquerdo`, `vem_de` (de onde vem o passe), `barreira`, `goleiro`: `pula`, `volta` (encoberto) ou `parado`, `goleiro_adiantado`, `goleiro_x`, `perseguidor`, `linha` (distância na falta), `num`; `titulo2` entra no meio, `titulo_gol` quando a bola entra; `fala2` começa na batida |
| `comemoracao` | corrida para a câmera | `titulo`, `fala` |
| `festa` | final | `taca` (só se valeu título), `fundo`, `titulo`, `fala`, `pergunta` |

Ordem que funciona: gancho em movimento → o que estava em jogo → a jogada → `chute` → `comemoracao` → `festa` com a pergunta.

## Texto e voz
- **Gancho** (título da 1ª cena): até 7 palavras, no quadro 0, com ídolo, clube grande ou Seleção e o que está em jogo ou o feito: "FALTA 1 GOL PRO FLA SER TRI", "RONALDINHO CALOU A INGLATERRA". Nunca data, campeonato, "Você sabia" ou promessa vazia.
- O vídeo se entende **sem som** pelos títulos.
- Falas de torcedor, 180 a 330 caracteres no total, números por extenso, 4 palavras ou mais em cada fala. Não comece a primeira fala com F ou S ("Na final..." sai melhor que "Final..."): a voz engole o som.
- Duração: 15 a 28 s (o piloto aprovado tem 21 s).
- **Pergunta final** respondida com uma palavra.
- Legenda: gancho com 👀 / até 3 linhas curtas / 💬 pergunta / 👥 chamada do grupo ("link na bio" no Instagram, "chama no PV" no TikTok) / 3 a 5 hashtags.

## Estoque
`g5/estoque/<slug>/` guarda gols prontos e **já aprovados pelo Marcelo**, para o dia em que o novo não ficar bom a tempo. Meta: 3.
- Usou um? Mova a pasta para `g5/posts/AAAA-MM-DD-slug/`, registre em `curiosidades.md`, avise o Vini em 1 linha e reponha assim que sobrar uma noite.
- Só entra no estoque o que tem APROVADO. Use primeiro o mais antigo.

## O que o Marcelo confere
1. **Fatos:** cada frase da tela, da voz e da legenda em 2 fontes, com buscas próprias. Erro = REPROVADO. Detalhe só do desenho, sem fonte, não reprova se não estiver escrito nem dito, mas reprova se contrariar uma fonte.
2. **Desenho** (`check.jpg`, e quadros do `video.mp4` se tiver dúvida): dá para entender o lance; bola visível até a rede; ninguém tapando o gol na hora H; título sem corte e sem cobrir a ação; placar certo antes e depois; uniforme certo; nenhum escudo, logo ou marca.
3. **Voz:** o gerador disse `NARRAÇÃO: sim`; a transcrição bate com as falas; volume perto de -15 LUFS (`ffmpeg -hide_banner -nostats -i video.mp4 -af ebur128 -f null - 2>&1 | grep "I:" | tail -1`).
4. **Gancho, pergunta, duração e legenda** nas regras acima; 1080x1920.
5. **Não repete** gol já postado nem do estoque. **Nada de apostas.**
Responda no formato do `REVISAO-G5.md` (VEREDITO e PROBLEMAS). Não há limite de rodadas: enquanto não for APROVADO, refaz.
