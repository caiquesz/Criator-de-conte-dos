# Reels Cor e Arte Artesanato — edição em HyperFrames

O vídeo chega já cortado. Esta pasta só adiciona as camadas de edição — legendas, títulos/destaques,
zooms, transições e efeitos sonoros — no estilo medido nas referências (ver [STYLE.md](STYLE.md)).
Cada vídeo tem o seu plano em `edits/<nome>.json`; os vídeos e renders ficam fora do git.

| Vídeo | Plano |
| --- | --- |
| Mantas natalinas | `edits/mantas-natalinas.json` |
| Live de Black Friday | `edits/black-friday.json` (voz tratada com `eq`) |
| Tapetes de porta | `edits/tapetes-porta.json` (voz tratada com `eq`) |
| Última live do ano (7 de dezembro) | `edits/loja.json` (estilo da INID; voz tratada com `eq`; o vídeo já vem com transições de celular, que ficam livres) |
| Capas de almofadas bordadas (R$35,00) | `edits/almofadas.json` (estilo atual, Dani Fernandes; só takes de produto; um bloco por vez, sem zoom) |
| Tapete Carrara (1,5 × 2 m) | `edits/tapete-carrara.json` (estilo atual: tudo centralizado no meio da tela, duas linhas por bloco, um destaque a cada dois blocos, texto com movimento, sans Regular e sombra um pouco mais forte por causa da sala clara) |
| Tapete Dunas (1,5 × 2 m, várias cores) | `edits/tapete-dunas.json` (mesmo estilo do Carrara v5: centralizado no meio, duas linhas, 10 destaques em 19 blocos, texto com movimento) |
| Tapete Cairo (1,5 × 2 m, bordado) | `edits/tapete-cairo.json` (mesmo estilo do Dunas; sombra um pouco mais forte só nos blocos sobre os tapetes dobrados de estampa miúda, campo `shadow` do bloco) |
| Beira cama de malha (R$45,00) | `edits/beira-cama.json` (estilo atual, blocos centralizados a pedido do cliente; rosto dela aparece no alto em alguns takes: blocos desviam) |

## Fluxo

```bash
# 1. padroniza o vídeo, trata a voz, lista os cortes, transcreve e recorta a pessoa no gancho
tools/prepare.sh ~/Downloads/video-cortado.mp4 black-friday 4.5 eq
#                                               nome         fim do gancho (0 = sem recorte)
#                                                                eq = corrige voz estridente/fina

# 2. plano de edição: copie edits/exemplo.json para edits/<nome>.json e preencha
#    (palavras pelo id da transcrição: w0, w1, …; transições nos tempos de assets/cuts/<nome>.txt)

# 3. acha o rosto em cada quadro (para a legenda nunca ficar no rosto; precisa de opencv-python-headless)
python tools/faces.py edits/black-friday.json
# 3b. abertura com texto atrás da pessoa (como a INID): recorte só do gancho, limpo
npx hyperframes remove-background gancho.mp4 -o gancho-cut.webm --quality best   # gancho.mp4 = 0 a FIM do vídeo
python tools/refine_matte.py edits/black-friday.json gancho-cut.webm 0 FIM       # -> assets/cutout/<nome>-gancho.webm

# 3c. estilo atual: posiciona os blocos de texto onde o fundo é mais escuro
python tools/place_blocks.py edits/black-friday.json

# 4. gera a composição (index.html + compositions/)
#    e confere que nenhuma letra sai da área segura do Reels (empurra o bloco que passou)
node tools/build.mjs edits/black-friday.json && node tools/fit_lines.mjs edits/black-friday.json --fix   # 10 px entre as linhas
node tools/build.mjs edits/black-friday.json && node tools/safe_check.mjs edits/black-friday.json --fix

node tools/build.mjs edits/black-friday.json

# 5. confere
npx hyperframes check
npx hyperframes snapshot --at 0.5,1.5,8

# 6. renderiza e normaliza o áudio para Reels
npx hyperframes render --quality delivery --output renders/black-friday-render.mp4
tools/finish.sh renders/black-friday-render.mp4 renders/black-friday-final.mp4
```

A transcrição usa `faster-whisper` (`pip install faster-whisper`, modelo `large-v3-turbo`).
O rosto usa o detector YuNet do OpenCV (`pip install opencv-python-headless`; o modelo, MIT, é baixado na primeira vez).

## Voz (`tools/voz.sh`)

Só equalização, compressão leve e volume: a voz continua a mesma (a altura medida antes e depois não muda).
Sem `eq`, a voz é só nivelada em −16 LUFS, para os cliques ficarem na mesma proporção das referências.
Com `eq`: corte de ronco abaixo de 105 Hz, +3 dB de corpo em 300 Hz, −4 a −4,5 dB na faixa estridente
de 2,4–4,3 kHz e compressão 2,2:1. É cerca de metade da diferença medida contra as vozes das referências.

## edits/<nome>.json

