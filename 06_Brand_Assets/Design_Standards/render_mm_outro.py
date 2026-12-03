#!/usr/bin/env python3
"""render_mm_outro.py 1.0.0 (Design, Will, 2026-12-03)

Metrics & Mayhem YouTube outro: an animated 16:9 end card that holds for YouTube's
end-screen elements. It replaces the June 2026 waveform outro (`render_podcast_outro.py`)
and is the bookend of the guest bumper (`render_mm_guest_bumper.py`). Same motif: the house
SIGNAL LINE (design-tokens.json marks.signal_line). In the bumper it breaks. Here the healthy
trace runs, settles flat ("the signal goes quiet"), then rises to become the divider under
"More signals soon." (the codex's locked close, §19.5).

CTA set is the codex long-form end card (§19.7, v1.9.28): THE BOOK, NEWSLETTER, NEXT EPISODE,
FOLLOW THE SHOW. NEXT EPISODE is two YouTube video elements; FOLLOW THE SHOW is the
YouTube subscribe element. Their zones are drawn as quiet frames so the elements drop onto
them in YouTube Studio (coordinates printed with --guides).

One command:
  python3 render_mm_outro.py --show signal-drop --out mm_outro_signal-drop_16x9.mp4
  python3 render_mm_outro.py --show tech-tuesday --out mm_outro_tech-tuesday_16x9.mp4
  python3 render_mm_outro.py --show signal-drop --frame 19 --out held.png         (still)
  python3 render_mm_outro.py --show signal-drop --frame 19 --guides --out guides.png
Options: --dur 20 --bed podcast_outro_bed.wav (bakes the June bed; default is silent,
because the guest host-read may run over the end screen, codex §19.5.2).
Env: MO_FONTS (the six house TTFs), MO_TOKENS (design-tokens.json).
"""
import argparse, json, os, shutil, subprocess, sys, pathlib

HERE = pathlib.Path(__file__).resolve().parent
VERSION = "1.0.0"
SHOWS = {"signal-drop": "METRICS & MAYHEM · SIGNAL DROP",
         "tech-tuesday": "METRICS & MAYHEM · TECH TUESDAY",
         "show": "METRICS & MAYHEM"}

ap = argparse.ArgumentParser()
ap.add_argument("--show", choices=list(SHOWS), default="signal-drop")
ap.add_argument("--out", required=True)
ap.add_argument("--dur", type=float, default=20.0)
ap.add_argument("--bed", help="optional audio bed wav to bake in")
ap.add_argument("--frame", type=float, help="render one PNG at this time")
ap.add_argument("--guides", action="store_true", help="with --frame: label the YouTube zones")
a = ap.parse_args()

FONTS = pathlib.Path(os.environ.get("MO_FONTS", HERE.parent / "fonts"))
tok = json.load(open(os.environ.get("MO_TOKENS", HERE / "design-tokens.json")))
dark, mot = tok["colour"]["dark"], tok["motion"]
T = {"ground": dark["dark-ground"], "motif": dark["dark-motif"], "border": dark["dark-border"],
     "teal": dark["teal"], "bright": dark["teal-bright"], "body": dark["on-dark-body"],
     "soft": dark["on-dark-soft"], "wash": tok["structure"]["wash"]["dark"],
     "ease": mot["easing"]["enter"], "rise_ms": mot["reveal"]["rise-fade"]["duration"],
     "rise_px": int(str(mot["reveal"]["rise-fade"]["offset"]).replace("px", "")),
     "stagger_ms": mot["reveal"]["rise-fade"]["stagger_ms"],
     "scan_ms": mot["reveal"]["scan-line"]["duration"], "fps": mot["frame_rate"], "version": tok.get("version")}
for f in ["Montserrat-ExtraBold", "DMSans-Regular", "SpaceMono-Regular", "SpaceMono-Bold"]:
    if not (FONTS / f"{f}.ttf").exists():
        sys.exit(f"render_mm_outro: font missing: {FONTS}/{f}.ttf (set MO_FONTS)")
CFG = {"eyebrow": SHOWS[a.show], "dur": a.dur, "guides": a.guides, "tok": T}

