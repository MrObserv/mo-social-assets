// mo_show_cover.js v1.1.0 (2026-12-05, Design, Will)
// The Metrics & Mayhem SHOW cover: the podcast's own artwork in Spotify, Apple and
// every RSS app, the parent of the three episode squares (mo_episode_square.js:
// Signal Drop waveform, Tech Tuesday terminal, Guest Spot). Same ground, glow,
// margins, two-line title and foot rule as the squares, and NONE of their episode
// furniture: no number, no ghost numeral, no day chip, no series label, no cadence.
// Carries only: the ring mark, METRICS & MAYHEM as the hero, ALLAN MANN, and (when
// the token ruling exists) the house line. The motif is the house signal line
// (marks.signal_line), drawn from the mark's own geometry at a cover weight so it
// survives 160px; its breach is the one place amber appears.
// Declares no colour: every value is a token read through mo-tokens.js.
//
//   node mo_show_cover.js check <spec.json>
//   node mo_show_cover.js build <spec.json> --out <dir>
// Spec: { "house": false }  (true needs lockup.endorsement.show_cover in the tokens)
// 1.1.0 (Al, 5 Dec: "can we get my headshot in there"): optional host portrait.
//   "host": { "portrait": "<cut-out RGBA png>", "head": [crownY, chinY, faceCentreX] in the
//             portrait's own pixels, "layout": "title_bottom" | "title_top", "grade": "colour" | "mono",
//             "trace": true | false }
// The portrait is a real photograph, cut out, never retouched; the producer grades it with
// photography.headshot_grade (or greyscale), scales it to the layout's head height, places it
// on the layout's face centre, and lays a ground-colour scrim over its lower body so no straight
// crop edge shows. Portrait files stay on G: (Thumbnail_System/Portraits/), never in this repo.
// Writes mm_show_cover_3000.jpg and mm_show_cover_1400.jpg, plus mm_show_cover_qa.png
// (the cover at 3000/600/160/64 side by side) for the 160px check.
"use strict";
const fs = require("fs");
const path = require("path");
const T = require(path.join(__dirname, "mo-tokens.js"));
const Dm = require(path.join(__dirname, "mo_diagram.js"));
const S = require(path.join(__dirname, "mo_social.js"));
if (!Dm.METRICS || !Dm.MO_DIAGRAM_VERSION) throw new Error("mo_show_cover: needs producers/mo_diagram.js 2.0.0 or later.");
T.assertNoRetired(fs.readFileSync(__filename, "utf8"), "mo_show_cover.js");
const VERSION = "1.1.0";

// Geometry shared with mo_episode_square.js 1.1.0 so the parent and its episodes line up.
const W = 3000, PX = 190, PY = 200, INNER = W - 2 * PX;
const C = {
  ground: T.dark["dark-ground"], teal: T.dark.teal, accent: T.dark["teal-bright"], body: T.dark["on-dark-body"],
  soft: T.dark["on-dark-soft"], border: T.dark["dark-border"], high: T.dark["semantic-high"], title: T.light.panel,
};
const F = {
  mono: { font: Dm.FONT.mono, weight: 700 }, monoR: { font: Dm.FONT.mono, weight: 400 },
  display: { font: Dm.FONT.display, weight: Dm.DISPLAY_WEIGHT },
};
const GLOW = [0.50, 0.30, 0.20];                 // one radial teal wash, centred over the trace
const HERO = { lines: ["METRICS", "& MAYHEM"], max: 520, min: 300, lh: 0.98, ls: -14 };
const HOST = { text: "ALLAN MANN", size: 150, ls: 24 };
const MARK_PX = 190;                             // ring mark, top left; centre dot reads at 160px
const TRACE = { w: 26, dot: 34, dash: [64, 52], dashW: 10, band: 600 };
// Host layouts. headTop/headH/cx place the face; scrim runs ground-transparent to ground-solid
// between its two y values; heroTop is the first hero baseline's cap top; traceY/traceBand place
// the signal line (title_bottom only).
const LAYOUTS = {
  // the host above, the show name below: Modern Wisdom and Diary of a CEO, in the house family
  title_bottom: { headTop: 280, headH: 820, cx: 0.5, scrim: [1180, 1760], heroMax: 420, heroTop: 1750, traceY: 1360, traceBand: 280 },
  // the show name above, the host below and to the right: No Bullsh!t Leadership, Psychology of Money
  title_top: { headTop: 1340, headH: 700, cx: 0.66, scrim: [2420, 2840], heroMax: 440, heroTop: 470 },
};

