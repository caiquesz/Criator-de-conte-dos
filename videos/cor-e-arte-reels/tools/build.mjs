// Gera a edição HyperFrames a partir de um plano de edição + transcrição por palavra.
//   node tools/build.mjs edits/<video>.json
// Escreve: index.html, compositions/titles.html, compositions/captions.html, compositions/fx.html
//
// Estilo medido nas referências (ver STYLE.md; a atual é a INID):
//   legendas  — frase curta de 2–4 palavras, Poppins, fade de 0,1 s na entrada e corte seco na saída;
//               modo "type" (ref B): letra a letra, com a palavra-chave grande
//   títulos   — gancho em serifada escrito letra a letra no ritmo da fala, atrás da cabeça da pessoa;
//               tópicos "1. …" em serifada itálica, secos; ainda: número gigante, Poppins Bold, blur-rise
//   cortes    — secos, com um estouro de luz dourada no primeiro corte de plano
//   som       — clique seco nos tópicos, na palavra solta do gancho e no estouro de luz
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";

const dir = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const editFile = process.argv[2];
if (!editFile) throw new Error("uso: node tools/build.mjs edits/<video>.json");
const edit = JSON.parse(fs.readFileSync(path.resolve(editFile), "utf8"));
// "fix": { "w12": "" } apaga uma palavra que a transcrição inventou
const words = JSON.parse(fs.readFileSync(path.join(dir, edit.transcript), "utf8")).filter((w) => (edit.fix || {})[w.id] !== "");

const W = 1080;
const H = 1920;
const FPS = 30;
const F = 1 / FPS;
const r3 = (n) => Math.round(n * 1000) / 1000;
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

const fix = edit.fix || {};
const wordById = new Map(words.map((w, i) => [w.id, { ...w, i, text: fix[w.id] ?? w.text }]));
const wordAt = (id) => {
  const w = wordById.get(id);
  if (!w) throw new Error(`palavra ${id} não existe na transcrição`);
  return w;
};

const probe = (file) =>
  parseFloat(
    execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path.join(dir, file)])
      .toString()
      .trim(),
  );
const videoDur = edit.video.duration ?? probe(edit.video.src);
const D = Math.floor(videoDur * FPS) / FPS; // nunca passar do fim do arquivo
const clampEnd = (t) => Math.min(t, D);

// ---------- fontes (cada arquivo precisa declarar as suas) ----------
const FONT_FACES = `
      @font-face { font-family: "Poppins"; font-weight: 300; src: url("assets/fonts/Poppins-300.woff2") format("woff2"); }
      @font-face { font-family: "Poppins"; font-weight: 400; src: url("assets/fonts/Poppins-400.woff2") format("woff2"); }
      @font-face { font-family: "Poppins"; font-weight: 500; src: url("assets/fonts/Poppins-500.woff2") format("woff2"); }
      @font-face { font-family: "Poppins"; font-weight: 600; src: url("assets/fonts/Poppins-600.woff2") format("woff2"); }
      @font-face { font-family: "Poppins"; font-weight: 700; src: url("assets/fonts/Poppins-700.woff2") format("woff2"); }
      @font-face { font-family: "Poppins"; font-weight: 800; src: url("assets/fonts/Poppins-800.woff2") format("woff2"); }
      @font-face { font-family: "Playfair Display"; font-style: normal; font-weight: 400 900; src: url("assets/fonts/PlayfairDisplay-VF.woff2") format("woff2"); }
      @font-face { font-family: "Playfair Display"; font-style: italic; font-weight: 400 900; src: url("assets/fonts/PlayfairDisplay-Italic-VF.woff2") format("woff2"); }
      @font-face { font-family: "Cormorant Garamond"; font-style: italic; font-weight: 300 700; src: url("assets/fonts/CormorantGaramond-Italic-VF.woff2") format("woff2"); }`;

// ---------- sons ----------
// pico de cada arquivo (medido com `hyperframes audio --json`): o som entra 1 frame depois da imagem
const SFX = {
  click: [
    { src: "assets/sfx/click-1.mp3", peak: 0.077 },
    { src: "assets/sfx/click-2.mp3", peak: 0.069 },
    { src: "assets/sfx/click-3.mp3", peak: 0.076 },
  ],
  whoosh: [
    { src: "assets/sfx/whoosh-1.mp3", peak: 0.162 },
    { src: "assets/sfx/whoosh-2.mp3", peak: 0.176 },
    { src: "assets/sfx/whoosh-3.mp3", peak: 0.15 },
  ],
  pop: [{ src: "assets/sfx/pop.mp3", peak: 0.12 }],
};
const VOL = { click: 1, whoosh: 0.6, pop: 0.5, ...(edit.sfxVolume || {}) };
const rot = { click: 0, whoosh: 0, pop: 0 };
const cues = [];
const cue = (name, t, vol) => {
  if (cues.some((c) => c.name === name && Math.abs(c.t - t) < 0.12)) return; // sem cliques empilhados
  const take = SFX[name][rot[name]++ % SFX[name].length];
  take.dur ??= probe(take.src);
  const start = r3(Math.max(0, t + F - take.peak));
  cues.push({ name, t, src: take.src, start, end: Math.min(D, start + take.dur), vol: vol ?? VOL[name] });
};

// ---------- títulos (gancho, destaques, seções) ----------
const ENTER = {
  // referência 3: sobe de baixo, desfocado → nítido
  "blur-rise": (sel, t, size) =>
    `tl.fromTo(${sel}, { opacity: 0, y: ${Math.round(size * 0.32)}, filter: "blur(16px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.24, ease: "power3.out" }, ${r3(t)});`,
  // referência 2: só desfoque, sem deslocamento
  blur: (sel, t) =>
    `tl.fromTo(${sel}, { opacity: 0, scale: 1.06, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.2, ease: "power2.out" }, ${r3(t)});`,
  cut: (sel, t) => `tl.set(${sel}, { opacity: 1 }, ${r3(t)});`,
  // selo (AO VIVO): cresce de 60% com um leve rebote
  pop: (sel, t) =>
    `tl.fromTo(${sel}, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.2)" }, ${r3(t)});`,
};
const STYLE_CLASS = { sans: "sans", "sans-sm": "sans sm", serif: "serif", "serif-up": "serif up", badge: "badge", num: "num" };

const titles = (edit.titles || []).map((ti, n) => {
  const id = ti.id || `t${n}`;
  const enter = ti.enter || "blur-rise";
  const lead = ti.lead ?? 0.04; // a palavra aparece um tiquinho antes de ser falada
  const tokens = [];
  ti.lines.forEach((line, li) =>
    line.tokens.forEach((tk, ki) => {
      const appear = tk.at ?? wordAt(tk.w).start - lead;
      tokens.push({ ...tk, li, ki, appear: Math.max(0.05, appear), kid: `${id}-${li}-${ki}` });
    }),
  );
  const first = Math.min(...tokens.map((t) => t.appear));
  const lastWord = ti.to ? wordAt(ti.to).end : Math.max(...tokens.map((t) => (t.w ? wordAt(t.w).end : t.appear + 0.4)));
  const start = ti.start ?? first;
  const end = clampEnd(ti.end ?? lastWord + (ti.hold ?? 0.45));
  return { ...ti, id, enter, tokens, start: r3(start), end: r3(end) };
});

// palavras que viram título não aparecem como legenda
const suppressed = new Set();
for (const ti of titles) {
  if (!ti.from || !ti.to) continue;
  for (let i = wordAt(ti.from).i; i <= wordAt(ti.to).i; i++) suppressed.add(words[i].id);
}

