# 把 CC BY 4.0 的楼道实拍加工成剧中王姐 2009-04-17 拍的 IMG_0417.JPG
# 原图：Artem Svetlov, "Moscow Sudakova Street 30 2013-02 301.JPG", CC BY 4.0, Wikimedia Commons
# 改动：去掉门号、加 302 门牌与福字、墙上加拆掉门牌的痕迹与小广告、按 2009 年卡片机重新成像
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance, ImageOps
random.seed(417)
SRC='src/Moscow_Sudakova_Street_30_2013-02_301.jpg'
HEI='../fonts/NotoSansSC.ttf'
im=ImageOps.exif_transpose(Image.open(SRC)).convert('RGB')
W,H=im.size

def font(sz,w='Bold'):
    f=ImageFont.truetype(HEI,sz)
    try: f.set_variation_by_name(w)
    except Exception: pass
    return f

def feather(size,r):
    m=Image.new('L',size,0); d=ImageDraw.Draw(m)
    d.rectangle((r,r,size[0]-r,size[1]-r),fill=255)
    return m.filter(ImageFilter.GaussianBlur(r/2))

def grain_mask(size,amount=60,blur=1.2):
    n=Image.effect_noise(size,amount).filter(ImageFilter.GaussianBlur(blur))
    return n

def paste_layer(base,layer,xy,opacity=1.0,mode='normal',soft=1.8):
    # layer: RGBA
    if soft: layer=layer.filter(ImageFilter.GaussianBlur(soft))
    x,y=xy; w,h=layer.size
    region=base.crop((x,y,x+w,y+h))
    rgb=layer.convert('RGB'); a=layer.split()[3]
    if opacity<1: a=a.point(lambda v:int(v*opacity))
    if mode=='multiply': rgb=ImageChops.multiply(region,rgb)
    region.paste(rgb,(0,0),a); base.paste(region,(x,y))

# 1. 去掉原门号：用旁边的门板盖住
patch=im.crop((2700,320,2770,410))
im.paste(patch,(2783,320),feather(patch.size,10))

# 2. 302 门牌：蓝底白字搪瓷牌，四角螺丝
pw,ph=176,96
pl=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(pl)
d.rounded_rectangle((0,0,pw-1,ph-1),radius=7,fill=(38,78,132,255),outline=(196,204,210,255),width=4)
d.rounded_rectangle((6,6,pw-7,ph-7),radius=4,outline=(200,214,232,255),width=1)
f=font(64); tw=d.textlength('302',font=f)
d.text(((pw-tw)/2,4),'302',font=f,fill=(226,228,222,255))
for (sx,sy) in [(9,9),(pw-10,9),(9,ph-10),(pw-10,ph-10)]:
    d.ellipse((sx-3,sy-3,sx+3,sy+3),fill=(170,176,182,255))
