#!/usr/bin/env python3
"""render_mm_furniture_ref.py 0.2.0 (Design, Will, 2026-12-04): REFERENCE frames for Design's
review of MM_Guest_Episode_Furniture_Standard.md (John, 3 Dec). Not the producer: the Podcast
lane's scripts stay canonical for the burn; these frames show the numbers Design rules.
0.2.0: placeholder copy only. Guest names, quotes and art never go in the public repo before
the guest is announced; episode-specific frames are rendered in the episode folder on G:.

  python3 render_mm_furniture_ref.py --out DIR [--frame stand_in.png]
Env: MO_FONTS, MO_TOKENS.
"""
import argparse, json, os, pathlib, base64
ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--frame")
a = ap.parse_args()
HERE = pathlib.Path(__file__).resolve().parent
FONTS = pathlib.Path(os.environ["MO_FONTS"]); tok = json.load(open(os.environ["MO_TOKENS"]))
d = tok["colour"]["dark"]; out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
frame = ("data:image/png;base64," + base64.b64encode(open(a.frame, "rb").read()).decode()) if a.frame else ""
CFG = {"K": d, "wash": tok["structure"]["wash"]["dark"], "frame": frame}

HTML = r"""<!doctype html><meta charset=utf-8><style>
@font-face{font-family:MX;src:url(FONTS/Montserrat-ExtraBold.ttf)}
@font-face{font-family:SM;src:url(FONTS/SpaceMono-Regular.ttf)}
@font-face{font-family:SMB;src:url(FONTS/SpaceMono-Bold.ttf)}
@font-face{font-family:DM;src:url(FONTS/DMSans-Regular.ttf)}
html,body{margin:0;background:transparent}canvas{display:block}</style>
<canvas id=c width=1920 height=1080></canvas><script>
const C=__CFG__, K=C.K, W=1920, H=1080, cv=document.getElementById('c'), x=cv.getContext('2d');
const rgba=(h,a)=>{const n=parseInt(h.slice(1),16);return `rgba(${n>>16},${(n>>8)&255},${n&255},${a})`;};
// ---- the ruled numbers -------------------------------------------------------------
const SAFE_B = 1026;          // action-safe bottom (5 per cent of 1080)
const COL = 200;              // one text column for all furniture (name card and quote share it)
const TRACK = 0.31;           // label tracking, em (tokens type.label: 4px at 12px; outro 8px at 26px)
const STRIP_A = 0.95, QUOTE_A = 0.85;   // label solid, voice lighter: both deliberate
const MEASURE = 1180;         // quote measure, about 45 Space Mono characters at 44px
// --------------------------------------------------------------------------------------
function bg(){ x.clearRect(0,0,W,H); }
function track(px){ x.letterSpacing = Math.round(px*TRACK)+'px'; }
function ring(cx,cy,r){ x.strokeStyle=rgba(K.teal,0.75); x.lineWidth=3; x.beginPath(); x.arc(cx,cy,r,0,7); x.stroke();
  x.beginPath(); x.arc(cx,cy,r*0.6,0,7); x.stroke(); x.fillStyle=K['teal-bright']; x.beginPath(); x.arc(cx,cy,r*0.22,0,7); x.fill(); }
function nameCard(kicker, name, desc){
  const top = 880;                                   // strip runs to the frame edge: no sliver of picture under it
  x.fillStyle = rgba(K['dark-ground'], STRIP_A); x.fillRect(0, top, W, H-top);
  x.fillStyle = K.teal; x.fillRect(0, top, W, 4);
  ring(120, 965, 32);
  x.textAlign='left'; x.textBaseline='alphabetic';
  x.font='22px SMB'; track(22); x.fillStyle=K['teal-bright']; x.fillText(kicker, COL, 926); x.letterSpacing='0px';
  x.font='60px MX'; x.letterSpacing='-1.5px'; x.fillStyle='#FFFFFF'; x.fillText(name, COL, 988); x.letterSpacing='0px';
  x.font='30px DM'; x.fillStyle=K['on-dark-body']; x.fillText(desc, COL, SAFE_B);
}
function wrap(txt, font, max){ x.font=font; const w=txt.split(' '); const lines=[]; let cur='';
  for (const t of w){ const n = cur? cur+' '+t : t; if (x.measureText(n).width > max && cur){ lines.push(cur); cur=t; } else cur=n; }
  lines.push(cur); return lines; }
function quote(text, who, ctx){
  const qf='44px SM', lead=58; x.letterSpacing='0px';
  const lines = wrap(text, qf, MEASURE);
  if (lines.length > 2) throw new Error('quote wraps to '+lines.length+' lines: max 2. Cut at a breath or drop it.');
  x.font=qf; const tw = Math.max(...lines.map(l=>x.measureText(l).width));
  x.font='22px SMB'; track(22); const nw = x.measureText(who).width; x.letterSpacing='0px';
  x.font='28px DM'; const cw = x.measureText(ctx).width;
  const inner = Math.max(tw, nw + 24 + cw);
  const padT=44, padB=40, attrGap=50;
  const h = padT + 34 + (lines.length-1)*lead + attrGap + padB;
  const X0=120, Y1=SAFE_B, Y0=Y1-h, X1=COL+inner+64;
  x.fillStyle=rgba(K['dark-ground'], QUOTE_A); x.fillRect(X0, Y0, X1-X0, h);
  x.fillStyle=K.teal; x.fillRect(X0, Y0, 10, h);
  x.font='68px MX'; x.fillStyle=K['teal-bright']; x.textAlign='left'; x.fillText('“', 136, Y0+padT+50);
  let y = Y0 + padT + 34; x.font=qf; x.fillStyle='#FFFFFF';
  lines.forEach((l,i)=>{ x.fillText(l, COL, y + i*lead); });
  const by = y + (lines.length-1)*lead + attrGap;           // ONE baseline for name and context
  x.font='22px SMB'; track(22); x.fillStyle=K['teal-bright']; x.fillText(who, COL, by); x.letterSpacing='0px';
  x.font='28px DM'; x.fillStyle=K['on-dark-body']; x.fillText(ctx, COL+nw+24, by);
}
function chapter(n, title){
  x.fillStyle=K['dark-ground']; x.fillRect(0,0,W,H);
  const g=x.createRadialGradient(W/2,H*0.46,0,W/2,H*0.46,W*0.55); g.addColorStop(0,rgba(K.teal,C.wash)); g.addColorStop(1,rgba(K.teal,0));
  x.fillStyle=g; x.fillRect(0,0,W,H);
  x.strokeStyle=rgba(K.teal,0.12); x.lineWidth=1;
  for(let i=80;i<W;i+=80){x.beginPath();x.moveTo(i+0.5,0);x.lineTo(i+0.5,H);x.stroke();}
  for(let j=80;j<H;j+=80){x.beginPath();x.moveTo(0,j+0.5);x.lineTo(W,j+0.5);x.stroke();}
  x.textAlign='center';
  x.font='28px SMB'; track(28); x.fillStyle=K['teal-bright']; x.fillText('CHAPTER '+n, W/2+Math.round(28*TRACK)/2, 452); x.letterSpacing='0px';
  x.font='88px MX'; x.letterSpacing='-2px'; x.fillStyle='#FFFFFF'; x.fillText(title, W/2, 560); x.letterSpacing='0px';
  x.fillStyle=K.teal; x.beginPath(); x.arc(W/2, 622, 10, 0, 7); x.fill();
}
const load=u=>new Promise(r=>{const i=new Image(); i.onload=()=>r(i); i.src=u;});
let FR=null;
window.__ready = Promise.all(['22px SMB','44px SM','60px MX','30px DM'].map(f=>document.fonts.load(f)))
  .then(()=> C.frame ? load(C.frame).then(i=>{FR=i;}) : null).then(()=>true);
window.draw = (what, under) => { bg(); if (under && FR){ x.drawImage(FR, 0, 0, W, H); }
  if (what==='name') nameCard('EPISODE TITLE','GUEST NAME','One line under the name, in the guest\u2019s own words.');
  if (what==='quote') quote("A verbatim line, as spoken.", 'GUEST NAME', 'context line');
  if (what==='quote_long') quote("A longer verbatim line wraps at the measure onto a second line, never a third.", 'GUEST NAME', 'context line');
  if (what==='chapter') chapter('05','The chapter title, one line');
  return true; };
</script>"""
page = out / "_ref.html"
page.write_text(HTML.replace("__CFG__", json.dumps(CFG)).replace("FONTS/", FONTS.as_uri() + "/"))
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1920, "height": 1080})
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(page.as_uri()); pg.evaluate("window.__ready")
    for what in ["name", "quote", "quote_long", "chapter"]:
        pg.evaluate(f"window.draw('{what}', false)")
        pg.locator("canvas").screenshot(path=str(out / f"mm_furniture_{what}_v1.1.png"), omit_background=True)
        if a.frame and what != "chapter":
            pg.evaluate(f"window.draw('{what}', true)")
            pg.locator("canvas").screenshot(path=str(out / f"_composite_{what}_v1.1.png"))
    if errs: raise SystemExit("; ".join(errs))
    b.close()
page.unlink()
print("wrote", sorted(p.name for p in out.glob("*.png")))
