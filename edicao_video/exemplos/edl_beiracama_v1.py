# Rota do Sol / Beira cama de linha com bico - v1 (organico, CTA "comenta Beira Cama")
# Ordem: 8666 gancho (ela com a pilha) -> 8671 voz (camera tapada) sobre b-roll da pilha -> 8672 ela abre o tapete -> 8673 CTA
# Voz 1.0x (sem acelerar) e poucos destaques, como no ultimo organico aprovado. B-roll mudo, em tempo real.
SRC_DIR = "dl"
SPEED = 1.0
FPS = 30
Z0 = (1.0, 1.0, 0.0, 1.0, "lin", (0.5, 0.5))
RT = {"speed": 1.0}
AUDIO = [
    ("IMG_8666", 0.60, 5.05, 6.0, 0.02),   # 0 Prepare-se para se apaixonar pelas nossas novas cores do nosso beira cama de linha com bico.
    ("IMG_8671", 0.68, 5.40, 6.2, 0.02),   # 1 Recebemos reposicao em todas essas cores, sao tantas opcoes que fica ate dificil escolher.
    ("IMG_8672", 0.70, 7.38, 5.5, 0.02),   # 2 Ele tem o tamanho de 80 por 1,5 e ele e perfeito para colocar na lateral da cama e dar um charme a mais no seu quarto.
    ("IMG_8673", 0.56, 4.45, 7.0, 0.02),   # 3 Quer saber mais informacoes sobre ele? Comenta aqui embaixo Beira Cama.
]
SHOTS = {
    1: [(0.00, "IMG_8667", 0.0, Z0, RT),   # "Recebemos reposicao": pilha de perto (dobra escura)
        (1.02, "IMG_8668", 0.2, Z0, RT),   # "em todas essas cores": pilha na diagonal
        (2.10, "IMG_8670", 0.6, Z0, RT)],  # "sao tantas opcoes... dificil escolher": pilha de frente, perto
    3: [(0.00, "IMG_8673", 0.56, Z0, RT),  # "Quer saber mais informacoes sobre ele?": ela falando
        (1.84, "IMG_8669", 1.0, Z0, RT)],  # "Comenta aqui embaixo Beira Cama": pilha de frente (faixa escura embaixo da mesa)
}
WORD_FIX = {"IMG_8666": {"s0": 0.66}, "IMG_8671": {"s0": 0.74}, "IMG_8672": {"s0": 0.76}, "IMG_8673": {"s0": 0.62}}
A, B, C_, D = "IMG_8666", "IMG_8671", "IMG_8672", "IMG_8673"
CAPTIONS = [
    (A, 0, 4, "base", "Prepare-se para se apaixonar"),
    (A, 5, 6, "base", "pelas nossas"),
    (A, 7, 8, "stack", [(7, "novas cores", "big")], 0.1),
    (A, 9, 12, "base", "do nosso beira cama"),
    (A, 13, 16, "base", "de linha com bico."),
    (B, 0, 1, "base", "Recebemos reposição"),
    (B, 2, 5, "base", "em todas essas cores,"),
    (B, 6, 8, "base", "são tantas opções"),
    (B, 9, 11, "base", "que fica até"),
    (B, 12, 13, "base", "difícil escolher."),
    (C_, 0, 4, "base", "Ele tem o tamanho de"),
    (C_, 5, 8, "stack", [(5, "0,80 x 1,5", "big")], 0.1),
    (C_, 9, 12, "base", "e ele é perfeito"),
    (C_, 13, 16, "base", "para colocar na lateral"),
    (C_, 17, 18, "base", "da cama"),
    (C_, 19, 22, "base", "e dar um charme"),
    (C_, 23, 27, "base", "a mais no seu quarto."),
    (D, 0, 3, "base", "Quer saber mais informações"),
    (D, 4, 5, "base", "sobre ele?"),
    (D, 6, 10, "stack", [(6, "COMENTA AQUI EMBAIXO", "small"), (9, "beira cama", "big")], 0.1),
]
STACK_SFX = {}
SFX_OFF = True   # cliente pediu sem efeitos sonoros
SFX = []
SFX_MUTE = {}
STACK_C0 = 1085
# Legendas: branco + sombra suave (SOFT_SHADOW=1 SHADOW_ALPHA=40 SHADOW_BLUR=9) - escolhido pelo cliente so neste video (cenas muito claras)
CAPTION_Y_BY_INDEX = {0: 1540, 1: 1540, 3: 1540, 4: 1540,          # gancho: faixa mais escura embaixo (prateleira/chao)
                      5: 700, 6: 420, 7: 1500, 8: 1500, 9: 1500,     # b-roll da pilha: dobras escuras / sombra embaixo da mesa
                      10: 1540, 12: 940, 13: 940, 14: 940, 15: 900, 16: 860,   # tapete aberto: listras, longe do rosto
                      17: 1260, 18: 1260}                            # CTA: abaixo do rosto
_SY = {2: 1490, 11: 1080, 19: 1480}   # 11: medida subida a pedido do cliente
STACK_DY_BY_INDEX = {i: y - STACK_C0 for i, y in _SY.items()}
SMALL_DY_BY_INDEX = {19: -48}   # CTA: "COMENTA AQUI EMBAIXO" mais perto de "beira cama" (pedido do cliente)
