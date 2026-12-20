import sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080; FPS=30; N=90
NAVY=(10,14,23); MINT=(100,255,218); TEAL=(20,163,168); YEL=(255,209,102); RED=(255,90,90)
def mont(sz,w=800):
    f=ImageFont.truetype("/root/.fonts/Montserrat-VF.ttf",sz); f.set_variation_by_axes([w]); return f
ft=mont(58); fl=ImageFont.truetype("/root/.fonts/SpaceMono-Bold.ttf",28)
X0,X1=int(.10*W),int(.80*W)
# boxes
labels=["RECEIVER","PROCESSOR","EXPORTER"]
bw,bh=300,96; by=int(.27*H)
gap=(X1-X0-3*bw)/2
boxes=[(int(X0+i*(bw+gap)),by) for i in range(3)]
cy=by+bh//2
def base():
    im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im)
    # faint grid backdrop
    for x in range(0,W,80): d.line([x,0,x,H],fill=(16,24,38))
    for y in range(0,H,80): d.line([0,y,W,y],fill=(16,24,38))
    d.text((X0,int(.13*H)),"Observability for the people",font=ft,fill=(255,255,255))
    return im
B=base()
def ease(t): return t*t*(3-2*t)
for n in range(N):
    t=n/N
    im=B.copy(); d=ImageDraw.Draw(im)
    # "who get the call." types in, mint
    s="who get the call."
    k=min(len(s),int(len(s)*ease(min(1,t/0.45))))
    wpre=d.textlength("Observability for the people ",font=ft)
    d.text((X0+wpre,int(.13*H)),s[:k],font=ft,fill=MINT)
    # arrows
    for i in range(2):
        xa=boxes[i][0]+bw; xb=boxes[i+1][0]
        d.line([xa+10,cy,xb-14,cy],fill=TEAL,width=5)
        d.polygon([(xb-14,cy-12),(xb,cy),(xb-14,cy+12)],fill=TEAL)
    # pulse position along whole line
    px=X0+(X1-X0)*((t*1.0)%1.0)
    # noisy dots before processor get dropped (red fall)
    for j in range(6):
        ph=(t*2+j/6)%1
        x=X0+ (boxes[1][0]-X0)*ph
        if x<boxes[1][0]:
            off=math.sin(j*1.7+ph*9)*26
            d.ellipse([x-6,cy+off-6,x+6,cy+off+6],fill=RED if j%2 else YEL)
    # clean pulse after processor
    gl=Image.new("RGB",(W//4,H//4),(0,0,0)); gd=ImageDraw.Draw(gl)
    gd.ellipse([px/4-10,cy/4-10,px/4+10,cy/4+10],fill=MINT)
    gl=gl.filter(ImageFilter.GaussianBlur(6)).resize((W,H))
    im=Image.blend(im,Image.composite(gl,im,gl.convert("L")),0.9)
    d=ImageDraw.Draw(im); d.ellipse([px-9,cy-9,px+9,cy+9],fill=(230,255,248))
    for i,(bx,byy) in enumerate(boxes):
        lit= px>=bx
        d.rounded_rectangle([bx,byy,bx+bw,byy+bh],radius=14,outline=MINT if lit else TEAL,width=5,fill=(14,34,48) if lit else NAVY)
        d.text((bx+bw/2,byy+bh/2),labels[i],font=fl,fill=MINT if lit else (150,175,190),anchor="mm")
    sys.stdout.buffer.write(im.tobytes())
