"""Self-contained film artwork. All layout units are half resolution."""
from pathlib import Path
from functools import lru_cache
import skia as sk, math, random, numpy as np, json, re, os
ROOT=Path(__file__).resolve().parent
ART=ROOT.parent/'art'
MEDIA=ROOT/'media'
OUT=Path(os.getenv('MOVIE_OUT',ROOT.parent/'out')).resolve()
WORK=OUT/'work'
WORK.mkdir(exist_ok=True,parents=True)
source=(ROOT.parent/'全季无旁白试读.html').read_text('utf8')
book=json.loads(re.search(r'const \{episodes,frames,cast\}=(.*?);</script>',source)[1])
cast=book['cast']|{'王':'王姐','许':'小川小姨'}
actors=dict(遥='陆遥',满='陈满',罗='罗玉芬',王='王姐',顾='顾宁')
sign=dict(遥='慢慢来。',满='下雨了。。。',王='有事请留言',罗='报门牌号 谢谢',顾='上门修电脑',值='后勤 · 分机216',赵='后勤交接',周='再来一盘')
fontdir=ROOT.parents[1]/'v1/prototype/fonts'
faces=[sk.Typeface.MakeFromFile(str(fontdir/('Noto'+n+'SC.ttf'))) for n in ('Sans','Serif')]
@lru_cache(None)
def typeface(bold,serif):
    k=sk.FontArguments.VariationPosition
    coords=k.Coordinates([k.Coordinate(2003265652,bold)])
    return faces[serif].makeClone(sk.FontArguments().setVariationDesignPosition(k(coords)))
@lru_cache(300)
def font(size,bold,serif=False):
    ft=sk.Font(typeface(bold,serif),size)
    ft.setSubpixel(True);ft.setHinting(sk.FontHinting.kSlight)
    return ft
@lru_cache(40000)
def width(st,sz,b=450,ser=False):return font(sz,b,ser).measureText(st)
def wrap(st,sz,w,b=450,ser=False):
    lines=[''];ln=0
    for ch in st:
        ww=width(ch,sz,b,ser)
        if ln+ww>w and lines[-1]:
            lines.append('');ln=0
        lines[-1]+=ch;ln+=ww
    # Avoid orphaned punctuation or a single trailing Hanzi in dialogue.
    if len(lines)>=2 and (len(lines[-1])==1 or lines[-1][0] in '！？。…，：、）】」'):
        v=lines[-2]
        cut=max(v.rfind('　'),v.rfind(' '),v.rfind('，')+1)
        if cut<max(2,len(v)-6):cut=max(1,len(v)-4)
        end=v[cut:].lstrip()+lines[-1]
        if width(end,sz,b,ser)<=w:lines[-2:]=[v[:cut],end]
    return lines
def fit(st,sz,mw,b=450,ser=False):
    while sz>10 and width(st,sz,b,ser)>mw:sz-=.5
    return sz
def rgb(h,a=255):return int(h,16)|(int(a)<<24)
@lru_cache(1024)
def ink(h,a=255):return sk.Paint(Color=rgb(h,a),AntiAlias=True)
@lru_cache(8000)
def gradpaint(y,h,colors):
    return sk.Paint(Shader=sk.GradientShader.MakeLinear([(0,y),(0,y+h)],[rgb(v) for v in colors]),AntiAlias=True)
@lru_cache(200)
def ramp(n,colors):
    a=np.array([list(bytes.fromhex(k))[::-1]+[255] for k in colors],dtype=np.uint8)
    q=np.linspace(0,len(a)-1,n)
    return np.stack([np.interp(q,np.arange(len(a)),v) for v in a.T],axis=1).astype(np.uint8)[:,None,:]
