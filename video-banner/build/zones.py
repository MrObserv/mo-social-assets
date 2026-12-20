from PIL import Image, ImageDraw, ImageFont
W,H=1920,1080
im=Image.open("pattern.png").convert("RGBA")
ov=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",30)
red=(255,60,60,120)
d.rectangle([0,0,W,int(.10*H)],fill=red)                 # desktop crop + phone status bar
d.rectangle([0,int(.40*H),W,H],fill=(0,0,0,170))          # desktop fade
d.rectangle([0,int(.10*H),int(.10*W),int(.28*H)],fill=red) # phone back arrow
d.rectangle([int(.80*W),int(.10*H),W,int(.28*H)],fill=red) # phone search/menu
d.ellipse([int(.40*W),int(.52*H),int(.60*W),int(.80*H)],fill=red) # phone icon
g=(100,255,218,255)
d.rectangle([int(.10*W),int(.12*H),int(.80*W),int(.38*H)],outline=g,width=8)
d.text((int(.10*W)+14,int(.12*H)+10),"SAFE: text + eyes (12-38% high)",font=f,fill=g)
d.text((int(.10*W)+14,int(.40*H)+14),"Desktop fades to black below 40%: faces may run into it, nothing important",font=f,fill=(255,209,102,255))
Image.alpha_composite(im,ov).convert("RGB").save("MM_banner_safezone_overlay.png")
