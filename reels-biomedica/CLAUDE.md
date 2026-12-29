# Reels da biomédica

Antes de editar, leia `README.md` (o que as referências mostram, os formatos de foto, o fluxo) e
`../reels-imobiliaria/CLAUDE.md` (regras do mesmo cliente, que valem aqui também) e carregue a
skill `/hyperframes`. Os scripts ficam em `../reels-imobiliaria/scripts/`; a composição sai do
`plano.json` via `gerar.py`: ajuste o plano ou o gerador, não o HTML gerado.

## Como os vídeos chegam

Pela página "Envio da Biomédica" (https://claude.ai/artifact/Dm5w3uprQVKwq9PZGXGTBk, slug
`67556ddf-776c-4945-bc27-0dda6e5e0baf`, fonte em `envio/envio-biomedica.html`, armazenamento
próprio). Cada envio é um documento da coleção `envios` (ler com `db_get`/`db_list`):

- `arquivos: [{nome, tamanho, duracao, largura, altura, partes: [ids]}]`: o vídeo, em um ou mais
  arquivos na ordem escolhida. Baixe as partes de cada arquivo na ordem com `read_asset`
  (`max_bytes: 4194304`; o arquivo fica salvo em `tool-results/` e o resultado traz o sha256 para
  conferir) e junte com `cat`. Um arquivo a mais pode ser material para o vídeo, não uma
  continuação: leia as `observacoes` antes de emendar (a gravação de tela da Virgínia era para a
  tela dividida).
- **Pedaços de 4 MiB:** o `read_asset` só baixa até 4 MiB. A página guarda tudo em pedaços de até
  4 MiB; envios antigos, de pedaços de 19 MiB, ela mesma refaz quando o cliente abre a página
  (`pequenas: true` no documento quando termina; os ids antigos ficam em `partesGrandes`, para
  apagar com `delete_asset` depois de baixar e conferir).
- `fotos: [{nome, tamanho, tipo, largura, altura, categoria, grupo, quando, layout, partes}]`:
  `categoria` é `antes`, `depois`, `famosa` ou `outra`; `grupo` junta o antes e o depois da mesma
  pessoa (ou dá o nome da famosa); `quando` diz em que fala a foto entra; `layout` é `auto`
  (eu escolho), `cards`, `dividida`, `atras` ou `cheia`. Quase sempre `partes` tem um id só (a
  foto inteira); `emPedacos: true` significa juntar com `cat`; `convertida: true`, que a página
  já mandou em JPEG. Salve em `projetos/NOME/fotos-originais/`.
- `briefing: {tema, destaques, observacoes, musica}`, `status`, `nota` e `entrega` como nas
  páginas da imobiliária (mesmo formato de entrega, partes de até 19 MiB). Para mandar mais de uma
  versão para a cliente escolher, grave `entregas: [{rotulo, arquivo, tamanho, sha256, descricao, partes}]`
  (um botão "Baixar <rotulo>" para cada; com `entregas`, apague `entrega`). Foi assim no Bate-bola, em 16/11:
  opção A (arco) e opção B (tela cheia).

**Entrega com as ferramentas novas:** corte o .mp4 em partes de até 19 MiB (nenhuma começando com
`<`) e suba com `upload_asset`, no máximo 3 partes por chamada (o limite é uns 60 MB por envio); o
resultado traz o sha256 de cada parte, confira contra o local. Grave `entrega` com `db_write`
(`ifVersion` da última leitura). Pelo chat vai a versão leve (~45 MB, 5,5 Mbit/s).

**Limpeza do armazenamento:** depois de baixar e conferir, apague com `delete_asset` os ids de
`partesGrandes` e grave `partesGrandes: []`. Se a página foi fechada no meio da preparação, ficam
pedaços soltos de uma primeira tentativa, que nenhum documento cita: compare `list_assets` com os
ids de **todos** os documentos (`db_list` da coleção inteira) antes de apagar, nunca pela hora em que
foram criados. Em 12/11 isso apagou os pedaços de um segundo envio (a mesma gravação de tela, mandada
de novo) que eu tomei por sobra; o conteúdo já estava baixado, mas a regra é conferir antes.
Regra do cliente para liberar espaço: ficam só os vídeos originais da Nádia (e as fotos dos envios); os editados
saem da página e a nota do envio diz "O vídeo editado saiu daqui para liberar espaço; peça pelo chat se precisar
dele de novo" (tire `entrega` antes de apagar as partes, para a página não mostrar um botão quebrado). O ambiente
desta sessão pode ser reiniciado e perder `renders/` e `assets/video/` (ficam fora do git): antes de apagar um
editado, veja se ainda há cópia local; se não houver, avise que a versão cheia só existe na página. Em 27/11, com
isso dito, ele mandou apagar o "Posso pesar o clima?" v7 e o "Caso de paciente" v8 (página de 836 para 622 MiB).
O arquivo 4d6a4a4f5d0fe08f0dde5c780d1f8cdb (19 MiB, sem envio) fica: ele recusou apagá-lo.
**Limpeza interrompida:** em 07/12 a limpeza parou no meio ("não apague mais", com um vídeo subindo) e 109 pedaços dos
originais do Caso de paciente e do Verão ficaram soltos (os documentos já diziam que tinham saído). Em 21/12, quando
ele pediu "libere espaço", eles saíram (423 MiB; a página de 1002 para 646 MiB). Antes de apagar, compare os soltos com
a lista da limpeza aprovada (`apagar.txt` no rascunho da sessão, se ainda existir).
**Originais também podem sair, quando ele escolhe:** em 29/12 ("libere espaço") só sobrava um editado (Flacidez v2,
sem cópia local depois do reinício do ambiente) e cinco originais. Perguntei o que apagar e ele escolheu os originais do
"Menos é mais" e do "Bioestimulador" (já entregues); o editado do Flacidez ficou. A página foi de 978 para 727 MiB. Nos
documentos, `partes: []` no arquivo e a nota dizendo que o original saiu.
**Página cheia no meio de uma reentrega** (27/11, "Verão" v2: 1 GB batido na 4ª parte): o `upload_asset` guarda as
partes antes da que falhou. Tire `entrega` do documento (status `editando` e uma nota "2ª versão sendo enviada"), apague
as partes da versão anterior (só as que nenhum outro documento cita), suba o resto, confira o sha256 de cada parte e
grave a `entrega` nova. Cada vídeo da Nádia ocupa ~200 MiB e cada entrega ~120 MiB: com 4 originais guardados, a
página aguenta uma entrega por vez.

## Regras

- **Siga as referências que ela manda, à risca, e estude cada uma antes de editar** (17/11: "até agora você não
  fez nenhum vídeo com base nas referências"). Grade a 2 quadros/s, tiras a 10–15 quadros/s nas transições,
  letras de perto. As duas de 17/11 valem daqui para a frente:
  - `referencias/ref-blazer-marrom.mp4` (a moça sentada de blazer marrom): **a estética de tudo** — planos
    aberto e fechado alternando em corte seco (zoom in, zoom out), P&B nas falas de drama (entra seco; sai num
    clarão ou esmaecendo escurecido para a cor), luz quente nas transições, as legendas dela (abaixo) e um som
    em cada evento. **Sem color grade:** a cor da moça de blazer (pele dourada, vinheta) ela recusou na 3ª versão;
    vale a regra do Bate-bola, a cor do vídeo dela nunca muda.
  - **legendas = o formato da referência, em Poppins, com o gosto dela** (4ª e 5ª versões, 17/11). Na 4ª: "as
    legendas que você fez não têm nada a ver com as que eu pedi; a única coisa que eu falei foi para usar a
    Poppins" (na 2ª eu fiz palavra por palavra do desfoque; na 3ª, sem vírgula nenhuma). Medido na referência,
    quadro a quadro, e é o formato: **uma frase curta por vez** (2 a 6 palavras, cortadas nas pausas), numa linha,
    centralizada, com o meio da linha fina a ~78% da altura (y ≈ 1500); **a frase inteira de uma vez e troca em
    corte seco**; fina **itálica Light minúscula** (Poppins 300 itálica, 45 px); a palavra que pesa em **ExtraBold
    itálica do mesmo tamanho**, dentro da frase; de vez em quando a frase sozinha em ExtraBold itálica maior (58 px)
    entrando com borrão de lado; a palavra de impacto em **ExtraBold reta grande** (~1,75x, até 65% da largura) com
    a fina pequena em cima, entrando seca na palavra dela; duas linhas só no fim; **com as vírgulas da fala** e sem
    ponto final; só a primeira palavra do vídeo com maiúscula. **O gosto dela, por cima da referência (5ª versão):**
    (a) **letras juntinhas** ("gosto muito da estética quando elas ficam mais juntinhas": −0,045em na fina, −0,04em
    no negrito, −0,05em na grande) e **linhas próximas** (entrelinha 1,08; a grande 0,98). Na 3ª ela já tinha pedido
    "espaçamento entre linhas bem diminuído" e eu li como reclamação e abri para 1,45 na 4ª: era pedido; (b) **um
    padrão só de cor**: a fala **sempre branca** e tudo o que pesa **sempre bege #EED6A4** (o negrito dentro da
    frase, a frase forte e a palavra grande), com a sombra no tom escuro do bege ("uma hora a fonte tá bege, na outra
    tá branca, não tem um padrão": na 4ª o negrito e a frase forte eram brancos e a grande, bege); sem serifada (a
    "harmonioso" em Playfair branca saiu). Modelo: `LEGENDAS` no `roteiro.py` e o CSS do `montar_plano.py` do Caso
    de paciente. Poppins ExtraBold itálica vem do npm (`@fontsource/poppins`; o GitHub dá 403);
  - **cor do vídeo e das fotos igual à que ela mandou:** o vídeo dela vem em **faixa limitada (16–235) e Display P3**,
    e as fotos do iPhone em P3. O `enquadrar.py` lia como faixa cheia e sem converter o P3, e o `preparar_fotos.py`
    jogava fora o perfil: tudo saía lavado ("você tirou a saturação do vídeo"). Agora os dois leem a etiqueta e
    convertem para BT.709/sRGB. Na padronização de takes, **só a luz** (`--cor-pela luz`: um ganho por take, igual
    nos três canais; "alterando apenas a iluminação"): nada de balanço de branco nem saturação. Confira a saturação
    (média de máx−mín do RGB) contra o original lido certo antes de entregar;
  - **efeitos sonoros que se ouçam:** a voz dela é gravada ~14 dB abaixo da do André e o `mixar.py` baixa os
    efeitos junto; na 2ª versão, a 0,2–0,3, quase não se ouviam ("senti falta de efeitos sonoros"). Um som em
    cada evento (grave no P&B a 0,9, whoosh nas trocas de plano a 0,4–0,5, whoosh e clique nas fotos a 0,6–0,7,
    clique agudo nas palavras que pesam a 0,7, brilho no resultado, transições a 0,8), nunca dois a menos de 0,4 s;
  - **zoom sem tremor:** nunca `zoompan` do ffmpeg num zoom lento (arredonda a posição e a imagem treme ~2 px a
    cada quadro; ela viu na foto). Use o `empurrar()` do `montar_video.py` (warpAffine fracionário no YUV) ou a
    escala do GSAP, e meça com `scripts/medir_tremor.py` (ECC quadro a quadro);
  - `referencias/ref-dentista-antes-depois.mp4`: **o antes e depois**, minimalista e delicado — a foto numa
    faixa no alto com ela embaixo; o par lado a lado, encostado, com um fio branco no meio, atravessando o peito
    dela e crescendo de leve; uma foto só em faixa de cantos arredondados, entrando do desfoque; a foto em tela
    cheia esmaecendo. Nada de cards inclinados, molduras ou sombras, e **nada de recorte da pessoa** (o antes
    atrás dela, recortado, ficou feio na borda).
  Modelo: `projetos/caso-paciente/roteiro.py`, `montar_video.py` e `montar_plano.py` (5ª versão).
