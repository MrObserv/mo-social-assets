import sys, subprocess, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080; FPS=30; SEG=90
NAVY=(10,14,23); MINT=(100,255,218); TEAL=(20,163,168); YEL=(255,209,102); RED=(255,90,90)
SRC="/tmp/banner/repo/video-banner/sources/"
def mont(sz,w=800):
    f=ImageFont.truetype("/root/.fonts/Montserrat-VF.ttf",sz); f.set_variation_by_axes([w]); return f
FT=mont(96); FL=ImageFont.truetype("/root/.fonts/SpaceMono-Bold.ttf",24)
TX=int(.52*W); L1=int(.14*H); L2=int(.25*H)
S=1.35; SW,SH=int(W*S),int(H*S)
EYE=(int(.32*W),int(.28*H))
shots=[("diagram",None,("Clean","signal.")),
       ("al_1",(1.3,0.485,0.296),("Real","incidents.")),
       ("guest_3",(1.5,0.528,0.54),("Real","engineers.")),
       ("al_3",(1.3,0.482,0.389),("No","noise."))]
if len(sys.argv)>1: shots=[s for s in shots if s[0] in sys.argv[1:]] 
def frames(name):
    p=subprocess.Popen(["ffmpeg","-loglevel","error","-i",SRC+name+".mp4","-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    while True:
        b=p.stdout.read(W*H*3)
        if len(b)<W*H*3: break
        yield Image.frombuffer("RGB",(W,H),b)
# shade mask for video shots: darken right (text side) and bottom
xs=np.linspace(0,1,W)[None,:]; ys=np.linspace(0,1,H)[:,None]
right=np.clip((xs-0.40)/0.16,0,1)*0.80
bottom=np.clip((ys-0.40)/0.22,0,1)*0.88
a=1-(1-right)*(1-bottom)
SHADE=Image.fromarray((a*255).astype(np.uint8),"L")
NAVYIMG=Image.new("RGB",(W,H),NAVY)
def ease(t): t=max(0,min(1,t)); return 1-(1-t)**3
def text(im,w1,w2,n):
    d=ImageDraw.Draw(im)
    for i,(w,c) in enumerate(((w1,(255,255,255)),(w2,MINT))):
        t=ease((n-4*i)/7)
        if t<=0: continue
        y=(L1 if i==0 else L2)+int((1-t)*24)
        col=tuple(int(NAVY[k]+(c[k]-NAVY[k])*t) for k in range(3))
        d.text((TX,y),w,font=FT,fill=col)
def wipe(im,n):
    # mint scan line sweeping across in first 8 frames of a shot
    if n>=8: return
    x=int(W*(n/8))
    d=ImageDraw.Draw(im)
    d.rectangle([x-3,0,x+3,H],fill=MINT)
    gl=Image.new("L",(W//4,H//4),0); ImageDraw.Draw(gl).rectangle([x//4-6,0,x//4+6,H//4],fill=160)
    gl=gl.filter(ImageFilter.GaussianBlur(8)).resize((W,H))
    im.paste(Image.new("RGB",(W,H),MINT),(0,0),gl)
# diagram (left half), redrawn compact
X0,X1=int(.10*W),int(.44*W); bw,bh=180,70; by=int(.24*H); cy=by+bh//2
gap=(X1-X0-3*bw)/2; boxes=[(int(X0+i*(bw+gap)),by) for i in range(3)]
labels=["RECEIVER","PROCESSOR","EXPORTER"]
def diagram_base():
    im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im)
    for x in range(0,W,80): d.line([x,0,x,H],fill=(16,24,38))
    for y in range(0,H,80): d.line([0,y,W,y],fill=(16,24,38))
    return im
DB=diagram_base()
def diagram(n):
    t=n/SEG; im=DB.copy(); d=ImageDraw.Draw(im)
    for i in range(2):
        xa=boxes[i][0]+bw; xb=boxes[i+1][0]
        d.line([xa+6,cy,xb-12,cy],fill=TEAL,width=4); d.polygon([(xb-12,cy-10),(xb,cy),(xb-12,cy+10)],fill=TEAL)
    px=X0+(X1-X0)*min(1,t*1.15)
    for j in range(6):
        ph=(t*2+j/6)%1; x=X0+(boxes[1][0]-X0)*ph
        off=math.sin(j*1.7+ph*9)*20
        d.ellipse([x-5,cy+off-5,x+5,cy+off+5],fill=RED if j%2 else YEL)
    gl=Image.new("L",(W//4,H//4),0); ImageDraw.Draw(gl).ellipse([px/4-8,cy/4-8,px/4+8,cy/4+8],fill=255)
    gl=gl.filter(ImageFilter.GaussianBlur(5)).resize((W,H))
    im.paste(Image.new("RGB",(W,H),MINT),(0,0),gl)
    d=ImageDraw.Draw(im); d.ellipse([px-8,cy-8,px+8,cy+8],fill=(230,255,248))
    for i,(bx,byy) in enumerate(boxes):
        lit=px>=bx
        d.rounded_rectangle([bx,byy,bx+bw,byy+bh],radius=12,outline=MINT if lit else TEAL,width=4,fill=(14,34,48) if lit else NAVY)
        d.text((bx+bw/2,byy+bh/2),labels[i],font=FL,fill=MINT if lit else (150,175,190),anchor="mm")
    return im
out=sys.stdout.buffer
for name,eye,(w1,w2) in shots:
    if name=="diagram":
        it=(diagram(n) for n in range(SEG))
    else:
        S=eye[0]; SW,SH=int(W*S),int(H*S)
        ex,ey=int(eye[1]*SW)-EYE[0],int(eye[2]*SH)-EYE[1]
        ex=max(0,min(SW-W,ex)); ey=max(0,min(SH-H,ey))
        it=(f.resize((SW,SH),Image.BICUBIC).crop((ex,ey,ex+W,ey+H)) for f in frames(name))
        it=list(it) if False else it
    for n,im in enumerate(it):
        if n>=SEG: break
        if name!="diagram": im=Image.composite(NAVYIMG,im,SHADE)
        text(im,w1,w2,n); 
        wipe(im,n)
        out.write(im.tobytes())
