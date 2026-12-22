import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080
NAVY=(0x0D,0x21,0x27); TEAL=(0x2F,0x9E,0x8D); TB=(0x74,0xDD,0xCD); HIGH=(0xFF,0xD1,0x66)
MOTIF=(0x13,0x31,0x3A); BORDER=(0x2E,0x53,0x5C); SOFT=(0x9F,0xB0,0xBD)
FMS=ImageFont.truetype("/root/.fonts/SpaceMono-Bold.ttf",24)
SLOY=int(.37*H); K=1.3
def fy(v): return SLOY+(v-52)*K
SW=960                       # samples per screen width
X=np.arange(2*SW)/SW         # two sweeps, x in [0,2)
rng=np.random.default_rng(11)
def pnoise(n,amp):
    s=np.zeros_like(X)
    for k in range(1,n): s+=rng.normal(0,1)/k**0.9*np.sin(math.pi*k*X+rng.uniform(0,6.28))
    return amp*s/np.abs(s).max()
base=114+pnoise(60,7)+pnoise(260,2.4)
def beat(c,A,w):
    d=(X-c+1)%2-1
    return (-0.16*A*np.exp(-((d+0.9*w)/(0.35*w))**2)+A*np.exp(-(d/(0.32*w))**2)
            -0.32*A*np.exp(-((d-0.85*w)/(0.3*w))**2)+0.13*A*np.exp(-((d-2.6*w)/(0.9*w))**2))
# sweep 1: small, big breach, near miss.  sweep 2: near miss, double breach (aftershock), small, tiny
y=base-(beat(0.17,36,0.016)+beat(0.37,96,0.019)+beat(0.885,62,0.017)
        +beat(1.11,58,0.017)+beat(1.27,84,0.018)+beat(1.305,66,0.015)+beat(1.62,40,0.016)+beat(1.93,26,0.014))
PX=(X%1)*W; PY=fy(y)
LABELS=["BREACH 14:22","BREACH 14:37"]
def static_bg():
    xs=np.linspace(0,1,W)[None,:]; ys=np.linspace(0,1,H)[:,None]
    r=np.sqrt(((xs-0.62)/0.7)**2+((ys-0.25)/0.6)**2); glow=np.clip(1-r,0,1)**1.6
    bg=np.zeros((H,W,3),np.float32)
    for k in range(3): bg[...,k]=NAVY[k]+(TEAL[k]-NAVY[k])*0.20*glow
    BG=Image.fromarray(bg.astype(np.uint8)); d=ImageDraw.Draw(BG)
    for yy in range(20,H,40):
        for xx in range(20,W,40): d.ellipse([xx-1,yy-1,xx+1,yy+1],fill=MOTIF)
    for v in (20,60,100,140): d.line([0,fy(v),W,fy(v)],fill=BORDER,width=1)
    for xx in range(0,W,24): d.line([xx,SLOY,xx+12,SLOY],fill=HIGH,width=2)
    d.text((200,SLOY-34),"SLO 400MS",font=FMS,fill=HIGH)
    d.text((200,fy(150)+14),"CHECKOUT \u00b7 P99 LATENCY \u00b7 LIVE",font=FMS,fill=SOFT)
    return BG
GAP=90
def mix(c,a): return tuple(int(NAVY[k]+(c[k]-NAVY[k])*a) for k in range(3))
def render(im,g,N):
    half=N//2; s=(g//half)%2; T=(g%half)/half; hx=T*W
    d=ImageDraw.Draw(im)
    cur=np.arange(s*SW,(s+1)*SW); old=np.arange(((s+1)%2)*SW,((s+1)%2+1)*SW)
    ci=cur[PX[cur]<=hx]
    if len(ci)>1:
        m=Image.new("L",(W,H),0)
        ImageDraw.Draw(m).polygon(list(zip(PX[ci],PY[ci]))+[(PX[ci[-1]],fy(150)),(PX[ci[0]],fy(150))],fill=40)
        im.paste(Image.new("RGB",(W,H),TEAL),(0,0),m)
    def seg(idx,alpha_fn):
        for a,b in zip(idx,idx[1:]):
            if b!=a+1: continue
            hot=PY[a]<SLOY or PY[b]<SLOY
            d.line([(PX[a],PY[a]),(PX[b],PY[b])],fill=mix(HIGH if hot else TEAL,alpha_fn(PX[a])),width=5 if hot else 3)
    seg(ci,lambda x:1.0)
    oi=old[PX[old]>hx+GAP]
    seg(oi,lambda x:0.25+0.35*min(1,(x-hx-GAP)/(W*0.5)))
    j=cur[min(SW-1,int(T*SW))]; hot=PY[j]<SLOY
    gl=Image.new("L",(W//4,H//4),0); ImageDraw.Draw(gl).ellipse([hx/4-9,PY[j]/4-9,hx/4+9,PY[j]/4+9],fill=255)
    gl=gl.filter(ImageFilter.GaussianBlur(5)).resize((W,H))
    im.paste(Image.new("RGB",(W,H),HIGH if hot else TB),(0,0),gl)
    d=ImageDraw.Draw(im); d.ellipse([hx-7,PY[j]-7,hx+7,PY[j]+7],fill=(240,255,250))
    bi=cur[int(np.argmin(PY[cur]))]
    if hx>=PX[bi]:
        col=mix(HIGH,min(1,(hx-PX[bi])/120)); tw=FMS.getlength(LABELS[s]); x0,y0=PX[bi]-26-tw-26,SLOY+10
        d.ellipse([PX[bi]-7,PY[bi]-7,PX[bi]+7,PY[bi]+7],fill=col)
        d.polygon([(x0+8,y0+4),(x0+16,y0+13),(x0+8,y0+22),(x0,y0+13)],fill=col); d.text((x0+26,y0),LABELS[s],font=FMS,fill=col)
