#!/usr/bin/env python3
"""render_mm_guest_bumper.py 2.0.0 (Design, Will, 2026-12-03)

Metrics & Mayhem GUEST-EPISODE bumper. Replaces the Podcast lane's 1.0 first pass
(John, 2026-12-03), keeping its concept: a steady metrics pulse under the "Metrics" line,
and the signal breaking when "Mayhem" lands.

What changed from 1.0, and why:
  * The pulse is now the house SIGNAL LINE motif (design-tokens.json marks.signal_line;
    marks/mo_signal_line_on_dark.svg), animated: a sampled trace at ONE weight with round
    joins, a dashed THRESHOLD, and a breach segment in caution that really breaches it
    ("a diagram, not a squiggle"). The 1.0 sine and random-jitter burst are gone.
  * Same discipline as the Signal Drop waveform (one shape, one decisive gesture, a collapse
    to a seam) and the Tech Tuesday intro (scan-line title reveal, one wash). Not a copy of
    either: the trace belongs to the franchise because the name line is about numbers.
  * Every colour, the easing, rise-fade and scan-line timings are READ from
    design-tokens.json. Nothing is typed here except geometry.
  * The break is timed to the WORD, not to a guess: --break is the moment "Mayhem" lands in
    the chosen take (take 1 at a 0.5 s offset puts it at 7.1 s, not 5.3 s).
  * 16:9 master and a 9:16 layout of its own (Al's rule: every motion piece ships both).

One command:
  python3 render_mm_guest_bumper.py --aspect 16x9 --out mm_guest_bumper_16x9.mp4
  python3 render_mm_guest_bumper.py --aspect 9x16 --out mm_guest_bumper_9x16.mp4
  python3 render_mm_guest_bumper.py --aspect 16x9 --out preview.mp4 --vo namebumper_take1.wav
Options: --break 7.1 --metrics-at 3.35 --title-at 1.0 --vo-offset 0.5 --dur 11.4
Env: MO_FONTS (dir with the six house TTFs), MO_TOKENS (design-tokens.json).
Needs: python playwright (chromium) and ffmpeg. Output is H.264 yuv420p BT.709, 30 fps;
silent unless --vo is given.
"""
import argparse, json, os, shutil, subprocess, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
VERSION = "2.0.0"

ap = argparse.ArgumentParser()
ap.add_argument("--aspect", choices=["16x9", "9x16"], default="16x9")
ap.add_argument("--out", required=True)
ap.add_argument("--break", dest="brk", type=float, default=7.1, help="seconds: 'Mayhem' lands")
ap.add_argument("--metrics-at", type=float, default=3.35, help="seconds: 'Metrics,' lands")
ap.add_argument("--title-at", type=float, default=1.0, help="seconds: title scan-line starts")
ap.add_argument("--dur", type=float, default=11.4)
ap.add_argument("--vo", help="optional voice-over wav, for a review preview only")
ap.add_argument("--vo-offset", type=float, default=0.5)
ap.add_argument("--frame", type=float, help="render one PNG at this time instead of a video")
a = ap.parse_args()

FONTS = pathlib.Path(os.environ.get("MO_FONTS", HERE.parent / "fonts"))
TOKF = pathlib.Path(os.environ.get("MO_TOKENS", HERE / "design-tokens.json"))
tok = json.load(open(TOKF))
dark = tok["colour"]["dark"]
mot = tok["motion"]
T = {
    "ground": dark["dark-ground"], "panel": dark["dark-panel"], "border": dark["dark-border"],
    "teal": dark["teal"], "bright": dark["teal-bright"], "body": dark["on-dark-body"],
    "soft": dark["on-dark-soft"], "high": dark["semantic-high"],
    "wash": tok["structure"]["wash"]["dark"],
    "ease": mot["easing"]["enter"], "rise_ms": mot["reveal"]["rise-fade"]["duration"],
    "rise_px": int(str(mot["reveal"]["rise-fade"]["offset"]).replace("px", "")),
    "scan_ms": mot["reveal"]["scan-line"]["duration"], "fps": mot["frame_rate"],
    "version": tok.get("version"),
}
for f in ["Montserrat-ExtraBold", "DMSans-Regular", "SpaceMono-Regular", "SpaceMono-Bold"]:
    if not (FONTS / f"{f}.ttf").exists():
        sys.exit(f"render_mm_guest_bumper: font missing: {FONTS}/{f}.ttf (set MO_FONTS)")

