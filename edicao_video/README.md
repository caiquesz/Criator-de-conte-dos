# Kit de edição de Reels (agência Nux)

Scripts para montar Reels 1080x1920 a partir dos takes do Drive. Eles cuidam dos cortes de respiração, da voz acelerada com o tom mantido, do b-roll mudo, das legendas em libass e dos SFX discretos.

## Preparar um ambiente novo

```bash
./setup.sh   # instala as dependências, baixa as fontes (Google Fonts, OFL) e gera os SFX em sfx/
```

As pastas `fonts/` e `sfx/` são geradas pelo `setup.sh` e não vão para o git.

## Fluxo

1. **Baixar os takes** do Drive para uma pasta própria, por exemplo `dl/`.
2. **Transcrever** (faster-whisper large-v3, palavra a palavra):
   `python3 -I transcribe.py dl work/words.json "*.MOV"`
3. **Achar o início e o fim reais da fala** e as respirações:
   `python3 -I envelope.py dl/IMG_0001.MOV work/words.json env.png`
   O resultado vira `WORD_FIX` no EDL.
4. **Escolher os trechos de b-roll**:
   - `takestrip.py` gera a tira de frames;
   - `darkbands.py` mostra as faixas escuras onde cabe legenda branca.
5. **Escrever o EDL.** Veja `exemplos/edl_beiracama_v1.py`. Ele define `AUDIO` (trechos da narração), `SHOTS` (b-roll por trecho), `CAPTIONS` e as posições das legendas.
6. **Montar o vídeo limpo**:
   `python3 -I render_video.py edl.py <base> work/clean.mp4 work/timeline.json`
7. **Conferir a legibilidade** de cada legenda:
   `python3 -I legibility.py work/clean.mp4 work/final_caps.json`
   O `final_caps.json` sai do `finalize`. Gere-o antes com `--still`.
8. **Legendas, SFX e encode final**:
   `python3 -I finalize.py edl.py <base> work/timeline.json work/words.json work/clean.mp4 work/final.mp4 [--still t1,t2]`
9. **Folha de contato** com a área segura:
   `python3 -I sheet.py work/final_still_ 1.0,2.0 sheet.jpg`

## Padrão Rota do Sol

**Voz**
- Narração a 1.1x com o tom mantido. Orgânicos minimalistas ficam em 1.0x.
- Sem processar a voz: só ganho fixo, com o alvo perto de −24 LUFS.
- Corte dos "pode ir" e das respirações. Nunca cortar frase ou informação.
- Início de cada take: conferir se a fala já começa no primeiro frame (envelope em −10 dB logo no 0 s). Se começar, procurar outro take com silêncio antes da primeira palavra (no favo de mel o gancho saiu do 9243 por isso). Fade de entrada curto (5 a 10 ms) para não comer o ataque.

**B-roll**
- Sempre mudo e em tempo real (`RT`).
- Sem zoom exagerado.

**Legendas**
- Brancas, centralizadas, sem borda e sem sombra. O cliente recusou a sombra suave no favo de mel ("borda preta"): em vez dela, cada legenda vai para onde o fundo é escuro o tempo todo, e o b-roll pode ficar um pouco mais lento para isso (0,8x a 0,9x).
- A sombra suave (`SOFT_SHADOW=1 SHADOW_ALPHA=40 SHADOW_BLUR=9 SMALL_SHADOW_ALPHA=20 SMALL_SHADOW_BLUR=4`) só saiu no beira cama; não usar sem pedir.
- Base: Manrope ExtraBold, tamanho 64.
- Destaque: palavra grande Instrument Serif (`BIG_EM` 160) com a linha pequena em caixa alta, espaçada. A partir do favo de mel a linha pequena é a Lora SemiBold (serifada, mais cheia e delicada): `SMALL_FONT = "Lora SemiBold"`, `SMALL_EM = 34`, `SMALL_SP = 6` na EDL. Antes era Manrope SemiBold 31.
- Poucos destaques; o destaque do nome do produto fica no centro da tela.

**SFX**
- Click na linha pequena.
- Pop na palavra grande.
- Teclado no texto digitado.
- Para um vídeo sem efeitos sonoros, use `SFX_OFF = True` na EDL ou `NO_SFX=1` no `finalize` (o beira cama saiu assim a pedido do cliente).

**Encode final**
- x264 High, nível 4.1, `CRF` 17 com teto `MAXRATE` de 20M; AAC 192k 48 kHz estéreo.
- O teto deixa o arquivo com cerca de 50 MB por 20 s, mais leve para tocar no celular e no app.

**Posicionamento**
- Nunca cobrir rosto.
- Destaque em cima da cabeça de quem fala: `STACK_X_BY_INDEX` desloca o stack na horizontal para centrar na cabeça (no favo de mel ela fica à direita do centro e o lado esquerdo é parede clara). O topo do stack fica em y ≥ 285.
- Ficar dentro da área segura: y entre 285 e ~1400. Abaixo disso a legenda do Instagram (perfil e texto do post) cobre a legenda do vídeo: legenda base com centro até ~1340, destaque com a palavra grande terminando até ~1360 (pedido do cliente no beira cama).
- Sobre fundo escuro, com nota de legibilidade ≤ 0.03.

**Variações e pergunta final**
- Anúncio e orgânico usam cada um só a sua própria narração.
- Pergunta final do orgânico: efeito de digitação, 3 linhas, no meio da tela, sem caixa (`typebox`).
