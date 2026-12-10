// Export an Excalidraw scene as light and dark .excalidraw.svg files with the scene embedded,
// so both SVGs reopen as editable drawings in excalidraw.com or the VS Code extension.
//
//   npm ci && npm run build
//   node render.mjs [--palette palette.json] [--png] FILE.excalidraw...
//
// Writes NAME-light.excalidraw.svg and NAME-dark.excalidraw.svg next to each FILE (and PNG
// previews with --png). The official Excalidraw CLI draws both images. The dark copy swaps each
// light colour for its dark partner in the palette, instead of the CLI's dark theme, which
// inverts every colour with a filter. Both SVGs embed the light source scene.
// Convert Mermaid first: npx excalidraw mermaid x.mmd --out x.excalidraw, then restyle.py.
import { createRequire } from "module";
import { execFileSync } from "child_process";
import http from "http";
import fs from "fs";
import os from "os";
import path from "path";

const here = path.dirname(new URL(import.meta.url).pathname);
const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || "playwright");
const cli = path.join(here, "node_modules", ".bin", "excalidraw");

const args = process.argv.slice(2);
const opt = (name, fallback) => { const i = args.indexOf(name); if (i < 0) return fallback; const v = args[i + 1]; args.splice(i, 2); return v; };
const flag = (name) => { const i = args.indexOf(name); if (i < 0) return false; args.splice(i, 1); return true; };
const palette = JSON.parse(fs.readFileSync(opt("--palette", path.join(here, "palette.json")), "utf8"));
const png = flag("--png");
if (!args.length || args.some((f) => !f.endsWith(".excalidraw"))) {
  console.error("usage: node render.mjs [--palette p.json] [--png] FILE.excalidraw..."); process.exit(2);
}
for (const need of [cli, path.join(here, "bundle.js")]) {
  if (!fs.existsSync(need)) { console.error(`${need} missing: run npm ci && npm run build`); process.exit(2); }
}

// The page builds the embedded-scene block, in the format Excalidraw itself writes.
const server = http.createServer((req, res) => {
  const p = path.join(here, decodeURIComponent(req.url.split("?")[0]));
  if (!p.startsWith(here) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": p.endsWith(".js") ? "text/javascript" : p.endsWith(".html") ? "text/html" : "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
}).listen(0, "127.0.0.1");
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(`http://127.0.0.1:${server.address().port}/index.html`);
await page.waitForFunction("window.EXR_READY");

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "excalidraw-"));
const swap = (c) => palette.map[(c || "").toUpperCase()] || c;
let failed = 0;
for (const file of args) {
  const base = file.replace(/\.excalidraw$/, "");
  try {
    const scene = JSON.parse(fs.readFileSync(file, "utf8"));
    const metadata = await page.evaluate(async (scene) => {
      const svg = await window.EXR.exportToSvg({ elements: scene.elements, files: scene.files || {},
        appState: { exportEmbedScene: true, exportBackground: true, viewBackgroundColor: scene.appState?.viewBackgroundColor } });
      return svg.querySelector("metadata").innerHTML;
    }, scene);
    const variants = {
      light: { ...scene, appState: { ...scene.appState, viewBackgroundColor: palette.light_bg, exportWithDarkMode: false } },
      dark: { ...scene, appState: { ...scene.appState, viewBackgroundColor: palette.dark_bg, exportWithDarkMode: false },
        elements: scene.elements.map((e) => ({ ...e, strokeColor: swap(e.strokeColor), backgroundColor: swap(e.backgroundColor) })) },
    };
    for (const [mode, v] of Object.entries(variants)) {
      const src = path.join(tmp, `${mode}.excalidraw`);
      fs.writeFileSync(src, JSON.stringify(v));
      const out = `${base}-${mode}.excalidraw.svg`;
      execFileSync(cli, ["render", src, "--out", out, "--theme", "light", "--padding", "24"], { stdio: "pipe" });
      const svg = fs.readFileSync(out, "utf8");
      if (!/<metadata\s*\/>|<metadata><\/metadata>/.test(svg)) throw new Error("no empty <metadata> to fill");
      fs.writeFileSync(out, svg.replace(/<metadata\s*\/>|<metadata><\/metadata>/, `<metadata>${metadata}</metadata>`));
      if (png) execFileSync(cli, ["render", src, "--out", `${base}-${mode}.png`, "--theme", "light", "--padding", "24", "--scale", "2"], { stdio: "pipe" });
    }
    console.log(`ok ${file}`);
  } catch (e) { console.error(`FAIL ${file}: ${String(e.stderr || e.message).split("\n")[0]}`); failed++; }
}
fs.rmSync(tmp, { recursive: true, force: true });
await browser.close();
server.close();
process.exit(failed ? 1 : 0);
