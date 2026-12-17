# Estilo de edição — Cor e Arte Artesanato (Reels)

**Referência atual (desde 17/12/2026): o Reels da Dani Fernandes no Mercatto da Casa** (32,6 s, enviado pelo
cliente para "estudar muito" e usar daqui em diante). Medido quadro a quadro a 30 fps, com rastreio de rosto
(zoom), transcrição por palavra (tempo de cada texto contra a fala) e áudio separado (efeitos e música).
O estilo anterior (INID) está em [estilos/inid.md](estilos/inid.md).

O vídeo chega já cortado: nada aqui altera tempo, só adiciona camadas por cima.

## Pedidos do cliente (valem acima da referência)

- Serifada: **Cormorant Garamond Italic 400** (o cliente não gosta da Playfair Display, que é a da referência).
- Sans: **Poppins**, letras **bem juntinhas, mas legíveis**.
- Texto **sempre branco**. Na legenda pequena, **sombra bem discreta** (pedido de dezembro, para fundo claro).
- **Nunca texto no rosto.** Os blocos grandes passam na frente do tronco, como na referência, nunca na cara.
- Datas por extenso. Sem logo. Sem cards de B-roll.
- **As transições entre takes são as do cliente.** Não pomos transição nossa.

## O que o cliente aprovou e o que recusou (almofadas, 17/12)

- **Aprovou** a tela "para deixar vários / **cantinhos** / da sua casa": Poppins Light 72 px em cima à esquerda,
  a serifada grande no meio, o resto alinhado à direita embaixo, linhas encostando. É o modelo de todo bloco.
- **Recusou** a primeira versão por ficar **vazia**: um bloco curto sozinho na tela ("apenas R$ 35") e um trecho
  longo só com a legenda pequena. Também faltou **efeito sonoro** e **movimento**.
- Daí em diante:
  - **a tela nunca fica com um bloco pequeno sozinho**. Cada tela soma 2 a 3 blocos em zigue-zague (em cima,
    meio, embaixo), como a referência faz em "o que falta / na sua casa pode ser / identidade apenas";
  - **contraste de tamanhos dentro da sans**: uma palavra grande (Poppins Light 140 px: "olha", "todas essas",
    "nova cara") ao lado de palavras pequenas (55–72 px) na mesma linha ou na de baixo;
  - em vídeo só de produto, **tudo em blocos**, sem trecho só de legenda;
  - **clique em toda palavra-chave serifada** e **whoosh em todo salto de zoom** (o cliente gosta de clique e
    whoosh; a referência é mais seca, mas o pedido vale mais);
  - saltos de zoom de 1,0 ↔ 1,18–1,25 a cada tela nova. Para o zoom não borrar, a fonte do vídeo é preparada em
    1440×2560.

## As duas camadas de texto

A referência tem só duas coisas escritas na tela:

1. **Blocos**: a frase dita vira uma composição tipográfica grande, com uma palavra-chave em serifada itálica
   enorme e as outras palavras em Poppins fina, encaixadas em volta dela.
2. **Legenda corrida**: uma linha pequena e fina embaixo, que vai ganhando palavra por palavra. Aparece nos
   takes de produto (B-roll) e nos trechos falados que não viraram bloco.

Nunca aparecem as duas com a mesma fala ao mesmo tempo. A referência repete uma vez ("e aromatização"), mas a
regra do cliente é não repetir.

## Fontes e tamanhos (em 1080×1920)

Os tamanhos foram calculados pela largura medida na referência e convertidos para as nossas fontes.

| Papel | Fonte | Tamanho | Letras | Exemplos da referência |
| --- | --- | --- | --- | --- |
| Palavra-chave | Cormorant Garamond Italic 400 | 250–280 px; palavra longa 185–210 px. A palavra ocupa **60–83% da largura** do quadro | −0,02 em | Muitas, decoração, identidade, fixação, ambiente, cheirinho |
| Sans grande | Poppins Light (300) | 130–150 px | −0,06 a −0,07 em | "vezes o que", "não é", "Uma", "Dani Fernandes" |
| Sans média | Poppins Light | 85–105 px | −0,06 em | "o que falta", "na sua casa pode ser", "que está chegando" |
| Sans pequena | Poppins Light | 65–80 px | −0,06 em | "das marcas", "faz parte", "qualquer", "por esse", "falta" |
| Sans mínima | Poppins Light | ~50 px | −0,06 em | "e projeção", "com", "é" |
| Legenda corrida | Poppins Light | ~52 px | −0,06 em | "o cheiro também cria memória" |