const titleMarkup = [];
const titleScript = [];
for (const c of edit.cards || []) {
  const pos = `left:${c.x}px;top:${c.y}px;width:${c.w}px;height:${c.h}px;object-position:${c.focus || "50% 50%"}`;
  titleMarkup.push(
    `      <video id="${c.id}" class="clip card" src="${c.src || edit.video.src}" data-start="${r3(c.start)}" data-duration="${r3(c.end - c.start)}" data-media-start="${r3(c.mediaStart)}" data-playback-rate="${c.rate || 1}" data-track-index="5" data-hf-media-start-basis="local" muted playsinline style="${pos}"></video>`,
  );
}
titles.forEach((ti, n) => {
  const lines = ti.lines
    .map((line, li) => {
      const toks = line.tokens
        .map((tk, ki) => {
          const t = ti.tokens.find((x) => x.li === li && x.ki === ki);
          const cls = STYLE_CLASS[tk.s || "sans"];
          const style = [`font-size:${tk.size}px`];
          if (tk.dx) style.push(`margin-left:${tk.dx}px`);
          if (tk.dy) style.push(`top:${tk.dy}px`);
          if (tk.opacity) style.push(`--tk-o:${tk.opacity}`);
          const text = tk.t ?? wordAt(tk.w).text;
          const en = tk.enter || ti.enter;
          const inner =
            en === "type" || en === "chars" || en === "type-sync"
              ? [...text].map((ch, ci) => `<span class="ch" id="${t.kid}-c${ci}">${ch === " " ? "&nbsp;" : esc(ch)}</span>`).join("")
              : esc(text);
          return `<span class="tk ${cls}${en === "chars" || en === "type-sync" ? " chars" : ""}" id="${t.kid}" style="${style.join(";")}">${inner}</span>`;
        })
        .join("");
      const ls = [`justify-content:${line.justify || ti.align || "center"}`];
      if (li > 0) ls.push(`margin-top:${line.gap ?? -18}px`);
      if (line.gapX != null) ls.push(`gap:${line.gapX}px`);
      if (line.width) ls.push(`width:${line.width}px`, "margin-left:auto", "margin-right:auto");
      return `          <div class="tl-line" style="${ls.join(";")}">${toks}</div>`;
    })
    .join("\n");
  const pad = ti.padX ?? 80;
  titleMarkup.push(`      <div id="${ti.id}" class="clip title" data-start="${ti.start}" data-duration="${r3(ti.end - ti.start)}" data-track-index="${n % 4}" data-layout-allow-overlap>
        <div class="title-in" id="${ti.id}-in" style="top:${ti.y}px;padding:0 ${pad}px">
${lines}
        </div>
      </div>`);

  titleScript.push(`      // ${ti.id}`);
  const appearTimes = [];
  for (const tk of ti.tokens) {
    const sel = `"#${tk.kid}"`;
    const enter = tk.enter || ti.enter;
    if (enter === "type-sync") {
      // ref A: letra a letra ao longo do tempo em que a palavra é dita; cada letra entra desfocada → nítida
      const text = tk.t ?? wordAt(tk.w).text;
      const n = [...text].length;
      const span = tk.dur ?? (tk.w ? wordAt(tk.w).end - wordAt(tk.w).start : n * 0.05);
      const per = Math.min(0.07, Math.max(0.025, (span * 0.9) / Math.max(1, n)));
      titleScript.push(`      tl.set("#${tk.kid}", { opacity: 1 }, ${r3(tk.appear)});`);
      [...text].forEach((_, ci) =>
        titleScript.push(
          `      tl.fromTo("#${tk.kid}-c${ci}", { opacity: 0, filter: "blur(6px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.14, ease: "power2.out" }, ${r3(tk.appear + ci * per)});`,
        ),
      );
    } else if (enter === "type") {
      const text = tk.t ?? wordAt(tk.w).text;
      const per = ti.typeSpeed ?? 0.045;
      titleScript.push(`      tl.set("#${tk.kid}", { opacity: 1 }, ${r3(tk.appear)});`);
      [...text].forEach((_, ci) =>
        titleScript.push(`      tl.set("#${tk.kid}-c${ci}", { opacity: 1 }, ${r3(tk.appear + ci * per)});`),
      );
    } else if (enter === "chars") {
      // números grandes da ref ("30%"): um caractere por vez, cada um sobe desfocado → nítido
      const text = tk.t ?? wordAt(tk.w).text;
      const st = tk.stagger ?? ti.stagger ?? 0.09;
      titleScript.push(`      tl.set("#${tk.kid}", { opacity: 1 }, ${r3(tk.appear)});`);
      [...text].forEach((_, ci) =>
        titleScript.push(
          `      tl.fromTo("#${tk.kid}-c${ci}", { opacity: 0, y: ${Math.round(tk.size * 0.1)}, filter: "blur(18px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out" }, ${r3(tk.appear + ci * st)});`,
        ),
      );
    } else {
      titleScript.push(`      ${ENTER[enter](sel, tk.appear, tk.size)}`);
    }
    appearTimes.push(tk.appear);
  }
  if ((ti.exit || "blur") === "blur") {
    titleScript.push(
      `      tl.to("#${ti.id}-in", { opacity: 0, filter: "blur(10px)", duration: 0.16, ease: "power2.in" }, ${r3(ti.end - 0.18)});`,
    );
  }
  // sons: clique em cada entrada (refs 2 e 3) ou só na primeira (ref 1)
  const mode = ti.sfx ?? "each";
  const uniq = [...new Set(appearTimes.map((t) => r3(t)))].sort((a, b) => a - b);
  if (ti.tokens.some((tk) => (tk.enter || ti.enter) === "pop")) cue("pop", uniq[0]);
  else if (mode === "each") uniq.forEach((t) => cue("click", t));
  else if (mode === "first") cue("click", uniq[0]);
  else if (mode === "whoosh") cue("whoosh", uniq[0]);
});