const txt = (x, y, s, size, fill, f, ls = 0) => Dm.line(x, y, s, Object.assign({ size, fill, ls }, f));

// The signal line comes from the manifest mark, by name: its points, its threshold and its peak.
function signalLine() {
  const svg = fs.readFileSync(T.mark("signal_line", "on_dark"), "utf8");
  const vb = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
  const polys = [...svg.matchAll(/<polyline points="([^"]+)"[^>]*stroke="([^"]+)"/g)]
    .map((m) => ({ pts: m[1].trim().split(/\s+/).map((p) => p.split(",").map(Number)), stroke: m[2].toLowerCase() }));
  const thr = svg.match(/<line [^>]*y1="([\d.]+)"/);
  const dot = svg.match(/<circle cx="([\d.]+)" cy="([\d.]+)"/);
  if (!vb || polys.length !== 2 || !thr || !dot) throw new Error("mo_show_cover: marks.signal_line no longer has the shape this producer reads (two polylines, a threshold line, a peak dot)");
  const breach = polys.find((p) => p.stroke === C.high.toLowerCase());
  if (!breach) throw new Error("mo_show_cover: the signal line's breach is not semantic-high in the mark file");
  const healthy = polys.find((p) => p !== breach);
  const ty = Number(thr[1]);
  // the marks rule: the breach must actually cross the threshold
  if (!(Math.min(...breach.pts.map((p) => p[1])) < ty && Math.max(...healthy.pts.map((p) => p[1])) > ty)) throw new Error("mo_show_cover: the signal line no longer breaches its threshold");
  return { vw: Number(vb[1]), healthy: healthy.pts, breach: breach.pts, ty, dot: [Number(dot[1]), Number(dot[2])] };
}

function validate(spec) {
  spec = spec || {};
  const extra = Object.keys(spec).filter((k) => k !== "house" && k !== "host");
  if (extra.length) throw new Error("mo_show_cover: the show cover carries nothing per episode; unknown spec keys: " + extra.join(", "));
  let house = null;
  if (spec.house) {
    const e = T.raw.lockup.endorsement || {};
    if (!e.show_cover) throw new Error("mo_show_cover: house line asked for, but lockup.endorsement.show_cover is not set. Turning an endorsement on is a token edit, never a producer one (lockup.endorsement.rule).");
    house = S.assertCopy(e.show_cover, "house line");
  }
  let size = HERO.max;
  const wide = (sz) => Math.max(...HERO.lines.map((l) => Dm.wpx(l, sz, Object.assign({ ls: HERO.ls }, F.display))));
  while (size > HERO.min && wide(size) > INNER) size -= 2;
  if (wide(size) > INNER) throw new Error("mo_show_cover: hero does not fit at the floor");
  if (Dm.wpx(HOST.text, HOST.size, Object.assign({ ls: HOST.ls }, F.mono)) > INNER) throw new Error("mo_show_cover: host line too long");
  if (house && Dm.wpx(house, 66, Object.assign({ ls: 16 }, F.mono)) > INNER - MARK_PX - 60) throw new Error("mo_show_cover: house line too long for the header");
  let host = null;
  if (spec.host) {
    const h = spec.host, L = LAYOUTS[h.layout];
    if (!L) throw new Error("mo_show_cover: host.layout must be one of " + Object.keys(LAYOUTS).join(", "));
    if (!h.portrait || !fs.existsSync(h.portrait)) throw new Error("mo_show_cover: host.portrait not found: " + h.portrait);
    if (!Array.isArray(h.head) || h.head.length !== 3 || !(h.head[1] > h.head[0])) throw new Error("mo_show_cover: host.head is [crownY, chinY, faceCentreX] in the portrait's pixels");
    if (!["colour", "mono"].includes(h.grade || "colour")) throw new Error("mo_show_cover: host.grade is colour or mono");
    host = { portrait: h.portrait, head: h.head, layout: h.layout, L, grade: h.grade || "colour", trace: h.trace !== false };
    size = Math.min(size, L.heroMax);
  }
  return { size, house, host, trace: signalLine() };
}

