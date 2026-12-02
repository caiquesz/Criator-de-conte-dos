# Edição: "Promoção de Natal" — Auto Escola Lara

Reels de 24,8 s em **1.1x** (1080x1920, 30 fps, -14 LUFS) feito com os 5 takes do Drive (4K 120 fps).

- **Base**: `prep.py` corta as sobras de cada take, acelera para `SPEED` = 1.1 (imagem a partir dos 120 fps do bruto,
  fala com `atempo`, sem mudar o tom) e junta tudo em 1080x1920 / 30 fps (`base.mov`). Cada take fecha num número
  inteiro de quadros; o `timeline.py` lê esses quadros do `prep.py`, então os cortes caem no quadro certo.
- **Tempo das palavras**: alinhamento forçado (`../alinhar.py`, texto em `dados/texto.txt`) feito na base já em 1.1x.
- **Gancho**: só a legenda, sem título nem desenhos (zoom leve no take 1, com um "soco" na abertura).
- **"Não é sorteio"**: legenda normal (sem card).
- **Cena verde (paleta da Lara)** abrindo e fechando em círculo:
  "matriculados de DEZEMBRO" → pacote de **5 aulas** (bolinhas numeradas 1–5) **+1 aula grátis** (bolinha laranja
  com anéis) → pacote de **10 aulas** (1–10) **+3 aulas grátis**.
- **Calendário** pequeno, no peito (não cobre o rosto), com a legenda passando para **acima da cabeça**. Dois modos
  (`overlay.html?cal=dia` é o padrão; `OV_QS=cal=mes node render_overlay.js …` gera o outro):
  - `dia`: no estilo do ícone do **Calendário do iPhone** (fundo branco arredondado, dia da semana em vermelho e
    número grande em Inter Display Light): "Terça-feira 15", circulado, com o texto "1 aula de brinde" embaixo (sem
    caixa); no "marcação" troca pra "Segunda-feira 7" e entra "Marcação até 07/12"; no "dia 7" o 7 é circulado e uma **tachinha** crava o ícone.
  - `mes`: o mês inteiro em ~60% do tamanho, com 15 e 7 circulados e a mesma tachinha no 7.
- **Final**: sem logo.
- **Legenda constante**: simples e minimalista, toda em Montserrat branca (sem palavra em destaque), palavra por
  palavra; quebra em até 2 linhas equilibradas. Fica no peito e, durante o calendário, acima da cabeça.
- **Áudio**: voz tratada, sem música (a trilha "Christmas Gifts" da Mixkit fica desligada em `audio.py`, `MUSICA`), efeitos baixos (pops, cliques,
  tique-taque, tachinha), sem os "plim" de brilho.

## Render
```bash
cd edicao_video && ./baixar_assets.sh && cd natal_lara
python3 prep.py <pasta_com_os_MOV> base.mov
ffmpeg -i base.mov -ac 1 -ar 16000 base16k.wav && python3 ../alinhar.py base16k.wav dados/texto.txt dados/palavras.json
python3 timeline.py dados/palavras.json timeline.json
node render_overlay.js /tmp/ov 4
python3 audio.py base.mov /tmp/audio.wav
python3 composite.py base.mov /tmp/ov /tmp/audio.wav promo_natal_lara.mp4
# versão com o mês inteiro: OV_QS=cal=mes node render_overlay.js /tmp/ov_mes 4
```
Ajustes: tempos das cenas em `SC` (`timeline.py`), visual em `overlay.html` (`build`/`render`).

## Capa
`capa.html` (1080x1920): quadro do Bruno sorrindo (IMG_7531 em 3,10 s, tirado do bruto 4K) com "Promoção de Natal /
Até 3 aulas grátis / na Autoescola Lara" em Montserrat branca, no peito, dentro da área do grid do perfil (3:4).
```bash
ffmpeg -ss 3.10 -i IMG_7531.MOV -frames:v 1 -vf "scale=1080:1920:flags=lanczos,eq=contrast=1.05:saturation=1.08:gamma=0.98" -q:v 1 /tmp/frame.jpg
# abrir capa.html?bg=file:///tmp/frame.jpg no Chromium (1080x1920) e tirar print de #capa
```