HTML = r"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:MX;src:url(FONTS/Montserrat-ExtraBold.ttf)}
@font-face{font-family:DS;src:url(FONTS/DMSans-Regular.ttf)}
@font-face{font-family:SM;src:url(FONTS/SpaceMono-Regular.ttf)}
@font-face{font-family:SMB;src:url(FONTS/SpaceMono-Bold.ttf)}
html,body{margin:0;background:#000;overflow:hidden}canvas{display:block}
</style></head><body><canvas id=c></canvas><script>
const CFG = __CFG__, K = CFG.tok, W = 1920, H = 1080;
const cv = document.getElementById('c'); cv.width = W; cv.height = H; const x = cv.getContext('2d');
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n>>16},${(n>>8)&255},${n&255},${a})`; };
const bz = (() => { const [p1,p2,p3,p4] = K.ease.match(/[\d.]+/g).map(Number);
  const cx = t => 3*p1*t*(1-t)**2 + 3*p3*t*t*(1-t) + t**3, cy = t => 3*p2*t*(1-t)**2 + 3*p4*t*t*(1-t) + t**3;
  return u => { if (u<=0) return 0; if (u>=1) return 1; let lo=0, hi=1; for (let i=0;i<30;i++){ const m=(lo+hi)/2; if (cx(m)<u) lo=m; else hi=m; } return cy((lo+hi)/2); }; })();
const clamp = (v,a,b) => Math.max(a, Math.min(b, v));
const RISE = K.rise_ms/1000, OFF = K.rise_px*1.5, STAG = K.stagger_ms/1000, SCAN = K.scan_ms/1000;

// ---- layout (geometry is the only thing typed here) ----
const L = 120;                          // left column x
const COL_R = 1000;                     // left column right edge
const SLOT = { x: 1180, w: 620, h: 349, y1: 196, y2: 597 };   // two YouTube video elements, 16:9
const SUB = { cx: 225, cy: 900, r: 105 };                      // YouTube subscribe element
const TR = { x0: 120, x1: 1800, y: 560, amp: 13, pulse: 60, dx: 56, stroke: 7 };
const DIV = { x0: L, x1: 700, y: 330, stroke: 5 };

function rnd(k){ let h = (k*2654435761) >>> 0; h ^= h>>>13; h = Math.imul(h, 1274126177)>>>0; return ((h ^ (h>>>16))>>>0)/4294967295; }
const SPS = 0.25, VEL = TR.dx / SPS;
function val(k){ return ((k % 4 === 2) ? -TR.pulse : 0) + (rnd(k)-0.5)*2*TR.amp; }
function trace(t){
  // 0.3-1.3 draw in; 1.3-2.4 run; 2.4-3.2 settle to flat; 3.2-4.0 rise and shrink to the divider
  const reveal = bz((t-0.3)/1.0), settle = bz((t-2.4)/0.8), move = bz((t-3.2)/0.8);
  if (reveal <= 0) return;
  const x0 = TR.x0 + (DIV.x0 - TR.x0)*move, x1 = TR.x1 + (DIV.x1 - TR.x1)*move, y = TR.y + (DIV.y - TR.y)*move;
  const xs = x0 + reveal*(x1 - x0), amp = 1 - settle;
  const tt = Math.min(t, 3.2);         // the trace stops running once it has settled
  x.strokeStyle = K.bright; x.lineWidth = TR.stroke + (DIV.stroke - TR.stroke)*move; x.lineCap = 'round'; x.lineJoin = 'round';
  x.beginPath(); let first = true;
  const n = Math.ceil((x1 - x0)/ (TR.dx*(1 - 0.6*move))) + 2;
  for (let i = 0; i <= 400; i++){
    const px = x0 + (x1 - x0)*i/400; if (px > xs) break;
    const s = tt - (TR.x1 - (TR.x0 + (px - x0)/(x1 - x0)*(TR.x1 - TR.x0)))/VEL;
    const k = Math.floor(s/SPS), f = s/SPS - k, v = val(k)*(1-f) + val(k+1)*f;
    const py = y + v*amp;
    if (first){ x.moveTo(px, py); first = false; } else x.lineTo(px, py);
  }
  x.stroke();
  if (move < 1 && reveal >= 1){ x.lineWidth = 3; x.beginPath(); x.arc(xs, y, TR.stroke*1.6, 0, Math.PI*2); x.stroke(); }
}
function label(txt, X, Y){ x.font = '22px SMB'; x.letterSpacing = '5px'; x.fillStyle = K.bright; x.textAlign = 'left'; x.fillText(txt, X, Y); x.letterSpacing = '0px'; }
function block(t0, t, lab, title, detail, Y, X){
  const p = bz((t - t0)/RISE); if (p <= 0) return; X = X || L; const dy = (1-p)*OFF;
  x.globalAlpha = p; label(lab, X, Y + dy);
  x.fillStyle = '#FFFFFF'; x.font = '42px MX'; x.fillText(title, X, Y + 52 + dy);
  x.fillStyle = K.body; x.font = '28px DS'; x.fillText(detail, X, Y + 94 + dy); x.globalAlpha = 1;
}
function slot(t0, t, X, Y, w, h){
  const p = bz((t - t0)/RISE); if (p <= 0) return; x.globalAlpha = p;
  x.fillStyle = rgba(K.motif, 0.85); x.strokeStyle = K.border; x.lineWidth = 2;
  x.beginPath(); x.roundRect(X, Y, w, h, 6); x.fill(); x.stroke(); x.globalAlpha = 1;
}
function renderAt(t){
  x.setTransform(1,0,0,1,0,0); x.globalAlpha = 1; x.fillStyle = K.ground; x.fillRect(0,0,W,H);
  const g = x.createRadialGradient(W*0.32, H*0.42, 0, W*0.32, H*0.42, W*0.55);
  g.addColorStop(0, rgba(K.teal, K.wash)); g.addColorStop(1, rgba(K.teal, 0)); x.fillStyle = g; x.fillRect(0,0,W,H);
  x.strokeStyle = rgba(K.teal, 0.12); x.lineWidth = 1;
  for (let i=80; i<W; i+=80){ x.beginPath(); x.moveTo(i+0.5,0); x.lineTo(i+0.5,H); x.stroke(); }
  for (let j=80; j<H; j+=80){ x.beginPath(); x.moveTo(0,j+0.5); x.lineTo(W,j+0.5); x.stroke(); }

  trace(t);
  // eyebrow
  let p = bz((t - 3.7)/RISE);
  if (p > 0){ x.globalAlpha = p; x.font = '26px SM'; x.letterSpacing = '8px'; x.fillStyle = K.bright; x.textAlign = 'left'; x.fillText(CFG.eyebrow, L, 170 + (1-p)*OFF); x.letterSpacing = '0px'; x.globalAlpha = 1; }
  // headline: scan-line reveal, once per piece (motion.reveal.scan-line)
  const s0 = 3.9, sp = clamp((t - s0)/SCAN, 0, 1);
  if (t >= s0){
    x.save(); x.font = '92px MX'; const w1 = x.measureText('More signals ').width, w2 = x.measureText('soon.').width, tw = w1 + w2;
    const scanX = L - 30 + bz(sp)*(tw + 60); x.beginPath(); x.rect(0,0,scanX,H); x.clip();
    x.textAlign = 'left'; x.fillStyle = '#FFFFFF'; x.fillText('More signals ', L, 290); x.fillStyle = K.bright; x.fillText('soon.', L + w1, 290); x.restore();
    if (sp < 1){ x.fillStyle = rgba(K.bright, 0.16); x.fillRect(scanX-24, 210, 22, 104); x.fillStyle = K.bright; x.fillRect(scanX-2, 210, 5, 104); }
  }
  // CTA set, codex §19.7 long-form end card
  const c0 = 4.6;
  block(c0, t, 'THE BOOK', 'Metrics & Mayhem', 'Free chapter at masteringobservability.com', 410);
  block(c0 + STAG*2, t, 'NEWSLETTER', 'The Signal', 'Weekly at masteringobservability.com', 570);
  // NEXT EPISODE: two YouTube video elements
  p = bz((t - (c0 + STAG*4))/RISE); if (p > 0){ x.globalAlpha = p; label('NEXT EPISODE', SLOT.x, SLOT.y1 - 26 + (1-p)*OFF); x.globalAlpha = 1; }
  slot(c0 + STAG*4, t, SLOT.x, SLOT.y1, SLOT.w, SLOT.h);
  slot(c0 + STAG*6, t, SLOT.x, SLOT.y2, SLOT.w, SLOT.h);
  // FOLLOW THE SHOW: YouTube subscribe element
  p = bz((t - (c0 + STAG*8))/RISE);
  if (p > 0){ x.globalAlpha = p; x.fillStyle = rgba(K.motif, 0.85); x.strokeStyle = K.border; x.lineWidth = 2;
    x.beginPath(); x.arc(SUB.cx, SUB.cy, SUB.r, 0, Math.PI*2); x.fill(); x.stroke();
    const X = SUB.cx + SUB.r + 40, dy = (1-p)*OFF; label('FOLLOW THE SHOW', X, SUB.cy - 22 + dy);
    x.fillStyle = '#FFFFFF'; x.font = '42px MX'; x.fillText('Metrics & Mayhem', X, SUB.cy + 30 + dy);
    x.fillStyle = K.body; x.font = '28px DS'; x.fillText('Wherever you get your podcasts', X, SUB.cy + 72 + dy); x.globalAlpha = 1; }
  if (CFG.guides){
    x.fillStyle = '#FFD166'; x.font = '24px SMB'; x.textAlign = 'center';
    [[SLOT.x, SLOT.y1],[SLOT.x, SLOT.y2]].forEach(([X,Y],i)=>{ x.fillText(`VIDEO ${i+1}: x${X} y${Y} ${SLOT.w}x${SLOT.h}`, X + SLOT.w/2, Y + SLOT.h/2); });
    x.fillText(`SUBSCRIBE: centre ${SUB.cx},${SUB.cy} d${SUB.r*2}`, SUB.cx + 20, SUB.cy - SUB.r - 14); x.textAlign = 'left';
  }
  const f = clamp((t - (CFG.dur - 0.5))/0.5, 0, 1); if (f>0){ x.globalAlpha = f; x.fillStyle = K.ground; x.fillRect(0,0,W,H); x.globalAlpha = 1; }
}
window.renderAt = renderAt;
window.__ready = Promise.all(['92px MX','40px DS','40px SM','40px SMB'].map(f=>document.fonts.load(f))).then(()=>{ renderAt(0); return true; });
</script></body></html>"""

work = pathlib.Path(os.environ.get("MO_WORK", "/tmp/mm_outro_work")); work.mkdir(parents=True, exist_ok=True)
page = work / "outro.html"
page.write_text(HTML.replace("__CFG__", json.dumps(CFG)).replace("FONTS/", FONTS.as_uri() + "/"))
from playwright.sync_api import sync_playwright
fps = T["fps"]; n = round(a.dur * fps)
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(page.as_uri()); pg.evaluate("window.__ready")
    if errs: sys.exit("render_mm_outro: page error: " + "; ".join(errs))
    if a.frame is not None:
        pg.evaluate(f"window.renderAt({a.frame})"); pg.screenshot(path=a.out); b.close(); print("frame ->", a.out); sys.exit(0)
    silent = work / "silent.mp4"
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-i", "-",
        "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium",
        "-crf", "18", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(silent)], stdin=subprocess.PIPE)
    last = None
    for i in range(n):
        t = i / fps
        if t > 6.0 and t < a.dur - 0.5 and last is not None:   # the hold is static: reuse the frame
            ff.stdin.write(last); continue
        pg.evaluate(f"window.renderAt({t:.5f})"); last = pg.screenshot(type="png"); ff.stdin.write(last)
    ff.stdin.close(); ff.wait(); b.close()
if a.bed:
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent), "-i", a.bed, "-filter_complex", "[1:a]apad[a]",
        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], check=True)
else:
    shutil.move(str(silent), a.out)
print(f"render_mm_outro {VERSION} (tokens {T['version']}): {a.show} {n} frames -> {a.out}")
