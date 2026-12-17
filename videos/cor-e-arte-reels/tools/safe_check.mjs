// Confere, com as fontes de verdade, se todo bloco de texto cabe na área segura do Reels.
//   node tools/safe_check.mjs edits/<video>.json [--fix]
// Com --fix, empurra o bloco que passou da margem exatamente o quanto passou (mais 6 px), regera a composição
// (tools/build.mjs) e mede de novo, até tudo caber (no máximo 4 rodadas).
// Desenha cada bloco sozinho (todas as palavras visíveis) sobre fundo preto no Chromium, acha onde os pixels
// brancos começam e terminam (inclui o pedaço da itálica que passa da caixa da letra) e compara com a área
// segura: margens e o canto dos botões, os mesmos valores de tools/place_blocks.py ("safe" no plano muda).
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright"); // o Playwright do ambiente (require acha a instalação global)

const dir = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const planPath = path.resolve(process.argv[2]);
const fix = process.argv.includes("--fix");
let plan = JSON.parse(fs.readFileSync(planPath, "utf8"));
const SAFE = { left: 70, right: 1010, top: 220, bottom: 1440, btn_x: 900, btn_y: 1000, ...(plan.safe || {}) };

let page = "";
const makePage = () => {
  const tpl = fs.readFileSync(path.join(dir, "compositions/titles.html"), "utf8");
  const inner = tpl.replace(/^[\s\S]*?<template>/, "").replace(/<\/template>[\s\S]*$/, "").replace(/<script>[\s\S]*?<\/script>/g, "");
  page = `<!doctype html><html><head><meta charset="utf-8"><style>
  html, body { margin: 0; width: 1080px; height: 1920px; background: #000; overflow: hidden; }
  #root { position: absolute; inset: 0; }
  .clip { display: none; }
  .clip.on { display: block !important; }
  .bk { opacity: 1 !important; text-shadow: none !important; }
</style></head><body>${inner}</body></html>`;

};
makePage();
const server = http.createServer((req, res) => {
  if (req.url === "/" || req.url === "/check.html") {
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
const port = server.address().port;

const browser = await chromium.launch();
const tab = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
await tab.goto(`http://127.0.0.1:${port}/check.html`);
await tab.evaluate(() => document.fonts.ready);

let bad = 0;
for (let round = 0; round < (fix ? 5 : 1); round++) {
  bad = 0;
  const moves = [];
  if (round) console.log(`--- rodada ${round + 1}`);
for (const b of plan.blocks || []) {
  await tab.evaluate((id) => {
    document.querySelectorAll(".clip").forEach((el) => el.classList.remove("on"));
    document.getElementById(id).classList.add("on");
  }, b.id);
  await tab.waitForTimeout(30);
  const png = await tab.screenshot({ type: "png" });
  // lê os pixels pelo próprio navegador (sem dependência de decodificador de PNG no Node)
  const box = await tab.evaluate(async (b64) => {
    const img = new Image();
    img.src = "data:image/png;base64," + b64;
    await img.decode();
    const c = document.createElement("canvas");
    c.width = img.width;
    c.height = img.height;
    const g = c.getContext("2d");
    g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, c.width, c.height).data;
    let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
    for (let y = 0; y < c.height; y++)
      for (let x = 0; x < c.width; x++) {
        const i = (y * c.width + x) * 4;
        if (d[i] > 60 || d[i + 1] > 60 || d[i + 2] > 60) {
          if (x < x0) x0 = x;
          if (x > x1) x1 = x;
          if (y < y0) y0 = y;
          if (y > y1) y1 = y;
        }
      }
    return { x0, y0, x1, y1 };
  }, png.toString("base64"));
  const problems = [];
  if (box.x0 < SAFE.left) problems.push(`esquerda ${box.x0} < ${SAFE.left}`);
  if (box.x1 > SAFE.right) problems.push(`direita ${box.x1} > ${SAFE.right}`);
  if (box.y0 < SAFE.top) problems.push(`topo ${box.y0} < ${SAFE.top}`);
  if (box.y1 > SAFE.bottom) problems.push(`base ${box.y1} > ${SAFE.bottom}`);
  if (box.x1 > SAFE.btn_x && box.y1 > SAFE.btn_y) problems.push(`encosta nos botões (${box.x1}, ${box.y1})`);
  if (problems.length) {
    bad++;
    let dx = 0, dy = 0;
    if (box.x0 < SAFE.left) dx = SAFE.left - box.x0 + 6;
    if (box.x1 > SAFE.right) dx = SAFE.right - box.x1 - 6;
    if (box.y0 < SAFE.top) dy = SAFE.top - box.y0 + 6;
    if (box.y1 > SAFE.bottom) dy = SAFE.bottom - box.y1 - 6;
    if (box.x1 + dx > SAFE.btn_x && box.y1 + dy > SAFE.btn_y) {
      const up = SAFE.btn_y - (box.y1 + dy) - 6, left = SAFE.btn_x - (box.x1 + dx) - 6;
      if (-up <= -left) dy += up;
      else dx += left;
    }
    moves.push([b.id, dx, dy]);
  }
  console.log(`${b.id.padEnd(5)} x ${box.x0}–${box.x1}  y ${box.y0}–${box.y1}  ${problems.length ? "FORA: " + problems.join("; ") : "ok"}`);
}
  if (!fix || !moves.length) break;
  for (const [id, dx, dy] of moves) {
    const blk = plan.blocks.find((x) => x.id === id);
    blk.x = Math.round(blk.x + dx);
    blk.y = Math.round(blk.y + dy);
    blk.fixed = true;
  }
  fs.writeFileSync(planPath, JSON.stringify(plan, null, 2) + "\n");
  execFileSync("node", [path.join(dir, "tools/build.mjs"), planPath], { stdio: "ignore" });
  makePage();
  await tab.reload();
  await tab.evaluate(() => document.fonts.ready);
}
await browser.close();
server.close();
console.log(bad ? `${bad} bloco(s) fora da área segura` : "todos os blocos dentro da área segura");
process.exit(bad ? 1 : 0);