// ---------- blocos (referência Dani Fernandes, ver STYLE.md) ----------
// Cada frase vira um bloco: uma palavra-chave em Cormorant Garamond Italic grande e as outras em Poppins Light,
// encaixadas nos cantos. Cada palavra aparece quando é dita, com fade linear curto, sem movimento; o bloco some
// seco em "end" (o corte ou o salto de zoom seguinte). As palavras do bloco saem da legenda corrida.
// blocks: [{ id, from, to, end, x, y, anchor: left|right|center,
//            lines: [{ align: left|right|center, indent, gap, tokens: [{ w, t, s: key|xl|l|m|s, size, click }] }] }]
const BLOCK_SIZE = { key: 250, xl: 140, l: 95, m: 72, s: 50 };
const blocks = (edit.blocks || []).map((b, n) => {
  const id = b.id || `b${n}`;
  const toks = [];
  b.lines.forEach((ln, li) =>
    ln.tokens.forEach((tk, ki) => {
      const appear = Math.max(0.02, tk.at ?? wordAt(tk.w).start - (edit.blockLead ?? 0.05));
      toks.push({ ...tk, li, ki, appear: r3(appear), kid: `${id}-${li}-${ki}` });
    }),
  );
  const start = r3(Math.min(...toks.map((t) => t.appear)));
  const end = r3(clampEnd(b.end ?? wordAt(b.to).end + (b.hold ?? 0.4)));
  return { ...b, id, toks, start, end };
});
for (const b of blocks) if (b.from && b.to) for (let i = wordAt(b.from).i; i <= wordAt(b.to).i; i++) suppressed.add(words[i].id);
const blockMarkup = [];
const blockScript = [];
blocks.forEach((b, n) => {
  const lines = b.lines
    .map((ln, li) => {
      const toks = ln.tokens
        .map((tk, ki) => {
          const st = tk.s || "m";
          const size = tk.size ?? BLOCK_SIZE[st];
          const text = tk.t ?? wordAt(tk.w).text;
          return `<span class="bk ${st === "key" ? "bk-key" : "bk-sans"}${tk.join ? " bk-join" : ""}" id="${b.id}-${li}-${ki}" style="font-size:${size}px">${esc(text)}</span>`;
        })
        .join(" ");
      const css = [`text-align:${ln.align || "left"}`];
      if (ln.indent) css.push(`padding-${ln.align === "right" ? "right" : "left"}:${ln.indent}px`);
      if (li > 0) css.push(`margin-top:${ln.gap ?? 0}px`);
      return `<div class="bk-line" style="${css.join(";")}">${toks}</div>`;
    })
    .join("");
  const anchor = b.anchor || "left";
  const pos = anchor === "right" ? `right:${W - b.x}px` : anchor === "center" ? `left:${b.x}px;transform:translateX(-50%)` : `left:${b.x}px`;
  blockMarkup.push(
    `      <div id="${b.id}" class="clip block" data-start="${b.start}" data-duration="${r3(b.end - b.start)}" data-track-index="${4 + (n % 2)}"><div class="bk-in" data-layout-allow-overlap style="${pos};top:${b.y}px${b.shadow ? `;--bk-shadow:${b.shadow}` : ""}">${lines}</div></div>`,
  );
  // clique na entrada da palavra-chave (edit.blockClick: "key" põe em todo bloco; senão só onde tiver "click")
  // um clique por palavra-chave (as partes coladas de um preço, "join", não contam de novo)
  if (edit.blockClick === "key" && !b.toks.some((t) => t.click))
    for (const t of b.toks.filter((t) => t.s === "key" && !t.join)) cue("click", t.appear + 0.06, edit.clickVol);
  for (const tk of b.toks) {
    const size = tk.size ?? BLOCK_SIZE[tk.s || "m"];
    if (edit.blockEnter === "rise") {
      // entrada com movimento (pedido "vídeo muito parado"): a fina sobe um pouco e sai do desfoque; a grande
      // cresce de leve até o lugar. Sem mexer no vídeo (nada de zoom).
      const from = tk.s === "key"
        ? `{ opacity: 0, scale: 1.14, filter: "blur(14px)" }`
        : `{ opacity: 0, y: ${Math.round(size * 0.35)}, filter: "blur(8px)" }`;
      const to = tk.s === "key"
        ? `{ opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.42, ease: "power3.out", immediateRender: false }`
        : `{ opacity: 1, y: 0, filter: "blur(0px)", duration: 0.34, ease: "power3.out", immediateRender: false }`;
      blockScript.push(`      tl.fromTo("#${tk.kid}", ${from}, ${to}, ${tk.appear});`);
    } else {
      blockScript.push(
        `      tl.fromTo("#${tk.kid}", { opacity: 0 }, { opacity: 1, duration: ${edit.blockFade ?? 0.18}, ease: "none", immediateRender: false }, ${tk.appear});`,
      );
    }
    if (tk.click) cue("click", tk.appear + 0.06, edit.clickVol);
  }
  if (edit.blockExit === "blur" && b.end - b.start > 0.5) {
    // saída rápida: some subindo um pouco e desfocando (0,16 s) em vez de cortar seco
    blockScript.push(
      `      tl.to("#${b.id} .bk-in", { opacity: 0, y: -14, filter: "blur(8px)", duration: 0.16, ease: "power2.in" }, ${r3(b.end - 0.17)});`,
    );
  }
});

// ---------- legendas ----------
const C = { y: 1210, size: 44, maxWords: 4, maxChars: 24, pause: 0.25, yAt: [], emph: [], ...(edit.captions || {}) };
// Enquanto um título que substitui a fala (from/to) está na tela, não há legenda: as palavras dele somem
// da legenda e o que for dito depois espera o título sair. Rótulo de seção com "captions": "after-speech"
// tira só a fala dele e deixa a legenda continuar embaixo.
const blockWindows = titles
  .filter((t) => t.from)
  .map((t) => [t.start, t.captions === "after-speech" ? Math.min(t.end, wordAt(t.to).end) : t.end]);