function svg(v) {
  const [gx, gy, ga] = GLOW;
  let m = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${W}" viewBox="0 0 ${W} ${W}">` +
    `<defs><radialGradient id="g" cx="${gx * W}" cy="${gy * W}" r="${0.62 * W}" gradientUnits="userSpaceOnUse">` +
    `<stop offset="0" stop-color="${C.teal}" stop-opacity="${ga}"/><stop offset="1" stop-color="${C.teal}" stop-opacity="0"/></radialGradient></defs>` +
    `<rect width="${W}" height="${W}" fill="${C.ground}"/><rect width="${W}" height="${W}" fill="url(#g)"/>`;
  // header: the ring mark (on_dark, full variant: it renders well above crossover), house line beside it if ruled
  const ring = "data:image/svg+xml;base64," + fs.readFileSync(T.mark("ring_mark", "on_dark")).toString("base64");
  m += `<image href="${ring}" x="${PX}" y="${PY - 20}" width="${MARK_PX}" height="${MARK_PX}"/>`;
  if (v.house) m += txt(PX + MARK_PX + 56, PY - 20 + MARK_PX / 2 + 24, v.house, 66, C.accent, F.mono, 16);
  // foot: rule and host, the squares' foot without the cadence
  const ruleY = W - PY - 75 - 80;
  m += `<rect x="${PX}" y="${ruleY}" width="${INNER}" height="4" fill="${C.body}" opacity="0.2"/>`;
  m += txt(PX, W - PY - 6, HOST.text, HOST.size, C.body, F.mono, HOST.ls);
  // middle block: trace band, then the two-line hero, centred between header and rule
  const heroH = v.size * HERO.lh * 2, gap = 170;
  const H = TRACE.band + gap + heroH;
  const top = PY + MARK_PX - 20, y0 = top + (ruleY - top - H) / 2;
  const t = v.trace, sx = INNER / t.vw;
  const ys = [...t.healthy, ...t.breach].map((p) => p[1]).concat([t.ty]);
  const yMin = Math.min(...ys), yMax = Math.max(...ys), sy = TRACE.band / (yMax - yMin);
  const X = (x) => (PX + x * sx).toFixed(1), Y = (y) => (y0 + (y - yMin) * sy).toFixed(1);
  m += `<line x1="${PX}" y1="${Y(t.ty)}" x2="${W - PX}" y2="${Y(t.ty)}" stroke="${C.border}" stroke-width="${TRACE.dashW}" stroke-dasharray="${TRACE.dash.join(" ")}"/>`;
  const pl = (pts, col) => `<polyline points="${pts.map((p) => X(p[0]) + "," + Y(p[1])).join(" ")}" fill="none" stroke="${col}" stroke-width="${TRACE.w}" stroke-linecap="round" stroke-linejoin="round"/>`;
  m += pl(t.healthy, C.accent) + pl(t.breach, C.high);
  m += `<circle cx="${X(t.dot[0])}" cy="${Y(t.dot[1])}" r="${TRACE.dot}" fill="${C.high}"/>`;
  // hero: white then teal-bright, as the squares set their two title lines
  let y = y0 + TRACE.band + gap + v.size * 0.73;
  m += txt(PX - v.size * 0.04, y, HERO.lines[0], v.size, C.title, F.display, HERO.ls);
  m += txt(PX - v.size * 0.04, y + v.size * HERO.lh, HERO.lines[1], v.size, C.accent, F.display, HERO.ls);
  return m + "</svg>";
}

