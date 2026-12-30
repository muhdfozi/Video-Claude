from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import sys
W,H=1080,1920
bg=Image.open('build/thumb/3671.jpg').convert('RGB')
bg=bg.resize((int(W*1.12),int(H*1.12)),Image.LANCZOS).crop((40,150,40+W,150+H))
bg=ImageEnhance.Contrast(bg).enhance(1.12); bg=ImageEnhance.Color(bg).enhance(1.15)
# gradien gelap atas & bawah
g=Image.new('L',(1,H))
for y in range(H):
    a=max(0,1-y/760)*235 if y<760 else (max(0,(y-1450)/470)*200)
    g.putpixel((0,y),int(a))
bg.paste(Image.new('RGB',(W,H),(8,8,10)),(0,0),g.resize((W,H)))
d=ImageDraw.Draw(bg)
E=lambda s: ImageFont.truetype('build/fonts/Euro.ttf',s)
F1=lambda s: ImageFont.truetype('raw/Font Type/Formula1-Bold_web_0.ttf',s)
def ctext(t,y,font,fill,stroke=0,sc=(0,0,0)):
    w=d.textlength(t,font=font); d.text(((W-w)/2,y),t,font=font,fill=fill,stroke_width=stroke,stroke_fill=sc)
RED=(224,20,27)
ctext('KENAPA BELI',255,E(84),(255,255,255),6,(10,10,10))
# blok merah "YANG KOSONG?"
f=E(88); t='YANG KOSONG?'; w=d.textlength(t,font=f)
lay=Image.new('RGBA',(W,H),(0,0,0,0)); ld=ImageDraw.Draw(lay)
ld.rounded_rectangle(((W-w)/2-30,375,(W+w)/2+30,505),18,fill=RED+(255,))
lay=lay.rotate(2.0,center=(540,454),resample=Image.BICUBIC)
bg.paste(lay,(0,0),lay); d=ImageDraw.Draw(bg)
ctext(t,390,f,(255,255,255))
# watak 3D Abang (kagum tengok GT wing)
ab=Image.open('build/thumb/abang.png').convert('RGBA'); k=0.82
ab=ab.resize((int(ab.width*k),int(ab.height*k)),Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT)
r,g_,b,a=ab.split(); rgb=ImageEnhance.Brightness(Image.merge('RGB',(r,g_,b))).enhance(1.25); ab=Image.merge('RGBA',(*rgb.split(),a))
fx,fy=ab.width-437*k,1295*k
bg.paste(ab,(int(860-fx),int(1515-fy)),ab); d=ImageDraw.Draw(bg)
# chip bawah
f=F1(54); t='TOYOTA GR86 RC 2024'; w=d.textlength(t,font=f)
d.rounded_rectangle(((W-w)/2-30,1540,(W+w)/2+30,1630),14,fill=(255,255,255))
ctext(t,1552,f,(15,15,18))
ctext('RC KOSONG  >  DAH FULL MOD',1665,F1(40),(255,255,255),3,(0,0,0))
bg.save(sys.argv[1],quality=95)
