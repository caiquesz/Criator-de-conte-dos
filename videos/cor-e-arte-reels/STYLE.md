# Estilo de edição — Cor e Arte Artesanato (Reels)

**Referência que se segue à risca: INID, "Se eu estivesse montando a sala de jantar"** (escolha do cliente
em dezembro, depois de recusar a edição no estilo da loja de decoração com números gigantes).
Medido quadro a quadro (30 fps) e no áudio separado (demucs). O vídeo chega já cortado: nada aqui altera
tempo, só adiciona camadas por cima.

Pedidos do cliente que valem sempre, acima da referência:

- legenda **sempre branca**, **sem sombra nenhuma**, em **Poppins** com letras **bem estreitinhas, mas
  legíveis** (−0,06 em; a INID usa Montserrat espaçada, o cliente prefere Poppins);
- legenda **acima da cabeça** da Luana (a blusa listrada apaga a legenda embaixo) e, nos takes de produto,
  **no meio da tela**;
- **nunca texto no rosto** da Luana; título que cruza o corpo dela fica **atrás** dela (é o que a INID faz);
- **nunca escurecer** a imagem;
- datas **por extenso** ("Dia 7 de dezembro"), nunca "7/12";
- **sem logo**, **sem cards de B-roll**, **sem números gigantes**;
- a fala que vira título não se repete na legenda.

## Legenda

| | Valor | INID |
| --- | --- | --- |
| Bloco | frase curta, 2–4 palavras, até 26 letras, com vírgula e ponto | "Esses são os", "A primeira peça", "é um móvel multifuncional," |
| Entrada | **fade de 0,1 s** (3 quadros) | igual |
| Saída | corte seco quando entra a próxima | igual |
| Fonte | Poppins SemiBold 44 px, letras −0,06 em (INID: Montserrat SemiBold ~42 px, espaçada) | pedido do cliente |
| Posição | centralizada, **acima da cabeça**: altura fixa por plano, 40 px acima do topo da cabeça; nos takes sem a Luana (produtos), **no meio da tela** (y ≈ 960) | pedido do cliente (a INID põe no colo) |
| Cor | branca, sem sombra, sem caixa | igual |

`captions.place: "above"` faz isso sozinho com o rastreio da cabeça (`tools/facetrack.py`) e as janelas do
recorte: plano com a pessoa → acima da cabeça; plano sem a pessoa → meio da tela; trecho curto entre cortes
(transição de celular) mantém a altura do plano anterior.

## Gancho (0 a ~3,4 s)

- Serifada (Playfair Display, letras −0,05 em), alinhada à esquerda, a partir de x ≈ 70, em três tamanhos:
  - linha 1, reta, ~100 px: a frase principal ("Se eu estivesse" → "Dia 7 de dezembro");
  - linha 2, itálica, ~84 px, encostada na de cima ("Montando a" → "é dia de");
  - linha 3, reta e pequena, ~56 px ("Sala de jantar" → "Cor e Arte").
- **Letra a letra no ritmo da fala**: cada palavra é escrita enquanto é dita, e cada letra entra desfocada → nítida
  em 0,14 s (`enter: "type-sync"`).
- A linha 1 fica **na altura do topo da cabeça e passa por trás dela** (a pessoa recortada fica na frente).
- Uma palavra solta, reta e pequena (~60 px), ao lado do rosto, entra seca com um **clique**
  ("Hoje" → "ao vivo").
- Tudo some junto, em corte seco, quando a legenda começa.
- No fechamento, o mesmo desenho volta com a data e a hora ("Dia 7 de dezembro" / "às 18h").

## Tópicos

"1. Buffet", "3. Mesa", "3. Cristaleira": Playfair Display Italic ~96 px, aparecem **secos** com um
**clique** quando a palavra é dita e trocam secos pelo próximo. A legenda continua embaixo, sem a palavra do
tópico. Nos takes de produto o tópico fica **centralizado no meio da tela**, com a legenda logo abaixo.
Aqui: "1. Tapetes", "2. Cama posta", "3. Mesa posta", "4. Almofadas".
**Sem os cards de B-roll** que a INID põe embaixo (pedido do cliente).

## Cortes e transição

- A transição da INID é sempre o mesmo **estouro de luz**, medido quadro a quadro (cor média de cada quadro):
  9 quadros (0,3 s), vermelho → laranja → dourado → quase branco → dourado → laranja → volta.
  A imagem continua aparecendo por baixo (luz somada, `screen`); o corte cai no 7º quadro e o clique no 3º.
  `transitions: [{ "t": <corte>, "type": "inid" }]`.
- Na INID ele aparece em cada troca de enquadramento, a cada ~25–30 s. Aqui: na entrada do B-roll (17,6 s) e
  na virada do B-roll para "Tudo do artesanato" (24,3 s). Os demais cortes ficam secos.
- Sem zoom, chicote, flash ou whoosh: a INID não tem.
- Se o vídeo já chega com transições prontas (animação de celular), elas ficam livres.

## Som

- A INID tem só **cliques secos**: um em cada tópico, um na palavra solta do gancho e um em cada estouro de luz.
  A escrita letra a letra não faz som.
- Música de fundo baixinha (16 dB abaixo da voz) na INID: não colocamos; no Instagram ela é escolhida no app.
- O pico de cada efeito cai 1 frame depois da imagem. Mix final em −14 LUFS, pico −1 dBFS (`tools/finish.sh`).

## Medida certa

- Gancho no primeiro segundo; tópicos quando a fala enumera; data e hora no fechamento. Mais nada.
- Sem logo.
