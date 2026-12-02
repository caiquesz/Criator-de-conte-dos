# Edição: "Promoção de Natal" — Auto Escola Lara

Reels de 27 s (1080x1920, 30 fps, -14 LUFS) feito com os 5 takes do Drive (4K 120 fps).

- **Base**: `prep.py` corta as sobras de cada take e junta tudo em 1080x1920 / 30 fps (`base.mov`).
- **Tempo das palavras**: alinhamento forçado (`../alinhar.py`, texto em `dados/texto.txt`).
- **Gancho**: selo minimalista "PROMOÇÃO DE NATAL" abaixo do rosto (não cobre a cabeça), presente cai no
  "presente de Natal", treme e solta a **CNH** no "tão sonhada CNH?". Zoom de impacto na abertura.
- **"Não é sorteio"**: carimbo com tremida da câmera.
- **Cena verde (paleta da Lara, limpa, só com neve leve)** abrindo e fechando em círculo:
  "matriculados de DEZEMBRO" → pacote de **5 aulas** (bolinhas numeradas 1–5) **+1 aula grátis** (bolinha laranja
  com anéis) → pacote de **10 aulas** (1–10) **+3 aulas grátis**.
- **Calendário de dezembro/2026** entra no "repetir o exame", com a legenda passando para **acima da cabeça**:
  o **15** é circulado e ganha a etiqueta "1 AULA DE BRINDE"; no "marcação" o **7** é circulado e entra a faixa
  "MARCAÇÃO ATÉ 07/12"; no "dia 7" uma **tachinha** cai e crava no dia.
- **Final**: logo da Lara.
- **Legenda constante**: Montserrat + destaques em Archivo Black verde com contorno branco.
- **Áudio**: voz tratada, trilha "Christmas Gifts" (Mixkit) ~17 dB abaixo da voz, pops, cliques, sino, brilho,
  carimbo e tachinha (clique + batida).

## Render
```bash
cd edicao_video && ./baixar_assets.sh && cd natal_lara
python3 prep.py <pasta_com_os_MOV> base.mov
ffmpeg -i base.mov -ac 1 -ar 16000 base16k.wav && python3 ../alinhar.py base16k.wav dados/texto.txt dados/palavras.json
python3 timeline.py dados/palavras.json timeline.json
node render_overlay.js /tmp/ov 4
python3 audio.py base.mov /tmp/audio.wav
python3 composite.py base.mov /tmp/ov /tmp/audio.wav promo_natal_lara.mp4
```
Ajustes: tempos das cenas em `SC` (`timeline.py`), visual em `overlay.html` (`build`/`render`).
