# Estilo INID (live de 7 de dezembro) — arquivado em 17/12/2026; o estilo atual está em ../STYLE.md

**Referência que se segue à risca: INID, "Se eu estivesse montando a sala de jantar"** (escolha do cliente
em dezembro, depois de recusar a edição no estilo da loja de decoração com números gigantes).
Medido quadro a quadro (30 fps) e no áudio separado (demucs). O vídeo chega já cortado: nada aqui altera
tempo, só adiciona camadas por cima.

Pedidos do cliente que valem sempre, acima da referência:

- legenda **sempre branca**, em **Poppins** com letras **bem estreitinhas, mas legíveis** (−0,06 em; a INID usa
  Montserrat espaçada, o cliente prefere Poppins), com **sombra bem discreta** (pedido de dezembro, para ler em
  fundo claro; nada de contorno ou sombra forte);
- legenda **acima da cabeça** da Luana (a blusa listrada apaga a legenda embaixo) e, nos takes de produto,
  **no meio da tela**;
- **nunca texto no rosto**: fora a abertura, todo texto fica acima da cabeça (ou ao lado, numa transição), com
  folga; na abertura o texto passa **por trás** da cabeça, como na INID, com o recorte limpo (ver Gancho);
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
| Cor | branca, sem caixa | igual |
| Sombra | discreta: contato curto + halo largo e fraco, `0 1px 3px rgba(0,0,0,.3), 0 0 8px rgba(0,0,0,.18), 0 2px 20px rgba(0,0,0,.28)` (`captions.shadow`) | pedido do cliente (a INID não tem); testados 4 níveis em tecido claro, esse é o mais fraco que deixa ler |

`captions.place: "above"` faz isso sozinho com o detector de rosto (`tools/faces.py`, quadro a quadro, a cada
0,1 s, inclusive dentro das transições de celular do cliente):
- cada plano tem uma altura fixa, 60 px acima da cabeça mais alta do plano;
- se numa transição o rosto atravessa essa altura, a legenda sobe acima de todas as cabeças da janela, ou sai
  antes de o rosto chegar (sobrando ≥ 0,35 s de leitura), ou desliza 150 px para o lado livre;
- plano sem rosto (B-roll) → meio da tela.
Depois de gerar, conferir que nenhum texto encosta em rosto nenhum (folga de 20 px) em todos os quadros.

## Gancho (0 a ~3,4 s)

- Serifada (Playfair Display, letras −0,05 em), alinhada à esquerda, a partir de x ≈ 70, em três tamanhos:
  - linha 1, reta, ~100 px: a frase principal ("Se eu estivesse" → "Dia 7 de dezembro");
  - linha 2, itálica, ~84 px, encostada na de cima ("Montando a" → "é dia de");
  - linha 3, reta e pequena, ~56 px ("Sala de jantar" → "Cor e Arte").
- **Letra a letra no ritmo da fala**: cada palavra é escrita enquanto é dita, e cada letra entra desfocada → nítida
  em 0,14 s (`enter: "type-sync"`).
- Igual à INID: o bloco fica **ao lado dela, na altura da cabeça**, e a linha 1 passa **por trás do cabelo**
  (a pessoa recortada fica na frente do texto).
- O recorte é só da abertura e é limpo à parte (`tools/refine_matte.py`), porque o recorte automático solto
  deixava "bug" (o cliente viu): pompom da almofada grudado no cabelo, borda dura. O script deixa acima do pescoço
  só o que está numa elipse em volta do rosto, tira fundo de cor forte em cima da cabeça (pela matiz, para não
  furar o cabelo com reflexo avermelhado), suaviza a borda e usa a cor do vídeo original. Conferir sobre fundo
  verde antes de renderizar.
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
- **Não colocamos transição nossa entre takes**: o cliente já monta o vídeo com as transições que quer
  (animação de celular etc.) e elas ficam como vieram. O tipo `inid` fica no gerador só para o caso de o
  cliente pedir num vídeo que chegue sem transições.
- Sem zoom, chicote, flash ou whoosh: a INID não tem.

## Som

- A INID tem só **cliques secos**: um em cada tópico e um na palavra solta do gancho (e um no estouro de luz,
  que aqui não usamos).
  A escrita letra a letra não faz som.
- Música de fundo baixinha (16 dB abaixo da voz) na INID: não colocamos; no Instagram ela é escolhida no app.
- O pico de cada efeito cai 1 frame depois da imagem. Mix final em −14 LUFS, pico −1 dBFS (`tools/finish.sh`).

## Medida certa

- Gancho no primeiro segundo; tópicos quando a fala enumera; data e hora no fechamento. Mais nada.
- Sem logo.
