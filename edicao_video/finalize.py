"""Legendas (libass) + SFX + encode final, a partir do video limpo do render_video.py.

uso: python3 -I finalize.py <edl.py> <base_dir> <timeline.json> <words.json> <clean.mp4> <saida.mp4> [--still t1,t2,...]
env: BASE_FONT="Manrope ExtraBold" BASE_SIZE=64 BIG_EM=160 (padroes)

Padrao visual (cliente Rota do Sol):
  - legendas brancas, SEM borda e SEM sombra, centralizadas
  - base: Manrope ExtraBold, tamanho ASS 64
  - destaque (stack): linha pequena em CAIXA ALTA espacada (Manrope SemiBold) + palavra grande Instrument Serif (BIG_EM px de em)
    linha pequena entra com "click", palavra grande com "pop"
  - typebox: pergunta final digitada (3 linhas), sem caixa, com som de teclado

EDL (alem do que o render_video usa):
  CAPTIONS = [
    (take, w0, w1, "base", "texto"),
    (take, w0, w1, "stack", [(w, "TEXTO", "small"|"big"|"small2"), ...][, antecipacao_s]),
    (take, w0, w1, "typebox", [[(w, "palavra"), ...], [...], ...]),   # linhas
  ]   w = indice da palavra no words.json do take
  CAPTION_Y_BY_INDEX {i: y}      centro visual da legenda base (padrao CAPTION_Y = 1380)
  STACK_DY_BY_INDEX  {i: dy}     centro do stack = STACK_C0 (1085) + dy
  STACK_EM_BY_INDEX  {i: em}     tamanho da palavra grande
  SMALL_DY_BY_INDEX  {i: dy}     aproxima/afasta a linha pequena da palavra grande (padrao -75)
  STACK_X_BY_INDEX   {i: x}      centro horizontal do stack (padrao 540); para por o destaque em cima da cabeca de quem fala
  SMALL2_DY_BY_INDEX {i: dy}     desloca a linha pequena de baixo (small2); negativo aproxima da palavra grande
  TBOX_Y (centro do bloco), TBOX_EM (46)
  STACK_SFX {"small": "click", "big": "pop", "small2": "click"}; SFX [(t_timeline, nome, ganho_dB)]; SFX_MUTE {i: True}
  WORD_FIX {take: {"s12": 3.40, "e12": 3.80}}   corrige inicio (s) / fim (e) de palavras do whisper
"""
import sys, os, re, json, subprocess, importlib.util, glob
import numpy as np
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")
SFXDIR = os.path.join(HERE, "sfx")
SR = 48000
W, H = 1080, 1920
BASE_FONT = os.environ.get("BASE_FONT", "Manrope ExtraBold")
BASE_SIZE = float(os.environ.get("BASE_SIZE", 64))
BIG_FONT = os.environ.get("BIG_FONT", "Instrument Serif")
BIG_EM = float(os.environ.get("BIG_EM", 160))
SMALL_FONT = os.environ.get("SMALL_FONT", "Manrope SemiBold")
SMALL_EM = float(os.environ.get("SMALL_EM", 31))
SMALL_SP = float(os.environ.get("SMALL_SP", 9))
BIG_MAXW = 820
TEXT_COLOR = os.environ.get("TEXT_COLOR", "FFFFFF")   # RRGGBB (padrao branco)
SHADOW_ALPHA = os.environ.get("SHADOW_ALPHA", "60")   # hex: 00 opaco .. FF invisivel
SHADOW_BLUR = os.environ.get("SHADOW_BLUR", "10")
SMALL_SHADOW_ALPHA = os.environ.get("SMALL_SHADOW_ALPHA", SHADOW_ALPHA)   # linha pequena (fina): sombra mais justa ajuda
SMALL_SHADOW_BLUR = os.environ.get("SMALL_SHADOW_BLUR", SHADOW_BLUR)
SOFT_SHADOW = os.environ.get("SOFT_SHADOW", "0") == "1"   # sombra difusa (sem contorno) so para videos muito claros
SFX_DB = {"click": -2.0, "pop": -1.0, "key": -4.0}
NO_SFX = os.environ.get("NO_SFX", "0") == "1"           # sem efeitos sonoros (tambem: SFX_OFF = True na EDL)
CRF = os.environ.get("CRF", "17")
MAXRATE = os.environ.get("MAXRATE", "20M")               # teto de bitrate: arquivo leve e compativel com celular
FONT_FILES = {"Manrope ExtraBold": "ManropeExtraBold.ttf", "Manrope SemiBold": "ManropeSemiBold.ttf",
              "Instrument Serif": "InstrumentSerif-Regular.ttf"}