def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,max(w,.01),max(h,.01))
def box(x,y,w,h,k,r=0,a=255):
    if w*h>800 and (a<255 or type(k)!=str):
        x1,y1=max(0,int(x*2)),max(0,int(y*2))
        x2,y2=min(1080,int((x+w)*2)),min(1920,int((y+h)*2))
        view=pixels[y1:y2,x1:x2,:]
        if not view.size:return
        if type(k)==str:
            if a<45:
                # Diffuse frame shadow only contributes at exposed edges.
                r1=min(24,len(view)//2);r2=min(24,view.shape[1]//2)
                if r1 and r2 and h>150:
                    for region in [view[:r1],view[-r1:],view[r1:-r1,:r2],view[r1:-r1,-r2:]]:
                        np.multiply(region[:,:,:3],(255-a)/255,out=region[:,:,:3],casting='unsafe')
            else:
                val=np.array(list(bytes.fromhex(k))[::-1]+[255],dtype=np.uint16)
                view[:]=((view.astype(np.uint16)*(255-int(a))+val*int(a))>>8)
                view[:,:,3]=255
        else:
            pal=ramp(y2-y1,tuple(k))
            if r>0:
                view[5:-5]=pal[5:-5];view[:5,5:-5]=pal[:5];view[-5:,5:-5]=pal[-5:]
            else:view[:]=pal
        return
    paint=ink(k,a) if type(k)==str else gradpaint(y,h,tuple(k))
    if r:c.drawRoundRect(rect(x,y,w,h),r,r,paint)
    else:c.drawRect(rect(x,y,w,h),paint)
def edge(x,y,w,h,k,r=0,sw=.7):
    p=sk.Paint(Color=rgb(k),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=sw)
    c.drawRoundRect(rect(x,y,w,h),r,r,p)
def line(x,y,u,v,k='829eb7',w=1):c.drawLine(x,y,u,v,pen(k,w))
@lru_cache(None)
def pen(k,w):return sk.Paint(Color=rgb(k),AntiAlias=True,StrokeWidth=w)
def txt(t,x,y,sz=16,k='142338',b=450,ser=False,mw=0,align=0):
    if not t:return
    t=t.replace("▰","■").replace("☑","√").replace("▱","□")
    if mw:sz=fit(t,sz,mw,b,ser)
    if align:x-=width(t,sz,b,ser)*align
    c.drawString(t,x,y+sz*.91,font(sz,b,ser),ink(k))
def centered(t,x,y,sz=16,k='142338',b=450,ser=False,mw=0):txt(t,x,y,sz,k,b,ser,mw,.5)
def shadow(x,y,w,h,r=7):
    for n in [3,7]:
        for a,b,u,v in [(x-n,y,n,h),(x+w,y,n,h),(x-n,y+h,w+2*n,n)]:
            view=pixels[max(0,int(b*2)):int(2*(b+v)),max(0,int(a*2)):int(2*(a+u))]
            if view.size:
                view[:]=(view.astype(np.uint16)*229)>>8;view[:,:,3]=255
def load(p):
    data=sk.Data.MakeWithCopy(p.read_bytes())
    return sk.Image.MakeFromEncoded(data).makeRasterImage()
icons=json.loads((MEDIA/'icons.json').read_text())
atlas=load(MEDIA/'icons.png')
sprites={k:atlas.makeSubset(sk.IRect.MakeXYWH(i%8*96,i//8*96,96,96)) for i,k in enumerate(icons)}
images={k:load(MEDIA/(k+'.png')) for k in ('hall','field','key')}
images.update({k:load(ART/('avatar-'+v+'.png')) for k,v in [('遥','pear'),('满','rain')]})
sampling=sk.SamplingOptions(sk.FilterMode.kLinear)
def img(im,x,y,w,h=0):
    if type(im)==str:im=images[im]
    if im.width()==2*w and im.height()==2*(h or w):
        c.save();c.resetMatrix();c.drawImage(im,round(x*2),round(y*2));c.restore()
    else:c.drawImageRect(im,rect(x,y,w,h or w),sampling)
@lru_cache(120)
def iconres(name,w):
    return sprites[name].resize(w*2,w*2,sampling)
def ico(name,x,y,w=20):img(iconres(name,round(w)),x,y,round(w))
@lru_cache(20)
def portrait(k,w):return images[k].resize(w*2,w*2,sampling)
def avatar(k,x,y,w):
    box(x-1,y-1,w+2,w+2,'ffffff');edge(x-2,y-2,w+4,w+4,'27619b',2)
    if k in images:img(portrait(k,w),x,y,w);return
    v=dict(王=('fff4a4','f29213','star'),顾=('eefff8','66a69b','pc'),罗=('fff4ee','f58e85','folder'),周=('fafaff','ac91cc','game'),赵=('f9f4dd','c5c19f','home'),何=('d8f8fe','6ca9e6','person')).get(k,('f6fdff','8fbbdf','person'))
    box(x,y,w,w,v[:2]);ico(v[2],x+w*.08,y+w*.08,w*.84)
def controls(x,y,win=False):
    for i,t in enumerate(('－','□','×')):
        a=x-68+i*23
        box(a,y,21,20,('f8986a','b93412') if i==2 else (('86aff9','225bbe') if win else ('78e6fe','108bc9')),3)
        edge(a,y,21,20,'ffffff',3)
        centered(t,a+10,y-.5,17,'ffffff',600)
def btn(x,y,w,h,t,active=False):
    box(x,y,w,h,('d0e6f9','ffffff') if active else ('ffffff','d5edff','98caf4'),3)
    edge(x,y,w,h,'557eab',3)
    centered(t,x+w/2,y+(h-17)/2,15,'142c4c',470,True,w-4)
def xp(x,y,w,h,title,icon='folder'):
    shadow(x,y,w,h);box(x,y,w,h,'1551bd',6)
    box(x+1,y+1,w-2,34,('80bbfe','176bf6','004bd0','0d50c2'),6)
    box(x+3,y+33,w-6,h-36,'ffffff')
    ico(icon,x+6,y+5,23);txt(title,x+34,y+6,17,'ffffff',630,False,w-118)
    controls(x+w-6,y+6,True)
_wall=None
first_file={name:next(f['idx'] for f in book['frames'] if f.get('open') and f['pop']['title']==name)
            for name in ['IMG_0417.JPG','问罗姨.txt','今晚轮班.txt','家属问法.doc · 只读']}
def desktop(f):
    global _wall
    if _wall is None:
        img('field',0,0,540,960);_wall=pixels.copy()
    else:pixels[:]=_wall
    who=f['pair'][0]
    specific={'遥':['folder','三月票据'],'王':['folder','保单'],'罗':['folder','抄表记录'],'满':['folder','我的录音'],'顾':['folder','维修记录']}[who]
    items=[('pc','我的电脑'),('folder','我的文档'),('bin','回收站'),('oo','OO2009'),('web','网窗浏览器'),('play','轻听音乐'),('game','同桌棋牌'),specific,('web','网上邻居')]
    if who=='遥' and f['idx']>first_file['IMG_0417.JPG']:items.append(('pic','IMG_0417'))
    if who=='遥' and f['idx']>first_file['问罗姨.txt']:items.append(('paper','问罗姨'))
    if who=='满' and f['idx']>first_file['今晚轮班.txt']:items.append(('paper','今晚轮班'))
    if who=='王' and f['idx']>first_file['家属问法.doc · 只读']:items.append(('paper','家属问法'))
    for i,(k,t) in enumerate(items):
        x=49+(i%5)*106;y=18+i//5*84
        ico(k,x-21,y,42)
        if i in (3,4,5,6):
            box(x-20,y+28,13,12,'ffffff');txt('↗',x-20,y+26,12,'1a2c48',700)
        centered(t,x+1,y+44,15,'062741',650,False,102)
        centered(t,x,y+43,15,'ffffff',580,False,102)
def tray(f,t,doc=False):
    y=923
    box(0,y,540,37,('6da3ff','296de3','1954c7','235edb','153786'))
    box(-14,y,109,37,('a4d888','4aaf38','32852a','4eaf34','327729'),13)
    ico('home',6,928,26);txt('开始',38,928,20,'ffffff',700,True)
    tab=({'照片':'pic','扫描':'pic','记录':'oo','音乐':'play','文件':'folder','记事':'paper'}.get(f['pop']['kind'],'web') if doc else 'oo')
    for i,(k,title) in enumerate([('oo','OO·'+cast[f['pair'][0]]),(tab,f['pop']['title'] if doc else cast[f['pair'][1]])]):
        x=102+i*119;w=115+i*58
        box(x,928,w,28,('15419d','2060cb') if i else ('5a9aec','2e72d5'),3)
        edge(x,928,w,28,'0c45a3',3);ico(k,x+3,930,23)
        txt(title[:10],x+29,932,15,'ffffff',480,False,w-36)
    box(401,924,139,36,('4dbafa','0c91df','119fe7','0c7acd'))
    txt('中',410,933,14,'ffffff');ico('sound',429,931,20);ico('oo',451,931,20);txt(t[:5],476,933,16,'ffffff',500)
def buddy(f):
    me,k=f['pair']
    x,y,w,h=238,112,272,685
    shadow(x,y,w,h);box(x,y,w,h,('49cefd','078ccf','53c6f9'),6)
    box(x+4,y+4,w-8,124,('92e4ff','0094de'));txt('OO2009',x+10,y+4,15,'ffffff',700)
    controls(x+w-6,y+2);avatar(me,x+14,y+38,51)
    txt(cast[me]+'　[我在线上]',x+75,y+39,16,'002b50',600)
    txt(sign[me],x+75,y+66,14,'07385f')
    box(x+8,y+102,w-16,25,'def6ff',2);txt('查找联系人、群、讨论组',x+12,y+106,14,'60869f')
    ico('find',x+w-37,y+103,22)
    box(x+7,y+133,w-14,503,'ffffff')
    for i,a in enumerate(('person','oo','mail','star')):ico(a,x+29+i*61,y+138,23)
    box(x+7,y+164,w-14,27,'ddecf5')
    txt('▼ 常用联系人  [2/4]',x+16,y+166,16)
    # Keep the active buddy first and give each machine its own contact list.
    others={'遥':['满','王','罗','晓芸'],'满':['遥','王','罗','顾'],'顾':['王','周','罗','遥'],'罗':['何','王','值','遥'],'王':['周','顾','罗','遥']}[me]
    for i,a in enumerate([k]+[v for v in others if v!=k][:3]):
        yy=y+202+i*64
        if not i:box(x+9,yy-6,w-18,57,'d9f1ff')
        avatar(a,x+27,yy,43)
        txt(cast.get(a,a),x+85,yy,16,'0a263c' if i<2 else '7f8385')
        txt(sign.get(a,'我在线上' if not i else ''),x+85,yy+23,14,'737a83')
    for i,a in enumerate(['我的好友  [8/35]','家人  [3/16]','陌生人  [0/1]','黑名单  [0/0]']):txt('▶ '+a,x+17,y+470+35*i,16)
    ico('oo',x+10,y+643,32);txt('设置　　查找',x+133,y+648,16,'002d57')
def cursor(x,y,down=False):
    c.save();c.translate(x,y);c.scale(.88 if down else 1,.88 if down else 1)
    path=sk.Path().moveTo(0,0).lineTo(.2,22).lineTo(5.6,17).lineTo(10,26).lineTo(14,24).lineTo(10,15).lineTo(17.2,15).close()
    c.translate(1,2);c.drawPath(path,ink('121622',92));c.translate(-1,-2)
    c.drawPath(path,ink('ffffff'));c.drawPath(path,sk.Paint(Color=sk.ColorBLACK,AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=1.3))
    c.restore()
def init(arr):
    global c,surface,pixels
    pixels=arr
    surface=sk.Surface(arr);c=surface.getCanvas();c.scale(2,2)

def showcard(x,y,w,h):
    box(x,y,w,h,('bedff8','ecfaff','fcffff','deeffc'))
    edge(x,y,w,h,'ecfbff')
    centered('OO秀',x+w/2,y+6,15,'6bacca',590)
    c.save();c.translate(x+w*.5,y+h*.37);c.scale(w/110,w/110)
    # Empty profile mannequin in the unactivated dress-up panel.
    path=sk.Path().moveTo(-8,-15).cubicTo(-25,-24,-20,-46,1,-47).cubicTo(22,-47,23,-21,8,-15)
    path.lineTo(7,-10).quadTo(24,-9,23,1).lineTo(30,32).quadTo(27,40,24,33).lineTo(14,10).lineTo(11,27)
    path.quadTo(16,36,14,45).lineTo(11,75).lineTo(16,82).quadTo(17,86,5,84).lineTo(0,42).lineTo(-5,84)
    path.quadTo(-16,86,-15,82).lineTo(-10,75).lineTo(-14,43).quadTo(-17,34,-11,26).lineTo(-15,9)
    path.lineTo(-24,32).quadTo(-27,38,-30,32).lineTo(-23,0).quadTo(-21,-8,-7,-10).close()
    c.drawPath(path,ink('e9a8bd',107));c.drawPath(path,sk.Paint(Color=rgb('ffffff',170),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=1.5))
    c.restore();centered('点此装扮',x+w/2,y+h-25,13,'7caac2',460)
def panel(f,doc):
    me,k=f['pair'];x=12;y=420 if doc else 103;w=516;h=858-y
    shadow(x,y,w,h);box(x,y,w,h,('37cbff','9bd6f9','c9e8fd'),7)
    edge(x,y,w,h,'116aa5',7,1.3)
    box(x+2,y+1,w-4,60,('8de5ff','25bde9','1fa8e2'),6)
    box(x+4,y+3,w-8,13,'ffffff',4,29)
    controls(x+w-6,y+3)
    avatar(k,x+12,y+9,43)
    txt(cast[k],x+67,y+4,20,'052540',630,False,205)
    ico('star',x+70+min(width(cast[k],20,630),205),y+10,16)
    txt(sign.get(k,'我在线上'),x+68,y+33,14,'0a4669')
    if not doc:
        box(x+3,y+59,w-6,39,('1bb3ed','88d6ff'))
        for i,m in enumerate(('video','mic','folder','pc','mail','game','person')):
            ico(m,25+i*59,y+61,31);txt('▼',57+i*59,y+70,10,'256591')
        txt('»',484,y+64,19,'1a5076')
    logTop=486 if doc else 202
    right=521 if doc else 408
    box(18,logTop,right-18,644-logTop,'ffffff')
    if not doc:
        box(18,logTop,390,27,'edf6ff')
        ico('note',23,logTop+5,16)
        txt('交谈中请勿轻信汇款、中奖信息，勿轻易拨打陌生电话。',42,logTop+6,12,'416791')
        box(411,201,110,640,('54afe7','ccedf9','b3ddff'))
        edge(411,201,110,640,'509bce');avatar(k,418,210,96)
        showcard(416,653,101,180)
        line(410,575,410,605,'8caac9')
        txt('‹',409,580,18,'3c719e')
    end=647 if doc else 644
    box(18,end,right-18,36,('dbefff','c1e4ff'));line(18,end,right,end,'aed3ed')
    txt('A',26,end+3,21,'164fb4',610,True)
    for i,s in enumerate(('smile','pic','note','folder','cut')):ico(s,52+i*42,end+6,24);txt('▼',75+i*42,end+10,9,'36608b')
    ico('mail',right-119,end+7,23);txt('消息记录 ▼',right-92,end+8,15,'204069')
    box(18,end+36,right-18,111,'ffffff');line(18,end+36,right,end+36,'a7cbe8')
    box(18,791,right-18,57,('ccecff','92d4fc'))
    btn(right-215,803,90,31,'关闭(C)');btn(right-119,803,109,31,'发送(S)　▼')
    edge(18,logTop,right-18,848-logTop,'5c9ed7',1)
    return (logTop if doc else logTop+27,right,end)
def chatlog(f,records,doc):
    top,right,end=panel(f,doc)
    me=f['pair'][0]
    sz=23 if doc else 24;wd=right-66
    rows=[];last=''
    for k,d,t,body in records[-11:]:
        if d!=last:
            rows.append((32,None,d,None));last=d
        bodylines=wrap(body,sz,wd,530,True)
        rows.append((28+len(bodylines)*(sz+6)+6,k,t,bodylines))
    c.save();c.clipRect(rect(19,top+1,right-20,end-top-1))
    total=sum(el[0] for el in rows)
    y=min(top+5,end-6-total)
    for ht,k,d,ll in rows:
        if y>=top-2 or y+ht>end-10:
            if k is None:
                line(28,y+16,right-19,y+16,'e1edf4')
                box((right+17)/2-75,y,150,32,'ffffff')
                centered(('昨天　' if d=='0416' else '')+'2009-'+d[:2]+'-'+d[2:],(right+17)/2,y+4,16,'6a8aa8')
            else:
                color='094dc1' if k==me else '07805b'
                txt(cast[k]+'  '+d,30,y+2,17,color,500)
                for j,s in enumerate(ll):txt(s,47,y+27+j*(sz+6),sz,'0c1119',530,True)
        y+=ht
    c.restore()
    if total>end-top:box(right-8,top+2,7,end-top-3,'e8f1f6');box(right-7,end-42,5,40,'a7c4d8',2)
def entry(f,doc,s,raw,options,blink,typing,send):
    right=521 if doc else 408
    lines=wrap(s,23,right-60,510,True)
    y=693 if doc else 691
    for j,t in enumerate(lines[-3:]):txt(t,29,y+j*29,23,'111921',510,True)
    pos=30+width(lines[-1],23,510,True);yy=y+min(2,(len(lines)-1))*29
    if blink:box(pos,yy,1.2,25,'1a2535')
    if raw:
        dx=min(pos,182);dy=min(779,yy+27)
        shadow(dx,dy,333,61,1)
        box(dx,dy,333,61,('ffffff','f1f9ff'),2);edge(dx,dy,333,61,'407ba9',2,1)
        line(dx+5,dy+26,dx+328,dy+26,'bccbd6')
        txt(raw,dx+10,dy+1,18,'163475',480,False,294)
        ico('find',dx+305,dy+3,18)
        off=dx+8
        for i,opt in enumerate(options):
            tok=str(i+1)+'.'+opt
            ln=width(tok,18,500,True)
            if off+ln>dx+320:break
            txt(tok,off,dy+32,18,'c51312' if i==0 else '1b3863',500,True)
            off+=ln+13
    if typing:
        x=82;ty=453 if doc else 136
        box(x-3,ty-2,225,22,'39b7e5',2)
        txt('对方正在输入'+'.'*typing,x,ty,15,'003f5d',490)
    if send:btn(right-119,803,109,31,'发送(S)　▼',True)

# Auxiliary windows. Each variant uses only the current saved evidence.
TOOLS={'文件':'文件夹','网页':'网窗','帖子':'网窗','扫描':'图像查看器','记事':'记事本','音乐':'轻听音乐','记录':'消息记录','搜索':'网窗','照片':'图像查看器'}
@lru_cache(32)
def photofit(k,w,h):return images[k].resize(w,h,sampling)
def picture(k,big=False,zoom=0):
    zoom=round(zoom*12)/12
    size=500 if not big else 510
    y=13 if not big else 253
    xp(11,y,518,439 if big else 399,'IMG_0417.JPG' if k=='hall' else 'IMG_0424.JPG','pic')
    w,h=(510,382) if big else (510,359)
    box(15,y+33,w,h,'eaeae4')
    c.save();c.clipRect(rect(15,y+33,w,h))
    r=h/0.75*(1+zoom*.20)
    ww=int(2*r);hh=int(1.5*r);img(photofit(k,ww,hh),15+w/2-r*(.5+zoom*.035),y+33+h/2-r*.375,ww/2,hh/2)
    c.restore()
    if big:
        box(15,y+415,w,21,'edebdb');centered('◀　▶　　　－　　　＋　　　　适合窗口',270,y+415,14)
def paper(x,y,w,h,seed):
    box(x,y,w,h,'a9a99e')
    box(x+12,y+6,w-25,h-10,('fbf9ed','fffdfa','f7f4e9'))
    for q in range(2):box(x+12+q*3,y+6,4,h-10,'594935',0,15-q*7)
    rng=random.Random(seed)
    for i in range(130):
        a=rng.randrange(0,32)
        box(rng.uniform(35,493),rng.uniform(y+10,y+h-10),rng.random()*1.5,.85,'806843',0,a)
    for i in (y+51,y+h-49):
        c.drawCircle(44,i,5,ink('d6d2c5'));c.drawCircle(44,i+1,3.6,ink('adab9c'))
def seal(y,full):
    box(69,y,195,68,'fffdf7');edge(69,y,195,68,'8c9189')
    txt('甲　302',85,y+22,20,'665b45',500,True)
    if full:
        box(264,y,200,68,'fffdf7');edge(264,y,200,68,'8c9189')
        txt('乙　303',354,y+22,20,'665b45',500,True)
    c.save()
    if not full:c.clipRect(rect(69,y-3,195,75))
    for r in (36,32):
        c.drawCircle(264,y+34,r,sk.Paint(Color=rgb('b84233',200),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=1.6))
    centered('收讫',264,y+13,15,'a63a30',600,True)
    centered('3',264,y+30,24,'b63424',600)
    c.restore()
def audiofile(p):
    return p['kind']=='音乐' or (p['kind']=='文件' and any(q in (' '.join(p['rows'])+p['title']) for q in ['.wav','录音','［播放］']))
def triangle(points,color,alpha=255):
    p=sk.Path().moveTo(*points[0])
    for pt in points[1:]:p.lineTo(*pt)
    p.close();c.drawPath(p,ink(color,alpha))
def ticket(title,base):
    # Preserve the tear and needle marks across all three views.
    side='左.jpg' in title;back='铅笔面' in title
    box(15,base,510,327,('686762','959083','76746e'))
    y=base+43
    rng=random.Random(2706)
    seam=[(rng.uniform(-5,5)+math.sin(i*.34)*6,i*7.5) for i in range(33)]
    for half in (0,1):
        c.save()
        obverse=not back and (not side or half==1)
        if side:
            c.translate(14 if half else -14,4 if half else -7)
            c.rotate(3 if half else -4,377 if half else 155,y+119)
        x=270+half
        edgePts=[(x+dx,y+(240-dy if obverse else dy)) for dx,dy in (seam[::-1] if obverse else seam)]
        wall=482 if half else 58
        pts=[(wall,y),*edgePts,(wall,y+240)]
        triangle([(u+3,v+5) for u,v in pts],'171817',147)
        triangle(pts,'f5e6c2' if back or side and not half else 'ede2bf')
        for i in range(540):
            u=rng.randrange(64,259)+half*214
            box(u,rng.uniform(y+3,y+237),rng.random()*3+.2,.8,'583e23',0,rng.randrange(10,60))
        left=69 if not half else 282
        for ofs in [0,4]:
            for yy in (y+12+ofs,y+228-ofs):line(left+ofs,yy,left+186-ofs,yy,'b56553',1.3)
            xx=left+ofs if not half else left+186-ofs
            line(xx,y+12,xx,y+228,'b56553',1.4)
        if obverse:
            c.save();c.clipRect(rect(273 if half else 67,y+18,193 if half else 200,201))
            centered('松岚棉纺厂',270,y+26,22,'713528',630,True)
            centered('夜 班 补 餐 券',270,y+93,39,'8e3027',750,True)
            centered('一九九八年六月',270,y+143,19,'80402c',520,True)
            txt('西字第 27 号',89,y+184,19,'994634',640,True)
            c.restore()
        elif side:
            c.save();c.rotate(-4,250,y+86);txt('小川　 八',98,y+51,37,'524f46',480,True);c.restore()
        for dx,dy in [(23,175),(43,176)]:
            if obverse:dy=240-dy
            px=x+dx*(1 if half else -1)
            c.drawCircle(px,y+dy,5.4,ink('c6ac82'));c.drawCircle(px,y+dy-1,3.3,ink('424143'))
        if not half:
            c.save()
            if obverse:
                c.translate(0,2*y+240)
                c.scale(1,-1)
            for m in range(2):
                p=sk.Path().moveTo(247,y+174+m).cubicTo(235,y+161,230,y+177,227,y+175+m).quadTo(214,y+180,203,y+170+m)
                c.drawPath(p,sk.Paint(Color=rgb('365783'),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=1.4))
            c.restore()
        c.restore()
    if back:
        c.save();c.rotate(-4,250,y+86)
        txt('小川　 八  岁',98,y+51,37,'524f46',480,True)
        for xx in (339,357):line(xx,y+63,xx-5,y+98,'544f49',2.3)
        c.drawCircle(398,y+84,16,sk.Paint(Color=rgb('655c50'),Style=sk.Paint.kStroke_Style,AntiAlias=True,StrokeWidth=2.1))
        c.restore()
def repair(title,base,seg):
    opened='展开' in title
    y=base+19
    paper(15,base,510,327,417)
    centered('家属院维修站　报修联',269,y+4,24,'314e64',650,True)
    txt('维 17-6',61,y+47,18,'944a43',630)
    txt('2009 年 4 月 17 日　21:24',230,y+47,18,'21364a',550,True)
    edge(59,y+78,421,183,'426273')
    for r in [136,200]:line(59,y+r,480,y+r,'426273')
    txt('二号楼东三层　303　已收',76,y+91,23,'1d3354',530,True)
    if '维17-6' in title and '报修联' in title:
        box(61,y+138,417,60,'f3f1e7');centered('住户联',270,y+151,21,'617386',520,True)
    else:txt('内侧可应答，外侧无门。',76,y+149,25,'152c46',540,True)
    txt('接报签收',76,y+216,21,'34465a',550,True)
    if opened:
        c.save();c.rotate(-4,270,y+223)
        txt('赵明诚',262,y+207,28,'263858',550,True)
        c.restore()
        line(227,y+277,484,y+174,'cdc4a6',1.25)
    else:
        triangle([(201,y+281),(496,y+184),(496,y+281)],'aea999')
        triangle([(201,y+281),(496,y+184),(436,y+116)],'5a4c37',65)
        triangle([(201,y+281),(496,y+184),(431,y+122)],'e5ddc9')
        line(201,y+281,496,y+184,'fffdf2',2)
def lending(title,base):
    front='正面' in title
    paper(15,base,510,327,26)
    y=base+21
    centered('私 借 登 记',270,y+3,25,'403931',650,True)
    txt('东-26',373,y+7,19,'aa4339',610)
    edge(61,y+53,420,210,'766b5d')
    for i in [121,191]:line(61,y+i,481,y+i,'766b5d')
    if front:
        txt('交存处　302',80,y+71,23,'352f29',530,True)
        txt('陈满',81,y+132,30,'172e4c',520,True)
        txt('满',112,y+131,30,'243959',580,True)
        txt('陆遥代收',261,y+137,23,'172e4c',500,True)
        txt('续背 →',349,y+210,24,'17334d',550,True)
    else:
        txt('红胶布一把，交陈满本人。',79,y+73,24,'152c46',530,True)
        txt('厂方实收　＿＿＿＿',79,y+140,23,'423d36',510,True)
        if '上半' in title:box(29,y+182,481,114,'a5a29b')
        else:
            c.save();c.rotate(-4,150,y+231)
            edge(77,y+203,123,46,'bb4e45',2,2)
            txt('背面收讫',89,y+212,23,'b74335',630,True);c.restore()
            txt('赵明诚　4月16日',225,y+210,23,'1b3145',550,True)
def banner(title,ep,b):
    local='本机' in title
    if '同桌棋牌' in title or '十二桌' in title:
        return ('同桌棋牌','牌局记录','game','195d49','348268','table')
    if '新澜' in title:return ('新澜网','新闻中心','web','813222','b1452e','xinlan')
    if '松岚晚报' in title or ep==10 and '6月12日' in title:return ('松岚晚报','地方报刊','paper','782e23','ab4335','press')
    if local:return ('网页归档','本地副本','folder','475964','738490','local')
    if any(tok in title for tok in ['县','4176','附件二','核对','补充笔录','单户','历史更正','当夜接报']) or ep>=13 and '个人暂存' not in title:
        return ('松岚县服务窗','受理查询','home','155682','267eac','service')
    return ('松岚棉纺厂','后勤服务','home','194f8b','337bc5','songlan')
def webhead(title,ep,b):
    label,area,icon,col,light,domain=banner(title,ep,b)
    box(17,b,506,47,(light,col))
    for i in range(7):
        line(263+i*15,b+41,346+i*15,b+4,light,1)
    ico(icon,26,b+8,31)
    txt(label,65,b+6,25,'ffffff',700,True)
    txt(area+'　|　首页',345,b+14,17,'ffffff',510,True)
    box(17,b+47,506,32,'eeefe9');line(17,b+79,523,b+79,'a6b1bb')
    txt('当前位置  >  '+title,30,b+52,17,'23455f',500,True,465)
    return b+86
def demo(rows,b,fill):
    box(29,b,482,162,'f3f3eb');edge(29,b,482,162,'a8b8cc')
    if '……' in rows[0]:
        for i,r in enumerate(rows):
            box(47,b+15+64*i,263,54,'ffffff');edge(47,b+15+64*i,263,54,'829ec2')
            txt(r,63,b+27+i*64,23,'111829',500,True)
        box(310,b+14,43,119,'dadee9')
        centered('↔',331,b+59,23,'244971')
    else:
        for i,v in enumerate(['本人领取','含挂靠户']):
            x=57+i*219
            box(x,b+35,23,23,'ffffff');edge(x,b+35,23,23,'576c87')
            if i==0 or '仅301' not in rows[-1] or fill<.28:
                line(x+4,b+46,x+10,b+52,'08762c',3);line(x+10,b+52,x+20,b+39,'08762c',3)
            txt(v,x+33,b+31,23,'102c46',510,True)
        if len(rows)>1:
            btn(57,b+89,88,40,'预览',.5<fill<.57)
            if fill>.55:txt('仅301' if '仅301' in rows[-1] else '301、302、303',189,b+94,22,'14396d',540,True)


def folded_note(y):
    # A folded slip left blank on the back. Folds change the tint of the same ink.
    box(15,y,510,328,('87857f','a7a69d','8b867e'))
    c.save()
    c.rotate(-3.3,270,y+163)
    c.translate(66,y+33)
    box(3,5,408,264,'56564e',1)
    box(0,0,408,264,'fbfaf0')
    for ix,iy,c1,c2 in [(0,0,'f6f4e9','eeebe0'),(204,0,'f8f6ed','f4f1e7'),
                          (0,132,'fcfaf3','f7f4e9'),(204,132,'ebeadd','f7f5ec')]:
        c.drawRect(rect(ix,iy,204,132),gradpaint(iy,132,(c1,c2)))
    for i in range(18):
        c.drawCircle(13+i*22.3,8.5,3.7,ink('bbb8ac'))
        c.drawCircle(13+i*22.3,9.4,3.1,ink('888781'))
    rng=random.Random(417)
    for i in range(750):
        box(rng.uniform(1,406),rng.uniform(1,261),rng.uniform(.6,2.1),.74,'71684f',0,rng.randrange(4,29))
    for k,tint in [(-3,'edeadc'),(-1,'d0cfc2'),(0,'bfbdb4'),(1,'fffdf6'),(2,'fffef4')]:
        line(204+k,1,202+k,264,tint,.92)
        line(0,130+k,408,134+k,tint,.93)
    curves=[sk.Path().moveTo(76,136).cubicTo(130,129,247,83,316,75),
            sk.Path().moveTo(167,39).cubicTo(172,99,158,203,193,212)
              .cubicTo(241,224,336,199,376,174).quadTo(391,164,381,129)]
    for curve in curves:
        for off,w,color,alpha in [(.45,3.5,'29488a',54),(0,2.45,'182c77',209),(-.4,.7,'435983',165)]:
            c.save();c.translate(off,off*.8)
            c.drawPath(curve,sk.Paint(Color=rgb(color,alpha),AntiAlias=True,Style=sk.Paint.kStroke_Style,StrokeWidth=w,StrokeCap=sk.Paint.kRound_Cap))
            c.restore()
    for px,py in [(204,99),(167,131),(203,214)]:
        line(px-1,py-2,px,py+2,'ceccc5',.8)
    c.restore()

def dock(f,big=False,fill=1.0,focus=-1):
    p=f['pop'];kind,title,rows=(p['kind'],p['title'],p['rows'])
    if kind=='照片' or '接收完成' in title:
        return picture('hall' if kind=='照片' else 'key',big,max(0,(fill-.55)*2) if big else 0)
    aud=audiofile(p)
    scan=kind=='扫描';web=kind in ('网页','搜索','帖子')
    sx=11;y=246 if big else 13;h=455 if big else 397
    app='play' if aud else 'pic' if scan else 'web' if web else 'oo' if kind=='记录' else 'paper' if kind=='记事' else 'folder'
    transfer=title=='OO2009 · 接收文件'
    xp(sx,y,518,h,title if transfer else title+' - '+('轻听音乐' if aud and kind!='音乐' else TOOLS[kind]),'oo' if transfer else app)
    xpY=y+34
    box(15,xpY,510,27,'eeeddf')
    txt('文件传输　　　接收文件　　　历史记录' if transfer else '文件(F)　编辑(E)　查看(V)　收藏(A)　工具(T)　帮助(H)' if web else '文件(F)　编辑(E)　查看(V)　工具(T)　帮助(H)',25,xpY+4,13,'242827',470,True)
    base=y+62
    if web:
        box(15,base,510,36,('eaf5ff','c8e0f7'))
        ico('web',20,base+4,26);txt('◀  ▶',53,base+7,15,'27567e')
        box(99,base+4,332,26,'ffffff');edge(99,base+4,332,26,'8ba2bb')
        url='dukou' if kind=='搜索' else 'bbs' if kind=='帖子' else banner(title,f['ep'],base)[-1]
        txt('file:///D:/水费/副本2.htm' if url=='local' else 'http://www.'+url+'.example/',106,base+7,15,'273a50',410)
        ico('find',451,base+4,25);ico('star',486,base+4,24)
        base+=36
    if transfer:
        box(15,base,510,326,'edf8ff')
        avatar('王',42,base+25,50)
        txt('小王办保险（301）',111,base+23,20,'0055a5',580)
        txt('向您发送了一个文件',111,base+53,17,'162c3a',480)
        box(36,base+105,469,123,'ffffff',3)
        edge(36,base+105,469,123,'8eb7db',3)
        ico('pic',54,base+120,39)
        txt('IMG_0417.JPG',107,base+123,22,'1e3444',550)
        if fill<.29:
            btn(245,base+174,96,36,'接收',.23<=fill)
            btn(355,base+174,118,36,'另存为…')
        else:
            edge(54,base+176,427,18,'87a3ba')
            box(56,base+178,423*min(1,(fill-.29)/.52),14,('a2e279','55ac38','7bc950'))
            txt('接收完毕　　打开文件' if fill>=.81 else '正在接收…',55,base+245,19,'0b5896',520)
        return
    if '家属院水费查询' in title:
        box(19,base,502,52,('175c9c','3180be'))
        txt('松岚棉纺厂',37,base+7,28,'ffffff',710,True)
        txt('职工生活服务网',315,base+14,19,'ffffff',520,True)
        box(19,base+52,502,26,'d6e7f7')
        txt('首页　 |　厂内新闻　 |　职工之家　 |　后勤服务',34,base+56,15,'154a7e',470,True)
        centered('家属院水费查询',270,base+91,23,'183f76',650,True)
        line(54,base+126,486,base+126,'b2c8dc')
        txt('二号楼　四月　门牌',60,base+143,20,'233256',520,True)
        box(253,base+139,80,32,'ffffff');edge(253,base+139,80,32,'698cb4')
        second='302' in rows[0]
        code=('303' if fill<.22 else '302') if second else '303'[:min(3,int(fill*13))]
        txt(code,268,base+143,19,'162e49',500)
        if second and .07<=fill<.22:
            x=268+width('30',19,500)
            box(x,base+142,12,25,'16469b');txt('3',x,base+143,19,'ffffff',500)
        btn(345,base+138,90,34,'查  询',.30<fill<.38)
        if second and fill<.32:
            centered('303　查无此户',270,base+210,25,'a50008',620,True)
        if fill>.41:
            box(46,base+196,449,59,'f1f6fa');edge(46,base+196,449,59,'abc5df')
            centered(rows[-1],270,base+210,25,'a50008' if '查无' in rows[-1] else '174577',620,True,424)
        return
    if aud:
        box(15,base,510,79,'2c465c')
        ico('play',29,base+12,42)
        txt('播放列表' if kind=='音乐' else '附件录音',83,base+10,16,'d2fce3')
        line(82,base+50,487,base+50,'688599',4)
        for i in range(25):
            lv=7+abs(math.sin(i*.4)*math.cos(i*.9))*22
            box(290+i*8,base+36-lv,5,lv,'a9d7ab')
        base+=79
    note=kind=='记事'
    bot=y+h-6
    if scan:
        if title=='王姐发来 · 纸条.jpg':return folded_note(base)
        if f['ep']==9 and any(v in title for v in ('左.jpg','铅笔面','同一裂口')):return ticket(title,base)
        if '维17-6' in title or '展开折角' in title:return repair(title,base,f['seg'])
        if f['ep']==12 and ('底联' in title or '背面完整' in title or '核销附件' in title):return lending(title,base)
        paper(15,base,510,bot-base,f['seg'])
        centered(title.replace('.jpg',''),275,base+19,20,'504a41',620,True,398)
        line(61,base+49,483,base+49,'9f9382',1.2)
        base+=45
    if kind=='网页':
        base=webhead(title,f['ep'],base)
        if title.startswith('演示 ·'):return demo(rows,base,fill)
        if '历史关联人员核对' in title:
            rows=['须本人到场　　　　　本人签名','江兰　　　　　　　　＿＿＿＿','许桂枝　　　　　　　＿＿＿＿','方小川　　　　　　　＿＿＿＿']
    elif kind=='帖子':
        box(16,base,507,43,'dbeafc')
        ico('boat',28,base+4,34)
        txt('摆渡吧',67,base+8,21,'183eaa',630)
        txt(title,155,base+10,18,'1d3d70',550,True,346)
        base+=45
    if kind=='搜索' and '快照' in title:
        box(15,base,510,34,'fff1aa');txt(title+'　·　网页存档',27,base+6,16,'745e11');base+=34
    elif kind=='搜索':
        ico('boat',27,base+7,36);txt('摆渡',66,base+9,23,'175572',700)
        box(124,base+9,280,35,'ffffff');edge(124,base+9,280,35,'7d9aba')
        query=rows[0];sz=fit(query,19,265)
        txt(query[:int(min(1,fill*2.35)*len(query))],130,base+14,sz,'16202a')
        btn(410,base+10,99,33,'摆渡一下',.40<fill<.46)
        box(15,base+54,510,4,'224aa0')
        base+=66;rows=rows[1:]
        if fill<.46:return
    # Conservative fitting keeps long receipt lines together on a phone.
    left=62 if scan else 30;aw=426 if scan else 466
    sz=24 if len(rows)<4 else 23
    if kind in ('帖子','网页','扫描','搜索'):
        maxline=max((width(s,sz,520,True) for s in rows),default=0)
        if maxline>aw-14 and maxline<1.22*(aw-14):
            sz=min(fit(s,sz,aw-14,520,True) for s in rows)
    def layout(s):
        return [wrap(r,s,aw-14,520,True) for r in rows]
    while sz>14:
        ll=layout(sz)
        hh=[82 if '收讫　③' in r else (sz+6)*len(w)+13 for w,r in zip(ll,rows)]
        if sum(hh)<bot-base-18:break
        sz-=.5
    yy=base+min(35,max(7,(bot-base-sum(hh))/2)) if scan else base+12
    total=sum(len(r) for r in rows)
    leftChars=math.ceil(total*min(1,fill*1.65))
    for i,(r,ls,dh) in enumerate(zip(rows,ll,hh)):
        if '收讫　③' in r:
            seal(yy+7,'合印' in r);yy+=dh;continue
        color='272116' if scan else '173044' if kind=='记录' else '08121a'
        table=kind=='网页' and not any(x in title for x in ['松岚晚报','新澜网','6月12日'])
        if table:
            box(left,yy,aw,dh, 'dbeafa' if i==0 else 'f9fcff');edge(left,yy,aw,dh,'98b0c8')
            if i==0:color='1f4b8d'
        elif scan:line(left,yy+dh-2,left+aw,yy+dh-2,'b9b1a4',.65)
        elif kind in ('记录','帖子'):
            line(left,yy+dh-2,left+aw,yy+dh-2,'d6e5f0')
            color='175a97' if i%2==0 else '1c493b'
        elif kind=='搜索':color='102fba' if not i else '28773b'
        if '303　查无此户' in r:color='a92019'
        if focus==i:box(left+2,yy+3,aw-5,dh-6,'2057a8');color='ffffff'
        for j,v in enumerate(ls):
            if note:
                vis=v[:max(0,leftChars)];leftChars-=len(v)
                if 0<=leftChars<len(v) and fill<.62:vis+='│'
                v=vis
            v=v.replace('（划去）','')
            if '●' in v and '绿铅笔' in r:color='21704f'
            txt(v,left+6,yy+5+j*(sz+6),sz,color,520,True)
            if kind=='搜索' and '快照' not in title and i==0:
                line(left+6,yy+sz+6+j*(sz+6),left+6+width(v,sz,520,True),yy+sz+6+j*(sz+6),'3538a2',.8)
            if '划去' in r and '回查' in v:
                start=left+6+width(v.split('回查')[0],sz,520,True)
                line(start-3,yy+sz*.92,start+sz*2+8,yy+sz*.65,'373128',2)
        yy+=dh
    if not note and yy+31<bot and not scan and (kind=='文件' or web):
        line(17,bot-23,522,bot-23,'d6d2c8')
        txt('完成',26,bot-20,13,'545e69')
        if web:txt('Internet',443,bot-20,13,'445563')

def opening(f,pct,ep):
    first=f['entries'][0]['time'] if f['entries'] else f['time']
    desktop(f);tray(f,'20:15' if ep==1 else first)
    k=actors[f['pair'][0]]
    if ep==1 and pct<.25:
        box(0,0,540,960,'06080a')
        centered('2009',270,386,45,'ffffff',330)
        edge(180,475,180,16,'b0b1bb',4,1.4)
        for i in range(3):
            q=int(pct*150-i)%19
            if q<17:box(185+q*9.8,478,8,10,('62b7fc','1c40bd','295acc'),1)
        return
    buddy(f)
    music=ep==1 and pct>.61
    if music:
        xp(25,276,351,248,'轻听音乐　2009','play')
        box(32,313,337,88,'17314e')
        txt('01　靠窗的位置',50,321,21,'d4faff',520)
        txt('00:0'+str(min(2,int((pct-.61)*6.8))),51,355,22,'f5d479')
        for n in range(20):
            h=3+(5+19*abs(math.sin(n*1.73+pct*40)))*abs(math.cos(n*.71))
            box(197+n*7,380-h,5,h,('f4ee9f','62b392'))
        txt('◀◀　　 Ⅱ　　 ▶▶　　 ■',57,411,18,'184572',600)
        box(32,442,337,30,'dfedfc');txt('01. 靠窗的位置　　　　　　03:26',44,447,16)
        txt('02. 晚班车　　　　　　　　04:02',44,480,16)
    # Unobtrusive slate outside the desktop story.
    if .25<pct<.87 or ep!=1 and pct<.87:
        box(0,575,540,183,'041b30',0,215)
        txt('查 无 此 户     /     第 %02d 集'%ep,46,593,19,'b9e0f7',560)
        txt(book['episodes'][ep-1]['title'],42,626,40,'ffffff',700,True,448)
        d='0417' if ep==1 else f['date']
        txt('2009.%s.%s    ·    %s的电脑'%(d[:2],d[2:],k),46,698,17,'c7dcf0',440)
    cursor(436-110*pct,401-90*pct)
def closing(ep):
    box(0,0,540,960,'071625')
    centered('查 无 此 户',270,373,38,'ffffff',650,True)
    centered('第 %02d 集　完'%ep if ep<14 else '全 剧 终',270,446,21,'a4d3ef',400)
    line(157,508,383,508,'41617b')
    centered('本故事纯属虚构',270,546,17,'bcd2e1')
    centered('场景为年代还原，含 AI 生成画面及音乐',270,578,15,'a6bed4')