CFG = {"aspect": a.aspect, "brk": a.brk, "metricsAt": a.metrics_at, "titleAt": a.title_at,
       "dur": a.dur, "tok": T}

HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:MX;src:url(FONTS/Montserrat-ExtraBold.ttf)}
@font-face{font-family:DS;src:url(FONTS/DMSans-Regular.ttf)}
@font-face{font-family:SM;src:url(FONTS/SpaceMono-Regular.ttf)}
@font-face{font-family:SMB;src:url(FONTS/SpaceMono-Bold.ttf)}
html,body{margin:0;background:#000;overflow:hidden}canvas{display:block}
</style></head><body><canvas id=c></canvas><script>
const CFG = __CFG__, K = CFG.tok, V = CFG.aspect === '9x16';
const W = V ? 1080 : 1920, H = V ? 1920 : 1080;
const cv = document.getElementById('c'); cv.width = W; cv.height = H; const x = cv.getContext('2d');
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n>>16},${(n>>8)&255},${n&255},${a})`; };

// tokens: motion.easing.enter, a cubic-bezier, solved numerically
const bz = (() => { const m = K.ease.match(/[\d.]+/g).map(Number); const [p1,p2,p3,p4] = m;
  const cx = t => 3*p1*t*(1-t)**2 + 3*p3*t*t*(1-t) + t**3, cy = t => 3*p2*t*(1-t)**2 + 3*p4*t*t*(1-t) + t**3;
  return u => { if (u<=0) return 0; if (u>=1) return 1; let lo=0, hi=1; for (let i=0;i<30;i++){ const m=(lo+hi)/2; if (cx(m)<u) lo=m; else hi=m; } return cy((lo+hi)/2); }; })();
const clamp = (v,a,b) => Math.max(a, Math.min(b, v));
const RISE = K.rise_ms/1000, OFF = K.rise_px * (V ? 1.6 : 1.5), SCAN = K.scan_ms/1000;

// ---- geometry per aspect (the only numbers typed here) ----
const G = V ? {
  cell: 90, washY: 0.47,
  eyeY: 500, eyeSize: 26, eyeLs: 8, titleY: 628, titleMax: 940, titleSize: 108, titleLs: 2, dotY: 690, dot: 30,
  lines: [[{t:'Metrics,',lead:1},{t:' because the numbers are'}],[{t:'supposed to tell you the truth.'}]],
  lines2: [[{t:'Mayhem,',lead:2},{t:' because when it breaks,'}],[{t:'they usually don’t.'}]],
  stSize: 44, st1Y: 815, st2Y: 960, stLead: 60,
  x0: 96, x1: 984, thr: 1188, healthy: 1296, amp: 12, pulse: 56, floor: 1390, peak: 1110,
  dx: 37, stroke: 7, labelSize: 20,
} : {
  cell: 80, washY: 0.42,
  eyeY: 214, eyeSize: 28, eyeLs: 9, titleY: 352, titleMax: 1500, titleSize: 128, titleLs: 3, dotY: 410, dot: 18,
  lines: [[{t:'Metrics,',lead:1},{t:' because the numbers are supposed to tell you the truth.'}]],
  lines2: [[{t:'Mayhem,',lead:2},{t:' because when it breaks, they usually don’t.'}]],
  stSize: 46, st1Y: 520, st2Y: 594, stLead: 0,
  x0: 384, x1: 1536, thr: 712, healthy: 818, amp: 11, pulse: 50, floor: 900, peak: 646,
  dx: 48, stroke: 7, labelSize: 18,
};
const SPS = 0.25;                       // one sample every 250 ms
const VEL = G.dx / SPS;                 // scroll speed, px per second
const TB = CFG.brk;

// ---- the trace: value as a function of sample-time s ----
function rnd(k){ let h = (k*2654435761) >>> 0; h ^= h>>>13; h = Math.imul(h, 1274126177)>>>0; return ((h ^ (h>>>16))>>>0)/4294967295; }
const BREACH0 = TB - 0.30, PEAK = TB + 0.12, COLLAPSE = TB + 0.62;
function healthyY(k){ // steady pulse: small jitter, a beat every 4th sample, always well under the threshold
  const beat = (k % 4 === 2) ? -G.pulse : 0; return G.healthy + (rnd(k)-0.5)*2*G.amp + beat; }
const KNOTS = [ [BREACH0, null], [TB-0.08, G.thr - 18], [PEAK, G.peak], [TB+0.34, G.thr - 46], [COLLAPSE, G.floor] ];
function yAt(s){
  if (s < BREACH0){ const k = Math.floor(s/SPS), f = s/SPS - k; return healthyY(k)*(1-f) + healthyY(k+1)*f; }
  if (s >= COLLAPSE) return G.floor;
  for (let i=0;i<KNOTS.length-1;i++){ const [s0,y0]=KNOTS[i], [s1,y1]=KNOTS[i+1];
    if (s>=s0 && s<s1){ const ya = y0===null ? yAt(s0-1e-6) : y0; return ya + (y1-ya)*(s-s0)/(s1-s0); } }
  return G.floor;
}
function phase(s){ return s < TB-0.16 ? 0 : (s < COLLAPSE ? 1 : 2); }      // healthy, breach, dead
function dropped(s){ if (s < COLLAPSE + 0.2) return false; const k = Math.floor(s/SPS); return rnd(k*7+3) < 0.34; }

function trace(t, reveal){
  const xs = Math.min(G.x1, G.x0 + reveal*(G.x1-G.x0));
  // dashed threshold + label
  x.save(); x.globalAlpha = clamp(reveal*1.4,0,1);
  x.strokeStyle = K.border; x.lineWidth = 2; x.setLineDash([16,14]);
  x.beginPath(); x.moveTo(G.x0, G.thr); x.lineTo(xs, G.thr); x.stroke(); x.setLineDash([]);
  x.fillStyle = K.soft; x.font = `${G.labelSize}px SM`; x.letterSpacing = '4px'; x.textAlign = 'left';
  x.fillText('THRESHOLD', G.x0, G.thr - 16); x.letterSpacing = '0px'; x.restore();
  // sample-time at the left and right edges
  const sR = t, sL = t - (G.x1 - G.x0)/VEL;
  const toX = s => G.x1 - (t - s)*VEL;
  const pts = [];
  let s = Math.ceil(sL/SPS)*SPS; pts.push(sL);
  const extra = KNOTS.map(k=>k[0]).concat([TB-0.16]);
  while (s < sR){ pts.push(s); s += SPS; }
  extra.forEach(e => { if (e>sL && e<sR) pts.push(e); });
  pts.push(sR); pts.sort((p,q)=>p-q);
  x.lineWidth = G.stroke; x.lineCap = 'round'; x.lineJoin = 'round';
  const col = p => p===0 ? K.bright : (p===1 ? K.high : K.soft);
  for (let i=0;i<pts.length-1;i++){
    const a0 = pts[i], a1 = pts[i+1]; const mid = (a0+a1)/2;
    if (dropped(mid)) continue;
    let X0 = toX(a0), X1 = toX(a1); if (X0 >= xs) continue; X1 = Math.min(X1, xs);
    const fr = (X1 - toX(a0)) / (toX(a1) - toX(a0) || 1);
    const Y0 = yAt(a0), Y1 = Y0 + (yAt(a1)-Y0)*fr;
    x.strokeStyle = col(phase(mid)); x.beginPath(); x.moveTo(X0, Y0); x.lineTo(X1, Y1); x.stroke();
  }
  // the breach point, as in the mark: one dot at the peak
  if (PEAK <= sR && PEAK >= sL && toX(PEAK) <= xs){
    x.fillStyle = K.high; x.beginPath(); x.arc(toX(PEAK), G.peak, G.stroke*1.45, 0, Math.PI*2); x.fill(); }
  // live head: a small ring at the newest sample while the signal is alive
  if (reveal >= 1 && sR < COLLAPSE){ const hy = yAt(sR);
    x.strokeStyle = col(phase(sR)); x.lineWidth = 3; x.beginPath(); x.arc(G.x1, hy, G.stroke*1.6, 0, Math.PI*2); x.stroke(); }
}

function tracked(txt, cx, y, font, ls){ x.font = font; x.letterSpacing = ls+'px'; const w = x.measureText(txt).width - ls; x.textAlign='left'; x.fillText(txt, cx - w/2, y); x.letterSpacing='0px'; return w; }
function runs(line, cx, y, size){
  const segs = line.map(r => ({ ...r, font: r.lead ? `${size}px SMB` : `${size}px DS` }));
  let w = 0; segs.forEach(r => { x.font = r.font; r.w = x.measureText(r.t).width; w += r.w; });
  let xx = cx - w/2; segs.forEach(r => { x.font = r.font; x.fillStyle = r.lead===1 ? K.bright : (r.lead===2 ? K.high : K.body); x.fillText(r.t, xx, y); xx += r.w; });
}
let titleSize = G.titleSize;

function renderAt(t){
  x.setTransform(1,0,0,1,0,0); x.globalAlpha = 1; x.fillStyle = K.ground; x.fillRect(0,0,W,H);
  // one radial wash, structure.wash.dark
  const g = x.createRadialGradient(W/2, H*G.washY, 0, W/2, H*G.washY, Math.max(W,H)*0.55);
  g.addColorStop(0, rgba(K.teal, K.wash)); g.addColorStop(1, rgba(K.teal, 0)); x.fillStyle = g; x.fillRect(0,0,W,H);
  // grid, as the Signal Drop intro: teal lines, static from frame 0
  x.strokeStyle = rgba(K.teal, 0.12); x.lineWidth = 1;
  for (let i=G.cell; i<W; i+=G.cell){ x.beginPath(); x.moveTo(i+0.5,0); x.lineTo(i+0.5,H); x.stroke(); }
  for (let j=G.cell; j<H; j+=G.cell){ x.beginPath(); x.moveTo(0,j+0.5); x.lineTo(W,j+0.5); x.stroke(); }

  const rise = (t0) => bz((t - t0)/RISE);
  const cx = W/2;
  // eyebrow: rise-fade
  let p = rise(CFG.titleAt - 0.2); if (p>0){ x.globalAlpha = p; x.fillStyle = K.bright; tracked('MASTERING OBSERVABILITY', cx, G.eyeY + (1-p)*OFF, `${G.eyeSize}px SM`, G.eyeLs); }
  // title: scan-line reveal (motion.reveal.scan-line), once per piece
  const s0 = CFG.titleAt, sp = clamp((t - s0)/SCAN, 0, 1);
  if (t >= s0){
    x.save(); x.globalAlpha = 1; x.font = `${titleSize}px MX`; x.letterSpacing = G.titleLs+'px';
    const tw = x.measureText('Metrics & Mayhem').width - G.titleLs, tl = cx - tw/2;
    const scanX = tl - 30 + bz(sp)*(tw + 60);
    x.beginPath(); x.rect(0, 0, scanX, H); x.clip();
    x.fillStyle = '#FFFFFF'; x.textAlign = 'left'; x.fillText('Metrics & Mayhem', tl, G.titleY); x.restore();
    if (sp < 1){ const top = G.titleY - titleSize*0.82, bot = G.titleY + titleSize*0.22;
      x.fillStyle = rgba(K.bright, 0.16); x.fillRect(scanX-24, top, 22, bot-top);
      x.fillStyle = K.bright; x.fillRect(scanX-2, top, 5, bot-top); }
    x.letterSpacing = '0px';
  }
  // lens dot, as the Signal Drop lockup
  p = rise(s0 + SCAN - 0.1); if (p>0){ x.globalAlpha = p; x.fillStyle = K.teal; x.beginPath(); x.arc(cx, G.dotY + (1-p)*OFF, G.dot/2, 0, Math.PI*2); x.fill(); }
  // the name line, each sentence on its word
  p = rise(CFG.metricsAt); if (p>0){ x.globalAlpha = p; G.lines.forEach((ln,i)=>runs(ln, cx, G.st1Y + i*G.stLead + (1-p)*OFF, G.stSize)); }
  p = rise(TB); if (p>0){ x.globalAlpha = p; G.lines2.forEach((ln,i)=>runs(ln, cx, G.st2Y + i*G.stLead + (1-p)*OFF, G.stSize)); }
  x.globalAlpha = 1;
  // the trace: draws in left to right, then runs
  const rv = bz((t - 0.3)/1.0); if (rv>0) trace(t, rv);
  // tail fade for the cut
  const f = clamp((t - (CFG.dur - 0.7))/0.6, 0, 1); if (f>0){ x.globalAlpha = f; x.fillStyle = K.ground; x.fillRect(0,0,W,H); x.globalAlpha = 1; }
}
window.renderAt = renderAt;
window.__ready = document.fonts.load(`${G.titleSize}px MX`).then(()=>Promise.all(['40px DS','40px SM','40px SMB'].map(f=>document.fonts.load(f)))).then(()=>{
  x.font = `${titleSize}px MX`; x.letterSpacing = G.titleLs+'px';
  while (x.measureText('Metrics & Mayhem').width > G.titleMax) { titleSize -= 2; x.font = `${titleSize}px MX`; }
  x.letterSpacing = '0px'; renderAt(0); return {W, H, titleSize};
});
</script></body></html>"""

work = pathlib.Path(os.environ.get("MO_WORK", "/tmp/mm_bumper_work")); work.mkdir(parents=True, exist_ok=True)
page = work / "bumper.html"
page.write_text(HTML.replace("__CFG__", json.dumps(CFG)).replace("FONTS/", FONTS.as_uri() + "/"))

from playwright.sync_api import sync_playwright
Wd, Hd = (1080, 1920) if a.aspect == "9x16" else (1920, 1080)
fps = T["fps"]; n = round(a.dur * fps)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": Wd, "height": Hd})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(page.as_uri()); info = pg.evaluate("window.__ready")
    if errs: sys.exit("render_mm_guest_bumper: page error: " + "; ".join(errs))
    if a.frame is not None:
        pg.evaluate(f"window.renderAt({a.frame})"); pg.screenshot(path=a.out); b.close()
        print("frame", a.frame, "->", a.out); sys.exit(0)
    silent = work / f"silent_{a.aspect}.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
        "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(silent)], stdin=subprocess.PIPE)
    for i in range(n):
        pg.evaluate(f"window.renderAt({i / fps:.5f})"); ff.stdin.write(pg.screenshot(type="png"))
    ff.stdin.close(); ff.wait(); b.close()
if a.vo:
    ms = int(a.vo_offset * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", a.vo, "-filter_complex",
        f"[1:a]adelay={ms}|{ms},apad[a]", "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", a.out], check=True)
else:
    shutil.move(str(silent), a.out)
print(f"render_mm_guest_bumper {VERSION} (tokens {T['version']}): {a.aspect} {n} frames, title {info['titleSize']}px -> {a.out}")