const windowOf = (t) => blockWindows.findIndex(([a, b]) => t >= a - 0.05 && t < b);
// 1) frases: quebram em pontuação, pausa, título ou breakBefore
const phrases = [];
let phrase = null;
words.forEach((raw, i) => {
  const w = wordAt(raw.id);
  if (suppressed.has(raw.id)) {
    phrase = null;
    return;
  }
  w.win = windowOf(w.start);
  const prev = i > 0 ? wordAt(words[i - 1].id) : null;
  // palavra dita durante um título entra junto com a frase que vem depois dele
  const entering = w.win >= 0 && prev && prev.win !== w.win;
  const gap = w.win >= 0 || (prev && prev.win >= 0) ? 0 : w.start - (prev ? prev.end : 0);
  if (!phrase || /[.,!?;:…]$/.test(prev?.text || "") || gap >= C.pause || entering || (edit.breakBefore || []).includes(raw.id)) {
    phrase = [];
    phrases.push(phrase);
  }
  phrase.push(w);
});
// 2) cada frase vira blocos equilibrados, sem terminar bloco em palavra fraca ("de", "a", "com"…)
const WEAK = new Set("a o as os e de da do das dos na no nas nos em um uma com para pra por que se sua seu suas seus te me".split(" "));
const clean = (t) => t.toLowerCase().replace(/[.,!?;:…"]/g, "");
function splitPhrase(ws) {
  const n = ws.length;
  const best = new Array(n + 1).fill(Infinity);
  const from = new Array(n + 1).fill(0);
  best[0] = 0;
  for (let j = 1; j <= n; j++) {
    for (let i = Math.max(0, j - C.maxWords); i < j; i++) {
      const size = j - i;
      if (size > 1 && ws.slice(i, j).map((w) => w.text).join(" ").length > C.maxChars) continue;
      let cost = 1 + Math.abs(size - (C.target ?? 3)) * 0.3;
      if (j < n && WEAK.has(clean(ws[j - 1].text))) cost += C.weakCost ?? 2.5;
      if (size === 1 && n > 1) cost += 1.5;
      if (best[i] + cost < best[j]) {
        best[j] = best[i] + cost;
        from[j] = i;
      }
    }
  }
  const cuts = [];
  for (let j = n; j > 0; j = from[j]) cuts.unshift([from[j], j]);
  return cuts.map(([i, j]) => ({ words: ws.slice(i, j), text: ws.slice(i, j).map((w) => w.text).join(" ") }));
}
// Modo "type" (ref "loja de decoração"): blocos de 1–3 palavras escritos letra a letra; a palavra que vende
// ("condição", "certeza") fica grande e as 1–3 palavras antes dela ficam pequenas em cima, alinhadas à esquerda.
// captions.keys: ["w15", "w57-w58", { "k": "w99", "lead": 2, "align": "right" }]
const TYPE = C.mode === "type";
const keyAt = new Map();
for (const k of C.keys || []) {
  const spec = typeof k === "string" ? { k } : k;
  const [a, b] = spec.k.split("-");
  const ids = new Set();
  for (let i = wordAt(a).i; i <= wordAt(b || a).i; i++) ids.add(words[i].id);
  keyAt.set(a, { ...spec, ids });
}
function splitPhraseType(ws) {
  const out = [];
  let buf = [];
  for (let i = 0; i < ws.length; i++) {
    const k = keyAt.get(ws[i].id);
    if (!k) {
      buf.push(ws[i]);
      continue;
    }
    const key = [];
    let j = i;
    while (j < ws.length && k.ids.has(ws[j].id)) key.push(ws[j++]);
    // palavras pequenas em cima: até 2 (ou "lead"), no máximo 14 letras
    let n = 0;
    if (k.lead != null) n = Math.min(k.lead, buf.length);
    else while (n < Math.min(2, buf.length) && buf.slice(buf.length - n - 1).map((w) => w.text).join(" ").length <= 14) n++;
    const lead = buf.splice(buf.length - n, n);
    if (buf.length) out.push(...splitPhrase(buf));
    buf = [];
    const all = [...lead, ...key];
    out.push({ words: all, lead, key, align: k.align || "left", text: `${lead.map((w) => w.text).join(" ")} [${key.map((w) => w.text).join(" ")}]`.trim() });
    i = j - 1;
  }
  if (buf.length) out.push(...splitPhrase(buf));
  return out;
}
const groups = phrases.flatMap(TYPE ? splitPhraseType : splitPhrase);
const startOf = (g) => {
  const t = Math.max(0.1, g.words[0].start - 0.03);
  const w = g.words[0].win;
  return w >= 0 ? Math.max(t, blockWindows[w][1]) : t; // fala durante o título entra quando ele sai
};
groups.forEach((g, i) => {
  g.start = startOf(g);
  const lastEnd = g.words[g.words.length - 1].end;
  const next = groups[i + 1];
  let end = Math.max(lastEnd + 0.35, g.start + 0.5);
  if (next && startOf(next) - lastEnd < 0.7) end = startOf(next) - 0.03; // emenda sem buraco
  const nextBlock = blockWindows.find(([a]) => a > g.start);
  if (nextBlock) end = Math.min(end, nextBlock[0]);
  // a legenda não atravessa uma transição se a fala dela já acabou antes do corte
  for (const tr of [...(edit.transitions || []), ...(edit.cuts || []).map((t) => ({ t }))])
    if (tr.t > g.start && tr.t < end && lastEnd <= tr.t + 0.05) end = tr.t;
  g.end = clampEnd(end);
});
const capGroups = groups.filter((g) => g.end - g.start > 0.06);
const emph = new Set(C.emph);
const baseY = (t) => (C.yAt.find((r) => t >= r.from && t < r.to) || C).y;
// Legenda nunca no rosto: com o rastreio da cabeça (tools/facetrack.py → assets/faces/<nome>.json), cada legenda
// desce para ficar "faceGap" px abaixo do queixo mais baixo durante a sua janela, até "maxY" (acima da área dos
// botões do Reels).
const facesFile = path.join(dir, "assets/faces", path.basename(edit.video.src).replace(/\.[^.]+$/, ".json"));
const faces = fs.existsSync(facesFile) ? JSON.parse(fs.readFileSync(facesFile, "utf8")) : [];
// o rastreio é do vídeo sem zoom: com punch-in o queixo desce (origem do zoom + distância × escala)
const originY = (o) => (parseFloat(String(o).trim().split(/\s+/)[1] ?? "50") / 100) * H;
const zoomTrack = [];
{
  let s = 1;
  let o = edit.video.focus || "50% 30%";
  for (const z of [...(edit.zooms || [])].sort((a, b) => a.t - b.t)) {
    o = z.origin || o;
    zoomTrack.push({ t: z.t, from: s, to: z.scale, dur: z.dur || 0, oy: originY(o) });
    s = z.scale;
  }
}
const zoomAt = (t) => {
  let st = { s: 1, oy: originY(edit.video.focus || "50% 30%") };
  for (const p of zoomTrack) {
    if (p.t > t + 1e-6) break;
    const k = p.dur ? Math.min(1, (t - p.t) / p.dur) : 1;
    st = { s: p.from + (p.to - p.from) * k, oy: p.oy };
  }
  return st;
};
const chinFor = (g) => {
  const fs_ = faces.filter((f) => f.t >= g.start - 0.1 && f.t <= g.end + 0.1);
  if (!fs_.length) return null;
  const sorted = fs_.map((f) => { const z = zoomAt(f.t); return z.oy + (f.chin - z.oy) * z.s; }).sort((a, b) => a - b);
  return sorted[Math.floor((sorted.length - 1) * 0.9)]; // ignora um quadro solto do recorte
};
// "place": "above" (pedido do cliente): a legenda fica acima da cabeça, nunca no rosto. A cabeça vem de
// tools/faces.py (detector de rosto quadro a quadro, funciona também nas transições de celular do cliente).
// Altura fixa por plano (a cabeça mais alta do plano, menos "aboveGap"), e cada legenda ainda confere a cabeça na
// própria janela (a pessoa anda; a transição encolhe e move o quadro). Sem espaço acima, vai para baixo do queixo.
// Plano sem rosto (B-roll) põe a legenda no meio da tela ("centerY"); trecho curto entre cortes herda o anterior.
const shotBounds = [...new Set([0, ...(edit.cuts || []), ...(edit.transitions || []).map((tr) => tr.t), D])].sort((a, b) => a - b);
const facesIn = (a, b) => faces.filter((f) => f.t >= a && f.t <= b);
const zTop = (f) => { const z = zoomAt(f.t); return z.oy + (f.top - z.oy) * z.s; };
const zChin = (f) => { const z = zoomAt(f.t); return z.oy + (f.chin - z.oy) * z.s; };
const capH = C.size * 1.05;
const aboveY = [];
{
  let prev = null;
  for (let k = 0; k < shotBounds.length - 1; k++) {
    const a = shotBounds[k], b = shotBounds[k + 1];
    const fs_ = facesIn(a, b - 0.01);
    let y = null;
    if (b - a < 1.3 && prev != null && fs_.length) y = prev;
    else if (fs_.length >= 3) y = Math.min(...fs_.map(zTop)) - (C.aboveGap ?? 40) - capH;
    aboveY.push(y);
    if (y != null) prev = y;
  }
}
const capYFor = (g) => {
  if (C.place === "above") {
    const gap = C.aboveGap ?? 40;
    const k = Math.max(0, shotBounds.findIndex((a, i) => g.start >= a && g.start < shotBounds[i + 1]));
    const fw = facesIn(g.start - 0.15, g.end + 0.15);
    const half = Math.min(W / 2 - 60, (g.text.length * 0.52 * C.size) / 2 + 20); // meia largura estimada
    const lo = C.minY ?? 230, hi = C.maxY ?? 1450;
    let cx = W / 2;
    const touches = (y, f) =>
      y < zChin(f) + gap / 2 && y + capH > zTop(f) - gap + 1 && cx - half < f.x1 + 40 && cx + half > f.x0 - 40;
    const hitsIn = (y, a, b) => fw.filter((f) => f.t >= a && f.t <= b && touches(y, f));
    const base = Math.round(Math.max(lo, Math.min(aboveY[k] ?? (C.centerY ?? H / 2) - capH / 2, hi)));
    if (!hitsIn(base, g.start - 0.15, g.end + 0.15).length) return base;
    // acima de todas as cabeças da janela, se couber
    const top = Math.round(Math.min(...fw.map(zTop)) - gap - capH);
    if (top >= lo && !hitsIn(top, g.start - 0.15, g.end + 0.15).length) return top;
    const bad = hitsIn(base, g.start - 0.15, g.end + 0.15);
    // o rosto só passa pela legenda no fim (ou no começo) dela — típico das transições de celular: a legenda fica
    // na altura do plano e sai antes (ou entra depois) do rosto chegar, se ainda sobrar tempo para ler
    const first = Math.min(...bad.map((f) => f.t)), last = Math.max(...bad.map((f) => f.t));
    if (first - 0.1 - g.start >= 0.35 && !hitsIn(base, g.start - 0.15, first - 0.1).length) {
      g.end = r3(first - 0.1);
      return base;
    }
    if (g.end - (last + 0.1) >= 0.35 && !hitsIn(base, last + 0.1, g.end + 0.15).length) {
      g.start = r3(last + 0.1);
      return base;
    }
    // o rosto atravessa a altura do plano só de um lado (transição): a legenda desliza para o outro lado
    for (const x of [W / 2 - 150, W / 2 + 150]) {
      cx = x;
      if (!hitsIn(base, g.start - 0.15, g.end + 0.15).length) {
        g.dx = Math.round(x - W / 2);
        return base;
      }
    }
    cx = W / 2;
    // senão: acima de todas as cabeças da janela, logo abaixo do queixo mais baixo ou embaixo da tela
    const cands = [base, Math.min(...fw.map(zTop)) - gap - capH, Math.max(...fw.map(zChin)) + gap, hi].map((y) =>
      Math.round(Math.max(lo, Math.min(y, hi))));
    const n = (y) => hitsIn(y, g.start - 0.15, g.end + 0.15).length;
    return cands.reduce((best, y) => (n(y) < n(best) ? y : best), cands[0]);
  }
  let y = baseY(g.start);
  const chin = chinFor(g);
  if (chin != null) y = Math.max(y, chin + (C.faceGap ?? 70));
  return Math.round(Math.min(y, C.maxY ?? 1420));
};
// modo "type": a legenda é presa pela linha de baixo ("bottom", ref ≈ 76% da altura); sobe nunca, desce se o
// queixo encostar no topo do bloco
const KEY = C.keySize ?? 80;
const LEAD = C.leadSize ?? 30;
const capHeight = (g) => (g.key ? KEY * 0.95 + (g.lead.length ? LEAD * 1.05 : 0) : C.size * 1.05);
const capBottomFor = (g) => {
  let b = C.bottom ?? 1470;
  const chin = chinFor(g);
  if (chin != null) b = Math.max(b, chin + (C.faceGap ?? 70) + capHeight(g));
  return Math.round(Math.min(b, C.maxBottom ?? 1540));
};

// Cor da legenda: branca (pedido do cliente). Com "captions.color": "auto", escolhe por plano: branca sobre fundo
// médio/escuro, marrom-escura sobre tapete ou parede clara (mede o brilho da faixa da legenda entre os cortes).
const shotCuts = [0, ...(edit.transitions || []).map((tr) => tr.t), D].sort((a, b) => a - b);
const shotOf = (t) => Math.max(0, shotCuts.findIndex((c, k) => t >= c && t < (shotCuts[k + 1] ?? Infinity)));
const bandLuma = (t, y) => {
  const raw = execFileSync("ffmpeg", ["-v", "error", "-ss", String(t), "-i", path.join(dir, edit.video.src), "-frames:v", "1",
    "-vf", `crop=${Math.round(W * 0.6)}:60:${Math.round(W * 0.2)}:${Math.round(y)},scale=64:8,format=gray`, "-f", "rawvideo", "-"]);
  return raw.reduce((a, v) => a + v, 0) / raw.length;
};
const shotColor = new Map();
const capColor = (g) => {
  if (C.color !== "auto") return C.color || "#fff";
  const k = shotOf((g.start + g.end) / 2); // pelo meio: legenda que começa um quadro antes do corte é do plano seguinte
  if (!shotColor.has(k)) {
    const a = shotCuts[k], b = shotCuts[k + 1];
    const samples = [0.2, 0.4, 0.6, 0.8].map((f) => bandLuma(a + (b - a) * f, capYFor(g)));
    const luma = samples.reduce((x, y) => x + y, 0) / samples.length;
    shotColor.set(k, luma > (C.lightAbove ?? 145) ? (C.darkColor || "#2a1f17") : "#fff");
  }
  return shotColor.get(k);
};
// letra a letra no ritmo da fala: as letras de cada palavra entram ao longo do tempo em que ela é dita
const typeCues = [];
const typed = (g, i, ws) =>
  ws
    .map((w) => {
      const chars = [...w.text];
      const per = Math.min(0.05, Math.max(0.016, ((w.end - w.start) * 0.85) / Math.max(1, chars.length)));
      const t0 = Math.max(g.start, w.start - 0.03);
      return `<span class="w">${chars
        .map((ch, ci) => {
          const id = `c${i}-${w.i}-${ci}`;
          typeCues.push([id, r3(t0 + ci * per)]);
          return `<span class="c" id="${id}">${esc(ch)}</span>`;
        })
        .join("")}</span>`;
    })
    .join(" ");
// Modo "run" (referência Dani Fernandes): legenda corrida pequena; a linha ganha palavra por palavra, seca, no
// instante da fala. A posição final (centralizada, até 2 linhas de "lineChars") é calculada antes, então as
// palavras não empurram a linha. Zera no fim da frase.
const RUN = C.mode === "run";
const runGroups = [];
if (RUN) {
  const LC = C.lineChars ?? 28;
  for (const ph of phrases) {
    let cur = null;
    for (const w of ph) {
      if (!cur) {
        cur = { words: [], lines: [[]] };
        runGroups.push(cur);
      }
      const line = cur.lines[cur.lines.length - 1];
      const len = [...line, w].map((x) => x.text).join(" ").length;
      if (line.length && len > LC) {
        if (cur.lines.length < 2) cur.lines.push([w]);
        else {
          cur = { words: [], lines: [[w]] };
          runGroups.push(cur);
        }
      } else line.push(w);
      cur.words.push(w);
    }
  }
  runGroups.forEach((g, i) => {
    g.start = r3(Math.max(0.02, g.words[0].start - 0.02));
    g.text = g.words.map((w) => w.text).join(" ");
  });
  runGroups.forEach((g, i) => {
    const last = g.words[g.words.length - 1].end;
    const next = runGroups[i + 1];
    let end = next && next.start - last < 0.8 ? next.start : last + 0.5;
    const blk = blocks.find((b) => b.start > g.start + 0.05); // não fica embaixo do próximo bloco
    if (blk) end = Math.min(end, blk.start);
    g.end = r3(clampEnd(end));
  });
}
const captionMarkup = (RUN ? [] : capGroups)
  .map((g, i) => {
    if (TYPE) {
      const pos = `bottom:${H - capBottomFor(g)}px`;
      const attrs = `id="cap-${i}" class="clip cap ty" data-start="${r3(g.start)}" data-duration="${r3(g.end - g.start)}" data-track-index="${i % 2}" style="${pos}"`;
      if (!g.key) return `      <div ${attrs}><span class="cap-t">${typed(g, i, g.words)}</span></div>`;
      const lead = g.lead.length ? `<div class="lead">${typed(g, i, g.lead)}</div>` : "";
      return `      <div ${attrs}><div class="kb ${g.align}">${lead}<div class="key">${typed(g, i, g.key)}</div></div></div>`;
    }
    const html = g.words.map((w) => (emph.has(w.id) ? `<span class="em">${esc(w.text)}</span>` : esc(w.text))).join(" ");
    const y = capYFor(g); // antes dos tempos: pode encurtar a legenda para o rosto não passar por ela
    return `      <div id="cap-${i}" class="clip cap" data-start="${r3(g.start)}" data-duration="${r3(g.end - g.start)}" data-track-index="${i % 2}" style="top:${y}px${g.dx ? `;transform:translateX(${g.dx}px)` : ""}"><span class="cap-t" style="color:${capColor(g)}">${html}</span></div>`;
  })
  .join("\n")
  .concat(
    runGroups
      .map((g, i) => {
        const lines = g.lines
          .map((ln) =>
            ln
              .map((w) => {
                const id = `r${i}-${w.i}`;
                typeCues.push([id, r3(Math.max(g.start, w.start - 0.02))]);
                let txt = w.text;
                if (C.plain) txt = txt.replace(/[.,!?;:…]+$/g, "");
                if (C.plain && !(C.keepCase || []).includes(w.id)) txt = txt.toLowerCase();
                return `<span class="c" id="${id}">${esc(txt)}</span>`;
              })
              .join(" "),
          )
          .join("<br>");
        return `      <div id="cap-${i}" class="clip cap run" data-start="${g.start}" data-duration="${r3(g.end - g.start)}" data-track-index="${i % 2}" style="top:${baseY(g.start)}px"><span class="cap-t">${lines}</span></div>`;
      })
      .join("\n"),
  );

// ---------- transições ----------
const fxMarkup = [];
const rootFx = [];
const fxScript = [];
const camScript = [];
const cutWindows = [...((edit.cutout && edit.cutout.windows) || [])];
(edit.transitions || []).forEach((tr, i) => {
  const t = tr.t; // instante do corte no vídeo
  const id = `fx-${i}`;
  if (tr.type === "flash" || tr.type === "silhouette") {
    // ref 2: 1 frame branco antes do corte e meio frame depois
    const s = r3(t - 2 * F);
    fxMarkup.push(`      <div id="${id}" class="clip fx-flash" data-start="${s}" data-duration="${r3(4 * F)}" data-track-index="${i % 2}"><div class="fx-fill" id="${id}-f"></div></div>`);
    fxScript.push(`      tl.set("#${id}-f", { opacity: ${tr.type === "silhouette" ? 0 : 0.55} }, ${s});`);
    fxScript.push(`      tl.set("#${id}-f", { opacity: 1 }, ${r3(t - F)});`);
    fxScript.push(`      tl.set("#${id}-f", { opacity: 0.45 }, ${r3(t)});`);
    fxScript.push(`      tl.set("#${id}-f", { opacity: 0 }, ${r3(t + F)});`);
    if (tr.type === "silhouette") {
      // ref 3: a pessoa vira silhueta branca por 1 frame antes do flash
      cutWindows.push([s, r3(t - F)]);
      camScript.push(`      tl.set("#cam-cut", { filter: "brightness(0) invert(1)" }, ${s});`);
      camScript.push(`      tl.set("#cam-cut", { filter: "none" }, ${r3(t - F)});`);
    }
    cue("click", t - F);
    if (tr.whoosh !== false) cue("whoosh", t);
  } else if (tr.type === "leak") {
    // ref 1: estouro de luz quente (~8 frames) atravessando o corte
    const s = r3(t - 0.16);
    fxMarkup.push(`      <div id="${id}" class="clip fx-leak" data-start="${s}" data-duration="${r3(0.42)}" data-track-index="${i % 2}"><div class="fx-glow" id="${id}-g"></div><div class="fx-core" id="${id}-c"></div></div>`);
    fxScript.push(`      tl.fromTo("#${id}-g", { opacity: 0 }, { opacity: 1, duration: 0.14, ease: "power2.in" }, ${s});`);
    fxScript.push(`      tl.fromTo("#${id}-c", { opacity: 0 }, { opacity: ${tr.core ?? 0.85}, duration: 0.08, ease: "power2.in" }, ${r3(t - 0.08)});`);
    fxScript.push(`      tl.to("#${id}-c", { opacity: 0, duration: 0.12, ease: "power2.out" }, ${r3(t + 0.02)});`);
    fxScript.push(`      tl.to("#${id}-g", { opacity: 0, duration: 0.22, ease: "power2.out" }, ${r3(t + 0.04)});`);
    if ((tr.sfx ?? "whoosh") !== "none") cue(tr.sfx ?? "whoosh", tr.sfx === "click" ? t : t - 0.04);
  } else if (tr.type === "inid") {
    // INID: o mesmo estouro de luz em todo corte de plano, medido quadro a quadro na referência (cor média de cada
    // quadro): vermelho → laranja → dourado → quase branco → dourado → laranja → volta, 9 quadros; o corte cai
    // no 7º quadro e o clique no 3º.
    // cor de "screen" que leva a cor média de cada quadro da INID (base ≈ rgb 132,117,98) ao valor medido
    const KEYS = ["rgb(33,0,0)", "rgb(110,7,0)", "rgb(197,109,10)", "rgb(228,157,58)", "rgb(238,229,197)",
      "rgb(220,139,39)", "rgb(143,30,0)", "rgb(164,55,18)", "rgb(33,0,0)"];
    const s = r3(t - 6 * F);
    // fica na composição principal: o "screen" só mistura com o vídeo se estiver no mesmo contexto de empilhamento
    rootFx.push(`      <div id="${id}" class="clip fx-il" data-start="${s}" data-duration="${r3(KEYS.length * F + F)}" data-track-index="${12 + (i % 2)}"></div>`);
    KEYS.forEach((c, k) => camScript.push(`      tl.set("#${id}", { opacity: 1, backgroundColor: "${c}" }, ${r3(s + k * F)});`));
    camScript.push(`      tl.set("#${id}", { opacity: 0 }, ${r3(s + KEYS.length * F)});`);
    if ((tr.sfx ?? "click") !== "none") cue(tr.sfx ?? "click", s + F);
  } else if (tr.type === "whip") {
    // chicote: o quadro dispara para o lado (ampliado para não mostrar borda) e o próximo chega do outro lado
    const dx = Math.round(W * 0.18) * (tr.dir === "right" ? 1 : -1);
    camScript.push(`      tl.fromTo(["#cam", "#cam-cut"], { x: 0, scale: 1 }, { x: ${dx}, scale: 1.4, duration: 0.14, ease: "power3.in", immediateRender: false }, ${r3(t - 0.14)});`);
    camScript.push(`      tl.fromTo(["#cam", "#cam-cut"], { x: ${-dx}, scale: 1.4 }, { x: 0, scale: 1, duration: 0.24, ease: "power3.out", immediateRender: false }, ${r3(t)});`);
    cue("whoosh", t - 0.03);
  } else if (tr.type === "zoom") {
    // zoom que atravessa o corte: entra no quadro e o próximo plano chega ampliado e assenta
    camScript.push(`      tl.fromTo(["#cam", "#cam-cut"], { scale: 1 }, { scale: 1.32, duration: 0.16, ease: "power3.in", immediateRender: false }, ${r3(t - 0.16)});`);
    camScript.push(`      tl.fromTo(["#cam", "#cam-cut"], { scale: 1.32 }, { scale: 1, duration: 0.3, ease: "power3.out", immediateRender: false }, ${r3(t)});`);
    cue("whoosh", t - 0.03);
  }
});

// ---------- fundo escurece enquanto um título está na tela (a pessoa recortada continua clara) ----------
const dimWins = titles
  .filter((t) => t.dim)
  .map((t) => ({ a: t.start, b: t.end, v: t.dim }))
  .sort((p, q) => p.a - q.a)
  .reduce((acc, w) => {
    const last = acc[acc.length - 1];
    if (last && w.a - last.b < 0.35) { last.b = Math.max(last.b, w.b); last.v = Math.max(last.v, w.v); }
    else acc.push({ ...w });
    return acc;
  }, []);
for (const w of dimWins) {
  camScript.push(`      tl.fromTo("#dim", { opacity: 0 }, { opacity: ${w.v}, duration: 0.25, ease: "power2.out", immediateRender: false }, ${r3(w.a)});`);
  camScript.push(`      tl.to("#dim", { opacity: 0, duration: 0.2, ease: "power2.in" }, ${r3(w.b - 0.2)});`);
}

// ---------- zoom (punch-in seco, como na ref 3) ----------
const focus = edit.video.focus || "50% 30%";
camScript.unshift(`      tl.set(["#camz", "#cutz"], { scale: 1, transformOrigin: "${focus}" }, 0);`);
for (const z of edit.zooms || []) {
  const props = `{ scale: ${z.scale}${z.x ? `, x: ${z.x}` : ""}${z.y ? `, y: ${z.y}` : ""}${z.origin ? `, transformOrigin: "${z.origin}"` : ""}`;
  if (z.dur) camScript.push(`      tl.to(["#camz", "#cutz"], ${props}, duration: ${z.dur}, ease: "${z.ease || "power2.inOut"}" }, ${r3(z.t)});`);
  else camScript.push(`      tl.set(["#camz", "#cutz"], ${props} }, ${r3(z.t)});`);
  if (z.sfx) cue(z.sfx, z.t, z.vol); // ref: cada salto de zoom tem uma batida

}

if (edit.cutout) {
  // começa invisível pelo CSS: dois sets no tempo 0 se anulam quando o runtime busca o quadro
  for (const [a, b] of cutWindows) {
    camScript.push(`      tl.set("#cam-cut", { opacity: 1 }, ${r3(a)});`);
    camScript.push(`      tl.set("#cam-cut", { opacity: 0 }, ${r3(b)});`);
  }
}

for (const s of edit.sfx || []) cue(s.name, s.t, s.vol);
// final: fade para preto (referência Dani Fernandes: 0,4 s)
if (edit.fadeOut) camScript.push(`      tl.fromTo("#fadeout", { opacity: 0 }, { opacity: 1, duration: ${edit.fadeOut}, ease: "none", immediateRender: false }, ${r3(D - edit.fadeOut)});`);
cues.sort((a, b) => a.start - b.start);

// ---------- escrita ----------
const cut = edit.cutout;
// cada som numa faixa livre (sons sobrepostos na mesma faixa geram aviso)
const laneEnds = [];
const audioMarkup = cues
  .map((c, i) => {
    let lane = laneEnds.findIndex((e) => e <= c.start);
    if (lane < 0) lane = laneEnds.push(0) - 1;
    laneEnds[lane] = c.end;
    return `      <audio id="sfx-${i}" src="${c.src}" data-start="${c.start}" data-duration="${r3(c.end - c.start)}" data-track-index="${6 + lane}" data-volume="${c.vol}"></audio>`;
  })
  .join("\n");

const index = `<!doctype html>
<html lang="pt-BR">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=${W}, height=${H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: ${W}px; height: ${H}px; overflow: hidden; background: #000; }
      #cam, #cam-cut, #camz, #cutz, #dim { position: absolute; inset: 0; }
      #cam, #cam-cut { overflow: hidden; }
      #cam { z-index: 1; }
      #dim { z-index: 2; background: #000; opacity: 0; pointer-events: none; }
      #cam-cut { z-index: 4;${edit.cutout ? " opacity: 0;" : ""} }
      #main-video, #cutout { position: absolute; left: 0; top: 0; width: ${W}px; height: ${H}px; object-fit: cover; }
      .fx-il { position: absolute; inset: 0; z-index: 7; opacity: 0; mix-blend-mode: screen; pointer-events: none;
               -webkit-mask-image: radial-gradient(140% 110% at 30% 25%, #000 50%, rgba(0, 0, 0, 0.85) 100%);
               mask-image: radial-gradient(140% 110% at 30% 25%, #000 50%, rgba(0, 0, 0, 0.85) 100%); }
    </style>
  </head>
  <body>
    <!-- gerado por tools/build.mjs a partir de ${path.relative(dir, path.resolve(editFile))} -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="${r3(D)}" data-width="${W}" data-height="${H}"${edit.motionBlur ? ' data-motion-blur="on"' : ""}>
      <div id="cam"><div id="camz">
        <video id="main-video" class="clip" src="${edit.video.src}" data-start="0" data-duration="${r3(D)}" data-track-index="0" data-has-audio="true" playsinline></video>
      </div></div>
      <div id="dim"></div>
      <div id="titles" data-composition-id="titles" data-composition-src="compositions/titles.html" data-start="0" data-duration="${r3(D)}" data-track-index="1" data-track-kind="graphics" data-width="${W}" data-height="${H}" style="z-index: 3"></div>
      <div id="cam-cut"><div id="cutz">${
        cut
          ? `
        <video id="cutout" class="clip" src="${cut.src}" data-start="0" data-media-start="0" data-duration="${r3(cut.dur ?? cut.end)}" data-track-index="2" muted playsinline data-layout-allow-occlusion></video>
      `
          : ""
      }</div></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="${r3(D)}" data-track-index="3" data-track-kind="captions" data-width="${W}" data-height="${H}" style="z-index: 5"></div>
      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="${r3(D)}" data-track-index="4" data-track-kind="graphics" data-width="${W}" data-height="${H}" style="z-index: 6"></div>
${rootFx.join("\n")}${edit.fadeOut ? `
      <div id="fadeout" class="clip" data-start="${r3(D - edit.fadeOut)}" data-duration="${r3(edit.fadeOut)}" data-track-index="14" style="position:absolute;inset:0;background:#000;opacity:0;z-index:9"></div>` : ""}
${audioMarkup}
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      const tl = gsap.timeline({ paused: true });
${camScript.join("\n")}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
`;

const titlesHtml = `<template>
  <style>${FONT_FACES}
      #root { position: absolute; inset: 0; overflow: visible; }
      .title { position: absolute; inset: 0; z-index: 2; }
      .card { position: absolute; z-index: 1; object-fit: cover; }
      .title-in { position: absolute; left: 0; right: 0; }
      .tl-line { display: flex; align-items: baseline; white-space: nowrap; }
      .tk { display: inline-block; position: relative; color: #fff; opacity: 0; will-change: transform, filter, opacity;
            text-shadow: 0 4px 28px rgba(0, 0, 0, 0.22); }
      .tk + .tk { margin-left: 0.24em; }
      .ch { opacity: 0; }
      .sans { font-family: "Poppins", sans-serif; font-weight: 700; letter-spacing: -0.055em; line-height: 0.86; }
      .sans.sm { font-weight: 600; letter-spacing: -0.03em; }
      .serif { font-family: "Playfair Display", serif; font-style: italic; font-weight: 400; letter-spacing: -0.045em; line-height: 0.82;
               font-variant-numeric: lining-nums;
               color: rgba(255, 255, 255, var(--tk-o, 0.94)); }
      .serif.up { font-style: normal; letter-spacing: -0.055em; }
      .badge { font-family: "Poppins", sans-serif; font-weight: 700; letter-spacing: 0.01em; line-height: 1; color: #fff;
               display: inline-flex; align-items: center; gap: 0.36em; padding: 0.34em 0.7em 0.3em; border-radius: 999px;
               background: #e3264a; text-shadow: none; }
      .badge::before { content: ""; width: 0.46em; height: 0.46em; border-radius: 50%; background: #fff; }
      .chars .ch { display: inline-block; will-change: transform, filter, opacity; }
      .block { position: absolute; inset: 0; z-index: 3; }
      .bk-in { position: absolute; white-space: nowrap; }
      .bk-line { display: block; line-height: 0; font-size: 0; }
      .bk + .bk-sans { margin-left: 0.2em; }
      .bk + .bk-key { margin-left: 0.08em; }
      .bk + .bk-join { margin-left: 0; }
      .bk { display: inline-block; color: #fff; opacity: 0; transform-origin: 50% 70%; will-change: transform, filter, opacity; text-shadow: var(--bk-shadow, ${edit.blockShadow || "none"}); }
      .bk-key { font-family: "Cormorant Garamond", serif; font-style: italic; font-weight: 400; letter-spacing: -0.02em; word-spacing: -0.12em; line-height: 0.82;
                font-variant-numeric: lining-nums; }
      .bk-sans { font-family: "Poppins", sans-serif; font-weight: ${edit.blockSansWeight ?? 300}; letter-spacing: -0.06em; word-spacing: -0.04em; line-height: 0.92; }
      /* número gigante da ref ("30%"): Poppins ExtraBold, branco que se apaga para baixo */
      .num { font-family: "Poppins", sans-serif; font-weight: 800; letter-spacing: -0.075em; line-height: 0.8; text-shadow: none;
             filter: drop-shadow(0 8px 36px rgba(0, 0, 0, 0.16)); }
      .num .ch { padding: 0.12em 0.02em; margin: -0.12em -0.02em; color: transparent;
                 background: linear-gradient(180deg, #fff 0%, #fff 34%, rgba(255, 255, 255, 0.2) 100%);
                 -webkit-background-clip: text; background-clip: text; }
  </style>
  <div id="root" data-composition-id="titles" data-width="${W}" data-height="${H}">
${titleMarkup.join("\n")}
${blockMarkup.join("\n")}
  </div>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });
${titleScript.join("\n")}
${blockScript.join("\n")}
      window.__timelines["titles"] = tl;
    })();
  </script>
</template>
`;

const captionsHtml = `<template>
  <style>${FONT_FACES}
      #root { position: absolute; inset: 0; }
      .cap { position: absolute; left: 0; right: 0; padding: 0 ${Math.round(W * 0.1)}px; text-align: center; }
      .cap-t { display: inline-block; font-family: "Poppins", sans-serif; font-weight: ${C.weight ?? 600}; font-size: ${C.size}px; line-height: 1.04;
               letter-spacing: ${C.tracking ?? -0.045}em; color: #fff; text-shadow: ${C.shadow || "none"}; }
      .cap-t .em { font-family: "Playfair Display", serif; font-style: italic; font-weight: 500; font-size: 1.3em; line-height: 0.8;
                   letter-spacing: -0.03em; }
      .ty .cap-t { line-height: 1; white-space: nowrap; font-weight: ${C.weight ?? 600}; }
      .ty .c { opacity: 0; }
      .run .cap-t { line-height: 1.02; white-space: nowrap; word-spacing: ${C.wordSpacing ?? -0.03}em; }
      .run .c { opacity: 0; }
      .kb { display: inline-block; text-align: left; white-space: nowrap; color: #fff; font-family: "Poppins", sans-serif; }
      .kb.right { text-align: right; }
      .kb .lead { font-weight: ${C.leadWeight ?? 500}; font-size: ${LEAD}px; line-height: 1; letter-spacing: -0.03em; margin-bottom: ${Math.round(-LEAD * 0.08)}px; padding: 0 0.1em; }
      .kb .key { font-weight: ${C.keyWeight ?? 600}; font-size: ${KEY}px; line-height: 0.95; letter-spacing: -0.05em; }
  </style>
  <div id="root" data-composition-id="captions" data-width="${W}" data-height="${H}">
${captionMarkup}
  </div>
  <script>
    (function () {
      // legendas: fade curto na entrada (ref A) e corte seco na saída${TYPE ? "; no modo type as letras aparecem uma a uma" : ""}
      const tl = gsap.timeline({ paused: true });
      const cues = ${JSON.stringify(typeCues)};
      for (const [id, t] of cues) tl.set("#" + id, { opacity: 1 }, t);
      const fades = ${JSON.stringify(TYPE || !C.fadeIn ? [] : capGroups.map((g, i) => [`cap-${i}`, r3(g.start)]))};
      for (const [id, t] of fades) tl.fromTo("#" + id + " .cap-t", { opacity: 0 }, { opacity: 1, duration: ${C.fadeIn || 0.1}, ease: "none", immediateRender: false }, t);
      window.__timelines["captions"] = tl;
    })();
  </script>
</template>
`;

const fxHtml = `<template>
  <style>
      #root { position: absolute; inset: 0; pointer-events: none; }
      .fx-flash, .fx-leak, .fx-inid { position: absolute; inset: 0; }

      .fx-fill { position: absolute; inset: 0; background: #f7f3ef; opacity: 0; }
      .fx-glow { position: absolute; inset: 0; opacity: 0; mix-blend-mode: screen;
                 background: radial-gradient(130% 90% at 30% 25%, rgba(255, 226, 150, 1) 0%, rgba(255, 186, 84, 0.9) 45%, rgba(240, 140, 50, 0.55) 100%); }
      .fx-core { position: absolute; inset: 0; opacity: 0; background: #ffe3a6; }
  </style>
  <div id="root" data-composition-id="fx" data-width="${W}" data-height="${H}">
${fxMarkup.join("\n")}
  </div>
  <script>
    (function () {
      const tl = gsap.timeline({ paused: true });
${fxScript.join("\n")}
      window.__timelines["fx"] = tl;
    })();
  </script>
</template>
`;

fs.mkdirSync(path.join(dir, "compositions"), { recursive: true });
fs.writeFileSync(path.join(dir, "index.html"), index);
fs.writeFileSync(path.join(dir, "compositions/titles.html"), titlesHtml);
fs.writeFileSync(path.join(dir, "compositions/captions.html"), captionsHtml);
fs.writeFileSync(path.join(dir, "compositions/fx.html"), fxHtml);

console.log(`duração ${r3(D)}s · ${titles.length} títulos · ${capGroups.length} legendas · ${(edit.transitions || []).length} transições · ${cues.length} efeitos sonoros`);
for (const g of RUN ? runGroups : capGroups) console.log(`  ${r3(g.start).toFixed(2)}–${r3(g.end).toFixed(2)}  ${RUN ? g.lines.map((l) => l.map((w) => w.text).join(" ")).join(" / ") : g.text}`);
for (const b of blocks) console.log(`  bloco ${b.id} ${b.start.toFixed(2)}–${b.end.toFixed(2)}  ${b.toks.map((t) => (t.s === "key" ? `[${t.t ?? wordAt(t.w).text}]` : t.t ?? wordAt(t.w).text)).join(" ")}`);