- A Poppins da referência fica entre ExtraLight (200) e Light (300). Usamos Light, por legibilidade.
- **O espaço entre as palavras é quase nenhum** ("vezes oque", "ocheiro também"): `word-spacing` ≈ −0,15 em.
- As linhas de um bloco **se encostam ou se sobrepõem**: a sans encosta na linha de base da serifada, e os
  acentos e hastes chegam a cruzar a linha de cima.
- Branco puro, sem caixa e sem contorno. Os blocos grandes não têm sombra.

## Anatomia do bloco

- **Uma palavra-chave por frase**, em serifada. É o substantivo ou adjetivo que carrega a ideia (decoração,
  identidade, aromatização, fragrâncias, fixação, ambiente, cheirinho, encantar).
- **As outras palavras da frase** ficam em sans, encaixadas nos cantos da palavra-chave:
  - em cima à esquerda: "e" / aromatização, "com" / fragrâncias, "que marca" / ambiente, "não é" / decoração;
  - em cima à direita: "falta" sobre Muitas, "com" sobre fixação;
  - embaixo à direita: "apenas" sob identidade, "autorais", "e projeção", "qualquer", "vocês";
  - embaixo à esquerda: "vezes o que" sob Muitas, "faz parte", "por esse", "para".
- **A ordem na tela não precisa seguir a fala.** "Qualquer ambiente" vira **ambiente** grande com "qualquer"
  pequeno embaixo; "por esse cheirinho" vira **cheirinho** com "por esse" embaixo.
- Frase sem palavra-chave fica só em sans, com duas linhas de tamanhos diferentes:
  "Uma" grande / "das marcas" pequeno, "que está" / "chegando", "no" / "Mercatto da casa".
- Nome próprio fica em sans grande, numa linha só ("Dani Fernandes").

## Onde o bloco fica

- O bloco com serifada fica **no meio do quadro, na altura do tronco** (de 47% a 65% da altura), atravessando
  o corpo dela **por cima** (a referência não recorta a pessoa). Nunca na altura do rosto.
- Os blocos só em sans ocupam os **espaços livres**: em cima, acima da cabeça (15% a 30% da altura), e nas
  laterais.
- Quando uma tomada tem várias frases, os blocos se **somam** na tela, em zigue-zague: em cima à esquerda, no
  meio à direita, embaixo à esquerda ("Uma das marcas / que está chegando / no Mercatto da casa").
- A margem lateral fica em ~8–12% da largura. A serifada grande pode ir até ~2% da borda.

## Animação

- **Entrada**: cada palavra aparece **quando é dita**, com um **fade linear de 5 a 6 quadros (0,17–0,2 s)**,
  sem movimento, sem desfoque e sem escala. O fade começa ~0,05 s antes da palavra.
- Dentro do bloco, as palavras entram na **ordem da fala**, cada uma já no seu lugar final.
- **Saída**: o texto da tela **some todo junto, seco, no corte ou no salto de zoom seguinte**. Não tem animação
  de saída.
- **Legenda corrida**: cada palavra aparece **seca** (sem fade) no instante em que é dita. A posição final da
  linha é calculada antes (centralizada), então as palavras não empurram a linha. No máximo 2 linhas, ~26
  letras por linha. Zera no fim da frase e continua atravessando cortes se a frase continua.

## Câmera e cortes

- **Salto de zoom a cada bloco novo** nos trechos falados: o quadro aproxima ou afasta, seco, sempre junto com a
  troca de bloco. Medido na referência pelo tamanho do rosto:

  | Tempo | Zoom |
  | --- | --- |
  | 1,27 s | 0,94× |
  | 2,53 s | 1,33× |
  | 5,37 s | 1,05× |
  | 20,27 s | 1,39× |
  | 21,33 s | 0,95× |
  | 23,33 s | 1,10× |
  | 25,27 s | 0,81× |
  | 25,83 s | 1,17× |
  | 27,37 s | 0,77× |
  | 29,87 s | 0,89× |

  O padrão é alternar entre aproximar e afastar.
