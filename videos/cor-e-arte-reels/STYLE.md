# Estilo de edição — Cor e Arte Artesanato (Reels)

**Referência que se segue à risca: INID, "Se eu estivesse montando a sala de jantar"** (escolha do cliente
em dezembro, depois de recusar a edição no estilo da loja de decoração com números gigantes).
Medido quadro a quadro (30 fps) e no áudio separado (demucs). O vídeo chega já cortado: nada aqui altera
tempo, só adiciona camadas por cima.

Pedidos do cliente que valem sempre, acima da referência:

- legenda **sempre branca**, **sem sombra nenhuma**, em **Poppins** com letras bem juntas (a INID usa
  Montserrat espaçada; o cliente prefere Poppins);
- legenda **baixa**, longe do rosto;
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
| Fonte | Poppins Bold 48 px, letras −0,045 em (INID: Montserrat SemiBold ~42 px, espaçada) | pedido do cliente |
| Posição | centralizada, y ≈ 1450 (INID: 62% da altura, no colo); nunca a menos de 100 px do queixo | pedido "abaixar mais" |
| Cor | branca, sem sombra, sem caixa | igual |

Bold em vez de SemiBold por causa da blusa listrada da Luana: em SemiBold a legenda some nas listras.

## Gancho (0 a ~3,4 s)

- Serifada (Playfair Display), alinhada à esquerda, a partir de x ≈ 70.
  - Linha 1, reta, ~100 px: a frase principal ("Se eu estivesse" → "Dia 7 de dezembro").
  - Linha 2, itálica, ~84 px, encostada na de cima ("Montando a sala" → "Cor e Arte").
- **Letra a letra no ritmo da fala**: cada palavra é escrita enquanto é dita, e cada letra entra desfocada → nítida
  em 0,14 s (`enter: "type-sync"`).
- A linha 1 fica **na altura do topo da cabeça e passa por trás dela** (a pessoa recortada fica na frente).
- Uma palavra solta, reta e pequena (~60 px), ao lado do rosto, entra seca com um **clique**
  ("Hoje" → "ao vivo").
- Tudo some junto, em corte seco, quando a legenda começa.
- No fechamento, o mesmo desenho volta com a data e a hora ("Dia 7 de dezembro" / "às 18h").

## Tópicos

"1. Buffet", "3. Mesa", "3. Cristaleira": Playfair Display Italic ~96 px, à esquerda, aparecem **secos**
com um **clique** quando a palavra é dita e trocam secos pelo próximo. A legenda continua embaixo, sem a
palavra do tópico. Aqui: "1. Tapetes", "2. Cama posta", "3. Mesa posta", "4. Almofadas".
**Sem os cards de B-roll** que a INID põe embaixo (pedido do cliente).

## Cortes e transição

- Uma única transição: **estouro de luz dourada** (~0,4 s, pico de ~5 quadros) no primeiro corte de plano,
  com um clique. Aqui, na entrada do B-roll (17,6 s). Os demais cortes ficam secos.
- Sem zoom, chicote, flash ou whoosh: a INID não tem.
- Se o vídeo já chega com transições prontas (animação de celular), elas ficam livres.

## Som

- A INID tem só **cliques secos**: um em cada tópico, um na palavra solta do gancho e um no estouro de luz.
  A escrita letra a letra não faz som.
- Música de fundo baixinha (16 dB abaixo da voz) na INID: não colocamos; no Instagram ela é escolhida no app.
- O pico de cada efeito cai 1 frame depois da imagem. Mix final em −14 LUFS, pico −1 dBFS (`tools/finish.sh`).

## Medida certa

- Gancho no primeiro segundo; tópicos quando a fala enumera; data e hora no fechamento. Mais nada.
- Sem logo.