gl=Image.new('L',(pw,ph),0); ImageDraw.Draw(gl).polygon([(0,0),(pw*0.55,0),(pw*0.25,ph),(0,ph)],fill=60)
pl=Image.composite(Image.new('RGBA',(pw,ph),(255,255,255,255)),pl,gl.point(lambda v:v if v else 0)) if False else pl
pl=pl.rotate(-1.2,resample=Image.BICUBIC,expand=True)
sh=Image.new('RGBA',pl.size,(0,0,0,0)); sh.putalpha(pl.split()[3].point(lambda v:int(v*0.45)))
sh=sh.filter(ImageFilter.GaussianBlur(4))
paste_layer(im,sh,(2818-pw//2+4,318+6))
dirt=grain_mask(pl.size,70,2.5).convert('RGB')
rgbp=ImageChops.blend(pl.convert('RGB'),ImageChops.multiply(pl.convert('RGB'),ImageEnhance.Brightness(dirt).enhance(1.7)),0.45)
rgbp=rgbp.convert('RGBA'); rgbp.putalpha(pl.split()[3]); pl=rgbp
paste_layer(im,pl,(2818-pw//2,318),opacity=0.96)

# 3. 福字：春节贴的，晒了两个多月，褪成粉红，一角翘起
fs=190
fu=Image.new('RGBA',(fs,fs),(0,0,0,0)); d=ImageDraw.Draw(fu)
d.rectangle((0,0,fs-1,fs-1),fill=(196,58,52,255))
d.rectangle((8,8,fs-9,fs-9),outline=(214,170,92,255),width=3)
ff=font(132,'Black'); tw=d.textlength('福',font=ff)
d.text(((fs-tw)/2,10),'福',font=ff,fill=(30,22,20,255))
fu=fu.rotate(45,resample=Image.BICUBIC,expand=True)
# 褪色：降饱和、提亮，叠一层纸纹
rgb=ImageEnhance.Color(fu.convert('RGB')).enhance(0.45); rgb=ImageEnhance.Brightness(rgb).enhance(1.05); rgb=ImageEnhance.Contrast(rgb).enhance(0.78)
paper=grain_mask(fu.size,40,1.6).convert('RGB')
rgb=ImageChops.blend(rgb,ImageChops.multiply(rgb,ImageEnhance.Brightness(paper).enhance(1.7)),0.55)
a=fu.split()[3]
# 右下角撕掉一块
ad=ImageDraw.Draw(a); cx,cy=fu.size
ad.polygon([(cx*0.70,cy*0.80),(cx*0.84,cy*0.66),(cx*0.95,cy*0.52),(cx,cy*0.5),(cx*0.5,cy)],fill=0)
fu=rgb.convert('RGBA'); fu.putalpha(a.point(lambda v:int(v*0.86)))
fu=fu.transform(fu.size,Image.PERSPECTIVE,(1,0.02,0, 0.0,1,0, 0.00003,0),resample=Image.BICUBIC)
paste_layer(im,fu,(2818-fu.size[0]//2,600),soft=2.4)

# 4. 墙上：拆掉门牌的痕迹（比周围干净的一块漆面 + 四个螺丝孔）
gx,gy,gw,gh=1880,600,136,76
clean=im.crop((gx,gy,gx+gw,gy+gh))
clean=ImageEnhance.Brightness(clean).enhance(1.055); clean=ImageEnhance.Color(clean).enhance(1.10)
m=Image.new('L',(gw,gh),0); ImageDraw.Draw(m).rounded_rectangle((3,3,gw-4,gh-4),radius=6,fill=225)
m=m.filter(ImageFilter.GaussianBlur(3))
im.paste(clean,(gx,gy),m)
d=ImageDraw.Draw(im)
for (sx,sy) in [(gx+11,gy+11),(gx+gw-12,gy+11),(gx+11,gy+gh-12),(gx+gw-12,gy+gh-12)]:
    d.ellipse((sx-5,sy-5,sx+5,sy+5),fill=(58,64,58)); d.ellipse((sx-2,sy-3,sx+2,sy+1),fill=(30,32,30))
    d.line((sx+4,sy+5,sx+6,sy+14),fill=(150,140,110),width=2)  # 锈水印子
# 被封掉的门框：一圈极淡的抹灰缝，只有凑近才看得出
seam=Image.new('L',(W,H),0); sd=ImageDraw.Draw(seam)
x0,y0,x1,y1=1560,240,2240,1350
sd.line((x0,y1,x0,y0+8),fill=255,width=4); sd.line((x0,y0,x1,y0),fill=255,width=4); sd.line((x1,y0+8,x1,y1),fill=255,width=4)
seam=seam.filter(ImageFilter.GaussianBlur(2.2))
seam=ImageChops.multiply(seam,grain_mask((W,H),120,3).point(lambda v:min(255,v*2)))
dark=ImageEnhance.Brightness(im).enhance(0.86)
im=Image.composite(dark,im,seam.point(lambda v:int(v*0.55)))

# 5. 小广告：开锁红章（号码被刮掉半截）、墙根喷的"疏通下水道"
def stamp(text_lines,size,color,rot,xy,opacity,scrape=None):
    f=font(size); pad=14
    tmp=Image.new('L',(10,10)); td=ImageDraw.Draw(tmp)
    w=max(int(td.textlength(t,font=f)) for t in text_lines)+pad*2
    h=int(len(text_lines)*size*1.25)+pad*2
    L=Image.new('L',(w,h),0); ld=ImageDraw.Draw(L)
    for i,t in enumerate(text_lines): ld.text((pad,pad+i*size*1.25),t,font=f,fill=255)
    L=ImageChops.multiply(L,grain_mask((w,h),110,0.8).point(lambda v:255 if v>118 else int(v*1.6)))
    if scrape:
        sd=ImageDraw.Draw(L)
        for k in range(26):
            x=random.randint(scrape[0],scrape[2]); y=random.randint(scrape[1],scrape[3])
            sd.line((x,y,x+random.randint(20,60),y+random.randint(-6,6)),fill=0,width=random.randint(4,9))
    L=L.rotate(rot,resample=Image.BICUBIC,expand=True).filter(ImageFilter.GaussianBlur(1.9))
    col=Image.new('RGB',L.size,color)
    region=im.crop((xy[0],xy[1],xy[0]+L.size[0],xy[1]+L.size[1]))
    inked=ImageChops.multiply(region,col)
    region.paste(inked,(0,0),L.point(lambda v:int(v*opacity)))
    im.paste(region,xy)
stamp(['开锁 换锁 修锁','1380417 3'],58,(176,40,36),3.5,(1430,760),0.74)
wash=im.crop((1960,1020,2220,1120)); wash=ImageEnhance.Brightness(wash).enhance(1.13); wash=ImageEnhance.Color(wash).enhance(0.75)
wm=Image.new('L',wash.size,0); wd=ImageDraw.Draw(wm)
for k in range(9): wd.line((random.randint(0,30),12+k*10,random.randint(200,260),8+k*10+random.randint(-4,4)),fill=random.randint(170,235),width=random.randint(9,15))
wm=wm.filter(ImageFilter.GaussianBlur(3)); im.paste(wash,(1650,860),wm)
stamp(['开锁'],86,(176,40,36),-6,(2270,980),0.55)
stamp(['疏通下水道'],52,(36,36,40),1.0,(1480,1180),0.62,scrape=(60,0,200,70))

# 6. 裁成 4:3，按 2009 年的卡片机重新成像
cw=int(H*4/3); x0=W-cw-40
im=im.crop((x0,0,x0+cw,H)).resize((1600,1200),Image.LANCZOS)
# 偏暖、稍压饱和、提一点对比
r,g,b=im.split()
r=r.point(lambda v:min(255,int(v*1.05+4))); b=b.point(lambda v:int(v*0.90))
im=Image.merge('RGB',(r,g,b))
im=ImageEnhance.Color(im).enhance(0.88); im=ImageEnhance.Contrast(im).enhance(1.08)
# 机内锐化的白边
im=im.filter(ImageFilter.UnsharpMask(radius=2.2,percent=70,threshold=2))
# 噪点：亮度 + 彩色
ln=Image.effect_noise(im.size,26).convert('RGB')
im=ImageChops.blend(im,ImageChops.overlay(im,ln),0.22)
cn=Image.merge('RGB',[Image.effect_noise(im.size,30).filter(ImageFilter.GaussianBlur(1.1)) for _ in range(3)])
im=ImageChops.blend(im,ImageChops.overlay(im,cn),0.10)
# 暗角（小镜头）
vg=Image.new('L',im.size,0); vd=ImageDraw.Draw(vg)
for k in range(40):
    e=k/40; vd.ellipse((-260+e*240,-200+e*180,1860-e*240,1400-e*180),fill=int(255*e))
vg=vg.filter(ImageFilter.GaussianBlur(60))
im=Image.composite(im,ImageEnhance.Brightness(im).enhance(0.72),vg)
# 橙色日期
dd=ImageDraw.Draw(im); df=font(44,'Bold'); txt="'09 4 17"
tw=dd.textlength(txt,font=df)
glow=Image.new('L',im.size,0); ImageDraw.Draw(glow).text((1600-tw-58,1200-96),txt,font=df,fill=255)
glow=glow.filter(ImageFilter.GaussianBlur(3))
im=Image.composite(Image.new('RGB',im.size,(255,120,30)),im,glow.point(lambda v:int(v*0.55)))
dd=ImageDraw.Draw(im); dd.text((1600-tw-58,1200-96),txt,font=df,fill=(255,150,44))
# 存成当年的 JPEG：4:2:0，质量 72
im.save('../assets/IMG_0417.JPG',quality=72,subsampling=2,optimize=False)
im.crop((300,0,1000,700)).save('check_wall.jpg',quality=90)
print('ok',im.size)
