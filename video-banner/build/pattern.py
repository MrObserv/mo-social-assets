from PIL import Image, ImageDraw, ImageFont
W,H=1920,1080
im=Image.new("RGB",(W,H),(10,14,23))
d=ImageDraw.Draw(im)
fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",34)
fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",22)
rows="ABCDEFGHIJ"; cols=12
cw,rh=W/cols,H/10
band=[(20,40,70),(14,30,52)]
for r in range(10):
    for c in range(cols):
        x0,y0=c*cw,r*rh
        d.rectangle([x0,y0,x0+cw,y0+rh],fill=band[(r+c)%2])
        d.text((x0+cw/2,y0+rh/2),f"{rows[r]}{c+1}",font=fb,fill=(200,215,230),anchor="mm")
# row lines and % labels
for r in range(11):
    y=r*rh
    d.line([0,y,W,y],fill=(100,255,218),width=3)
    if 0<r<10: d.text((8,y+4),f"{r*10}%",font=fs,fill=(100,255,218))
for c in range(cols+1):
    d.line([c*cw,0,c*cw,H],fill=(60,90,120),width=2)
# centre cross and circles
cx,cy=W//2,H//2
d.line([cx,0,cx,H],fill=(255,209,102),width=3); d.line([0,cy,W,cy],fill=(255,209,102),width=3)
for rad in (100,200):
    d.ellipse([cx-rad,cy-rad,cx+rad,cy+rad],outline=(255,209,102),width=4)
# thick coloured edge bars
d.rectangle([0,0,W,12],fill=(255,80,80)); d.rectangle([0,H-12,W,H],fill=(255,80,80))
d.rectangle([0,0,12,H],fill=(255,80,80)); d.rectangle([W-12,0,W,H],fill=(255,80,80))
d.text((W-20,20),"M&M BANNER SAFE-ZONE TEST",font=fs,fill=(255,209,102),anchor="ra")
im.save("pattern.png")
