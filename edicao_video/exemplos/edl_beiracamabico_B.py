# Rota do Sol / Beira cama de linha com bico - proposta B v2 (takes da pasta "Teste": tapetes caindo, SEM ela aparecer - pedido do cliente)
# Sem a parte em que ela aparece sobram 7,09 s de imagem para 10,3 s de narracao: parado em camera lenta, queda em tempo real.
# A fonte e 120 fps, entao a camera lenta fica fluida.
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
# Tapete parado em camera lenta (parado a 0.531x, queda a 1.00x), queda em tempo real; troca de take ja na queda do tapete. Gerado por gen_shots_B.py
SHOTS = {
    0: [(0.0, "IMG_8732", 0.0, Z0, {"speed": 0.5309 / SPEED}),
        (0.7535, "IMG_8732", 0.4, Z0, {"speed": 1.0000 / SPEED}),
        (1.4335, "IMG_8732", 1.08, Z0, {"speed": 0.5309 / SPEED}),
        (2.4506, "IMG_8732", 1.62, Z0, {"speed": 1.0000 / SPEED}),
        (3.1306, "IMG_8732", 2.3, Z0, {"speed": 0.5309 / SPEED}),
        (4.355, "IMG_8732", 2.95, Z0, {"speed": 1.0000 / SPEED}),
        (4.465, "IMG_8733", 1.1, Z0, {"speed": 0.5309 / SPEED}),
        (4.8417, "IMG_8733", 1.3, Z0, {"speed": 1.0000 / SPEED})],
    1: [(0.0, "IMG_8733", 1.8916, Z0, {"speed": 1.0000 / SPEED}),
        (0.0284, "IMG_8733", 1.92, Z0, {"speed": 0.5309 / SPEED}),
        (1.2716, "IMG_8733", 2.58, Z0, {"speed": 1.0000 / SPEED}),
        (1.9116, "IMG_8733", 3.22, Z0, {"speed": 0.5309 / SPEED})],
    2: [(0.0, "IMG_8733", 3.4616, Z0, {"speed": 0.5309 / SPEED}),
        (0.5433, "IMG_8733", 3.75, Z0, {"speed": 1.0000 / SPEED}),
        (0.6933, "IMG_8734", 0.2, Z0, {"speed": 0.5309 / SPEED}),
        (1.07, "IMG_8734", 0.4, Z0, {"speed": 1.0000 / SPEED}),
        (1.69, "IMG_8734", 1.02, Z0, {"speed": 0.5309 / SPEED})],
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
CAPTION_Y_BY_INDEX = {1: 520, 2: 540, 3: 520, 4: 540, 6: 520, 7: 520, 8: 540, 9: 560, 10: 540, 11: 580}   # faixa listrada de cima do tapete
_SY = {0: 540, 5: 560}
STACK_DY_BY_INDEX = {i: y - STACK_C0 for i, y in _SY.items()}
SMALL2_DY_BY_INDEX = {0: -45}
