// Encaixa as linhas de cada bloco pela tinta das letras, não pela caixa da fonte.
//   node tools/fit_lines.mjs edits/<video>.json [--gap 10] [--fix]
// A caixa da Cormorant grande tem um vão acima dos números e das minúsculas (espaço do acento), então "que com" em
// cima de "R$45,00" ficava solto. Aqui cada linha é desenhada sozinha no Chromium (fundo preto, fontes de verdade),
// mede-se a primeira e a última linha de pixels brancos e o "gap" de cada linha passa a deixar exatamente
// --gap px (padrão 10) entre a tinta da linha de cima e a da de baixo, medido coluna a coluna — as hastes da itálica
// podem subir entre as letras da linha de cima, como no "cantinhos", mas nada encosta (acento, cedilha, "p" e "q"
// contam) e não sobra buraco. Sem --fix só mostra as medidas. Rode depois de tools/build.mjs; depois de --fix,
// rode de novo build.mjs e place_blocks.py (a altura do bloco muda).
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const dir = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const planPath = path.resolve(process.argv[2]);
const fix = process.argv.includes("--fix");
const gi = process.argv.indexOf("--gap");
const TARGET = gi > 0 ? Number(process.argv[gi + 1]) : 10;
const plan = JSON.parse(fs.readFileSync(planPath, "utf8"));

const tpl = fs.readFileSync(path.join(dir, "compositions/titles.html"), "utf8");
const inner = tpl.replace(/^[\s\S]*?<template>/, "").replace(/<\/template>[\s\S]*$/, "").replace(/<script>[\s\S]*?<\/script>/g, "");
const page = `<!doctype html><html><head><meta charset="utf-8"><style>
  html, body { margin: 0; width: 1080px; height: 1920px; background: #000; overflow: hidden; }
  #root { position: absolute; inset: 0; }
  .clip { display: none; }
  .clip.on { display: block !important; }
  .bk { opacity: 1 !important; text-shadow: none !important; }
  .bk-line.off { visibility: hidden; }
</style></head><body>${inner}</body></html>`;

const server = http.createServer((req, res) => {
  if (req.url === "/") {
    res.writeHead(200, { "content-type": "text/html; charset=utf-8" });
    return res.end(page);
  }
  const file = path.join(dir, decodeURIComponent(req.url.split("?")[0]));
  if (!file.startsWith(dir) || !fs.existsSync(file)) {
    res.writeHead(404);
    return res.end();
  }
  res.writeHead(200, { "content-type": file.endsWith(".woff2") ? "font/woff2" : "application/octet-stream" });
  fs.createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, r));
const browser = await chromium.launch();
const tab = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await tab.goto(`http://127.0.0.1:${server.address().port}/`);
await tab.evaluate(() => document.fonts.ready);

// para cada coluna x, a primeira e a última linha de pixels brancos (-1 onde não há tinta)
const inkCols = async () => {
  const png = await tab.screenshot({ type: "png" });
  return tab.evaluate(async (b64) => {
    const img = new Image();
    img.src = "data:image/png;base64," + b64;
    await img.decode();
    const c = document.createElement("canvas");
    c.width = img.width;
    c.height = img.height;
    const g = c.getContext("2d");
    g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height).data;
    const top = new Array(c.width).fill(-1), bot = new Array(c.width).fill(-1);
    for (let y = 0; y < c.height; y++)
      for (let x = 0; x < c.width; x++)
        if (d[(y * c.width + x) * 4] > 90) {
          if (top[x] < 0) top[x] = y;
          bot[x] = y;
        }
    return { top, bot };
  }, png.toString("base64"));
};
// menor distância vertical entre a tinta da linha de cima e a de baixo, olhando colunas vizinhas (±R px) para pegar
// diagonais; se não dividem coluna nenhuma (uma à esquerda, outra à direita), usa a distância entre as faixas
const R = 8;
const clearance = (up, lo) => {
  let best = Infinity;
  for (let x = 0; x < up.bot.length; x++) {
    if (up.bot[x] < 0) continue;
    for (let dx = -R; dx <= R; dx++) {
      const t = lo.top[x + dx];
      if (t === undefined || t < 0) continue;
      best = Math.min(best, t - up.bot[x] - 1);
    }
  }
  if (best === Infinity) {
    const ub = Math.max(...up.bot), lt = Math.min(...lo.top.filter((v) => v >= 0));
    best = lt - ub - 1;
  }
  return best;
};

let changed = 0;
for (const b of plan.blocks || []) {
  const n = b.lines.length;
  const rows = [];
  for (let li = 0; li < n; li++) {
    await tab.evaluate(
      ({ id, li }) => {
        document.querySelectorAll(".clip").forEach((el) => el.classList.remove("on"));
        const blk = document.getElementById(id);
        blk.classList.add("on");
        blk.querySelectorAll(".bk-line").forEach((el, k) => el.classList.toggle("off", k !== li));
      },
      { id: b.id, li },
    );
    rows.push(await inkCols());
  }
  const parts = [];
  for (let li = 1; li < n; li++) {
    const gapNow = clearance(rows[li - 1], rows[li]); // px livres entre a tinta das duas linhas
    const old = b.lines[li].gap ?? 0;
    // o gap da linha li move ela e todas abaixo juntas: só muda a distância entre li-1 e li
    const delta = TARGET - gapNow;
    parts.push({ li, gapNow, delta });
    if (fix && delta !== 0) {
      b.lines[li].gap = Math.round(old + delta);
      changed++;
    }
  }
  console.log(`${b.id.padEnd(5)} ${parts.map((p) => `linha ${p.li}: ${p.gapNow} px${fix && p.delta ? ` → ${TARGET}` : ""}`).join("  ") || "uma linha só"}`);
}
await browser.close();
server.close();
if (fix && changed) {
  fs.writeFileSync(planPath, JSON.stringify(plan, null, 2) + "\n");
  console.log(`${changed} espaçamento(s) ajustado(s); rode build.mjs e place_blocks.py de novo`);
}
