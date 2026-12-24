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
- A **segunda versão** (2 a 3 blocos somados por tela, sans de 140 px, clique + whoosh e saltos de zoom de até
  1,25×) ficou com **coisa demais**, e o cliente **não quer o quadro cortado: sem zoom nenhum**.
- O ponto certo, daí em diante:
  - **um bloco por vez**, sempre no desenho do "cantinhos" (Poppins Light 72 px em cima, palavra-chave grande no
    meio, o resto embaixo à direita), trocando pelo próximo bloco a cada frase;
  - **nenhum bloco pequeno sozinho**: a frase curta ganha a palavra-chave bem grande (ex.: "apenas" + R$ pequeno
    + **35** com 560 px);
  - em vídeo só de produto, **tudo em blocos**, sem trecho só de legenda;
  - **sem zoom** (nem salto, nem aproximação lenta): o quadro do cliente fica inteiro;
  - **clique em toda palavra-chave serifada**; sem whoosh (ia junto com o zoom).

## Proporção do bloco (almofadas v5, 17/12)

O cliente achou a v4 "esparramada" e desproporcional em três pontos. Regras daí em diante:

- **Bloco compacto**: nenhuma linha fina mais larga que a palavra-chave. A frase longa quebra em 2–3 linhas finas
  curtas empilhadas, e não numa linha comprida (ex.: "daquelas peças / que parecem / muito mais / **caras** /
  do que realmente são", coluna de ~540 px).
- **Nada de palavra pequena solta ao lado da serifada** ("muito mais" minúsculo colado em "caras" ficou feio): ela
  vira uma linha própria logo acima.
- Duas linhas finas seguidas não se sobrepõem (`gap` ≥ +6); a serifada encosta na fina (−22 a −30).
- **Lista falada** ("no sofá, na cama, naquela poltrona, ou até nas cadeiras"): **cada item na própria tela**, todos
  com o mesmo tamanho de palavra-chave, trocando no instante em que é falado. Juntar a lista na mesma tela ficou
  "horrível"; destacar só um item também não serve.
- **Preço**: "apenas" vai **embaixo** do valor, centralizado e encostado ("R$35,00" / "apenas"), não em cima e longe.
- Números na serifada com algarismos alinhados (`lining-nums`), para nada descer abaixo da linha.

## Posição: centralizado ou no fundo mais escuro

- **Centralizado** (`"center": true` no plano): todo bloco no meio da largura e no meio da área visível do Reels
  (y ≈ 830). Escolha do cliente no **beira cama** (tecido xadrez colorido, fundo médio: o branco aparece).
  **Todos no mesmo ponto do meio**: bloco que encostaria nos botões diminui (até ~80%) em vez de subir; só sobe se
  nem assim couber.
- **No fundo mais escuro** (padrão do `place_blocks.py`): para produto muito claro (almofadas de tecido cru), onde
  o meio da tela é quase branco e apaga as palavras finas. Medir antes: brilho médio do fundo no centro acima de
  ~170 (0–255) pede o fundo mais escuro, ou sombra mais forte.

## Encaixe das linhas (beira cama, 17/12)

O cliente achou o preço desproporcional ("que com" lá em cima, "R$45" lá embaixo, não encaixava) e pediu que tudo
encaixe direitinho, cada coisa no seu espaço, com menos espaçamento.

- **Entre uma linha e outra do bloco: exatamente 10 px de tinta a tinta**, medidos coluna a coluna no navegador
  (`node tools/fit_lines.mjs edits/<video>.json --fix`). A caixa da Cormorant grande tem um vão em cima (espaço do
  acento), então medir pela caixa deixava buraco; medir pela tinta deixa a haste da itálica subir entre as letras
  da linha de cima, como no "cantinhos", mas nada encosta (acento, cedilha, "p", "q" contam).
- **Preço proporcional**: o número a 290 px (não 470) e "R$" / ",00" a 110 px, com a sans do bloco a 64 px; "que
  com" logo em cima e "apenas" logo embaixo, centralizado no valor, os dois a 10 px da tinta do número.
- Ordem: `build.mjs` → `fit_lines.mjs --fix` → `build.mjs` → `place_blocks.py` → `build.mjs` → `fit_lines.mjs`
  (conferir; se o bloco diminuiu para caber, repetir) → `safe_check.mjs`.

### Cena clara e estampada (tapete Carrara, 24/12)

Sala toda branca e tapete de estampa miúda preto/branco: o centro mede ~168 e o lugar mais escuro ~149, e a estampa
apaga a letra fina mesmo onde é escura. Nesse caso: `texturePenalty: 0.8` (o `place_blocks.py` soma a textura ao
brilho e prefere fundo mais liso) e sombra um pouco mais forte, ainda macia e sem contorno:
`0 1px 3px rgba(0,0,0,.4), 0 0 10px rgba(0,0,0,.3), 0 2px 26px rgba(0,0,0,.42)`.

- A **primeira versão** do Carrara (cada bloco num canto diferente, no ponto mais escuro de cada cena, palavra-chave
  a ~66% da largura, Poppins Light) foi recusada: **"muito simples, confuso"**. O texto pulando de lugar confunde em
  vídeo só de produto, e a palavra-chave pequena deixa o texto fraco. Daí em diante, em vídeo só de produto:
  - **todos os blocos no mesmo lugar, centralizados** (`center: true`), como no beira cama;
  - **palavra-chave grande**, ~78% da largura (`keyWidth: 0.78`, até `keyMax: 300` px), como na referência;
  - em cena clara, a sans do bloco em **Poppins Regular (400)** a 72 px (`blockSansWeight: 400`), um degrau acima da
    Light, para não sumir no branco;
  - bloco centralizado que encostaria nos botões sobe até ~100 px (não se nota) antes de diminuir.

## No máximo duas linhas por bloco (24/12)

Regra do cliente, vale para todo vídeo: **cada bloco tem no máximo 2 linhas** — em cima as palavras finas, embaixo a
palavra-chave grande (pode levar uma palavra fina do lado, na mesma linha: "praticamente **tudo**", "**pesar** no
ambiente", "**1,5** por **2 m**"). Frase mais longa vira **dois blocos seguidos** ("um dos modelos mais /
**procurados**" e depois "da / **Cor e Arte**"). O desenho de três andares do "cantinhos" não é mais usado.

## Tudo no meio, poucos destaques (24/12)

Pedido do cliente no Carrara: "centralize todas as falas no meio da tela, estão lateralizadas; muitas palavras
destacadas; quero tudo no meio bonitinho". Daí em diante:

- **Cada linha centralizada** (`"align": "center"` em toda linha), nada alinhado à esquerda ou à direita.
- **Bloco no meio da tela de verdade**: `"centerY": 960` e `"centerLift": 0` (não sobe para fugir dos botões).
  Como no meio da tela o bloco passa da altura dos botões do Reels, **nenhuma linha passa de ~650 px** de largura
  (Poppins Regular 72 px ≈ 21 letras): linha mais longa quebra em duas, e frase que não cabe em duas linhas vira
  dois blocos. Assim todos os blocos ficam do mesmo tamanho.
- **Destaque na medida certa**: com destaque em todo bloco o cliente achou "muitas palavras destacadas"; com só 3
  (nome, medida, site) achou "muito sem destaque, muito parado". O ponto: **um destaque a cada dois blocos, mais
  ou menos** (Carrara: 10 palavras em 18 blocos — bonito, tudo, encontrar, Carrara, procurados, combinar,
  decoração, 1,5 por 2 m, site), sempre na palavra que vende.
- **Movimento no texto, não no vídeo** (`blockEnter: "rise"`, `blockExit: "blur"`): a palavra fina sobe ~⅓ do
  tamanho saindo do desfoque (0,34 s); a palavra grande cresce de 1,14× até o lugar saindo do desfoque (0,42 s);
  o bloco sai subindo 14 px e desfocando em 0,16 s. Sem zoom.
- O clique acompanha os destaques.

### Estampa geométrica miúda (Cairo)

Texto branco centralizado sobre tapete dobrado de estampa preta/vermelha em fundo branco some. Sem escurecer o vídeo:
só nesses blocos, sombra um pouco mais forte (campo `shadow` do bloco:
`0 1px 3px rgba(0,0,0,0.55), 0 0 14px rgba(0,0,0,0.45), 0 2px 32px rgba(0,0,0,0.55)`). O resto do vídeo fica com a
sombra discreta de sempre.

## Margens do Instagram (área segura)

Pedido do cliente: **nenhuma letra pode ficar cortada ou embaixo da interface do Reels**. Todo texto fica dentro de:

| | px em 1080×1920 | O que tem ali |
| --- | --- | --- |
| esquerda | ≥ 70 | borda da tela |
| direita | ≤ 1010 | borda da tela |
| topo | ≥ 220 | "Reels", câmera, nome |
| base | ≤ 1440 | nome do perfil, legenda do post, áudio |
| canto dos botões | nada à direita de 900 abaixo de 1000 | curtir, comentar, compartilhar, salvar |

`tools/place_blocks.py` já posiciona dentro dessa área e longe de qualquer rosto (`assets/faces/<nome>.json`, de `tools/faces.py`). Depois de gerar, `node tools/safe_check.mjs edits/<video>.json
--fix` desenha cada bloco no navegador com as fontes de verdade, mede onde os pixels brancos terminam (a itálica passa
da caixa da letra: o "f" de "sofá" desce e o de "favoritas" passa para a esquerda) e empurra o bloco que passou.

## Preço

Sempre **"R$35,00"** (assim, junto e com centavos; pedido do cliente). No bloco: "R$" e ",00" em Cormorant
pequenos (110 px) e o número (290 px), colados (`join` nos tokens); proporção e encaixe na seção acima.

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
- **Saída**: o bloco **some seco** quando entra o próximo (na referência, no corte ou no salto de zoom). Não tem
  animação de saída.
- **Legenda corrida**: cada palavra aparece **seca** (sem fade) no instante em que é dita. A posição final da
  linha é calculada antes (centralizada), então as palavras não empurram a linha. No máximo 2 linhas, ~26
  letras por linha. Zera no fim da frase e continua atravessando cortes se a frase continua.

## Câmera e cortes

- **Não usamos zoom** (pedido do cliente: o quadro não pode ser cortado). Na referência, para consulta, há salto
  de zoom a cada bloco novo, medido pelo tamanho do rosto:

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

- Os cortes entre takes da referência são todos **secos**. No nosso caso, as transições que o cliente já põe
  ficam como estão.
- **Final**: fade para preto em 0,4 s (imagem e som juntos).

## Som

- **Clique seco** na entrada de **toda** palavra-chave serifada (na referência, só nas 4 do gancho; o cliente pediu
  mais efeito sonoro).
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
