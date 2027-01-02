# Banco de imagens do Steady (mascote da Steady Money)

Personagem: bonequinho de palito, cabeça redonda branca, 3 fios de cabelo, sobrancelhas grossas,
óculos redondos finos, camiseta azul-marinho #1B2A41 (até a cintura), bermuda cinza-médio #8A8F96,
mãos brancas de cartoon, pés ovais pretos. Gerado pelo Vini no Gemini, fundo verde chroma #00FF00 (1024x1024).
Prompts completos: doc "Piloto de vídeo animado — Steady Money", aba "Banco de imagens".

## Onde paramos (03/11/2026)

Aprovadas: P01 (frente = referência principal), P03 pensativo, P04 confuso, P05 assustado, P08 apontando,
P12 lendo papel, P13 carteira vazia (com mariposa), P19 recibo comprido (pés grandes e manga longa, aceitável);
O01 moeda, O02 pilha de moedas, O03 nota, O06 cofrinho, O07/O08/O09 envelopes (casa/cadeado/estrela),
O11 sacola, O12 calendário. P19 refeita em 05/11 com pés menores (a anterior ficou em P19-v1.png).

Pendentes (o Vini estourou o limite do Gemini e vai terminar quando liberar):
- P18 relaxado na poltrona: versão de 05/11 salva (aceitável; bermuda virou 'tubos' na perna cruzada e apareceu uma orelha; o Vini pode refazer).
- Depois: montar o vídeo piloto ("Por que seu salário some antes do fim do mês"), 12 cenas, legenda palavra por palavra + trilha padrão; narração ainda não definida (versão só legenda é o plano B).

Notas técnicas: recorte por chroma (verdor g-max(r,b)); limpar manchas claras no topo de P12/O09;
poeira da P13 e folha da maçã da O11 ficam semitransparentes (animar poeira à parte).
Vistas 2-4 (3/4, perfil, costas) foram abandonadas: o Gemini não gira bem o boneco.

## Simulação (03/11/2026)
`tools/steady.py assets/steady/piloto.json` gera o piloto (47s, só legenda + trilha padrão). O Vini aprovou o estilo ("ficou ótimo").
Próximos passos: ele termina P18/P10 (e o ajuste da P19), depois decidir a narração.

## Narração (decidido pelo Vini em 03/11/2026)
Quando ele mandar as poses restantes (P18, P10 e o ajuste da P19): montar o piloto em 2 versões para comparar,
(a) só legenda + trilha padrão e (b) com voz de IA (ex.: ElevenLabs; ele precisa passar a chave de API).
Se usar voz de IA, marcar o vídeo como conteúdo de IA no TikTok (isAigc).

## Poses completas (05/11/2026)
P10 joinha (cena 9, calendário) e P18 poltrona (cena 10) entraram no piloto. Versão (a) do piloto (só legenda + trilha) gerada e enviada ao Vini. Versão (b) com voz de IA aguarda a chave de API.

## Vídeos diários com o Steady (decidido pelo Vini em 05/11/2026)
Intercalar no TikTok, para testar: um dia o formato atual (slides enxutos + cena de IA), no outro um vídeo com o Steady.
Só começa quando o `steady_video.py` virar gerador genérico (biblioteca de cenas lida do spec do dia), o que ainda está por fazer.
Poses/objetos extras para variar: P07, P09, P11 (semblante suave), P14, P16 e O13, todos recebidos em 05/11. Próximo passo: gerador genérico.

P16 placa: a placa está inclinada ~3,6° no sentido horário. Centro real (381, 494), bordas x 198–565, topo/base com inclinação 0,063, na imagem 1024x1024.
**Regra (pedida pelo Vini em 05/11/2026): texto escrito em placa, papel ou qualquer superfície tem que ficar centrado na superfície e com a MESMA inclinação dela** (nunca reto em 90° se o papel está torto). Medir as bordas antes, girar o texto junto e conferir o quadro com Read.

## Gerador genérico (05/11/2026)
`tools/steady.py` lê um roteiro `steady.json` (guia em `README-roteiro.md`). O piloto virou `piloto.json`. Teste: `posts/_teste-steady-5-perguntas/` enviado ao Vini para aprovar. Quando aprovado, mudar o status no CLAUDE.md para ATIVO.

## Ativado (06/11/2026)
O Vini aprovou o vídeo de teste. Intercalação ATIVA no CLAUDE.md. Próximo passo: narração com ElevenLabs (Starter) quando ele mandar a chave e liberar api.elevenlabs.io.

## Poses novas P20–P37 (10/12/2026)
O Vini gerou no Gemini as 18 poses do PROMPTS-NOVOS.md; todas recortadas, conferidas e listadas no README-roteiro.md.
Ajustes: P22 e P30 sem os tracinhos de movimento (falhavam no recorte; originais em -v1), P24 lente sem verde (original P24-v1), P33 pontas da corda esmaecidas (original P33-v1). P35 aceita `placa` (SURFACES no steady.py).
Prompts atualizados para não usar verde nos desenhos. Próximo: objetos O14–O31.

## Imagens coringa P38–P47, O28, O30–O32 (02/01/2027)
O Vini gerou no Gemini gratuito (iPad) as 14 primeiras da lista de coringas (imagens que servem em qualquer tema; lista completa com prompts em /mnt/project-files/imagens-steady/lista-imagens-novas.md do projeto). Todas conferidas no recorte e listadas no README-roteiro.md.
Ajuste: O31 (balança) tinha o fio central do prato esquerdo curto; igualado ao do direito.
As poses P38–P47 têm cabeça, corpo e pernas no mesmo enquadramento (1024x1024 original, sem recortar): dá pra trocar de pose sem o boneco pular.
Faltam da lista: P48 saco de dinheiro, O33 ratoeira, O34 porcentagem, O35 banco, O36 torta, O37 escada de moedas, O38 nota dormindo, O39 alvo, O40 guarda-chuva, O41 chave, O42 documento com carimbo (e P43b opcional, segunda pose da caminhada).
P43b (passo com pernas trocadas) e P43c (meio do passo, pernas juntas) recebidos em 02/01/2027: com a P43 formam o ciclo de caminhada P43, P43c, P43b, P43c (teste em /mnt/project-files/imagens-steady/teste-steady-andando.mp4 do projeto). Recortar as 3 com o MESMO retângulo (união dos contornos), senão o boneco pula.
Lote de coringas 15–22 recebido em 02/01/2027: P48 (saco abraçado na frente; a versão com o saco nas costas foi descartada), O33–O39. O38: bolhas e fitinhas de sono saíam esverdeadas no recorte; foram removidas (animar o sono à parte). Faltam O40 guarda-chuva, O41 chave, O42 documento com carimbo.