class FM:
    """metricas da fonte para converter em px exatamente como o libass faz"""
    def __init__(self, name):
        f = TTFont(os.path.join(FONTS, FONT_FILES.get(name, name.replace(" ", "") + ".ttf")))
        self.upm = f["head"].unitsPerEm; o = f["OS/2"]; hh = f["hhea"]
        self.win = (o.usWinAscent + o.usWinDescent) or (hh.ascent - hh.descent)
        self.asc, self.desc = hh.ascent, -hh.descent
        self.cap = getattr(o, "sCapHeight", 0) or int(0.7 * self.upm)
        self.xh = getattr(o, "sxHeight", 0) or int(0.5 * self.upm)
        self.cmap = f.getBestCmap(); self.hmtx = f["hmtx"].metrics
        self.kern = {}
    def size_for_em(self, em): return em * self.win / self.upm
    def em_for_size(self, size): return size * self.upm / self.win
    def width(self, txt, em, sp=0.0):
        g = [self.cmap.get(ord(c)) or self.cmap.get(ord("?")) for c in txt]
        return sum(self.hmtx[x][0] for x in g) * em / self.upm + sp * len(txt)
    def an5_y(self, baseline, em):
        """y do \\pos com \\an5 (meio da caixa da linha) para que a linha de base caia em `baseline`"""
        k = em / self.upm
        return baseline - (self.asc * k - self.desc * k) / 2


def load_edl(path):
    spec = importlib.util.spec_from_file_location("edl", os.path.abspath(path))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def ts(t):
    t = max(0.0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def esc(s):
    return s.replace("\\", "\\\\").replace("{", "(").replace("}", ")")


class Timeline:
    def __init__(self, tl):
        self.fps = tl["fps"]; self.speed = tl["speed"]; self.segs = tl["segments"]; self.total = tl["total_f"] / tl["fps"]
    def __call__(self, take, t):
        """tempo no take -> tempo na timeline (encosta no trecho se cair ate 0.35 s antes dele)"""
        best = None
        for sg in self.segs:
            if sg["take"] != take: continue
            a0, a1 = sg["a_in"], sg["a_in"] + sg["nf"] / self.fps * self.speed
            if a0 - 0.35 <= t <= a1 + 0.05:
                return sg["start_f"] / self.fps + (min(max(t, a0), a1) - a0) / self.speed
            if t < a0 and (best is None or a0 < best[0]):
                best = (a0, sg)
        if best:  # palavra cortada: vai para o inicio do proximo trecho do take
            return best[1]["start_f"] / self.fps
        raise ValueError(f"palavra fora dos trechos: {take} {t}")


def load_wav(name):
    p = os.path.join(SFXDIR, name + ".wav")
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32)
    return x.reshape(-1, 2)