- **Marcação com lápis na foto** (Caso de paciente, 6ª versão: "um lapisinho passando, como se fosse uma marcação,
  marcando o hip dips"): um lápis branco pequeno (como o dermográfico da clínica) contorna a região numa linha branca
  com textura de traço e sombra marrom leve, um lado de cada vez, ~0,8 s por lado, com som de lápis (`lapis.mp3`,
  sintetizado). A posição sai do contorno do corpo na foto (onde a borda fica reta logo abaixo do quadril) e a
  marcação acompanha o empurrão do plano. Modelo: `MARCACAO` no `roteiro.py` e `compositions/marcacao.html`.
- **Foto que a cliente retocou** (6ª versão: tirou uma manchinha que a paciente não quer mostrar): troque a original
  em `fotos-originais/` pela retocada (mesmo nome), rode `preparar_fotos.converter` e o `cortar_fotos.py`, e não
  guarde a versão sem retoque em lugar nenhum.
- **Trecho de voz gravado à parte** (Caso de paciente, 7ª versão: "nessa parte a gente gravou uma gravação de áudio
  dela, por isso o tom ficou diferente"): a voz continua intocada, **só aquele trecho** é igualado ao resto, e só
  porque ela pediu. Ache as emendas pelas pausas, meça o timbre **só nas vogais** contra trechos de 2,6 s da fala
  normal (com tudo, o "s" e o "ch" da frase enganam a medida) e confira a altura da voz (F0): lá era a mesma, a
  diferença era o microfone do celular (agudos +6 a +22 dB, um pouco de grave) e 2 dB a mais de volume. Corrija
  com EQ de fase linear (~90% da diferença) e o volume das frases vizinhas, transições de 20 ms nas pausas, e
  **nunca mude a altura da voz** (é o que soaria artificial). O resto sai idêntico ao original, amostra por
  amostra; o plano lê a voz de `assets/video/voz-igualada.wav`. Modelo: `projetos/caso-paciente/igualar_voz.py`.
- **Som do lápis baixo:** a 0,75 ela achou alto; 0,3 (uns 17 dB abaixo da voz) ficou o volume.
- **Efeitos sonoros mais baixos** (8ª versão: "tô achando eles muito altos"): depois de pedir mais efeitos na 3ª, ela
  achou altos os volumes que eu pus (P&B 0,9, whoosh 0,4–0,7, cliques 0,6–0,7). Ficou `"volume_efeitos": 0.5` no
  plano (todos 6 dB abaixo, o equilíbrio entre eles igual; o `gerar.py` aplica o fator em todos os efeitos). Comece
  os próximos vídeos dela já nesse nível.
- **Referência da Dra. de blazer branco** (`referencias/ref-pesar-o-clima.mp4`, 18/11, para o "Posso pesar o clima?": "pegue
  as fontes, as transições, como cada palavra entra e sai, tudo; só não o color grade"). Medido quadro a quadro: título
  em três linhas centralizadas a 38% da largura ("POSSO / PESAR" ultrafinas, "O CLIMA?" em negrito, o nome pequeno
  embaixo: "DRA." fino, o nome em negrito), entrando descendo em 0,3 s enquanto o vídeo sai de um zoom, e saindo numa
  luz quente (laranja e clarão branco); legendas finas com maiúsculas e pontuação normais, 1 a 4 palavras, a ~57% da
  altura, troca seca; palavras de impacto em maiúsculas ultrafinas grandes, linhas coladas, entrando de baixo em 0,2 s
  e saindo secas; P&B na frase de peso com luz quente na entrada e na saída; a assinatura em pincel no fim.
  (Os tempos e distâncias dessa 1ª leitura estavam errados: valem os da 3ª versão, abaixo.)
  **2ª versão ("tá com um zoom na pessoa"; "as fontes não estão nada iguais"):**
  - **o enquadramento faz parte da referência:** lá o rosto ocupa 30% da largura e fica a 30% da altura; no vídeo da
    Nádia, 18–19% e a 40%. Recorte fixo de 1,6x por take, do 4K (sem perder nitidez), deslizando junto nos zooms do
    próprio vídeo (`montar_video.py`). Meça o rosto (YuNet) nos dois vídeos antes de editar;
  - **a fonte é Helvetica Neue** (R de perna reta, G com esporão, "a" com rabinho, letras coladas), e a Inter da 1ª
    versão não parecia. Entre as livres, comparando na mesma escala: Roboto 100 nas maiúsculas e nas linhas finas do
    título (98 px, −0,06em), Roboto 300 nas legendas (**59 px**, −0,055em: a altura-x da referência é ~31 px; eu tinha
    posto 46) e FreeSans Bold (o clone da Helvetica Bold do GNU FreeFont, −0,025em) no "O CLIMA?" e no nome.
  **3ª versão ("o zoom é só na introdução, com a fonte na lateral"; "não quero nenhum contorno, nenhuma sombra";
  "até a posição das palavras eu quero idêntico"; "você não tá seguindo as referências"):**
  - **o zoom da 2ª era um erro de leitura:** na referência só a abertura (enquanto ela fala o título) é fechada, com o
    rosto à direita (centro a 69% da largura e 31% da altura, 28% da largura) e o título à esquerda; depois da luz
    volta o plano normal. Zoom fixo só nos quadros da abertura, o resto com o enquadramento original;
  - **sem sombra nenhuma** em texto nenhum (`SOMBRA = "none"`): a regra da imobiliária ("sombra nas letras") não
    vale quando a referência não tem;
  - **"idêntico" = medido em pixels, não a olho.** Para cada texto: caixa da letra na referência (1080×1920) contra
    a nossa no snapshot, e ajuste até ficar a 1–3 px. Medidas: título POSSO 882–947 / PESAR 960–1032 (as duas linhas
    finas com a mesma largura, x 277–550: o PESAR é maior) / O CLIMA? 1049–1120 (x 190–627), nome em maiúscula de
    25 px a 1216 e 1247 (x 319); legendas com a faixa do x em 1077–1106; maiúsculas com o bloco centrado em ~1107
    (letra de 68–70 px, linha a cada 82 px), o HARMONIZAÇÃO GLÚTEA à esquerda (x 208) com letra de 58 px;
    assinatura em x 280–840 / y 1067–1350;
  - **o movimento também se mede**, por correlação com o quadro parado (`reels-imobiliaria/scripts/movimento_texto.py`), não pelo
    olho em quadros soltos: na 1ª/2ª eu tinha posto o título descendo 70 px em 0,32 s e as maiúsculas subindo 60 px
    em 0,2 s, e o certo era: título descendo de 400 px em 0,5 s (power1.out) aparecendo em 0,47 s, e o nome
    separado, subindo 45 px em 0,18 s; maiúsculas com deslocamento e duração próprios por bloco (descendo de 360 px
    em 0,47 s no AGACHAMENTO, de 170 px em 0,38 s no NÃO É ISSO, de 235 px em 0,12 s no A PROJEÇÃO, subindo de 200 px
    em 0,22 s no HARMONIZAÇÃO) e as que vêm logo depois de outra trocam seco; assinatura aparecendo em 0,45 s,
    subindo 16 px, de 105% para 100%, com cortina suave da esquerda;
  - **o GSAP sobrescreve o `transform` do CSS:** um `y` animado apaga o `translateY(-50%)` (as maiúsculas da 2ª
    ficaram 80 px baixas). Use `yPercent` no próprio tween;
  - **a assinatura entra sozinha**, quando a última legenda sai, e fica 1,1 s; o vídeo dela acaba 0,4 s depois da
    última palavra, então o último quadro fica parado 26 quadros (`CAUDA` no `montar_video.py`; a voz vai para
    `assets/video/voz.wav`, amostra por amostra, mais silêncio). A letra de pincel agora é a Satisfy inclinada mais
    10° (o traço médio e os laços da referência); a Mr Dafoe era pesada demais.
  **4ª versão ("gostei muito, ficou muito igual"; "desce a legenda um pouco mais"; "não gostei da fonte da legenda
  tradicional, não achei igual à referência"; as maiúsculas ela aprovou):**
  - **legenda normal mais baixa que na referência:** centro da altura-x em 1159 (lá, 1091), uns 70 px abaixo. As
    maiúsculas continuam em 1107. Nos próximos vídeos dela, comece já com a legenda nessa altura;
  - **a legenda normal fica na Roboto 300 (59 px, −0,055em), a da 3ª versão.** Na 4ª eu troquei pela FreeSans
    (o desenho da Helvetica) afinada no FontForge até o peso da Light e ela achou "horrível": afinada, a FreeSans
    ficou com as letras estreitas, altas e espaçadas, nada da Helvetica Neue larga e colada da referência. Ela
    preferiu voltar à Roboto (5ª versão). Não tente de novo afinar uma fonte Regular para imitar uma Light; se ela
    pedir outra fonte, mande antes uma imagem com a frase da referência e as candidatas (na mesma altura-x e na
    mesma largura de frase) para ela escolher, sem renderizar o vídeo.
  **6ª versão ("dá para remover o barulho da xícara batendo?"; "tá entre o segundo 14 e o 20, depois disso é a
  batida da música"):**
  - **os vídeos dela já vêm com música** (aqui, batida de 120 por minuto do começo ao fim, com chimbal a cada
    0,25/0,5 s a partir dos 16 s). O chimbal parece estalo de objeto no detector de estalos: não é a xícara e fica;
  - **pergunte o trecho antes de caçar um ruído no vídeo todo.** Eu procurei sozinho e marquei 7,45, 15,47 e
    33,25 s; ao conferir, duas das janelas tinham voz (periodicidade alta na faixa de 80–1000 Hz, com a altura da
    voz dela, 210–260 Hz) e a limpeza ia comer o começo de palavras. Sempre meça a periodicidade da voz dentro de uma
    janela antes de mexer nela;
  - **a xícara (de metal, dourada) não é só o estalo:** cada batida deixa notas finas soando por até ~0,5 s (4,55 kHz
    a principal; ~3,6–4,1, ~6,9, ~7,2–7,5, ~10,6–11,4 kHz) e, quando ela segura, a xícara chacoalha no pires (série de
    estalinhos). Confira no vídeo quadro a quadro quando a mão está na xícara;
  - **como tirar sem mexer na voz** (`projetos/pesar-o-clima/limpar_xicara.py`): só nas janelas, (1) as notas da
    xícara e os picos estreitos de 3–13 kHz descem ao nível do espectro em volta e (2) nos estalos, acima de 2 kHz,
    cada faixa fica limitada à mediana dos 30 ms em volta. Abaixo de 2 kHz nada muda (a voz ficou idêntica, 0,0 dB) e
    fora das janelas o áudio sai igual ao original, amostra por amostra. O plano lê a voz de
    `assets/video/voz-sem-xicara.wav` (ordem: `montar_video.py`, `limpar_xicara.py`, `montar_plano.py`). Mudar só o
    áudio não pede render: `mixar.py` sobre o vídeo final anterior (ele copia a imagem e troca o som).
  - **7ª ("na parte do 'existe uma diferença muito grande'"):** ainda soava o metal por baixo da frase. Eu tinha
    deixado um buraco entre duas janelas (19,60–19,85 s), baixado as notas só 6–10 dB (ao nível médio em volta) e
    ignorado notas fora da lista (6,97, 7,40, 13,2–13,9 kHz, 2,43 kHz). Agora: a frase toda numa janela só e as notas
    da xícara até o quartil inferior do espectro em volta. Para achar o que sobra, compare a frase com trechos sem
    xícara (mesma voz, mesma música) e procure linhas paradas; abaixo de 3 kHz, confira se a linha não é harmônico da
    voz (freq ÷ altura da voz dá número inteiro) antes de tirar: as de 2,67 e 2,88 kHz eram, e ficaram.
  Fontes: Roboto e Satisfy do npm (`@fontsource/...`), FreeSans do apt (`fonts-freefont-ttf`), copiadas para
  `assets/fonts/`. Modelo: `projetos/pesar-o-clima/montar_plano.py` e `montar_video.py`. Os nomes das camadas
  próprias não podem ser `legendas.html` nem `cards.html` (o `gerar.py` escreve por cima).
- **"Verão" (27/11, sem referência nem observação no envio):** perguntei e ela escolheu a estética do "Posso pesar o
  clima?" (a da Dra. de blazer branco) e música leve; depois reforçou "com base nas referências das doutoras".
  Modelo pronto para os próximos: `projetos/verao/montar_video.py` e `montar_plano.py` (título curto em três linhas
  com o que ela diz no gancho, zoom só enquanto ele está na tela, legendas, blocos em maiúsculas, P&B numa frase de
  peso, assinatura). **Música:** mandei 3 amostras de 20 s por baixo da voz (Kevin MacLeod, CC BY, do incompetech.com)
  e ela escolheu "Airport Lounge" (lounge). **O vídeo pode vir do CapCut com a tela preta do logo no fim** (aqui
  65,37–67,4 s, muda): corte-a. **Ruído de rua sem mexer na voz** (`projetos/verao/reduzir_ruido.py`): o ronco do
  trânsito fica abaixo de ~130 Hz e a voz dela nunca desce de ~176 Hz (altura medida); um passa-altas de fase linear
  plano de 150 Hz para cima tira o ronco (−21,5 dB) e a faixa da voz sai idêntica; nos silêncios sem voz o resto
  desce 10 dB. Ela fala quase sem parar, então quase tudo é o passa-altas.
  **2ª versão do "Verão" ("não gostei do zoom no começo, ficou muito parecido com o pesar o clima"; "você mexeu na
  luz, não é para mexer na luz; todos os takes têm que ficar bem uniformes"; "tudo que você vê em outras referências que
  for ficar interessante, pode colocar"):**
  - **a estética de um vídeo não se copia inteira para outro:** o zoom com título à esquerda é a cara do "pesar"; num
    vídeo novo, misture as referências (planos alternando e P&B do blazer marrom, legendas e maiúsculas do "pesar");
  - **"mexer na luz" inclui os efeitos:** o recorte fechado da abertura escureceu a imagem em 19 de brilho (o cabelo
    escuro enche o quadro) e as luzes quentes clareavam até +43. Sem efeito de luz nenhum nos vídeos dela;
  - **takes uniformes = medir e igualar o tom de cada take** no fundo que não muda (cortina branca, quadro na parede):
    o celular muda o balanço de branco entre takes (aqui o azul variou 20). Ganho por canal por take até o tom dos
    neutros, num ramo do ffmpeg por take a partir do 4K (`projetos/verao/montar_video.py`), e conferir de novo no
    fundo depois. Procure também quadros pretos nos cortes do CapCut (aqui um em 22,77 s).
  **3ª versão do "Verão" ("ficou uma edição normal; pega coisas das referências, eu queria uma edição diferenciada";
  "o P&B pode ser só no 'acaba virando motivo de preocupação', você pegou a parte anterior e não fez sentido"; "pode
  acrescentar os efeitos sonoros, as transições"):**
  - **legenda + troca de plano não basta:** sem fotos no envio, a tela dividida esfumada da referência 1 (a que ela
    aprovou na Virgínia) ganhou **vídeos de verão** em cima, cada um só enquanto ela fala daquilo (a praia no gancho,
    a saída de praia, o dia de praia que vira piscina, "o verão é pra ser vivido"). Fonte: Mixkit (licença livre para
    uso comercial, sem crédito obrigatório; `projetos/verao/preparar_broll.py`). **Só cenas sem rosto reconhecível**
    (paisagem, piscina, mulher de costas ou contra a luz): é anúncio de clínica estética. O vídeo dela desce 360 px
    (painel de 880 px, 35% esfumado) e as legendas descem junto, no peito dela;
  - **transições de movimento, nunca de luz:** zoom com desfoque e chicote (o quadro corre de lado borrado e o seguinte
    chega do outro lado), em GSAP no `.cam` via `"js_raiz"` no plano (gerar.py); o painel de cima faz o mesmo movimento;
  - **planos por frase:** na lista ("separa o biquíni, / experimenta, / olha no espelho / e troca por outro") um corte
    seco por item com clique; fecha no rosto no P&B, no "que essas inseguranças ocupem o espaço" e no "agende". Cortes
    nas pausas medidas na voz (`SEGMENTOS` no `montar_video.py`);
  - **o P&B começa na palavra que pesa**, não na frase anterior: aqui "acaba" (30,17 s), não "ou um dia de piscina";
  - **mais efeitos = os de edição, não os de cena:** cliques na lista, whoosh em cada transição, grave no P&B ficaram.
    O mar por baixo das praias e o mergulho na piscina (Freesound CC0, via Openverse) ela pediu para tirar (4ª e 5ª
    versões: "pode fazer ele sem os efeitos sonoros, som da praia"; "pode tirar o mergulho também"). Nada de som
    ambiente ou de "foley" ilustrando a cena nos vídeos dela. Só tirar ou mudar som não pede render: `mixar.py` sobre o
    vídeo final anterior (copia a imagem, conferida igual pelo md5 do vídeo).
  - **versão sem imagens, para ela escolher** (28/11: "faça sem essas imagens, vou mandar os dois para ela ver qual quer;
    mesmo assim, dê uma diferencializada"): `VARIANTE=sem-imagens` no `montar_video.py` e no `montar_plano.py`. No lugar
    da tela dividida, **a fina pequena em cima da palavra de impacto** (referência de blazer marrom): quando entra um
    bloco em maiúsculas, a frase que vinha antes sobe 139–180 px e fica em cima dele, e o bloco chega de baixo ("o ano
    todo / ESPERANDO PELO VERÃO", "acaba virando / MOTIVO DE PREOCUPAÇÃO"); "UM DIA / DE PRAIA" escrito, e mais um corte
    de plano antes do P&B. **A página guarda uma entrega só** (e com os 4 originais não cabem duas de ~120 MB): as
    opções vão pelo chat (versão leve) e a escolhida fica na página.
  - **6ª versão (01/12), pedida a partir da 5ª:** com imagens, mas só a praia do gancho, a saída de praia e
    "o verão é pra ser vivido"; o drone correndo sobre a praia e a piscina ("deveria ser simples como aproveitar um dia
    de praia ou um dia de piscina") saíram. Imagem de banco só quando ilustra a fala com calma e bonita (paisagem, moça
    de costas); a de câmera correndo ela tirou. Padrão dos scripts: `VARIANTE=imagens`.
  - **as referências (`referencias/*.mp4`) somem quando o ambiente reinicia** e não estão em lugar nenhum da página:
    as notas acima são o que sobra delas. Se precisar ver de novo, peça para ela reenviar.
- **"Preenchimento glúteo" (07/12), no estilo do "Verão" (6ª), que o Caique escolheu:** o vídeo chegou já montado por
  ela, com música e vários ângulos (frontal, de lado, de perto, closes da seringa e da bandeja). Os ângulos e closes
  ficam como vieram; os planos aberto/fechado por frase entram só nos takes de frente (`projetos/preenchimento-gluteo/
  montar_video.py`, `FRONTAIS`). A luz dos takes de frente já era igual (medida): nada de cor. Sem música nova e sem
  tirar ruído: a mixagem lê o original (voz e música dela) e só soma os efeitos. Sem imagens de banco (é sobre corpo).
  - **maiúscula com acento na 2ª linha** (GLÚTEO, HISTÓRIA, AVALIAÇÃO): com a entrelinha 0,84 da referência o acento
    encosta na linha de cima; ali a entrelinha abre para 0,92 (automático no `montar_plano.py`);
  - **texto num close claro** (seringa sobre o mármore): o bloco sobe para a parte escura do quadro e sai no corte
    (`NO_CLOSE`); a assinatura no close final da bandeja ficou legível sobre o espelho;
  - o `gerar.py` carrega as fontes das composições padrão (Poppins, Caveat, Instrument Serif): copie a pasta
    `assets/fonts` inteira de um projeto, ou o `check` acusa 404.
  **2ª versão do "Preenchimento" (07/12, depois da amostra de estilos), o que ela escolheu:** a estética do Verão
  (legendas finas e maiúsculas, que ela "gosta muito") com os **números que contam** da amostra "como eu faria"
  (0→50, 0→100 um pouco maior, 0→240 e "A 300" entrando no "300"), em **bege sem sombra** ("a cor é linda, mas não
  gosto da sombra"). **Sem plano fechando por frase, sem zoom e sem chicote** ("a única coisa que eu não gosto no
  Verão"): só os cortes dela. Pergunta leva "?" ("É 50 ML / É POUCO?"). **P&B numa frase dramática**, não no mito
  ("no 100 ml é muito ficou estranho"): aqui "NÃO CONTA / A HISTÓRIA TODA". No close final das seringas, o
  **chamado** "AGENDE SUA / AVALIAÇÃO" (Roboto 300: a 100 some no claro sem sombra) e depois a assinatura. Ficou da
  amostra: os closes da seringa dela no "é 50 ml é pouco" e o "ÁREA EXTENSA" esticando. Use isto como padrão dela.
  **3ª versão (07/12): "fixe as legendas em um lugar só, não quero que fique sambando"; "na área extensa não quero que
  expanda"; "acrescente efeitos sonoros de acordo com as referências".** Regras daqui para a frente:
  - **todo texto com o meio na mesma altura** (`Y_TEXTO` 1159: legenda fina, maiúsculas, números, chamado), nada de
    bloco em outra altura nem descendo ou subindo ao entrar (as maiúsculas aparecem no lugar, 0,15 s). Por isso saíram
    os closes que eu tinha posto (o texto ficaria no mármore claro); só o "UM TERÇO" cai no close dela, claro, por 0,6 s;
  - **nada de palavra esticando** ou outra animação de texto que mude o desenho; os números contando ela aprovou;
  - **sons da referência** (um em cada evento): whoosh nos cortes dela (0,45), whoosh-rápido e clique nos closes (0,6),
    clique agudo nas maiúsculas (0,7), tique a cada 0,07 s enquanto o número conta (`tique.mp3`, 0,35; o nome não
    começa com "click" para o gerar.py não juntar os tiques) e clique agudo quando ele chega, grave no P&B (0,9),
    brilho no chamado; tudo com `volume_efeitos` 0,5.
- **Amostra de estilos (07/12, `projetos/amostras-estilos/montar.py`):** para escolher o estilo, o gancho do
  "Preenchimento glúteo" (0–11,7 s) em 7 versões seguidas, cada uma com um cartão de 1,5 s com o nome: 1 Verão,
  2 Posso pesar o clima, 3 Caso de paciente, 4 tamanhos misturados (referência do enxerto), 5 palavra por palavra
  (toxina), 6 Bate-bola (duas linhas, tema em negrito), 7 mistura (tela dividida esfumada com o close da bandeja dela
  no alto, bege com a fina em cima, zoom e P&B). Quando ela escolher, anote aqui qual e use como padrão.
  Depois, a pedido ("crie uma amostra de como você faria"), o **estilo 8, "como eu faria"**
  (`projetos/amostra-claude/montar.py`, 0–16 s): os closes da seringa que ela mesma gravou cortados no meio do "é 50 ml
  é pouco", os números contando (0→50 no alto do close, sobre a blusa escura; 0→100 maior no P&B), o tema e o "porquê"
  subindo de uma máscara, e "ÁREA EXTENSA" esticando (cada letra em transform; o letter-spacing animado o `check`
  recusa, trava quadro a quadro). Legendas a 1340 px no plano aberto: a 1400 caem na borda clara da mesa.
- **Motion final (cartão de fim dos vídeos dela, 07/12, `projetos/motion-final/`):** 5,5 s. **2ª versão, a que vale:** a foto
  dela (blazer vinho entre os quadros) **inteira e parada**, só desfocada (menos no rosto) e com um véu creme por cima;
  **tudo em dourado** (a logo e, no dourado mais fechado dela, "AGENDE SUA / AVALIAÇÃO", "vamos conversar?" escrito à
  mão com uma setinha, Instagram **@dra.nadiaresende** e WhatsApp **(32) 99969-8939**); a logo e o chamado **no meio
  da tela**; **só os escritos se movem** (monograma, nome e "BIOMÉDICA ESTETA" em tempos diferentes com um brilho, o
  título subindo de uma máscara, o manuscrito sendo escrito, os contatos). O que ele recusou na 1ª: a foto animada no
  Higgsfield ("não era pra mexer na Nádia, não era pra colocar ela andando"), a tela dividida com a foto sumindo no
  papel, a mistura de marrom com o dourado da logo; e, na prova da 2ª, **fundo escuro com dourado** ("não gostei do
  preto com dourado"): o fundo é claro, como a logo no branco. **As fontes dela são pagas:** Perandory (títulos) e Biro
  Script Plus (manuscrito); os posts não estão no Canva do Caique (nem kit de marca), então entraram as livres mais
  parecidas (Playfair Display 400 comprimida a 86% e Nothing You Could Do). Com os arquivos licenciados, troque os
  `@font-face` do `index.html`. Refazer os arquivos: `python3 preparar.py` (foto desfocada, logo cortada, som de caneta).
  **3ª versão ("centralize no meio, deixe os escritos dourado igual na logo pra tudo ornar e diminui o espaçamento entre
  agende sua avaliação"):** tudo centrado na tela (o bloco de texto com o meio a ~957 px), o manuscrito no meio sem a
  setinha; os escritos com o **degradê medido na logo** (da esquerda para a direita #CFB277 → #A8844A → #82642E; nos
  textos pequenos começando no #BE9D62, porque o dourado claro do começo some no fundo claro); "AGENDE SUA /
  AVALIAÇÃO" com 132 px de uma linha à outra (era 152): mais junto que isso, o til do "Ã" encosta no "S" de cima e
  parece um "Ş".
- **"Menos é mais" (17/12, `projetos/menos-e-mais/`):** chegou sem tema, sem observação e sem música (2026, a virada da
  harmonização corporal: "saiu o volume, entrou a proporção"). Editado no padrão do Preenchimento v3 sem perguntar:
  - **takes uniformes**: ela sentada na poltrona branca, 11 takes com corte seco; o celular mudou o balanço de branco
    entre eles (na parede da direita, azul − vermelho de −0,2 a +18,6 e brilho de 166 a 180). Ganho por canal por take
    até a mediana dos takes, medido na parede (`PAREDE` no `montar_video.py`); depois, todos a 1–2 do alvo;
  - **veio a 16,7 quadros/s** (exportado pelo CapCut/Dreamina: `DreaminaMetaInfo`, `te_is_reencode`): 42% dos quadros
    repetidos a 30. O movimento fica como ela mandou; se ela puder, exportar a 30;
  - P&B de "exagero" até o corte dela (26,48–30,13 s); o "2026" do começo contando (2000→2026) em bege;
  - **fundo todo claro** (poltrona branca, blazer bege, parede clara): a letra branca sem sombra só lê bem sobre o
    cabelo dela. Ficou o padrão dela (é o da referência de blazer branco), mas o número bege passou para Roboto 300 (a
    100 sumia) e a entrelinha das maiúsculas com acento na 2ª linha abriu para 0,96 (o Ú de GLÚTEA e o Ô de HARMÔNICA
    quase encostavam na linha de cima com 0,92);
  - **o motion final (3ª versão) no fim**, entrando em 0,4 s por cima do último take, logo depois da fala (no lugar do
    chamado e da assinatura do Preenchimento): o vídeo dele numa camada (`compositions/motion-fim.html`) e o som dele
    como efeito (`assets/sfx/motion-final.mp3`, vol 2,0 × `volume_efeitos` 0,5); a voz vai de `assets/video/voz.wav`
    (o original mais silêncio) e a música (Airport Lounge, a do Verão) continua por baixo do cartão até o fim.
  **2ª versão ("ficou bem a desejar a edição, me entregue algo bem melhor"; "a cor, o balanço que você deu ficou bem
  feio"; "no 'o que a paciente quer', firmeza, contorno, dá um zoom no rosto dela"):**
  - **nada de igualar a cor dos takes**, nem ganho por canal medido na parede: a cor fica a do vídeo dela, como veio
    (confira contra o `video.mp4` do `novo_projeto.sh`: diferença < 1 em 255). A regra "takes uniformes" do Verão
    era pedido daquele vídeo; aqui ele achou feio;
  - **o texto conta a virada com uma gramática só** (`BLOCOS` no `montar_plano.py`): o que saiu em maiúscula fina,
    **riscado** por um traço que corre com som de lápis e esmaece para 0,62 (a 0,5 sumia no claro); a fala em volta em
    fina pequena em cima e embaixo ("saiu o" / VOLUME riscado / "e entrou a" / PROPORÇÃO); todas as linhas do bloco já
    no lugar desde o começo, só aparecendo (nada sobe nem desce).
  **3ª versão ("quero o texto todo em branco"; "o zoom pode ser tipo zoom in mesmo, desse jeito ficou bem feio, bem
  brega"; "se achar que tem algo para incrementar, pode colocar"):**
  - **zoom = corte seco para o plano fechado, parado**, 1 quadro antes da palavra, voltando ao aberto no corte
    seguinte dela (`ZOOMS` no `montar_video.py`: recorte 18k × 32k do 4K, rosto medido com o YuNet por take). A
    aproximação animada da 2ª (1x→1,85x em 0,65 s e depois chegando devagar) ele achou brega. Três: "2026" (1,45x),
    "firmeza..." (2,1x) e "menos é mais" (2,1x), cada um com whoosh-rapido com o pico no corte;
  - **texto todo branco** (o bege saiu): a hierarquia fica no peso (Roboto 100 no que saiu, 300 no que entrou). Com
    fundo claro e sem sombra, o close a 2,1x com o rosto a 31% da altura põe o cabelo dela atrás do texto (1159 px);
  - incrementos que entraram: **o que entrou sublinhado** (o contrário do risco, mesmo som de lápis, só na última
    linha do bloco), **o "2026" do fim contando** como o do começo e **MENOS É MAIS palavra por palavra** na hora em
    que ela fala, no lugar de cada uma.

- **"Bioestimulador de colágeno" (21/12, `projetos/bioestimulador/`):** chegou com o tema e sem destaque, observação nem
  música; editado sem perguntar no padrão do "Menos é mais" v3 (scripts copiados de lá e adaptados). O que mudou:
  - **ela em pé** (blazer bege, blusa branca, iPad na mão, na frente da estante iluminada): a 1159 px o texto cairia no
    iPad e nas mãos. `Y_TEXTO` 1020, logo abaixo do queixo, onde o cabelo dela é a parte escura do quadro; a lista de 5
    linhas do gancho começa logo abaixo do queixo (no zoom de 1,45x com o rosto a 32% da altura);
  - **3 takes só** (8,5 s de frente, 2,8 s de lado no corredor do espelho, 29 s de frente): os planos aberto e fechado
    alternam por frase com zooms meus em corte seco (6, de 1,45x e 2,1x), e cada volta ao aberto ganha o whoosh dos
    cortes dela. Zoom que cai no começo do P&B fica só com o grave (sem o whoosh-rapido);
  - **a gramática do texto:** o que não funciona riscado (CREMES / ÁGUA / COLÁGENO EM PÓ / TREINO no "nada";
    RECEITINHAS; CREME / TREINO / OU DIETA, uma por linha: "CREME TREINO" sem a vírgula parecia uma palavra só), a solução
    sublinhada (É O ESTÍMULO palavra por palavra, E SUSTENTAÇÃO); P&B do problema ("frustração" até "na mesma
    intensidade") e a cor voltando com a solução ("O que existe é o estímulo");
  - exportado do CapCut/Dreamina a 16,2 quadros/s (46% dos quadros repetidos a 30).
  **2ª versão ("não gostei desses riscos em várias frases; pode deixar em alguma para algo mais dramático, mas em todas
  ficou enjoativo"; "desça as legendas um pouco"; "use muito sua criatividade, todos estão ficando muito iguais"):**
  - **um recurso de ênfase não se repete pelo vídeo todo.** O risco ficou num momento só, o mais dramático (no P&B:
    "Não existe / CREME / TREINO / OU DIETA") e o sublinhado saiu. Cada palavra que pesa ganhou um jeito próprio de
    entrar: a lista do gancho trocando no lugar, uma palavra grande por vez; VISÍVEL saindo do desfoque; SILENCIOSO
    letra por letra e sem som; FRUSTRAÇÃO e É O ESTÍMULO grandes;
  - **cada vídeo com uma ideia que é só dele, tirada da fala:** aqui, o gráfico do colágeno em linha branca fina
    (`compositions/grafico-bio.html`, desenhado com `stroke-dashoffset` e `pathLength="1"`), subindo até o "25 anos" e
    caindo devagar na frase seguinte; no fim, a queda apagada e uma linha nova subindo no "Ele devolve". Sem números no
    eixo da produção (é o desenho do que ela diz). O gráfico fica entre o queixo e a legenda, só no plano aberto, e a
    legenda no tempo dele tem uma linha só. E a música conta junto: abafada no P&B, limpa quando a cor volta
    (`preparar_musica.py`);
  - texto 90 px mais baixo (`Y_TEXTO` 1110); abre fechado no rosto e abre no "eu já sei".
  **3ª versão ("não gostei dos gráficos"; "pode descer a legenda um pouco mais"; "o zoom ficou muito agressivo, muito
  focado no rosto dela"):**
  - **nada de gráfico/infográfico** nos vídeos dela (a linha do colágeno saiu); no lugar, "Por volta dos / 25 / ANOS" com
    o número contando. A criatividade fica no jeito de cada palavra entrar, nos planos, nos sons e na música;
  - **zoom leve**: 1,2x (1,35x no momento mais forte), com o rosto na mesma altura do plano aberto, e o whoosh dele a
    0,45. Os 1,45x/2,1x com o rosto subindo para 31–33% da altura ele achou agressivos, "focados no rosto". Nada de abrir
    o vídeo já fechado no rosto;
  - **legenda a 1200 px** (Y_TEXTO) com ela em pé: cai na blusa branca e no iPad, então as maiúsculas são todas Roboto
    300 (a 100 sumia no claro).
  **4ª versão ("dá uma diferencializada, faz ele bem diferente mesmo; o que ficaria bom nessa estética da Nádia, de
  acordo com o seu gosto"):** a estética de **revista** (editorial de moda), escolhida por mim:
  - **pouca maiúscula, e a que fica é gigante**: COLÁGENO (190 px), o 25 contando (360 px), FRUSTRAÇÃO (160 px, no P&B) e
    ESTÍMULO (205 px) ocupam a largura da tela, as letras aparecendo depressa uma a uma (0,03 s) com um whoosh grave
    (`whoosh-grave`, pico a 0,205 s); o resto é legenda fina, uma frase por vez (tipo `h` e opção `tam` no `BLOCOS`);
  - **a lista do gancho numerada** como um índice: 01, 02, 03, 04 em Roboto 300 de 38 px, espaçado (0,3em), em cima de
    cada palavra (opção `indice`); a 30 px quase não se lia;
  - **música nova** ("Bossa Antigua", bossa nova, Kevin MacLeod, CC BY 4.0, do incompetech): a "Airport Lounge" estava em
    todos os vídeos dela. Continua abafada no P&B (`preparar_musica.py`).
  Ficou da 3ª: zooms leves, legenda a 1200, o risco só no "creme, treino ou dieta", VISÍVEL e SILENCIOSO.

- **"Caso Boca Rosa" (22/12, `projetos/boca-rosa/`, quadro de famosas):** "tipo o da Virgínia, com a estética de agora,
  fundo esfumado"; três vídeos da Boca Rosa pelo chat ("em qualquer momento, desde que mostrando o glúteo") e "as
  referências de antes e depois". Ela sentada no sofá branco, 3 takes. Ordem: `montar_video.py`, `preparar_clipes.py`,
  `montar_plano.py`.
  - **da Virgínia:** o gancho em tela dividida esfumada (painel de 840 px, 32% esfumado; o vídeo dela desce 140 px; os
    três vídeos trocando em corte seco nas frases) e a abertura do quadro numa pausa de 2,4 s no corte do 1º para o 2º
    take (8,333 s, no silêncio; a imagem parada fica debaixo da tela cheia). A abertura agora **sem luz, véu nem
    brilho** (regra do Verão): a piscina dela em câmera lenta saindo do desfoque, "CASO" pequeno espaçado e BOCA ROSA
    gigante letra por letra (whoosh grave); sai em corte seco para o 2º take;
  - **o antes e depois (a dentista) com vídeos no lugar das fotos:** o par com o fio branco no "o ácido hialurônico, que
    projeta, e o bioestimulador, que sustenta" (um lado por produto), a única de cantos arredondados no "volume e
    sustentação, quando trabalhados juntos" e a tela cheia esmaecendo no "E o que o caso da Boca Rosa traz pra gente?";
    o par e a única **abaixo do texto** (1300 px), sobre o colo e o iPad dela;
  - **os vídeos que vêm de post de outro profissional:** só o glúteo dela; recorte acima das legendas queimadas
    (~980–1090 px de 1280), abaixo da marca d'água ("@dr.verginelli", 147–213 px, do 3 s em diante) e sem a touca com a
    marca da clínica, a aplicação, o médico ou a mão de outra pessoa (`CLIPES` no `preparar_clipes.py`, com o que cada
    trecho mostra). Os originais ficam em `assets/broll-orig/` e os cortes em `assets/broll/`, fora do git;
  - estética do Bioestimulador v4: Roboto branca a 1200, palavras gigantes letra por letra (1 LITRO, CONSTRUÇÃO,
    AVALIAÇÃO), zoom leve em corte seco (1,2x; 1,35x no P&B e no fecho), P&B no "1 litro até assusta", **o único risco
    no "1 LITRO / EM UMA ÚNICA SESSÃO"** com o "Associou os dois produtos" entrando embaixo ainda com o riscado na tela
    (sozinho, o risco ficava 0,3 s: ela emenda a frase seguinte), "Airport Lounge" por baixo e o motion final;
  - **texto branco sobre a tela cheia clara** (parede branca, pele): o recorte centrado no corpo dela, para a frase cair
    na pele e não na parede.
  **2ª versão ("no geral tá indo no caminho bom; ficou ótimo esteticamente, gostei dos esfumados e das partes que você
  pegou dos vídeos"):**
  - **"a letra maiúscula ficou muito grande"; "mantenha o minimalismo de sempre; a do bioestimulador (v4) eu não gostei,
    pode manter as anteriores, por exemplo a do Menos é mais":** a estética de revista do Bioestimulador v4 (palavras
    gigantes letra por letra, de 160–230 px) não volta. Maiúsculas de 84 px (Roboto 300), um risco e um sublinhado,
    como no "Menos é mais" v3;
  - **"a parte que ela tá apertando o glúteo ficou cortada errado":** um vídeo vertical de glúteo de perto não cabe na
    faixa deitada da "única" (780×480): cortava o glúteo ao meio. Na faixa, só plano mais aberto em que o glúteo inteiro
    cabe (de lado, no quarto); o de perto vai em tela cheia. Confira na folha do `--conferir` que o glúteo aparece
    inteiro em todo recorte;
  - **"a entrada do caso ficou sem graça, dá uma mais animada":** montagem no tempo da música (a pausa passou a 3,13 s,
    seis tempos a 115 por minuto, `inicio_trilha` calculado para um tempo forte cair no começo): entra empurrando o
    vídeo dela para o lado (chicote com desfoque, `.cam` no `js_raiz` e o painel juntos), três planos do glúteo
    trocando a cada dois tempos com tranco de zoom, CASO / BOCA / ROSA subindo de uma máscara no tempo, traço
    sublinhando o nome; sai empurrada pelo 2º take já andando. Movimento, nada de luz. O título a 1200 cai na pele (no
    biquíni branco não se lia);
  - **"uma música mais animada":** "Disco con Tutti" (Kevin MacLeod, CC BY 4.0, incompetech), 11 dB abaixo da voz e
    subindo 6 dB na abertura. O bumbo medido na faixa de 40–150 Hz deu o tempo e a fase.
  **3ª versão:**
  - **"não gostei nem um pouco dessa música":** o disco retrô do incompetech não serve para ele. Agora é o **Epidemic
    Sound** (conector da conta dele): house animada sem voz cantada ("Conjunto", Duckmaw, 126 por minuto), baixada
    com `DownloadRecording` para `assets/musica/`. Ache a volta do grave depois de um compasso sem ele, medindo beat a
    beat na faixa de 40–120 Hz, e ponha essa volta no instante em que a abertura entra (`inicio_trilha`). O gancho
    começa com a batida cheia. Mandei junto duas amostras de 22 s com outras faixas ("World of Magic", "NEWSFLASH"),
    usando a prévia do catálogo. Trocar a música é só o `mixar.py`, sem renderizar de novo;
  - **"uma linha por cada fala, não 3 linhas no mesmo take; passou de uma linha, troca pra próxima" (como no "Posso
    pesar o clima"):** cada legenda é uma linha só, a fina ou a maiúscula, trocando seca. Nada empilhado (fina em cima de
    maiúscula também conta como duas linhas). Uma fala curta demais (< 0,3 s) junta com a vizinha. Medi a largura no
    Chromium (a maior, 851 px, cabe);
  - **"baixa as legendas, ficou muito próximo do rosto dela":** no gancho, com ela de longe e o vídeo descido 140 px, a
    legenda a 1200 caía no queixo. Agora fica a **1370**, na mão e no cabelo dela. O par e a única subiram para o alto,
    acima da cabeça (a ~530 px), no lugar dos quadros da parede;
  - **"não tô gostando desses riscos; construção não faz sentido com esse risco":** **nenhum risco nem sublinhado**
    nos vídeos dela, nem no título;
  - **"a entrada do caso, na hora que fala caso Boca Rosa, achei bem sem graça":** a da 2ª tinha planos em câmera lenta
    (0,3–0,6x) trocando a cada dois tempos. Agora são seis planos em velocidade normal, um por tempo, alternando a
    piscina e o quarto, com tranco de zoom, e o grave volta junto. "CASO" sobe no 2º tempo e BOCA ROSA (112 px) chega no
    3º, as letras se juntando de longe e saindo do desfoque.
  **4ª versão:**
  - **"um dos tratamentos está pegando uma bordinha branca":** o fio branco do par crescia logo depois do primeiro
    lado, sozinho na borda dele por 2 s, e parecia moldura. Agora ele só entra com o segundo lado. Confira também as
    bordas de cada recorte: nenhuma faixa clara colada na borda (o batente da porta e a quina do armário no quarto);
  - **"o que vem depois deu um corte no glúteo":** o recorte de perto na clínica parava acima da legenda queimada do
    post, e a legenda passa por cima da parte de baixo do glúteo. Lá o glúteo inteiro só cabe no plano de longe
    (56–58 s), que fica acima dela. Regra: o glúteo inteiro, com folga dos quatro lados, em todo quadro do trecho; se
    uma legenda queimada o atravessa, troque de trecho;
  - **música: ele escolheu a "World of Magic"** (Duckmaw, Epidemic Sound, funky house, 123,94 por minuto), uma das
    amostras da 3ª. A batida cheia entra na abertura (15,44 s do arquivo) e a pausa passou a 87 quadros (seis tempos
    nesse andamento). **"A música está um pouco alta":** 15 dB abaixo da voz (11 era alto) e +6 nas pausas. Comece os
    próximos vídeos dela já em 15.

- **"Flacidez" (23/12, `projetos/flacidez/`):** chegou com o tema e sem destaque, observação nem música; editado sem
  perguntar no padrão de agora (`montar_video.py` e `montar_plano.py`, copiados do "Boca Rosa" sem a pausa nem os
  clipes). Ela sentada na cadeira clara do consultório, 5 takes (aberto de frente, dois de lado, o longo de frente com
  as cinco histórias e um de perto no fim); a tela preta do CapCut (72,87 s em diante) saiu.
  - **a ideia do vídeo, tirada da fala:** as cinco histórias ("Vejo quem emagreceu... teve filho... treinou pesado...
    pegou sol... herdou uma pele mais fina") alternam o plano a cada uma (aberto, 1,2x, aberto, 1,2x, aberto), cada uma
    com a sua maiúscula, e o fecho "E TODAS TÊM FLACIDEZ" vem em P&B (1,35x), palavra por palavra. **A música conta
    junto:** "Sona" (Valante, Epidemic Sound, deep house, 120 por minuto) tem um respiro sem grave de 16 s; começando o
    arquivo em 15,95 s, a batida cheia entra com o vídeo, o respiro cai na 5ª história, no P&B e na reflexão, e a batida
    volta em 48,0 s, junto do "Os bioestimuladores de colágeno" e do zoom dele (medido no mix: grave de 35 para 8 em
    32,0 s e de volta a 37 em 48,0 s);
  - cada maiúscula entra de um jeito: o 30 do "MENOS DE 30 ANOS" contando de 10 até ela dizer "30" (algarismos
    tabulares, para a linha não andar), palavra por palavra, saindo do desfoque ou aparecendo no lugar;
  - legenda a **1240 px**: o mais escuro do quadro (o cabelo) fica entre 1120 e 1280; abaixo, a saia branca e o
    mármore. O meio da linha passa pela blusa creme (fundo claro sem sombra, como no "Menos é mais");
  - **sem imagens de banco:** pensei em ilustrar cada história com um vídeo (Mixkit), mas a busca no site foi
    bloqueada nesta sessão; ficou só o vídeo dela.
  **2ª versão ("no 'não é cedo demais' até 'a idade nem seja o motivo' quero em preto e branco"; "no outro take, antes
  de voltar para o ângulo, enquadre ele melhor"; "dá para aperfeiçoar ainda mais"):**
  - **P&B no 1º take de lado inteiro** (5,47–8,87 s, a frase cabe certinha nele), com o grave na entrada, além do
    "E todas têm flacidez". `PBS` no `montar_video.py`;
  - **o 2º take de lado reenquadrado:** vinha com ela à direita, o espelho grande ocupando a esquerda e muito teto. Agora
    1,2x com ela no meio e o rosto a 37% da altura (fica parecido com o take anterior), e 1,35x no "mas aqui no
    consultório";
  - **os cortes secos dela escondidos:** dentro do take longo ela emendou trechos (diferença entre quadros > 4x a
    mediana em volta: 20,03, 23,10, 27,93, 30,33, 32,33, 36,10, 42,93, 47,97, 54,23 s, e 67,0 s no de perto), e na 1ª
    versão três deles caíam no meio de um plano fechado e apareciam como pulo. Agora o vídeo é uma lista de planos
    (`PLANOS`), cada um com o seu recorte, e todo corte dela abre um plano novo (o script confere). Procure esses cortes
    em todo vídeo dela antes de pôr os zooms; os sons das trocas saem da mesma lista (`montar_plano.py`).

- **"Caso celulite" (29/12, `projetos/caso-celulite/`, envio "Caso de paciente"):** a paciente de 21 anos (celulite e
  pele sem firmeza; subcisão e bioestimulador). O vídeo dela veio pela página, sem destaque, observação nem música; as
  três fotos (o antes, a marcação a lápis branco e o depois) e o vídeo do procedimento (as mãos de luva com a seringa
  junto da marcação, sem rosto) vieram **pelo chat** ("essas são as fotos para você adicionar"). Ficam em
  `fotos-originais/` e `assets/broll-orig/`, fora do git. Ordem: `montar_video.py`, `preparar_midia.py`,
  `montar_plano.py`. Editado sem perguntar no padrão do "Flacidez" v2 (`PLANOS`, legenda a 1240, P&B, motion final):
  - **cada imagem na fala dela e no corte dela:** o antes numa faixa de cantos arredondados no alto (700×560, acima da
    cabeça; o cabelo começa a ~685 px) no "Essa foto é o antes do procedimento" (o trecho dela inteiro); a marcação em
    tela cheia chegando devagar no "Subcisão para soltar os septos que tracionavam a pele"; o vídeo do procedimento em
    tela cheia, com tranco de zoom, no "e bioestimulador de colágeno para devolver a firmeza" (o trecho dela inteiro); o
    depois na faixa no "Olha esse depois"; e o par no "A diferença é gritante" (o antes no corte dela, o depois e o fio
    no "diferença"), **na mesma escala de corpo** (a largura do quadril igual nos dois lados: o depois veio mais perto).
    `preparar_midia.py` confere a folga do glúteo nos quatro lados de cada recorte; as fotos convertidas de P3 para sRGB;
  - **P&B na fala da paciente** ("Nádia, eu sei que eu sou nova, mas as celulites me incomodam muito"), como uma
    lembrança, a 1,35x;
  - **a música conta junto:** "Coastal" (Heyson, Epidemic Sound, deep house, 120 por minuto). Começando o arquivo em
    94,2 s, a batida cheia vai só no gancho, o respiro (bumbo e baixo) começa no "Ela chegou até o consultório", a pausa
    de 1,5 s cai no "o que somou muito no resultado" e a batida cheia volta (o bumbo de 128,5 s do arquivo) no "Olha
    esse depois", com a foto e o brilho;
  - **o motion final saiu da entrega do Flacidez v2:** o render do projeto motion-final e a foto dele se perderam no
    reinício do ambiente (a logo voltou nos anexos). Baixei só as partes da página com o fim do arquivo (e o começo, onde
    está o índice do mp4) e cortei os quadros em que o cartão já cobre a tela inteira (0,417 s em diante); os sons dele
    entram como efeitos nos mesmos instantes (whoosh, sparkle, lápis, click-soft). Se a foto dele voltar, refaça com
    `motion-final/preparar.py` e renderize.
  **2ª versão ("gostei bastante, só que no começo, até lá pelos 20 segundos, faltou algo pra chamar a atenção, alguma
  imagem do paciente"; "pra prender a pessoa do começo até o final"):**
  - **o gancho é o resultado, já no 1º quadro**, e a 1ª imagem da paciente não pode esperar 17 s. Na 2ª eu pus o antes
    em cima e o depois embaixo **em tela cheia**, sem ela, abrindo como uma porta no "Ela chegou": **recusado na 3ª**
    ("nos 3 primeiros segundos, a foto ocupando a tela inteira e não mostrando a Nádia; achei que ficou muito
    exposto"). **O vídeo abre sempre com ela na tela.** Agora o gancho é o par no alto, acima da cabeça dela (o mesmo
    do "A diferença é gritante"), os dois lados juntos já no 1º quadro (só o antes, sozinho na metade esquerda, ficava
    torto), assentando de 0,95 para 1 com o fio crescendo e o brilho, e esmaecendo antes do "Ela chegou";
  - **as imagens dela mais cedo, cada uma na fala:** o procedimento no "que chegam aqui no consultório", a marcação no
    "Celulite e pele sem firmeza na região do glúteo e da coxa" (corte seco), o antes no "Essa foto é", e no "Subcisão"
    outro trecho do procedimento, cortando para o de perto no "e bioestimulador". Três trechos do vídeo do procedimento
    (`PROCS` no `preparar_midia.py`), cada um com tranco de zoom;
  - "o que somou muito no resultado" fecha a 1,35x na pausa da música e abre no "Olha esse depois", com a batida;
  - **CSS de camada própria por cima da tela cheia:** uma regra genérica (`.cheia img`, `object-fit: cover`) pegava as
    fotos de outro bloco e as ampliava 2x. Confira cada recorte no snapshot, não só na folha do `--conferir`.

- **O nome é Dra. Nádia Resende, com S** (o Whisper escreve "Rezende"/"Rezegues": corrija sempre).

- **Ela trabalha com glúteo**, não com rosto: harmonização corporal (glúteo, gordura localizada,
  celulite, flacidez de coxa). As fotos de antes e depois e das famosas são de corpo; enquadre pelo
  corpo (`"foco_fotos": "corpo"`, o padrão) e confira no snapshot que o glúteo aparece, nunca só o
  rosto.
- **Voz intacta**, legenda só quando ela fala, sombra nas letras: como no CLAUDE.md da imobiliária.
- **Legenda na frente dela** (`"legendas_na_frente": true`): nas referências o texto nunca passa
  atrás da pessoa.
- **Cada foto só enquanto ela fala daquilo**, como os cards de preço da imobiliária: entra na
  palavra que a chama e sai antes do assunto seguinte.
- **Antes e depois lado a lado, na mesma escala:** o antes à esquerda; o corpo do mesmo tamanho e
  na mesma altura nas duas fotos (o gerador alinha pela silhueta; confira e acerte `foco`/`zoom`). Sem `layout` pedido: par de antes e
  depois em `cards` na primeira vez e `dividida` quando ela comenta os detalhes; várias famosas em
  `dividida` (carrossel); uma famosa ou um resultado em `atras`; um resultado para impressionar em
  `cheia`, curto (2 a 4 s).
- **Siga as referências à risca.** Nada de cards, listas, selos ou etiquetas animadas (na v2 da
  Virgínia eu enchi o vídeo de motion e a cliente recusou: "não quero esses cards"). O que entra é
  o que as referências têm: legenda, tela dividida, foto no fundo ou em tela cheia, troca de plano,
  luz e flash nas transições, e som em cada evento.
- **Abertura do quadro:** a única animação. Os vídeos de famosas são um quadro ("Caso <famosa>"),
  e cada um abre com uma tela cheia, como a vinheta de um quadro, logo depois do gancho (na
  Virgínia, depois de "mas eu vou te contar agora"). Para não cobrir a fala, o vídeo ganha uma
  pausa de 2,4 s ali (`"pausas"` no plano, aberta pelo `reenquadrar.py`; a voz não muda, a mixagem
  lê de `assets/video/voz.wav`). **Delicada e feminina**, na estética da referência 1: o vídeo da
  famosa ao fundo em tom quente (ela gostou da famosa atrás), véu nude no alto, luz pêssego,
  brilhos pequenos, Poppins fina ("CASO" espaçado, o nome, a frase do gancho) entrando em fade com
  desfoque, som `brilho`, luz com whoosh leve na entrada e na saída. A primeira (preto e branco,
  letra pesada, tremor, som de impacto) ela achou pesada. Modelo:
  `projetos/gluteo-virginia/abertura.py`, montado com `"extras"`.
- **Quadro "Bate-bola com Dra. Nádia"** (perguntas rápidas, pergunta fora da câmera e ela
  responde). A primeira versão (abertura com véu nude, flash branco, legenda palavra a palavra) ela
  achou básica e mandou dois modelos para seguir o mais perto possível:
  - **abertura como a do bate-bola de uma doutora:** cursor de mouse em pixel clica nela duas vezes
    (cada clique fecha o plano, do 4K), estrelas douradas estouram e ficam girando, imagem quente com
    grão, "★ Bate Bola com" digitado em Poppins creme e o nome à mão em **Pinyon Script** (ali a
    letra cursiva é o modelo: ela só não quer cursiva nas legendas), trancos de zoom, barras
    coloridas de TV com bipe e corte. Música de abertura (CC BY, crédito no post) e pausa de 1,6 s
    depois do título;
  - **textos e legendas como os da Nina Secrets:** cada pergunta vira um texto em duas linhas, o tema
    em negrito e o resto regular (estilo `texto`, Poppins 400 44 px, palavras com `"b": true` em
    negrito); as respostas com a mesma tipografia, a palavra que pesa em negrito; cortes secos (sem
    flash) e as reações em preto e branco (`"pb"`), com um whoosh.
  Na terceira versão ela corrigiu: (1) a abertura só começa **depois** de ela dizer o título, como no
  modelo (pausa de 4,4 s logo depois da fala); (2) no fundo, **trechos dela falando**, nunca a imagem
  parada (pegou ela de olho fechado): `broll.py`, com a piscada medida quadro a quadro pelo mediapipe
  (blendshape `eyeBlink` < 0,35 em todos os quadros; precisa de `apt-get install libegl1`; medir pelo
  escuro do olho falha, os cílios e o delineado dela ficam escuros de olho fechado) e só onde ela fala;
  (3) **estrelas chapadas como as do modelo** (sem contorno, sem degradê: amarelo #DCAB55 e algumas
  caramelo #7C4D27, poucas e espalhadas), não douradas com brilho; (4) no fim, **nem aspas nem emoji**: só a
  frase, maior e em negrito (aspas abertas sem fechar ela notou na hora, e pediu para tirar o ✨ que pus no
  lugar); (5) Resende com S; (6) **um clique só**: o cursor clica e no mesmo instante entra a abertura
  inteira (com dois cliques o vídeo pulava para o trecho de perto sem nada e ela achou que bugou).
  (7) **emenda sem tranco:** depois ela notou um pico no som na entrada do quadro: a pausa caía no começo do
  "Nádia" da pergunta seguinte (a palavra partia ao meio) e o corte seco estalava. A pausa vai num silêncio
  medido (a frase acaba em 2,56 s, a pergunta começa em 2,90: pausa em 2,83, último quadro de olho aberto),
  com rampas de 25 ms (`reenquadrar.py`, só no fundo, nunca na voz); a música sobe do silêncio meio segundo
  antes do clique e a batida forte cai nele (`PICO_SFX` 0,5333); e a troca para o trecho de perto é uma
  transição de zoom (o quadro dela mergulha com desfoque e o trecho chega focando), sem esmaecer duplo.
  (8) **Sem estrelas e sem barras de TV:** em 16/11 a cliente recusou as estrelas, a entrada do quadro e a
  "tela falhada" (as barras coloridas com bipe), mesmo sendo do modelo. Quatro opções que mandei (pinceladas,
  luz dourada com bolinhas, moldura em arco, clique abrindo um círculo) ela achou **infantis**: quer algo
  **profissional, como a abertura de um programa de TV**. Gostou mais do arco (mas "bugou": dentro dele o trecho
  de perto se misturava com a imagem parada, imagem dupla) e da moldura de papel do título nas pinceladas. Agora
  o `abertura.py` tem `tv-arco` e `tv-cheia` (`python3 abertura.py ESTILO`): painéis retos caramelo/marrom com
  creme por cima sobem e revelam, o título na moldura de papel com as palavras subindo de uma máscara e um
  brilho, e os painéis voltam para a pergunta; toda troca de imagem fica escondida atrás dos painéis (nada de
  esmaecer uma imagem sobre a outra). Use o que ela escolher como padrão do script. Fica de todos: o título
  dito antes, os trechos de perto, a música, o nome em Pinyon.
  (9) **Sem bug nenhum:** ela notou o rosto parado, a música demorando a começar e a pele "muito branca, sem
  saturação" no quadro. Regras: **nunca uma imagem parada à vista** (na pausa o vídeo para: os painéis cobrem o
  rosto antes de ela parar e só descobrem com o vídeo andando; confira com `freezedetect` no render final);
  **a música entra quando ela termina a fala** (2,56 s; a batida forte do arquivo em 0,33 s) e a cauda some
  por baixo da pergunta, sem buraco de silêncio; **a cor do vídeo dela nunca muda** (nada de sépia, filtro
  quente, vinheta ou grão nos trechos de perto: eles têm que ficar iguais ao vídeo; grão só no fundo nude).
  Modelo: `projetos/bate-bola/montar_plano.py`, `broll.py` e `abertura.py`. O vídeo veio com música: o áudio
  fica como está, só entram a música da abertura e os efeitos.
- **Vídeo já montado, em vários takes, com luz e enquadramento diferentes** (Caso de paciente, 16/11: "uniformize a
  iluminação e os tons... e o enquadramento"): `scripts/separar_takes.py` corta o original 4K nos cortes do
  `analisar.py` (no quadro exato, passando antes para 30 quadros/s) e o `enquadrar.py` iguala os takes. Opções que
  esse vídeo pediu: `--passar 06` (a foto da paciente que a própria cliente pôs no meio entra como veio),
  `--sem-tripe 01,03,10,11` (câmera andando de propósito atrás dela: o tripé desfaria o movimento),
  `--tamanho mediana` (um take bem mais perto puxaria todos para um zoom forte) e `--cor-pela luz` (só o brilho;
  a 1ª versão usou `--cor-pela pele`, que mexia no balanço de branco, e ela pediu "alterando apenas a iluminação";
  pela parede, três takes na frente da madeira e um com a sala inteira saíam azulados). Confira
  numa grade antes/depois com um quadro de cada take. O vídeo sem ajuste fica em `video-sem-ajuste.mp4`; a voz
  vem do original (`"video_original": "assets/video/original.mov"`). Modelo: `projetos/caso-paciente/montar_plano.py`.
- **Legenda no top escuro dela** quando o colo e a parede são claros (y ≈ 1290 no Caso de paciente); na tela
  dividida o vídeo desce e o rosto dela fica nessa altura: ali a legenda sobe para logo abaixo da emenda (y ≈ 1010).
- **Celular em 31,58 quadros/s:** o Bate-bola chegou em 600/19 fps. O `novo_projeto.sh` e o
  `reenquadrar.py` passam tudo para 30 (os da composição) antes de contar quadros.
- **Legendas:** como nas referências, pequenas (Poppins 700, 46 px; `legenda-forte` 800, 64 px
  para a palavra que pesa), letras juntas (`tracking.legenda` -0.04), numa linha, na altura do
  peito dela (meio do bloco em y 1040, no top), a mesma em todo o vídeo, inclusive na tela
  dividida e na foto em tela cheia (na v1 a da foto ficou baixa demais). A frase entra inteira e
  troca seca (`"legendas_modo": "corte"`): uma nunca aparece com a anterior ainda na tela (na v1,
  "ter feito" ainda saía quando "harmonização glútea" entrou). **Nada de letra cursiva.**
- **Tela dividida meio a meio e esfumada** (`corte` 960, `"esfumado": true`, `"dissolve": 0.32`, a divisão bem esfumada na parte da famosa, como ela pediu no envio da Virgínia, referência 1):
  a famosa em cima, com o glúteo no meio da metade dela (`foco` no glúteo e `zoom` ~1.25), a
  biomédica embaixo; só enquanto ela fala do vídeo da famosa.
- **Não corte nem reenquadre o vídeo dela.** No Bate-bola ela pediu o vídeo "do jeito que ele tá":
  as trocas de plano aberto/fechado (`enquadramentos`), os trancos e o zoom lento pareceram cortes.
  Deixe um enquadramento só, escala 1, sem `zoom_lento`; o movimento fica nas animações por cima
  (abertura, textos) e nos efeitos que o modelo usa (preto e branco nas reações).
- **Fotos de pacientes são sensíveis:** ficam só no projeto local (`fotos-originais/` e
  `assets/fotos/` estão fora do git) e na página de envio; nunca em artefato publicado.
