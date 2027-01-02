# 3 verdades e 1 mentira: o vídeo dos dias alternados aos gols (Vini, 02/01/2027)

Nos dias em que não sai gol no palito, sai **um craque em 4 histórias encenadas com bonecos de palito e narradas; 1 é mentira** e é desmentida no próprio vídeo. Reel e TikTok. O Vini aprovou o piloto do Romário ("vídeo muito bom mesmo") e um craque novo a cada dia alternado.
O pedido dele: **"vídeo fluido, parecido com o Gol no Palito. Nada parecido com slides sendo passados ou só texto. Coisa viva, muito viva."** Ficou ruim, refaz até ficar bom. Reprovado pelo Marcelo nunca é publicado.
Este arquivo prevalece sobre o `G5.md` e o `REVISAO-G5.md` no que for diferente. A Regra nº 1 (nada de apostas) vale igual.

## Calendário e horários
- Dias: 03/01/2027 (Romário), 05, 07, 09, 11/01... É o dia em que esta conta dá VERDADES:
`python3 -c "from datetime import date as d; print('GOL' if (d.fromisoformat('AAAA-MM-DD')-d(2027,1,2)).days%2==0 else 'VERDADES')"`
- **TikTok 10:00, Reel 19:00, story 19:30** (Brasília). O Reel às 19:00 vem dos horários de atividade dos seguidores (Muse). O TikTok às 10:00 é teste: comparar com os gols (12:15) depois de 4 vídeos, antes de mudar.
- Não há estoque deste formato. Se o vídeo não for aprovado a tempo, não sai nada no dia, e o Vini é avisado em 1 linha.

## Escolher o craque e as histórias
- Craque que todo torcedor brasileiro conhece. Não repetir craque (`curiosidades.md` e `posts/`), nem usar o mesmo do gol da véspera ou do dia seguinte. Varie época e clube.
- **3 verdades:** surpreendentes, fáceis de encenar e diferentes entre si (um gol, uma viagem, um recorde, uma volta). **Cada uma em 2 fontes**, com busca. História famosa que os registros não confirmam fica fora (ex.: a folga de carnaval do Romário com o Cruyff).
- **1 mentira inofensiva e plausível,** sobre futebol, que troque um detalhe de um fato real ("o gol mil foi de bicicleta"; foi de pênalti). Assim a revelação mostra a verdade. Confirme em 2 fontes que é falsa. Nunca crime, doença, família, dinheiro, vida amorosa, briga ou algo que ofenda a pessoa.
- Varie a posição da mentira (1 a 4) em relação aos 2 vídeos anteriores.
- Uniforme: procure o usado no jogo; sem fonte, o tradicional. Nunca escudo, logo, patrocínio ou foto.

## Passo a passo
1. Uma vez por máquina: `bash g5/tools/gol/instalar.sh`.
2. Crie `g5/posts/AAAA-MM-DD-3-verdades-<craque>/spec.json` a partir do de `posts/2027-01-03-3-verdades-romario`.
3. `~/.g5gol/venv/bin/python g5/tools/verdades/verdades.py <pasta>/spec.json --previa` e abra o `check.jpg` com Read (8 momentos por cena). Ajuste até cada história se entender **sem som**.
4. O mesmo comando sem `--previa` gera `video.mp4`, `capa.jpg`, `story.jpg` e `check.jpg` (cerca de 1 minuto). Precisa dizer `NARRAÇÃO: sim`; compare a `TRANSCRIÇÃO` com as falas.
5. Escreva a `legenda.txt`, rode o Marcelo e refaça até APROVADO.

## Spec
Campos: `formato: "verdades"`, `pilar`, `craque`, `numero` (camisa), `escala` (altura do craque; 1 = comum, Romário 0.88), `cabelo` (`curto`, `careca`, `cascao` = franja do Ronaldo em 2002, `black`, `comprido`), `cor_cabelo`, `mentira` (1 a 4), `rotulos` (1 palavra por história), `source`, `kits` (nome → time, com os mesmos campos dos times do `GOL-NO-PALITO.md`), `pronuncia` (opcional), `capa_em` (segundo da capa) e `cenas`.
**Sempre 9 cenas, nesta ordem:** `gancho`, as 4 histórias, `conta`, `mentira`, a cena da verdade, `fim`. Cada uma tem `fala`, `titulo` ([[texto, tamanho], ...]; a `mentira` não tem título) e `arena`: [time do craque, adversário], nomes de `kits` (sem `arena`, vale a do gancho; a `mentira` usa a da história falsa).