- Os cortes entre takes da referência são todos **secos**. No nosso caso, as transições que o cliente já põe
  ficam como estão.
- **Final**: fade para preto em 0,4 s (imagem e som juntos).

## Som

- **Clique seco** na entrada da palavra-chave serifada, só no gancho (primeiros ~7 s): 4 cliques, em Muitas,
  decoração, identidade e aromatização. Depois disso a referência não tem mais efeito.
- Sem whoosh.
- Música de fundo suave, com batida a cada 0,75 s, 15 dB abaixo da voz (voz −14 LUFS, música −29 LUFS). Não
  colocamos música: o cliente escolhe no Instagram.

## Como aplicar (ferramentas)

- `edits/<video>.json` → `blocks[]`: cada bloco tem `from`/`to` (as palavras saem da legenda), `end` (o corte ou o
  salto de zoom seguinte) e `lines[]` com `tokens` (`w` palavra, `t` texto, `s`: `key` serifada, `xl`/`l`/`m`/`s`
  Poppins Light de 140/95/72/50 px; `click` põe o clique do gancho). `gap` negativo encosta as linhas; `align` e
  `indent` encaixam a sans nos cantos da serifada.
- `python tools/place_blocks.py edits/<video>.json` mede cada bloco com as fontes de verdade, dá à palavra-chave o
  tamanho que ocupa ~72% da largura (até 270 px) e põe o bloco onde o fundo é mais escuro naquele trecho (o
  texto é branco). Com `captions.autoY` também escolhe a altura da legenda corrida em cada trecho entre cortes.
- `captions.mode: "run"` é a legenda corrida (palavra a palavra, seca; `plain` deixa em minúsculas e sem
  pontuação, como na referência). `zooms[]` são os saltos de zoom; `fadeOut: 0.4` é o fade para preto do fim.
- Em fundo claro (almofadas, tecido cru), sombra bem discreta também nos blocos (`blockShadow`), a mesma ideia
  da sombra da legenda que o cliente aprovou.

## Partitura da referência (para consulta)

| Tempo | O que se ouve | O que se vê |
| --- | --- | --- |
| 0,0–1,27 | Muitas vezes o que falta | **Muitas** (meio, sobre o corpo) · "vezes o que" embaixo · "falta" em cima à direita. Clique |
| 1,27–2,53 | não é decoração | zoom 0,94× · "não é" + **decoração** acima da cabeça. Clique |
| 2,53–5,37 | O que falta na sua casa pode ser apenas identidade | zoom 1,33× · "o que / falta" em cima à esquerda · "na sua casa / pode ser" em cima à direita · **identidade** + "apenas" no tronco. Clique |
| 5,37–7,27 | E a aromatização faz parte disso | "e" + **aromatização** + "faz parte" + "disso" no tronco. Clique |
| 7,27–17,37 | o cheiro também cria memória… | B-roll da loja: só a legenda corrida |
| 17,37–20,27 | Por isso, uma das marcas que está chegando no mercado da casa | legenda "por isso" · blocos só em sans em zigue-zague |
| 20,27–21,33 | é Dani Fernandes | zoom 1,39× · "é" + "Dani Fernandes" acima da cabeça (a referência escreveu "fernades": erro dela) |
| 21,33–23,33 | Uma marca com fragrâncias autorais | "uma / marca" em cima à esquerda · "com" + **fragrâncias** + "autorais" no tronco |
| 23,33–25,27 | com fixação e projeção | "com" + **fixação** + "e projeção" |
| 25,27–27,37 | daquelas que marcam qualquer ambiente | legenda "daquelas" · "que marca" + **ambiente** + "qualquer" |
| 27,37–29,87 | Eu já estou apaixonada por esse cheirinho | legenda "eu já estou apaixonada" · **cheirinho** + "por esse" |
| 29,87–32,0 | E doida pra encantar vocês | "é doida" + **encantar** + "para" + "vocês" · fade para preto |

## Medida certa

- O gancho já começa com o primeiro bloco no quadro 1.
- Mais ou menos **uma frase por bloco**, e um bloco a cada 1,5–3 s nos trechos falados.
- Nos takes de produto, só a legenda corrida.
- Sem logo.
