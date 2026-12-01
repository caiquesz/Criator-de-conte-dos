# Estilo de edição — Cor e Arte Artesanato (Reels)

Medido quadro a quadro (30 fps) e no áudio separado (demucs) das duas referências enviadas em dezembro:
**ref A** (INID, "se eu estivesse montando a sala de jantar") e **ref B** (loja de decoração, "30% / 50%").
A ref B é a base da edição; a ref A entra no gancho e nos títulos pequenos em serifada.
O vídeo chega já cortado: nada aqui altera tempo, só adiciona camadas por cima.

Pedidos do cliente que valem sempre, acima das referências:

- legenda **sempre branca** e **sem sombra nenhuma**, em Poppins, letras bem juntas;
- **nunca texto no rosto** da Luana; título que cruza o corpo dela fica **atrás** dela (recorte);
- **nunca escurecer** a imagem;
- datas **por extenso** ("dia 7 de dezembro"), nunca "7/12";
- **sem logo**, **sem cards de B-roll**;
- a fala que vira título não se repete na legenda.

## Legenda (ref B) — `captions.mode: "type"`

| | Valor | Ref B |
| --- | --- | --- |
| Bloco | 1–3 palavras, até 18 letras, nunca terminando em palavra fraca (de, a, para…) | "eu tenho", "um segredo", "da quantidade", "de" |
| Entrada | **letra a letra**, no ritmo da fala: as letras de cada palavra entram ao longo do tempo em que ela é dita | "um s…", "um segred", "um segredo" |
| Saída | corte seco quando o próximo bloco começa | — |
| Palavra que vende | grande (80 px, Poppins Bold) com as 1–3 palavras antes dela pequenas em cima, alinhadas à esquerda dela (38 px) | "mais / **perto**", "a maior / **condição**", "eu tenho / **certeza**" |
| Palavra comum | 48 px, Poppins Bold, letras −0,045 em | — |
| Posição | centralizada, linha de baixo em y ≈ 1470 (76% da altura), na cintura; desce se o queixo chegar perto | 74–76% em todos os planos |
| Cor | branca, sem sombra e sem caixa | igual |

As palavras-chave são marcadas no plano (`captions.keys`): produto, benefício, lugar, chamada
("ao vivo", "oportunidade", "Resende Costa", "tapetes", "live shop"). Uma a cada 3–4 blocos; listas
("tapetes, cama posta, mesa posta, almofadas") podem ter várias seguidas, como "condição / exclusiva" na ref B.

Na blusa listrada a legenda fica menos nítida que na ref B (que tem roupa preta): por isso Bold em vez de
SemiBold e as palavras pequenas um pouco maiores (38 px em vez de 30 px). Sem sombra, a pedido do cliente.

## Destaques (poucos: 2 a 4 por vídeo)

- **Número gigante** (ref B, "30%"/"50%"): Poppins ExtraBold 390–560 px, letras −0,075 em, branco que se
  apaga para baixo (100% no topo → 20% na base). Cada caractere entra separado, 0,09 s depois do anterior,
  subindo desfocado → nítido em 0,3 s (`enter: "chars"`). Estilo `num`.
- **Serifada itálica** (ref B, "hoje / 15:00h" e "3 / itens"; ref A, "Se eu estivesse"): Playfair Display
  Italic 100–150 px, algarismos alinhados, entra com desfoque quando a palavra é dita (`enter: "blur"`).
- **Palavra pequena em sans** em cima do número ("dia" / **7**), como o "a maior" em cima de "condição".
- Ficam numa área livre do plano (acima da cabeça ou ao lado), nunca no rosto;
  `python tools/headroom.py edits/<video>.json --fix` mede a folga. Se cruzar o corpo, fica atrás dela.
- Enquanto um destaque está na tela, não há legenda (ref B: durante o "30%" não tem legenda).
- Saída: desfoque + fade em 0,16 s.

## Cortes e zoom (ref B)

- **Todos os cortes secos.** Sem flash, chicote, luz ou zoom de transição: a ref B não tem nenhum.
  (`transitions` fica vazio; os tipos antigos continuam no gerador para os vídeos já entregues.)
- O ritmo vem de **saltos de zoom** dentro do mesmo plano: 1,0 → 1,12–1,18 seco (sem animação), voltando a 1,0
  seco no próximo corte ou antes das transições de celular que já vêm no vídeo. Um a cada 6–10 s.
- Se o vídeo já chega com transições prontas (animação de celular), elas ficam livres: nada nosso por cima.

## Som (ref B)

- A ref B tem só **3 efeitos em 30 s**, todos batidas curtas no salto de zoom; a legenda escrita não faz som.
  Aqui: **whoosh** (volume 0,45) em cada salto de zoom e **clique** na entrada de cada palavra dos destaques,
  que são os efeitos de que o cliente gosta.
- A ref B tem música de fundo baixinha (13 dB abaixo da voz). Não colocamos música: no Instagram ela é
  escolhida no app, na hora de postar.
- O pico de cada efeito cai 1 frame depois da imagem. Mix final em −14 LUFS, pico −1 dBTP (`tools/finish.sh`).

## Medida certa

- Gancho no primeiro segundo (data, número ou promessa).
- 2 a 4 destaques no vídeo inteiro, nos números e na chamada final; o resto do peso fica nas palavras-chave
  da legenda.
- Sem logo.
