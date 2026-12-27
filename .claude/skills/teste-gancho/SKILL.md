---
name: teste-gancho
description: Planeja e lê testes A/B de gancho e de abertura dos vídeos da Steady Money (uma mudança por vez, regra de vitória definida antes). Use na análise semanal do Thiago e quando o Bruno for escrever o gancho num dia com teste ativo.
---

# Teste A/B de gancho — Steady Money

Adaptado da skill `experimentation-and-ab-testing` (pacote Social Media Skills, licença MIT), em 27/12/2026, a pedido do Vini.

**O que é diferente do placar:** o `placar.md` da skill `gancho` só **observa** (views por molde). O teste **compara de propósito** duas versões de uma coisa só, com o resto igual, para saber o que causa a diferença. Esta skill não cria regra de gancho: quem escreve o gancho continua seguindo a skill `gancho`; o teste só diz qual variação usar naquele dia.

## Regras do teste

1. **Uma coisa muda, o resto fica igual.** Mesmo formato, mesma linha de tema, mesmo horário, duração parecida. Se mudou duas coisas, não dá para saber qual funcionou.
2. **Regra de vitória escrita antes de publicar.** Padrão: ganha a versão com **mediana de views no TikTok (com 7 dias no ar) pelo menos 25% maior**, desde que a taxa de pulo do Reel não piore mais que 5 pontos. Abaixo disso é empate, e empate também é resultado.
3. **Pelo menos 3 vídeos de cada lado**, alternados (A, B, A, B…). Um vídeo só é sorte. A conta ainda é pequena e um vídeo pode variar muito sem motivo.
4. **Um teste por vez**, durando 2 a 3 semanas.
5. **Nunca inventar ou forçar resultado.** Não mude a regra depois de ver os números.
6. O teste **não passa por cima** das regras da skill `gancho` (teste das 4 perguntas, molde diferente do dia anterior) nem das regras da marca.

## O que vale testar (em ordem de impacto)

1. Abertura "Contagem até o impacto" x abertura normal do molde do dia.
2. Gancho em pergunta x gancho em afirmação (mesmo molde, mesma ideia).
3. Texto do 1º quadro com até 3 palavras x com 5–6 palavras.
4. Tela que "fala com o que a pessoa acabou de fazer" (skill `roteiro-retencao`) presente x ausente.
5. Pergunta de comentário no fim: experiência ("já caiu nessa?") x opinião ("você faria?").
6. Horário de publicação (só depois dos testes de conteúdo).

## Como roda

**Thiago (análise de segunda):**
1. Leia o teste ativo em `testes.md`. Acrescente as views da semana dos vídeos marcados com A ou B.
2. Se já tem 3 ou mais de cada lado com 7 dias no ar, aplique a regra de vitória escrita no teste, registre o resultado e feche o teste.
3. Se o resultado ganhou, proponha na mensagem ao Vini a mudança na skill certa (gancho ou roteiro-retencao). Mudar a skill exige 2 testes na mesma direção ou 1 teste + o placar concordando.
4. Sem teste ativo, abra o próximo da lista acima: escreva hipótese, as duas versões, a regra de vitória e as datas A/B no `testes.md`.

**Bruno (todo dia):** antes de escrever o gancho, veja se hoje tem letra (A ou B) no teste ativo do `testes.md`. Se tiver, faça a versão daquela letra e grave na `ficha` do `roteiro.json`: `"teste": "<id do teste>-<A|B>"`. O revisor (Rafael) confere que a versão bate com a letra do dia.