function hostSvgs(v) {
  const L = v.host.L, [gx, gy, ga] = GLOW;
  const ring = "data:image/svg+xml;base64," + fs.readFileSync(T.mark("ring_mark", "on_dark")).toString("base64");
  const open = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${W}" viewBox="0 0 ${W} ${W}">`;
  // back: ground and glow (centred on the face)
  const back = open + `<defs><radialGradient id="g" cx="${L.cx * W}" cy="${L.headTop + L.headH * 0.5}" r="${0.62 * W}" gradientUnits="userSpaceOnUse">` +
    `<stop offset="0" stop-color="${C.teal}" stop-opacity="${ga * 1.2}"/><stop offset="1" stop-color="${C.teal}" stop-opacity="0"/></radialGradient></defs>` +
    `<rect width="${W}" height="${W}" fill="${C.ground}"/><rect width="${W}" height="${W}" fill="url(#g)"/></svg>`;
  // front: scrim, ring mark, trace, hero, foot
  let f = open + `<defs><linearGradient id="s" x1="0" y1="${L.scrim[0]}" x2="0" y2="${L.scrim[1]}" gradientUnits="userSpaceOnUse">` +
    `<stop offset="0" stop-color="${C.ground}" stop-opacity="0"/><stop offset="1" stop-color="${C.ground}" stop-opacity="1"/></linearGradient></defs>` +
    `<rect x="0" y="${L.scrim[0]}" width="${W}" height="${W - L.scrim[0]}" fill="url(#s)"/>`;
  f += `<image href="${ring}" x="${PX}" y="${PY - 20}" width="${MARK_PX}" height="${MARK_PX}"/>`;
  if (v.house) f += txt(PX + MARK_PX + 56, PY - 20 + MARK_PX / 2 + 24, v.house, 66, C.accent, F.mono, 16);
  if (v.host.trace && L.traceY) {
    const t = v.trace, sx = INNER / t.vw, ys = [...t.healthy, ...t.breach].map((p) => p[1]).concat([t.ty]);
    const yMin = Math.min(...ys), yMax = Math.max(...ys), sy = L.traceBand / (yMax - yMin);
    const X = (x) => (PX + x * sx).toFixed(1), Y = (y) => (L.traceY + (y - yMin) * sy).toFixed(1);
    f += `<line x1="${PX}" y1="${Y(t.ty)}" x2="${W - PX}" y2="${Y(t.ty)}" stroke="${C.border}" stroke-width="${TRACE.dashW}" stroke-dasharray="${TRACE.dash.join(" ")}"/>`;
    const pl = (pts, col) => `<polyline points="${pts.map((p) => X(p[0]) + "," + Y(p[1])).join(" ")}" fill="none" stroke="${col}" stroke-width="${TRACE.w}" stroke-linecap="round" stroke-linejoin="round"/>`;
    f += pl(t.healthy, C.accent) + pl(t.breach, C.high) + `<circle cx="${X(t.dot[0])}" cy="${Y(t.dot[1])}" r="${TRACE.dot}" fill="${C.high}"/>`;
  }
  const y = L.heroTop + v.size * 0.73;
  f += txt(PX - v.size * 0.04, y, HERO.lines[0], v.size, C.title, F.display, HERO.ls);
  f += txt(PX - v.size * 0.04, y + v.size * HERO.lh, HERO.lines[1], v.size, C.accent, F.display, HERO.ls);
  const ruleY = W - PY - 75 - 80;
  f += `<rect x="${PX}" y="${ruleY}" width="${INNER}" height="4" fill="${C.body}" opacity="0.2"/>`;
  f += txt(PX, W - PY - 6, HOST.text, HOST.size, C.body, F.mono, HOST.ls);
  return { back, front: f + "</svg>" };
}