| tipo | o que mostra | campos extras |
|---|---|---|
| `gancho` | craque vem driblando e chuta a bola na câmera | |
| `cabecada` | sobe entre dois zagueiros, em câmera lenta | `gigantes` (escala dos zagueiros) |
| `bicicleta` | bicicleta vista de lado; como mentira, a câmera gira em volta | |
| `deserto` | Austrália: canguru salta por cima e leva a bola | |
| `entrada` | entra em campo e o time joga o craque para o alto | `chuva`, `titulo2` |
| `chute`, `corrida`, `passe`, `arrancada` | as cenas do gol no palito | os mesmos campos do `GOL-NO-PALITO.md`; `titulo_gol`; `goleiro_erra` (cai para o lado errado) |
| `conta`, `mentira`, `fim` | contagem, carimbo com a fita voltando, comemoração com a pergunta | |

**Cena nova (`cenas.py`):** história que não cabe nos tipos acima ganha cena própria. Crie `cenas.py` na pasta do post, com uma função `c_<tipo>(c,t,s,cn)` (`s` = segundos desde o começo da cena, `cn['d']` = duração). Ela roda com tudo do `verdades.py` e do `cena.py` à mão: `arena(cn)`, `Cam`, `campo`, `cena.gol`, `desenha`, `pose`, `correr`, `mix`, `bola`, `titulo`, `canguru`, `chuva`, `confete`. Comece copiando a função de uma cena parecida. No spec, `ponto_alto` (0 a 1) é o momento congelado se ela for a mentira e `sons` põe efeitos: [[segundo, "chute"|"baque"|"boing"|"apito"|"rede"]].
Pelo menos 1 das 4 histórias deve ter cena própria ou um cenário que não seja o campo comum: é o que deixa o vídeo vivo. Cena própria boa pode virar tipo fixo no `verdades.py`.

## Texto e voz
- **Gancho:** até 7 palavras, com o nome do craque: "1 HISTÓRIA DO ROMÁRIO É MENTIRA".
- Falas de torcedor, 330 a 460 caracteres no total, números por extenso, 4 palavras ou mais em cada fala. As histórias começam com "Um:", "Dois:", "Três:", "Quatro:". Duração de 24 a 33 s.
- Nada parado: em todo momento algo se mexe (câmera, boneco, bola ou torcida). Nenhuma tela só de texto.
- **Legenda:** gancho com 👀 / as 4 histórias numeradas (1️⃣ a 4️⃣), **sem entregar a mentira** / "💬 Qual é a mentira? Comenta só o número." / 👥 chamada do grupo ("link na bio" no Instagram, "chama no PV" no TikTok) / 3 a 5 hashtags.

## O que o Marcelo confere
1. **Fatos:** as 3 verdades e a revelação em 2 fontes, com buscas próprias, e que a mentira é mesmo falsa. Erro = REPROVADO.
2. **Mentira inofensiva,** revelada no vídeo com a versão verdadeira. A legenda não entrega.
3. **Desenho** (`check.jpg` e quadros do vídeo): cada história se entende sem som; craque visível; título sem corte; uniforme certo; nenhum escudo, logo ou marca; nada parado ou com cara de slide.
4. **Voz:** `NARRAÇÃO: sim`, transcrição bate com as falas, volume perto de -15 LUFS.
5. **Gancho, duração, legenda** nas regras acima; 1080x1920. Não repete craque. **Nada de apostas.**
Exagero que é só do desenho (canguru, companheiros jogando o craque para o alto) não reprova, se não for dito nem escrito como fato. Responda no formato do `REVISAO-G5.md`. Não há limite de rodadas.
