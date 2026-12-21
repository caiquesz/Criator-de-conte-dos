# Rota do Sol / Beira cama de linha com bico - proposta B (takes da pasta "Teste": ela segura e solta os tapetes)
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
    0: [(0.00, "IMG_8732", 0.20, Z0, RT),   # marrom -> rosa -> mostarda -> ela
        (3.44, "IMG_8733", 0.00, Z0, RT)],  # vinho (preco) -> cinza -> verde -> ela
    1: [(0.00, "IMG_8733", 1.9933, Z0, RT)],
    2: [(0.00, "IMG_8733", 4.36, Z0, RT),
        (0.225, "IMG_8734", 0.00, Z0, RT)], # vermelho -> mostarda -> ela (final)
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
CAPTION_Y_BY_INDEX = {1: 560, 2: 560, 3: 780, 4: 560, 6: 560, 7: 560, 8: 780, 9: 780, 10: 560, 11: 780}   # 780: abaixo do rosto quando ela aparece
_SY = {0: 540, 5: 540}
STACK_DY_BY_INDEX = {i: y - STACK_C0 for i, y in _SY.items()}
SMALL2_DY_BY_INDEX = {0: -45}