def main():
    global SMALL_FONT, SMALL_EM, SMALL_SP
    edl = load_edl(sys.argv[1]); base = sys.argv[2]
    # a EDL pode trocar a fonte da linha pequena (SMALL_FONT/SMALL_EM/SMALL_SP); variavel de ambiente tem prioridade
    for k in ("SMALL_FONT", "SMALL_EM", "SMALL_SP"):
        if k not in os.environ and hasattr(edl, k):
            globals()[k] = getattr(edl, k) if k == "SMALL_FONT" else float(getattr(edl, k))
    tl = Timeline(json.load(open(sys.argv[3]))); WORDS = json.load(open(sys.argv[4]))
    clean, out = sys.argv[5], sys.argv[6]
    tlj = json.load(open(sys.argv[3]))
    for take, fx in (getattr(edl, "WORD_FIX", {}) or {}).items():
        for k, v in fx.items():
            WORDS[take][int(k[1:])]["s" if k[0] == "s" else "e"] = v
    fb, fs, fg = FM(BASE_FONT), FM(SMALL_FONT), FM(BIG_FONT)
    base_em = fb.em_for_size(BASE_SIZE)
    CY = getattr(edl, "CAPTION_Y_BY_INDEX", {}); SDY = getattr(edl, "STACK_DY_BY_INDEX", {})
    SEM = getattr(edl, "STACK_EM_BY_INDEX", {}); C0 = getattr(edl, "STACK_C0", 1085)
    SMALL_DY = getattr(edl, "SMALL_DY_BY_INDEX", {})  # centro da linha pequena em relacao ao centro do stack (padrao -75)
    SMALL2_DY = getattr(edl, "SMALL2_DY_BY_INDEX", {})  # deslocamento da linha pequena de baixo (padrao 0)
    SX = getattr(edl, "STACK_X_BY_INDEX", {})  # centro horizontal do stack (padrao 540, centro da tela)
    STACK_SFX = getattr(edl, "STACK_SFX", {"small": "click", "big": "pop", "small2": "click"})
    MUTE = getattr(edl, "SFX_MUTE", {}) or {}
    TBOX_Y = getattr(edl, "TBOX_Y", 1130); TBOX_EM = getattr(edl, "TBOX_EM", 46)
    caps = edl.CAPTIONS
    W_ = lambda take, i: WORDS[take][i]

    def t_of(take, i, key="s"):
        return tl(take, W_(take, i)[key])

    starts = []
    for c in caps:
        take, w0 = c[0], c[1]
        lead = (c[5] if len(c) > 5 else 0.0) if c[3] == "stack" else 0.0
        st0 = max(0.0, t_of(take, w0) - lead - 0.03)
        starts.append(0.0 if st0 < 0.15 else st0)
    ev, info, hits = [], [], []
    for i, c in enumerate(caps):
        take, w0, w1, kind = c[0], c[1], c[2], c[3]
        st = starts[i]
        last_end = t_of(take, w1, "e")
        nxt = starts[i + 1] if i + 1 < len(caps) else tl.total
        en = min(nxt, max(last_end + 0.5, st + 0.45)) if nxt - last_end > 0.7 else nxt
        en = min(en, tl.total)
        if kind == "base":
            y = CY.get(i, getattr(edl, "CAPTION_Y", 1380))
            baseline = y + fb.cap * base_em / fb.upm / 2
            ev.append((st, en, "Base", f"{{\\an5\\pos(540,{fb.an5_y(baseline, base_em):.1f})\\fad(70,0)}}{esc(c[4])}"))
            info.append(dict(i=i, kind="base", txt=c[4], st=round(st, 3), en=round(en, 3), y=y,
                             w=round(fb.width(c[4], base_em))))
        elif kind == "stack":
            items = c[4]; lead = c[5] if len(c) > 5 else 0.0
            C = C0 + SDY.get(i, 0); em = SEM.get(i, BIG_EM); X = SX.get(i, 540)
            big = [x for x in items if x[2] == "big"]
            bigtxt = big[0][1] if big else ""
            if bigtxt and fg.width(bigtxt, em) > BIG_MAXW:
                em = em * BIG_MAXW / fg.width(bigtxt, em)
            has_small = any(x[2] == "small" for x in items)
            b_base = C + 100 * em / BIG_EM if has_small else C + fg.xh * em / fg.upm / 2
            d = dict(i=i, kind="stack", st=round(st, 3), en=round(en, 3), C=C, em=round(em, 1), big=bigtxt,
                     x=X, small_dy=SMALL_DY.get(i, -75))
            for (w, txt, role) in items:
                ta = max(st, t_of(take, w) - lead)
                if role in ("small", "small2"):
                    capm = fs.cap * SMALL_EM / fs.upm
                    sb = (C + SMALL_DY.get(i, -75) + capm / 2) if role == "small" else (b_base + fg.desc * em / fg.upm + 40 + capm + SMALL2_DY.get(i, 0))
                    ev.append((ta, en, "Small", f"{{\\an5\\pos({X},{fs.an5_y(sb, SMALL_EM):.1f})\\fsp{SMALL_SP:g}\\fad(80,0)}}{esc(txt)}"))
                    d["small" if role == "small" else "small2"] = txt
                    d["small_w"] = round(fs.width(txt, SMALL_EM, SMALL_SP))
                else:
                    size = fg.size_for_em(em)
                    ev.append((ta, en, "Big", f"{{\\an5\\pos({X},{fg.an5_y(b_base, em):.1f})\\fs{size:.1f}\\fad(90,0)"
                                              f"\\fscx94\\fscy94\\t(0,160,\\fscx100\\fscy100)}}{esc(txt)}"))
                    d["big_w"] = round(fg.width(txt, em))
                if not MUTE.get(i) and STACK_SFX.get(role):
                    hits.append((ta, STACK_SFX[role]))
            info.append(d)
        elif kind == "typebox":
            lines = c[4]; em = TBOX_EM; size = fb.size_for_em(em); ls = em * 1.28
            n = len(lines); last_key = -1
            d = dict(i=i, kind="typebox", st=round(st, 3), en=round(tl.total, 3), y=TBOX_Y, lines=[])
            for j, line in enumerate(lines):
                txt = " ".join(wd for _, wd in line)
                yc = TBOX_Y + (j - (n - 1) / 2) * ls
                bl = yc + fb.cap * em / fb.upm / 2
                # tempo de cada caractere: espalhado dentro da palavra falada
                times, pos = [], 0
                for k, (w, wd) in enumerate(line):
                    s, e = t_of(take, w), t_of(take, w, "e")
                    dur = max(0.04 * len(wd), min(e - s, 0.09 * len(wd)))
                    for q in range(len(wd)):
                        times.append(s + dur * q / len(wd))
                    if k + 1 < len(line):
                        times.append(s + dur)  # espaco
                for q, tq in enumerate(times):
                    t_next = times[q + 1] if q + 1 < len(times) else tl.total
                    shown, rest = txt[:q + 1], txt[q + 1:]
                    body = esc(shown) + (f"{{\\alpha&HFF&}}{esc(rest)}" if rest else "")
                    ev.append((tq, max(t_next, tq + 0.01), "Type",
                               f"{{\\an5\\pos(540,{fb.an5_y(bl, em):.1f})\\fs{size:.1f}}}{body}"))
                    if txt[q] != " " and tq - last_key >= 0.085 and not MUTE.get(i):
                        hits.append((tq, "key")); last_key = tq
                d["lines"].append(dict(txt=txt, y=round(yc), w=round(fb.width(txt, em))))
            info.append(d)
    for (t, name, g) in getattr(edl, "SFX", []) or []:
        hits.append((t, name, g))
    # ---------- ASS ----------
    stem = os.path.splitext(out)[0]
    ass = stem + ".ass"
    col = "&H00%s%s%s" % (TEXT_COLOR[4:6], TEXT_COLOR[2:4], TEXT_COLOR[0:2])
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Base,{BASE_FONT},{BASE_SIZE:g},{col},{col},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Small,{SMALL_FONT},{fs.size_for_em(SMALL_EM):.1f},{col},{col},&H00000000,&H00000000,0,0,0,0,100,100,{SMALL_SP:g},0,1,0,0,5,0,0,0,1
Style: Big,{BIG_FONT},{fg.size_for_em(BIG_EM):.1f},{col},{col},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: Type,{BASE_FONT},{fb.size_for_em(TBOX_EM):.1f},{col},{col},&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    with open(ass, "w", encoding="utf-8") as f:
        f.write(hdr)
        for (a, b, sty, txt) in sorted(ev, key=lambda e: e[0]):
            if SOFT_SHADOW:
                m = re.match(r"\{\\an5\\pos\(([0-9.]+),([0-9.]+)\)", txt)
                al, bl = (SMALL_SHADOW_ALPHA, SMALL_SHADOW_BLUR) if sty == "Small" else (SHADOW_ALPHA, SHADOW_BLUR)
                sh = txt.replace(m.group(0), "{\\an5\\pos(%s,%.1f)\\1c&H000000&\\alpha&H%s&\\blur%s" % (m.group(1), float(m.group(2)) + 3, al, bl), 1)
                f.write(f"Dialogue: 0,{ts(a)},{ts(b)},{sty},,0,0,0,,{sh}\n")
            f.write(f"Dialogue: 1,{ts(a)},{ts(b)},{sty},,0,0,0,,{txt}\n")
    json.dump(info, open(stem + "_caps.json", "w"), ensure_ascii=False, indent=1)
    for d in info:
        print(d["i"], d["kind"], f'{d["st"]:.2f}-{d["en"]:.2f}', d.get("txt") or f'{d.get("small", "")} / {d.get("big", "")}')
    src_video = tlj.get("master_audio") or clean
    vf = f"ass=filename='{ass}':fontsdir='{FONTS}'"
    if "--still" in sys.argv:
        for t in sys.argv[sys.argv.index("--still") + 1].split(","):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-copyts", "-i", src_video, "-vf", vf,
                            "-frames:v", "1", f"{stem}_still_{t}.png"], check=True)
        print("stills done"); return
    # ---------- audio: narracao + SFX ----------
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src_video, "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                                     capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    if NO_SFX or getattr(edl, "SFX_OFF", False):
        hits = []
    cache = {}
    for h in hits:
        t, name = h[0], h[1]; g = h[2] if len(h) > 2 else SFX_DB.get(name.split("_")[0], 0.0)
        if name == "key":
            name = f"key{np.random.default_rng(int(t * 1000)).integers(1, 5)}"
        if name not in cache:
            cache[name] = load_wav(name)
        x = cache[name] * (10 ** (g / 20)); i0 = int(t * SR)
        if i0 >= len(a): continue
        n = min(len(x), len(a) - i0); a[i0:i0 + n] += x[:n]
    pk = float(np.abs(a).max())
    print("SFX hits:", [(round(h[0], 2), h[1]) for h in hits])
    print(f"peak {20 * np.log10(pk + 1e-9):.1f} dBFS")
    raw = stem + "_mix.f32"; a.astype(np.float32).tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src_video, "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                    "-map", "0:v", "-map", "1:a", "-map_metadata", "-1", "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", CRF,
                    "-maxrate", MAXRATE, "-bufsize", str(int(MAXRATE.rstrip("M")) * 2) + "M", "-g", "60",
                    "-pix_fmt", "yuv420p", "-profile:v", "high", "-level:v", "4.1",
                    "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "2", "-movflags", "+faststart", out],
                   check=True)
    os.remove(raw)
    print("FINAL", out)


if __name__ == "__main__":
    main()
