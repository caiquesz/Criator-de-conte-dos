# Rota do Sol / Beira cama de linha com bico - proposta A (takes da pasta principal: 9 cores no chao, camera de cima)
# Narracao IMG_8731 (anuncio: preco + "clica no link") a 1.1x com o tom mantido. B-roll mudo, em tempo real.
# Legenda minimalista: base no resto, destaque so no nome do produto e no preco.
SRC_DIR = "src"
SPEED = 1.1
FPS = 30
Z0 = (1.0, 1.0, 0.0, 1.0, "lin", (0.5, 0.5))
RT = {"speed": 1 / SPEED}   # b-roll em tempo real
AUDIO = [
    ("IMG_8731", 0.48, 6.47, 2.2, 0.02),    # 0 Beira Cama de Linha com Bico, um dos produtos mais vendidos do nosso site, saindo por apenas R$ 89,90.
    ("IMG_8731", 7.10, 9.70, 2.2, 0.02),    # 1 E olha so a variedade de cores que temos disponiveis.
    ("IMG_8731", 10.10, 12.85, 2.2, 0.02),  # 2 Clica no link abaixo e garanta ja o seu antes que acabe.
]
SHOTS = {
    0: [(0.00, "IMG_8691", 1.00, Z0, RT),   # nome do produto: camera chega por cima do tapete
        (1.40, "IMG_8674", 1.25, Z0, RT),   # mais vendidos
        (3.30, "IMG_8688", 1.50, Z0, RT)],  # preco
    1: [(0.00, "IMG_8681", 1.90, Z0, RT),   # variedade de cores: cortes rapidos
        (0.59, "IMG_8685", 2.10, Z0, RT),
        (1.18, "IMG_8692", 1.80, Z0, RT),
        (1.77, "IMG_8699", 1.80, Z0, RT)],
    2: [(0.00, "IMG_8682", 1.55, Z0, RT),   # CTA
        (1.25, "IMG_8700", 1.50, Z0, RT)],
}
WORD_FIX = {"IMG_8731": {"s0": 0.54, "s21": 7.14, "s31": 10.15}}
N = "IMG_8731"
CAPTIONS = [
    (N, 0, 5, "stack", [(0, "beira cama", "big"), (2, "DE LINHA COM BICO", "small2")], 0.1),
    (N, 6, 8, "base", "um dos produtos"),
    (N, 9, 10, "base", "mais vendidos"),
    (N, 11, 13, "base", "do nosso site,"),
    (N, 14, 16, "base", "saindo por apenas"),
    (N, 17, 20, "stack", [(17, "R$ 89,90", "big")], 0.1),
    (N, 21, 25, "base", "E olha só a variedade"),
    (N, 26, 29, "base", "de cores que temos"),
    (N, 30, 30, "base", "disponíveis."),
    (N, 31, 34, "base", "Clica no link abaixo"),
    (N, 35, 39, "base", "e garanta já o seu"),
    (N, 40, 42, "base", "antes que acabe."),
]
STACK_SFX = {}
SFX_OFF = True
SFX = []
SFX_MUTE = {}
STACK_C0 = 1085
CAPTION_Y_BY_INDEX = {1: 1340, 2: 1340, 3: 1340, 4: 1120, 6: 1320, 7: 1180, 8: 1260, 9: 1320, 10: 1240, 11: 1260}
_SY = {0: 520, 5: 1180}
STACK_DY_BY_INDEX = {i: y - STACK_C0 for i, y in _SY.items()}
SMALL2_DY_BY_INDEX = {0: -45}
