# Rota do Sol / Capa de almofada favo de mel - v3 (organico minimalista, CTA "garanta pelo site")
# Ordem: 9243 gancho (unico take que comeca em silencio: o "Olha" sai inteiro) -> 9244 so o "nossa capa de almofada favo de mel"
#        -> 9249 voz (camera tapada)
#        sobre b-roll das almofadas (9246, 9245, 9247) -> 9251 CTA (almofada laranja)
# Voz 1.0x, sem acelerar. B-roll mudo.
SRC_DIR = "dl"
SPEED = 1.0
FPS = 30
Z0 = (1.0, 1.0, 0.0, 1.0, "lin", (0.5, 0.5))
RT = {"speed": 1.0}
SL = {"speed": 0.9}
# 9244, 9249 e 9251 comecam com a fala ja no primeiro frame (gravacao comecou atrasada): fade de entrada curto (5 ms).
# Por isso o gancho saiu do 9244 para o 9243, que tem 20 ms de silencio antes do "Olha" (cliente pediu para nao cortar palavra no inicio).
AUDIO = [
    ("IMG_9243", 0.00, 3.92, -3.0, 0.01),  # 0 Olha a nossa reposicao que acabamos de receber na loja Rota do Sol.
    ("IMG_9244", 3.48, 5.70, -4.0, 0.02),   # 1 nossa capa de almofada favo de mel.
    ("IMG_9249", 0.00, 4.97, -4.5, 0.005),   # 2 Um modelo lindo disponivel em varias cores para combinar com diferentes estilos de decoracao.
    ("IMG_9249", 5.20, 10.10, -4.5, 0.02),  # 3 Uma otima opcao para renovar os ambientes e deixar sua casa ainda mais bonita.
    ("IMG_9251", 0.00, 2.15, -2.0, 0.005),   # 4 Garanta a sua ja pelo nosso site.
]
SHOTS = {
    2: [(0.00, "IMG_9246", 0.00, Z0, {"speed": 0.85}),   # "Um modelo lindo disponivel em varias cores": verde e creme
        (1.90, "IMG_9245", 0.00, Z0, {"speed": 0.88}),   # "para combinar com": verde de perto
        (2.92, "IMG_9247", 0.00, Z0, {"speed": 0.78})],  # "diferentes estilos de decoracao...": creme, laranja, branco, verde
    3: [(0.00, "IMG_9247", 1.60, Z0, {"speed": 0.78}),   # "...uma otima opcao para renovar os ambientes": continua o mesmo take
        (2.74, "IMG_9246", 1.62, Z0, RT)],               # "e deixar sua casa ainda mais bonita": laranja, creme, branco
}
# Sem sombra (pedido do cliente no v2): cada legenda fica onde o fundo do b-roll e escuro o tempo todo.
# Para isso o b-roll ficou um pouco mais lento (0,78x a 0,88x); o 9247 so tem fundo escuro em cima (prateleira).
# Cortes nas trocas de frase; posicao de cada legenda escolhida onde o fundo e escuro (sem sombra)
WORD_FIX = {"IMG_9244": {"s12": 3.56}, "IMG_9249": {"s14": 5.28}, "IMG_9243": {"s0": 0.02}}
G, A, V, C_ = "IMG_9243", "IMG_9244", "IMG_9249", "IMG_9251"
CAPTIONS = [
    (G, 0, 3, "base", "Olha a nossa reposição"),
    (G, 4, 7, "base", "que acabamos de receber"),
    (G, 8, 12, "base", "na loja Rota do Sol."),
    (A, 13, 18, "stack", [(13, "CAPA DE ALMOFADA", "small"), (16, "favo de mel", "big")], 0.1),   # unico destaque: nome do produto
    (V, 0, 2, "base", "Um modelo lindo"),
    (V, 3, 6, "base", "disponível em várias cores"),
    (V, 7, 9, "base", "para combinar com"),
    (V, 10, 11, "base", "diferentes estilos"),
    (V, 12, 13, "base", "de decoração."),
    (V, 14, 16, "base", "Uma ótima opção"),
    (V, 17, 18, "base", "para renovar"),
    (V, 19, 20, "base", "os ambientes"),
    (V, 21, 24, "base", "e deixar sua casa"),
    (V, 25, 27, "base", "ainda mais bonita."),
    (C_, 0, 3, "base", "Garanta a sua já"),
    (C_, 4, 6, "base", "pelo nosso site."),
]
STACK_SFX = {}
SFX_OFF = True   # cliente pediu sem efeitos sonoros
SFX = []
SFX_MUTE = {}
STACK_C0 = 1085
# Tudo acima de y~1400: a legenda do Instagram cobre a parte de baixo da tela
CAPTION_Y_BY_INDEX = {0: 1000, 1: 1000, 2: 1000,             # gancho: sobre a almofada verde, abaixo do rosto
                      4: 1300, 5: 1300, 6: 1300,                # b-roll 9246/9245: faixa escura embaixo
                      7: 520, 8: 520, 9: 520, 10: 520, 11: 520,  # 9247: prateleira escura em cima (creme no meio)
                      12: 1300, 13: 1300,                        # 9246: faixa escura embaixo
                      14: 960, 15: 960}                          # CTA: sobre a almofada laranja, abaixo do rosto
_SY = {3: 1000}   # "CAPA DE ALMOFADA / favo de mel" no centro da tela, sobre a almofada (pedido do cliente no v2)
STACK_DY_BY_INDEX = {i: y - STACK_C0 for i, y in _SY.items()}
SMALL_DY_BY_INDEX = {3: -48}
SMALL2_DY_BY_INDEX = {}
# Linha pequena do destaque: serifada mais cheia e delicada (cliente pediu no v2, sem sombra/borda preta)
SMALL_FONT = "Lora SemiBold"
SMALL_EM = 34
SMALL_SP = 6