async function hostLayer(v, sharp) {
  const h = v.host, L = h.L, [crown, chin, fcx] = h.head, s = L.headH / (chin - crown);
  const meta = await sharp(h.portrait).metadata();
  if (!meta.hasAlpha) throw new Error("mo_show_cover: host.portrait must be a cut-out with transparency");
  const g = T.raw.photography.headshot_grade;
  let img = sharp(h.portrait).ensureAlpha();
  img = h.grade === "mono" ? img.grayscale() : img.modulate({ saturation: g.saturation, brightness: g.brightness });
  const w = Math.round(meta.width * s), hh = Math.round(meta.height * s);
  const buf = await img.resize(w, hh).png().toBuffer();
  const left = Math.round(L.cx * W - fcx * s), top = Math.round(L.headTop - crown * s);
  // crop to the canvas (sharp composite will not take an overlay larger than the base)
  const x0 = Math.max(0, -left), y0 = Math.max(0, -top), cw = Math.min(w - x0, W - Math.max(0, left)), ch = Math.min(hh - y0, W - Math.max(0, top));
  const part = await sharp(buf).extract({ left: x0, top: y0, width: cw, height: ch }).png().toBuffer();
  // gate: the face must sit fully on the canvas
  if (L.headTop < 0 || L.cx * W - (fcx - 0) * s > W) throw new Error("mo_show_cover: face falls off the canvas");
  return { input: part, left: Math.max(0, left), top: Math.max(0, top) };
}

async function build(spec, out) {
  const v = validate(spec), sharp = require("sharp");
  let s = null, layers = null;
  if (v.host) { const H = hostSvgs(v); layers = [H.back, await hostLayer(v, sharp), H.front]; } else s = svg(v);
  fs.mkdirSync(out, { recursive: true });
  const big = path.join(out, "mm_show_cover_3000.jpg"), small = path.join(out, "mm_show_cover_1400.jpg"), qa = path.join(out, "mm_show_cover_qa.png");
  const base = layers
    ? sharp(Buffer.from(layers[0])).composite([layers[1], { input: Buffer.from(layers[2]), left: 0, top: 0 }])
    : sharp(Buffer.from(s));
  const flat = await base.png().toBuffer();
  const buf = await sharp(flat).flatten({ background: C.ground }).jpeg({ quality: 92, chromaSubsampling: "4:4:4" }).toBuffer();
  fs.writeFileSync(big, buf);
  await sharp(buf).resize(1400, 1400).jpeg({ quality: 90 }).toFile(small);
  // QA: how most people meet it. 600, 160 and 64 px on a light strip.
  const sizes = [600, 160, 64], pad = 40, qaW = sizes.reduce((a, b) => a + b + pad, pad), qaH = 600 + 2 * pad;
  const tiles = await Promise.all(sizes.map((z) => sharp(buf).resize(z, z).png().toBuffer()));
  let x = pad; const comp = sizes.map((z, i) => { const c = { input: tiles[i], left: x, top: pad }; x += z + pad; return c; });
  await sharp({ create: { width: qaW, height: qaH, channels: 3, background: T.light.ground } }).composite(comp).png().toFile(qa);
  return { big, small, qa, hero_px: v.size };
}

module.exports = { VERSION, validate, svg, build };

if (require.main === module) {
  const a = S.args(process.argv.slice(2)), [cmd, file] = a._;
  if (!["check", "build"].includes(cmd) || !file) { console.error("usage: node mo_show_cover.js check|build <spec.json> [--out <dir>]"); process.exit(2); }
  const spec = JSON.parse(fs.readFileSync(file, "utf8"));
  (async () => {
    if (cmd === "check") { const v = validate(spec); svg(v); console.log(`mo_show_cover ${VERSION}: passes (hero ${v.size}px${v.house ? ", house line" : ""})`); return; }
    if (!a.out) throw new Error("build needs --out <dir>");
    const r = await build(spec, a.out);
    console.log(`mo_show_cover ${VERSION}: wrote ${r.big}, ${r.small} and ${r.qa}`);
  })().catch((e) => { console.error(e.message); process.exit(1); });
}
