---
name: roteiro-retencao
description: Estrutura o roteiro dos vídeos da Steady Money (episódio, explicativo, lista) para segurar a pessoa depois do gancho até o fim. Use ao escrever ou revisar o roteiro.json.
---

# Roteiro que segura — depois do gancho

O gancho (skill `gancho`) compra 3 segundos. O roteiro tem que recomprar a atenção várias vezes. A técnica de cada formato continua no `EPISODIO.md`, `EXPLICATIVO.md` e seção 2 do `FORMATOS.md`; esta skill diz **como as cenas se encadeiam**.

## Ideia única (Vini, 29/12/2026 — prevalece sobre a espinha abaixo)

Um vídeo = uma ideia (topo do `temas.md`). O 2º "só que…" só entra se for a mesma ideia vista de outro jeito, nunca um conceito novo; na dúvida, corte. Uma conta só, com números redondos. A regra salvável é **uma frase**, não uma lista. No lista, os itens são exemplos da mesma ideia, cada um entendido sem explicação extra. Se a pessoa precisaria pausar para entender, simplifique.

## A espinha (vale para os 3 formatos)

| Tempo | Função | O que a pessoa pensa |
|---|---|---|
| 0–3 s | **Gancho** (skill `gancho`) | "É comigo." |
| 3–8 s | **Aposta**: mostra o que está em jogo, em reais, e a lógica sedutora ("parece ótimo porque…") | "Eu faria isso." |
| 8–20 s | **1º "só que…"**: a primeira complicação | "Opa." |
| 20–35 s | **2º "só que…"** e a **pegadinha** revelada com a conta na tela | "Eu não sabia disso." |
| 35–50 s | **Regra salvável** (até 3 itens ou um número de corte) + frase mandável | "Vou salvar / mandar." |
| fim | **Volta ao gancho**: a última fala responde a pergunta do gancho e termina na mesma tela da cena 1 (loop) | — |

No lista: cada item é um "só que…"; o item mais forte fica em 3º lugar (não em 1º, para a pessoa ficar), e a pegadinha é anunciada no gancho ("o 3º pega quase todo mundo").

## Recompras de atenção (obrigatórias)

- **A cada 6–10 s uma virada falada**: "só que", "mas olha o detalhe", "e piora", "agora a parte que ninguém conta". Nunca duas cenas seguidas só explicando.
- **Laço aberto visível**: a pergunta do gancho fica num canto da tela (ou um saldo/contador que muda) até ser respondida.
- **Prometa a recompensa cedo**: até 8 s, diga que tem uma regra/conta no fim ("e no fim eu te mostro como conferir em 10 segundos").
- **Fale com o que a pessoa acabou de fazer** (referência de 27/12/2026): depois do impacto ou da pegadinha, uma tela curta que aponta o comportamento dela ("Você esperou 8 segundos pra ver isso. Seu dinheiro espera 2 anos de carência."). Quebra o ritmo e prende. Uma vez por vídeo, no máximo, e ligada ao tema.
- **Lista de dores empilhada**: "Mas você…" e 2 ou 3 cartões entrando um a um ("não confere o FGC", "não lê a taxa", "resgata antes do prazo"). Cada cartão é um "só que…" curto e visual.
- **Corte o meio morto**: se uma cena pode sair sem a história quebrar, sai. Duração boa é a menor que conta a história inteira.

## Frases

- Uma ideia por cena, falada como conversa ("pra", "você"), até ~14 palavras.
- Número dito do jeito que se fala ("dez mil reais") e mostrado do jeito que se lê ("R$ 10 mil").
- Corte palavras de enchimento: "basicamente", "na verdade", "é importante lembrar", "vamos entender".
- Verbo de ação e consequência: "some", "trava", "volta", "come", "fica preso". Evite "impacta", "influencia", "pode afetar".

## Realismo e visual (para o roteiro pedir certo ao gerador)

- Cada cena descreve **o que a pessoa veria na vida real**: a notificação do banco, o extrato com a linha da taxa, a mensagem no WhatsApp, a tela do app com o saldo. Abstrato vira objeto (imposto = dinheiro saindo da pilha; risco = cadeado abrindo; prazo = ampulheta).
- Mesmo objeto atravessa cenas (mesmo `id`) e muda de estado: o saldo cai, o celular toca de novo, a pilha diminui. Isso conta a história sem fala.
- A personagem reage ao que acontece (susto, desconfiança, alívio) e muda de pose a cada cena.
- O que o gerador consegue fazer está no `EPISODIO.md` (seções 6 e 6b) e `EXPLICATIVO.md`. Se a cena pedir algo que ele não faz, simplifique a cena, não a história.

## Checagem final (antes de mandar pro Rafael)

1. Leia só as falas, em voz alta, cronometrando: tem trecho de mais de 10 s sem virada? Reescreva.
2. Tire o som e passe os quadros de 2 em 2 s: a história se entende pela tela?
3. A última fala responde exatamente a pergunta do gancho?
4. A regra salvável cabe num print?
