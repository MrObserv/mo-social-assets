import sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H=1920,1080; BEAT=90
NAVY=(10,14,23); MINT=(100,255,218); TEAL=(20,163,168); WHITE=(255,255,255)
SRC="/tmp/banner/repo/video-banner/sources/"
def mont(sz,w=800):
    f=ImageFont.truetype("/root/.fonts/Montserrat-VF.ttf",sz); f.set_variation_by_axes([w]); return f
BEATS=[("al_1",(0.49,0.36),"Fewer","alerts."),
       ("guest_2",(0.52,0.46),"Real talk on","observability."),
       ("al_4",(0.50,0.40,1300),"Get the","signal.")]
TX=200; L1Y=160; L2Y=252; MAXW=650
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
rm=Image.new("L",(CW,CH),0); ImageDraw.Draw(rm).rounded_rectangle([0,0,CW-1,CH-1],radius=26,fill=255)
QMASK=rm.transform((CW,CH),Image.PERSPECTIVE,CO,Image.BICUBIC)
def warp(img): return img.transform((CW,CH),Image.PERSPECTIVE,CO,Image.BICUBIC)
# background
ys=np.linspace(0,1,H)[:,None]; xs=np.linspace(0,1,W)[None,:]
r=np.sqrt(((xs-0.62)/0.7)**2+((ys-0.25)/0.6)**2)
glow=np.clip(1-r,0,1)**1.6
bg=np.zeros((H,W,3),np.float32)
for k,(a,b) in enumerate(zip(NAVY,(16,52,70))): bg[...,k]=a+(b-a)*glow
BG=Image.fromarray(bg.astype(np.uint8))
d=ImageDraw.Draw(BG)
for y in range(20,H,40):
    for x in range(20,W,40): d.point((x,y),fill=(34,70,82))
# stacked layers behind card
LAYERS=Image.new("RGBA",(W,H),(0,0,0,0))
for off,col in ((36,(20,163,168,150)),(18,(100,255,218,200))):
    LAYERS.paste(Image.new("RGBA",(CW,CH),col),(CX+off,CY-off),QMASK)
BG=Image.alpha_composite(BG.convert("RGBA"),LAYERS).convert("RGB")
def frames(name):
    p=subprocess.Popen(["ffmpeg","-loglevel","error","-i",SRC+name+".mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    out=[]
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        out.append(Image.frombuffer("RGB",(W,H),b).copy())
    return out
def cardimg(fr,face):
    ww=face[2] if len(face)>2 else 900; hh=int(ww*9/16)
    x=int(face[0]*W-ww/2); y=int(face[1]*H-hh*0.42)
    x=max(0,min(W-ww,x)); y=max(0,min(H-hh,y))
    return warp(fr.crop((x,y,x+ww,y+hh)).resize((CW,CH),Image.BICUBIC))
CLIPS=[[cardimg(f,face) for f in frames(n)] for n,face,_,_ in BEATS]
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
LINEY=int(.45*H)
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
def text_layer(im,i,n):
    d=ImageDraw.Draw(im)
    def put(j,t_in,dy,alpha):
        a,b=BEATS[j][2],BEATS[j][3]; f1,f2=FONTS[j]
        for s,f,y,c in ((a,f1,L1Y,WHITE),(b,f2,L2Y,MINT)):
            col=tuple(int(NAVY[k]+(c[k]-NAVY[k])*alpha) for k in range(3))
            d.text((TX,y+dy),s,font=f,fill=col)
    prev=(i-1)%len(BEATS)
    if n<5:
        t=ease(n/4); put(prev,0,int(30*t),1-t)
    if n>=5:
        t=ease((n-5)/7); put(i,0,int(-30*(1-t)) if t<1 else 0,t)
out=sys.stdout.buffer
for i in range(len(BEATS)):
    prevclip=CLIPS[(i-1)%len(BEATS)]
    for n in range(BEAT):
        g=i*BEAT+n; T=g/TOTAL
        im=BG.copy()
        # telemetry line with glow
        pts=telemetry(T)
        gl=Image.new("L",(W//4,H//4),0); ImageDraw.Draw(gl).line([(x/4,y/4) for x,y in pts],fill=255,width=3)
        gl=gl.filter(ImageFilter.GaussianBlur(4)).resize((W,H))
        im.paste(Image.new("RGB",(W,H),TEAL),(0,0),gl.point(lambda v:int(v*0.7)))
        ImageDraw.Draw(im).line(pts,fill=MINT,width=3)
        # card
        src=prevclip[-1] if n<6 else CLIPS[i][min(n,len(CLIPS[i])-1)]
        im.paste(src,(CX,CY),QMASK)
        # panel wipe on card
        if n<14:
            wl=Image.new("RGB",(CW,CH),NAVY); wm=Image.new("L",(CW,CH),0); dw=ImageDraw.Draw(wl); dm=ImageDraw.Draw(wm)
            for k,col in enumerate((MINT,TEAL,(40,90,120))):
                p=(n-1.5*k)/9
                if 0<p<1:
                    x0=int((ease(p)*2-1)*CW*1.1)
                    dw.rectangle([x0,0,x0+CW,CH],fill=col); dm.rectangle([x0,0,x0+CW,CH],fill=255)
            im.paste(wl,(CX,CY),ImageChops.multiply(wm,QMASK))
        text_layer(im,i,n)
        out.write(im.tobytes())