| Campo | O que faz |
| --- | --- |
| `video.src`, `video.focus` | vídeo base e ponto de foco do zoom (rosto) |
| `fix` | correções de palavras da transcrição: `{ "w4": "Cor e Arte" }`; `""` apaga a palavra |
| `captions` | `mode: "type"` (ref B, loja de decoração): blocos de 1–3 palavras escritos letra a letra, presos pela linha de baixo `bottom` (≈ 1470); `keys` marca a palavra que vende (`"w15"`, `"w57-w58"` ou `{ "k": "w99", "lead": 2, "align": "right" }`), que fica grande (`keySize`) com as palavras antes dela pequenas em cima (`leadSize`); `size`, `weight`, `keyWeight`, `leadWeight`, `maxWords`, `maxChars`, `target` (tamanho preferido do bloco), `weakCost`. Sem `mode` (padrão atual, INID): legenda clássica por frase (`y`, `yAt`, `faceGap`, `maxY`, `emph`, `weight`, `tracking` em em, `fadeIn` em segundos, `shadow` em CSS text-shadow); `place: "above"` põe a legenda acima da cabeça em cada plano, desviando do rosto nas transições (`aboveGap`, `minY`, `maxY`), e no meio da tela nos planos sem rosto (`centerY`); usa `assets/faces/<nome>.json` de `tools/faces.py`. Sempre branca; `color` troca, e `"auto"` escolhe por plano |
| `breakBefore` | força quebra de legenda antes dessas palavras |
| `cutout` | recorte da pessoa: `src`, `dur` e `windows` (trechos em que ela fica na frente do texto). No estilo atual, só na abertura, com o recorte limpo por `tools/refine_matte.py` |
| `motionBlur` | `true` liga o desfoque de movimento do HyperFrames (chicotes e zooms) |
| `titles[]` | gancho, destaques e tópicos: `from`/`to` (palavras que saem da legenda), `y`, `align`, `padX`, `enter` (`blur-rise`, `blur`, `type`, `type-sync` (letra a letra no ritmo da fala, cada letra desfocada → nítida), `chars` (um caractere por vez, para números), `cut`, `pop`), `exit` (`blur`, `cut`), `end` ou `hold`, `sfx` (`each`, `first`, `whoosh`, `none`), `captions: "after-speech"` (legenda volta logo depois da fala), `dim` (escurece o fundo; não usar, o cliente não gosta) e `lines[]` com `gap`, `justify` e `tokens[]` (`w` palavra que dispara, `t` texto, `s` estilo `sans`/`sans-sm`/`serif`/`serif-up`/`num` (número gigante em degradê)/`badge`, `size`, `enter` próprio) |
| `blocks[]` | blocos de tipografia do estilo atual (palavra-chave em Cormorant Garamond Italic + Poppins Light); ver STYLE.md, "Como aplicar". `blockFade` (0,18 s), `blockLead` (0,05 s), `blockEnter: "rise"` e `blockExit: "blur"` (movimento do texto), `shadow` no bloco (sombra própria daquele bloco, para estampa muito miúda), `blockShadow`, `blockClick: "key"` (clique em toda palavra-chave), `clickVol`; em cada bloco `zone` [y mín, y máx] e `side` (left/right/center) para o `place_blocks.py`, ou `fixed` com `x`/`y`; tokens com `join` ficam colados ("R$35,00"); `safe` no plano muda as margens do Reels; `center: true` centraliza todos os blocos (`centerY` muda a altura, 960 = meio da tela; `centerLift` quanto pode subir para fugir dos botões); `texturePenalty` (ex.: 0,8) faz o `place_blocks.py` fugir de estampa miúda; `keyWidth`/`keyMax` dão o tamanho automático da palavra-chave; `blockSansWeight` (300 ou 400) |
| `fadeOut` | fade para preto no fim, em segundos |
| `cards[]` | trecho do vídeo num retângulo (não usado: o cliente não quer cards de B-roll) |
| `zooms[]` | `{ t, scale, origin }` salto de zoom seco; com `dur` vira zoom suave; `sfx: "whoosh"` põe o som no salto |
| `cuts[]` | instantes dos cortes que já existem no vídeo (a legenda não atravessa um corte depois que a fala acabou) |
| `transitions[]` | `{ t, type }` com `inid` (estouro de luz da INID; o cliente já põe as transições dele, então em geral fica vazio), `flash`, `silhouette`, `leak`, `whip` (com `dir`: `left`/`right`) ou `zoom`, no instante do corte; `sfx` (`click`, `whoosh`, `none`) e `core` (força do estouro de luz) |
| `sfx[]` | efeitos extras `{ t, name: "click" \| "whoosh" \| "pop", vol }` |
| `sfxVolume` | muda o volume padrão (`click` 1, `whoosh` 0,6, `pop` 0,5) |

`node tools/build.mjs` reescreve `index.html` e `compositions/`: edite o plano, não o HTML gerado.

## Fontes

`assets/fonts/`: Poppins (200–800), Cormorant Garamond Italic (variável; a serifada do estilo atual,
escolha do cliente) e Playfair Display (estilos antigos). Todas do Google Fonts, licença SIL Open Font License.

## Efeitos sonoros

`assets/sfx/click-*.mp3`: "Mouse click sounds" por Masgame, CC0 (Openverse/Freesound).
`assets/sfx/whoosh-*.mp3` e `pop.mp3`: biblioteca do HyperFrames (licença Pixabay).
