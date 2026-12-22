import sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H=1920,1080; BEAT=90
NAVY=(0x0D,0x21,0x27); MINT=(0x74,0xDD,0xCD); TEAL=(0x2F,0x9E,0x8D); WHITE=(255,255,255)
PANEL=(0x1C,0x3C,0x45); MOTIF=(0x13,0x31,0x3A); BORDER=(0x2E,0x53,0x5C); HIGH=(0xFF,0xD1,0x66); SOFT=(0x9F,0xB0,0xBD)
FM=ImageFont.truetype("/root/.fonts/SpaceMono-Bold.ttf",26); FMS=ImageFont.truetype("/root/.fonts/SpaceMono-Bold.ttf",24)
SRC="/tmp/banner/repo/video-banner/sources/"
def mont(sz,w=800):
    f=ImageFont.truetype("/root/.fonts/Montserrat-VF.ttf",sz); f.set_variation_by_axes([w]); return f
import ecg2
RING=Image.open('/tmp/banner/repo/06_Brand_Assets/Design_Standards/marks/mo_ring_mark_on_dark.png').resize((42,42),Image.LANCZOS)
FCHIP=ImageFont.truetype('/root/.fonts/SpaceMono-Bold.ttf',24)
BEATS=[("al_1",(0.49,0.36),"Fewer","alerts."),
       ("anim/collector_motion_1920x1080",None,"Real talk on","observability."),
       ("al_4",(0.50,0.40,1300),"Get the","signal."),
       ("al_2",(0.52,0.40),"Fewer","alerts."),
       ("anim/collector_motion_1920x1080#2",None,"Real talk on","observability."),
       ("al_3",(0.48,0.39),"Get the","signal.")]
TX=200; L1Y=150; L2Y=242; MAXW=650
def fit(s,base=92):
    sz=base
    while True:
        f=mont(sz)
        if f.getlength(s)<=MAXW or sz<60: return f
        sz-=4
FONTS=[(fit(a),fit(b)) for _,_,a,b in BEATS]
# card geometry
CW,CH=620,349; CX,CY=890,112
quad=[(0,30),(CW,0),(CW,CH),(0,CH-30)]  # left edge shorter -> tilt
def coeffs(pa,pb):
    m=[]
    for p1,p2 in zip(pa,pb):
        m.append([p1[0],p1[1],1,0,0,0,-p2[0]*p1[0],-p2[0]*p1[1]])
        m.append([0,0,0,p1[0],p1[1],1,-p2[1]*p1[0],-p2[1]*p1[1]])
    A=np.array(m,float); B=np.array(pb,float).reshape(8)
    return np.linalg.solve(A,B).tolist()
CO=coeffs(quad,[(0,0),(CW,0),(CW,CH),(0,CH)])
rm=Image.new("L",(CW,CH),0); ImageDraw.Draw(rm).rounded_rectangle([0,0,CW-1,CH-1],radius=12,fill=255)
QMASK=rm.transform((CW,CH),Image.PERSPECTIVE,CO,Image.BICUBIC)
def warp(img): return img.transform((CW,CH),Image.PERSPECTIVE,CO,Image.BICUBIC)
# background
ys=np.linspace(0,1,H)[:,None]; xs=np.linspace(0,1,W)[None,:]
r=np.sqrt(((xs-0.62)/0.7)**2+((ys-0.25)/0.6)**2)
glow=np.clip(1-r,0,1)**1.6
bg=np.zeros((H,W,3),np.float32)
for k in range(3): bg[...,k]=NAVY[k]+(TEAL[k]-NAVY[k])*0.20*glow
BG=Image.fromarray(bg.astype(np.uint8))
d=ImageDraw.Draw(BG)
for y in range(20,H,40):
    for x in range(20,W,40): d.ellipse([x-1,y-1,x+1,y+1],fill=MOTIF)
# stacked layers behind card
LAYERS=Image.new("RGBA",(W,H),(0,0,0,0))
for off,col in ((36,PANEL+(255,)),(18,TEAL+(255,))):
    LAYERS.paste(Image.new("RGBA",(CW,CH),col),(CX+off,CY-off),QMASK)
