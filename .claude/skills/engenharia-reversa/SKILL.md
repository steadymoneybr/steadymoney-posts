---
name: engenharia-reversa
description: Descobre por que um vídeo ou carrossel estourou (nosso ou de outra página) e transforma isso num princípio para a Steady Money, sem copiar. Use quando o Vini mandar um vídeo de referência, quando o Muse trouxer algo que está performando ou quando um post nosso sair muito acima da média.
---

# Engenharia reversa de viral — Steady Money

Adaptado da skill `viral-reverse-engineering` (pacote Social Media Skills, licença MIT), em 27/12/2026, a pedido do Vini.

**O que esta skill entrega:** "a alavanca foi X; aqui está X aplicado à Steady Money". Nunca uma cópia. O resultado vira um caso em `casos.md` e, só se tiver força, uma proposta de mudança nas skills `gancho` ou `roteiro-retencao` (quem muda é quem cuida da skill, com o número que sustente).

Ela **não cria regra de gancho nem de roteiro.** Se o mecanismo já existe como molde (skill `gancho`) ou recompra de atenção (skill `roteiro-retencao`), o caso só aponta para ele.

## 1. Pegar o conteúdo de verdade

Não dá para assistir um vídeo só pelo link. Trabalhe com o que chegou: descrição do Vini, prints ou quadros, transcrição, texto da tela, legenda, comentários de cima, números visíveis (views, curtidas, compartilhamentos) e tamanho da conta. Se faltar algo importante, diga o que falta e analise o resto. **Nunca invente** fala, cena ou número que você não viu.

## 2. Desmontar em camadas (uma linha cada, sem elogiar tudo)

1. **Gancho** (0–3 s e 1º quadro): o que aparece, o que é dito, qual dos moldes da skill `gancho` mais se parece.
2. **Gatilho emocional**: medo de perder, raiva, surpresa, identificação, "eu sabia!".
3. **Estrutura de retenção**: onde estão as viradas, o laço aberto, a recompensa prometida.
4. **Formato e acabamento**: animação, pessoa falando, texto na tela, ritmo de corte.
5. **Assunto e ângulo**: qual pegadinha, para quem.
6. **Por que alguém mandou para outra pessoa**: utilidade ("manda pro seu pai"), identidade, indignação, humor. Os comentários de cima são a melhor prova.
7. **Fatores de distribuição**: conta grande, assunto do dia, som em alta.

## 3. Achar a alavanca real (teste do "e se tirasse?")

Para cada camada: se tirasse isso, o vídeo ainda prenderia? O que não pode sair é a alavanca; o resto é enfeite. Quase sempre são 1 ou 2 camadas (normalmente gancho + gatilho). Copiar enfeite dá vídeo fraco.

## 4. Dá para repetir?

Desconfie antes de tirar lição:
- **Conta grande** puxa views sozinha. Compare com a média da própria conta, não com a nossa.
- **Momento único** (notícia, polêmica do dia) não se repete.
- **Um exemplo só é anedota.** Um padrão só vira regra depois de aparecer em vários vídeos (nossos ou de referência).
- **Sorte existe.** Se o sucesso parece ser mais distribuição que conteúdo, escreva "não dá para repetir" e pare.

## 5. Traduzir para a Steady Money

- Escreva o mecanismo em 1 linha e aplique ao nosso público (quem investe um pouco e quem é um pouco leigo) e às linhas de "Público e linhas" do `temas.md`.
- Mostre 1 ou 2 exemplos de como ficaria num tema real da fila, usando o gerador atual (`tools/explicativo.py`; o que ele faz está no `EXPLICATIVO.md` e `EPISODIO.md` 6/6b). O visual atual fica como está (Vini, 27/12/2026): nada de cena gerada por IA.
- **Filtro da marca (sempre):** nada que dependa de "comenta PALAVRA que eu te mando", "link na bio", promessa de lucro, urgência falsa, clickbait que o vídeo não entrega, recomendação de ativo, corretora ou aposta. Se a alavanca do viral for uma dessas, registre como "não serve pra nós".
- **Ética:** inspiração, não plágio. Nunca reaproveitar texto, personagem, arte, música ou identidade visual da outra página.

## 6. Registrar

Acrescente o caso no topo de `casos.md` com o modelo de lá. Se o mesmo mecanismo aparecer em 3 casos ou mais **e** não existir nas skills, proponha a mudança na skill certa (gancho ou roteiro-retencao) na mensagem ao Vini, com os casos como prova. Para testar antes de adotar, use a skill `teste-gancho`.

## Quem usa

- **Claude, na conversa com o Vini**, quando ele manda um vídeo de referência ou uma resposta do Muse com algo que está bombando.
- **Thiago, na análise de segunda**, para o vídeo nosso que ficou muito acima da mediana da semana (o dobro ou mais): o que ele teve de diferente? Para os que ficaram muito abaixo, a mesma desmontagem em versão curta.
