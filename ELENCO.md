# ELENCO da Steady Money — bíblia visual

**Status (19/12/2026): OPÇÃO A APROVADA pelo Vini ("Steady e o Atalho"), aguardando as imagens do Atalho e da Lupa** (o Vini gera no Gemini com os prompts do fim deste arquivo e sobe em `assets/elenco/atalho/` e `assets/elenco/lupa/`). Enquanto as imagens não existirem nessas pastas, os episódios usam só o Steady (`assets/steady/`) e representam o antagonista pela "voz da tentação" (`celular`, `balao` vermelho). Assim que existirem, use o Atalho como antagonista recorrente e a Lupa no momento da pegadinha. Depois da escolha, este arquivo vira a bíblia: nada de mudar rosto, roupa, proporção, paleta ou cenário-base sem avisar o Vini.

Critérios: reconhecível em miniatura; fácil de manter consistente no Gemini (fundo verde chroma #00FF00, 1024x1024, mesma pose-base); expressa medo, ganância, dúvida e alívio; sério sem virar desenho infantil; diferente de notas personificadas, Henrique/Ricaço, Guará/Urubu e avó anti-golpe; aguenta série longa. Tudo na paleta da marca (creme #FBF9F4, azul-marinho #1B2A41, dourado #9C7A3C) com um acento por antagonista.

---

## Opção A — "Steady e o Atalho" (APROVADA em 19/12/2026)

- **Protagonista / investidor comum: Steady.** O bonequinho de palito que já existe. Quase cai na pegadinha, desconfia, faz a conta. É o espectador na tela.
- **Antagonista recorrente: Atalho.** Vendedor de terno mostarda/dourado-escuro (#B8892E) largo demais, gravata vermelha (#B5473A), sorriso enorme com um dente dourado, maleta que se abre mostrando "%" brilhando. Sempre oferece um atalho: taxa alta, isenção "imperdível", robô que paga 1% ao dia, "resgata e transfere pra conta segura". Fala com lógica sedutora, nunca grita.
- **Secundária: Lupa.** Uma lupa dourada com olhinhos (objeto, não pessoa), que aparece no momento da pegadinha e "amplia a letra miúda". É o objeto que representa a pegadinha em todo episódio.
- **Cenário fixo:** papel creme com pontinhos (o fundo atual) + uma "rua" simples com a calçada do Atalho e a casa do Steady quando a história pedir.
- **Animação:** a do gerador atual (personagens recortados entrando, respirando, tremendo, pulando; dinheiro voando).
- **Voz e ritmo:** narrador (voz Lucas) conta; o Atalho só fala por balão vermelho curto.
- **Bordão:** "Antes do atalho, a conta." (fecha a regra prática)
- **Conta na tela:** barras, cards e o dinheiro saindo da mão do Steady para a maleta do Atalho (ou voltando).
- **Custo de produção:** o Vini gera ~10 poses do Atalho + 3 da Lupa no Gemini (prompts abaixo). Dá pra começar em 1 dia.

## Opção B — "Cota e a Taxinha"

- **Protagonista: Cota.** Investidora de cabelo preso, moletom azul-marinho com uma barrinha dourada no peito, caderninho na mão. Organizada, curiosa, às vezes impaciente.
- **Antagonista: Taxinha.** Criaturinha verde-oliva do tamanho de uma moeda, dentuça, que **morde pedaços do rendimento** (taxa de administração, IR, come-cotas, spread). Quanto mais tempo passa, mais ela engorda. É a metáfora visual do custo invisível.
- **Secundário: Seu Juro.** Vizinho aposentado de suspensório, que já errou de tudo e conta como foi (episódios de consequência).
- **Cenário:** a cozinha/mesa da Cota, com o cofre dela sobre a mesa.
- **Bordão:** "Quem tá comendo teu rendimento?"
- **Conta na tela:** o número cresce e a Taxinha arranca mordidas visíveis dele; barras "com Taxinha x sem Taxinha".
- **Força:** imposto e taxa viram imagem na hora. **Risco:** tom mais infantil; exige elenco 100% novo (~25 poses).

## Opção C — "Inspetora Prazo — Casos da Steady Money"

- **Protagonista: Inspetora Prazo.** Detetive de sobretudo azul-marinho, chapéu e lupa dourada, sempre calma. Cada episódio é um caso: "Caso nº 7: os 120% do CDI".
- **Antagonista: O Mágico.** Ilusionista de cartola que faz a taxa "aparecer" grande e o risco "sumir" (promessas, golpes, pirâmides). Some com fumaça quando a conta aparece.
- **Secundário: o cliente do caso.** O Steady faz o papel da vítima/cliente da semana (aproveita as poses existentes).
- **Cenário:** escritório de detetive com quadro de pistas (fotos, setas vermelhas).
- **Bordão:** "Caso resolvido: faz a conta."
- **Conta na tela:** pistas presas no quadro viram números; carimbo "CASO RESOLVIDO" no fim.
- **Força:** mistério no 1º segundo (mecanismo do @financasnoesquema), série natural. **Risco:** cenário mais pesado para gerar com consistência; ~20 poses novas.

---

## Prompts para o Gemini (Opção A — Atalho e Lupa)

Regras para todas as imagens: fundo verde chroma puro #00FF00 liso, 1024x1024, personagem inteiro centralizado, sem sombra no chão, sem texto, traço de cartoon limpo e contorno preto, mesmo estilo do Steady (mande a imagem `assets/steady/P01.png` junto como referência de estilo em toda geração). Gere primeiro a pose-base A01 e use-a como referência de personagem nas demais.

Base do personagem (repita no início de cada prompt):
"Personagem de cartoon 2D, estilo traço limpo igual à imagem de referência: vendedor adulto magro de palito, cabeça redonda branca, cabelo penteado para trás com gel e um topete brilhante, sobrancelhas finas arqueadas, sorriso largo com um dente dourado, terno mostarda/dourado escuro (#B8892E) largo demais com ombreiras, gravata vermelha (#B5473A), sapatos pretos bicudos, segurando uma maleta marrom. Fundo verde chroma puro #00FF00, sem texto, corpo inteiro, 1024x1024."

| Arquivo | Pose |
|---|---|
| A01 | de frente, sorriso confiante, maleta numa mão (pose-base) |
| A02 | abrindo a maleta, com um símbolo de porcentagem dourado brilhando lá dentro |
| A03 | piscando e apontando com o dedo para a direita, convidativo |
| A04 | esfregando as mãos, ganancioso |
| A05 | falando ao telefone com voz doce, mão na cintura |
| A06 | estendendo a mão aberta, como quem pede algo |
| A07 | segurando um leque de notas de dinheiro, sorrindo |
| A08 | flagrado: suando, sorriso amarelo, puxando a gola |
| A09 | correndo para a esquerda, segurando a maleta e o chapéu |
| A10 | de braços cruzados, irritado, olhando de lado |

Lupa (objeto com olhos): "Lupa de cartoon com aro dourado (#9C7A3C) e cabo azul-marinho (#1B2A41), com dois olhinhos expressivos desenhados no aro, mesmo traço da referência, fundo verde chroma #00FF00, sem texto, 1024x1024."
| L01 | lupa de frente, olhar curioso |
| L02 | lupa inclinada, olhos arregalados (achou a pegadinha) |
| L03 | lupa piscando, satisfeita |

Salvar em `assets/elenco/atalho/A01.png … A10.png` e `assets/elenco/lupa/L01.png … L03.png`. Uso no roteiro: `{"tipo": "personagem", "quem": "atalho", "pose": "A02", "x": 800, "virar": true}`.