BG=ecg2.static_bg()
def frames(name,ss=0,cnt=90):
    p=subprocess.Popen(["ffmpeg","-loglevel","error","-ss",str(ss),"-i",SRC+name+".mp4","-frames:v",str(cnt),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    out=[]
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        out.append(Image.frombuffer("RGB",(W,H),b).copy())
    return out
def cardimg(fr,face):
    if face is None:
        return warp(fr.crop((360,365,1497,1005)).resize((CW,CH),Image.BICUBIC))
    ww=face[2] if len(face)>2 else 900; hh=int(ww*9/16)
    x=int(face[0]*W-ww/2); y=int(face[1]*H-hh*0.42)
    x=max(0,min(W-ww,x)); y=max(0,min(H-hh,y))
    return warp(fr.crop((x,y,x+ww,y+hh)).resize((CW,CH),Image.BICUBIC))
def fr_for(n):
    if n.endswith('#2'): return frames(n[:-2],21,90)
    if n.startswith('anim'): return frames(n,2,90)
    return frames(n)
CLIPS=[[cardimg(f,face) for f in fr_for(n)] for n,face,_,_ in BEATS]
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
PTS=[(0,118),(15,112),(30,121),(45,108),(60,116),(75,104),(90,119),(105,110),(120,122),(135,113),(150,105),(165,117),(180,109),(195,120),(210,111),(225,102),(240,115),(255,107),(270,119),(285,110),(300,116),(315,99),(330,112),(345,104),(360,118),(375,96),(390,88),(405,64),(420,38),(435,26),(450,44),(465,72),(480,95),(495,106),(510,113),(525,104),(540,116),(555,108),(570,119),(585,111),(600,115)]
SLOY=int(.37*H); K=1.3
def fy(v): return int(SLOY+(v-52)*K)
GRID=[fy(v) for v in (20,60,100,140)]
def telemetry(T):
    # periodic over loop: integer cycles
    pts=[]
    for x in range(0,W+8,8):
        u=x/W - T  # scroll
        v=0.5*math.sin(2*math.pi*3*u)+0.3*math.sin(2*math.pi*7*u+1)
        spike=max(0,math.sin(2*math.pi*2*u))**18*3.2
        pts.append((x,LINEY-int((v+spike)*22)))
    return pts
TOTAL=BEAT*len(BEATS)
def chart(im,T):
    d=ImageDraw.Draw(im)
    for y in GRID: d.line([0,y,W,y],fill=BORDER,width=1)
    for x in range(0,W,24): d.line([x,SLOY,x+12,SLOY],fill=HIGH,width=2)
    d.text((860,SLOY-34),"SLO 400MS",font=FMS,fill=HIGH,anchor="ra")
    off=((-0.255-T)%1.0)*W
    seq=[]
    for rep in (-1,0,1):
        for px,py in PTS[:-1]:
            seq.append((off+rep*W+px/600*W, fy(py)))
    seq=[p for p in seq if -60<p[0]<W+60]
    fill=Image.new("L",(W,H),0); fd=ImageDraw.Draw(fill)
    fd.polygon(seq+[(seq[-1][0],fy(150)),(seq[0][0],fy(150))],fill=46)
    im.paste(Image.new("RGB",(W,H),TEAL),(0,0),fill)
    d.line(seq,fill=TEAL,width=3,joint="curve")
    peak=None
    for a,b in zip(seq,seq[1:]):
        if min(a[1],b[1])<fy(90): d.line([a,b],fill=HIGH,width=5)
        if peak is None or b[1]<peak[1]: peak=b
    if peak and 0<peak[0]<W:
        d.ellipse([peak[0]-7,peak[1]-7,peak[0]+7,peak[1]+7],fill=HIGH)
        if 120<peak[0]<820: x0,y0=peak[0]+18,peak[1]-40; d.polygon([(x0+8,y0+4),(x0+16,y0+13),(x0+8,y0+22),(x0,y0+13)],fill=HIGH); d.text((x0+26,y0),"BREACH 14:22",font=FMS,fill=HIGH)
    d.text((TX,fy(150)+14),"CHECKOUT \u00b7 P99 LATENCY \u00b7 -6H TO NOW",font=FMS,fill=SOFT)

def text_layer(im,i,n):
    d=ImageDraw.Draw(im)
    def put(j,t_in,dy,alpha):
        a,b=BEATS[j][2],BEATS[j][3]; f1,f2=FONTS[j]
        for s,f,y,c in ((a,f1,L1Y,WHITE),(b,f2,L2Y,MINT)):
            col=tuple(int(NAVY[k]+(c[k]-NAVY[k])*alpha) for k in range(3))
            d.text((TX,y+dy),s,font=f,fill=col)
    prev=(i-1)%len(BEATS)
    if n<5:
        t=ease(n/4); put(prev,0,int(12*t),1-t)
    if n>=5:
        t=ease((n-5)/7); put(i,0,int(12*(1-t)),t)
out=sys.stdout.buffer
for i in range(len(BEATS)):
    prevclip=CLIPS[(i-1)%len(BEATS)]
    for n in range(BEAT):
        g=i*BEAT+n; T=g/TOTAL
        im=BG.copy()
        # telemetry line with glow
        ecg2.render(im,g,TOTAL)
        im=Image.alpha_composite(im.convert('RGBA'),LAYERS).convert('RGB')
        # card
        src=prevclip[-1] if n<6 else CLIPS[i][min(n,len(CLIPS[i])-1)]
        im.paste(src,(CX,CY),QMASK)
        # panel wipe on card
        if n<14:
            wl=Image.new("RGB",(CW,CH),NAVY); wm=Image.new("L",(CW,CH),0); dw=ImageDraw.Draw(wl); dm=ImageDraw.Draw(wm)
            for k,col in enumerate((MINT,TEAL,PANEL)):
                p=(n-1.5*k)/9
                if 0<p<1:
                    x0=int((ease(p)*2-1)*CW*1.1)
                    dw.rectangle([x0,0,x0+CW,CH],fill=col); dm.rectangle([x0,0,x0+CW,CH],fill=255)
            im.paste(wl,(CX,CY),ImageChops.multiply(wm,QMASK))
        im.paste(RING,(TX,100),RING)
        dd=ImageDraw.Draw(im); dd.text((TX+54,108),"MASTERING OBSERVABILITY",font=FM,fill=MINT)
        tw=FCHIP.getlength("METRICS & MAYHEM"); cx0,cy0=CX+22,CY+9
        dd.rounded_rectangle([cx0,cy0,cx0+tw+28,cy0+42],radius=3,fill=NAVY,outline=TEAL,width=2)
        dd.text((cx0+14,cy0+21),"METRICS & MAYHEM",font=FCHIP,fill=MINT,anchor="lm")
        text_layer(im,i,n)
        out.write(im.tobytes())
