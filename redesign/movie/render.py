"""24 fps, 1080 × 1920. Render only changes. Encode CFR H.264 for the phone."""
from cut import *
import paint as g
import av, time,sys,os,copy,warnings
warnings.filterwarnings('ignore',category=DeprecationWarning)
def ease(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
def mix(a,b,r):return a+(b-a)*r
last_panel=None
last_surface=None
def shot(arr,q,skip=False):
    global last_panel,last_surface
    f=q['f'];mode=q['typ'];history=q['h'];dt=q['t'];count=q['n'];doc=q['doc']
    stamp=shot_time(q)
    if mode=='end':
        closing(f['ep'])
        for _ in range(count):yield None
        return
    if mode=='open':
        for j in range(count):
            opening(f,(j+.5)/count,f['ep'])
            yield None
        return
    cachekey=(f['pair'],f['date'],stamp[:5],history[-1:] if history else [],doc,str(f.get('pop')),mode=='proof')
    hit=last_panel==cachekey and mode not in ('machine','switch')
    if hit:arr[:]=last_surface
    else:
        g.desktop(f)
        tray(f,stamp,doc and mode not in ('switch','machine'))
    if mode in ('machine','switch'):
        buddy(f)
        if mode=='machine':
            box(26,350,199,97,'0e3762',4,211)
            centered(actors[f['pair'][0]]+'的电脑',125,365,20,'ffffff',550)
            centered('2009.%s.%s   %s'%(f['date'][:2],f['date'][2:],stamp[:5]),125,404,16,'bcdaeb',460)
    elif not hit:
        chatlog(f,history,doc)
        if doc and mode!='proof':dock(f)
        last_surface=arr.copy();last_panel=cachekey
    if skip:
        if mode=='proof':dock(f)
        if mode in ('write','draft'):entry(f,doc,*q['ct'][-2],True,0,False)
        return
    backdrop=arr.copy()
    ext=q.get('tar',q['pos'])
    px,py=q['pos'];tx,ty=ext
    last=None;lastFull=None;layer=None
    for j in range(count):
        r=(j+.5)/count
        s=j/FPS
        raw='';options=();w=q['prev'];typing=0;send=False;down=False
        blink=(int((dt+s)*2.4)%2==0)
        goal=ease(s/.47)
        if mode in ('draft','write'):
            ct=q['ct']
            written=(j+.5)/q.get('typing_frames',count)
            step=min(len(ct)-1,int(written*len(ct)*1.1))
            w,raw,options=ct[step];blink=blink or written<1;send=r>.94 and mode=='write'
            goal=ease((r-.62)*3)
        elif mode=='erase':w=w[:int(len(w)*(1-r))]
        elif mode=='wait':typing=int(s*4)%3+1
        elif mode=='proof':
            p=f['pop'];kind=p['kind'];aud=audiofile(p)
            full=kind=='照片' or '接收完成' in p['title']
            if full:
                tx,ty=165+round(173*ease((r-.27)*2)),513
            elif kind=='搜索' and '快照' not in p['title']:
                u=ease((r-.25)*7);v=ease((r-.50)*4)
                tx,ty=round(247+209*u-187*v),round(135+94*v)
            elif '接收文件' in p['title']:
                u=ease((r-.69)*6)
                tx,ty=round(289-86*u),round(265+65*u)
            elif kind=='记事':tx,ty=482,272
            elif p['title'].startswith('演示 ·'):
                if '重新进入' in p['title']:tx,ty=102,300
                elif '……' in p['rows'][0]:tx,ty=330+int(134*ease((r-.49)*2.6)),263
                else:
                    u=ease((r-.29)*4)
                    tx,ty=int(286-184*u),int(243+60*u)
            elif '铅笔面' in p['title']:tx,ty=231,310
            elif '展开折角' in p['title']:tx,ty=361,332
            elif '家属院水费查询' in p['title']:
                u=ease((r-.19)*8);v=ease((r-.47)*4)
                tx,ty=round(297+88*u+60*v),round(264+72*v)
            elif aud:tx,ty=50,98
            else:tx,ty=495,164+int(120*ease((r-.23)*2))
            down=.32<s<.46 or full and .51<r<.54
            if p['title'].startswith('演示 ·') and '☑' in p['rows'][0]:down=('仅301' in p['rows'][-1] and .26<r<.30) or .53<r<.58
            if kind=='搜索' and '快照' not in p['title']:down=.4<r<.46
            if '接收文件' in p['title']:down=.24<r<.29 or .93<r<.97
            if '家属院水费查询' in p['title']:down=.30<r<.38
        elif mode=='switch':tx,ty=302,341;down=.35<s<.45
        elif mode=='settle' and q['e']['who']!=f['pair'][0]:
            tx,ty=px+4,py+7
        x=int(mix(px,tx,goal));y=int(mix(py,ty,goal)-13*math.sin(math.pi*goal))
        special=mode=='proof'
        frame=(x,y,blink,typing,send,down,w,raw,options)
        if special:
            phase=int(r*14) if full or kind in ('搜索','记事') or '水费查询' in p['title'] else 0
            if kind=='记事':phase=int(r*65)
            if p['title'].startswith('演示 ·') or '水费查询' in p['title'] or '接收文件' in p['title']:phase=int(r*30)
            if aud:phase=int(r*50)
            frame=frame+(phase,.68<r<.89,r<.07)
        if frame==last:
            yield False;continue
        last=frame
        arr[:]=backdrop
        if mode not in ('machine','switch'):
            entry(f,doc,w,raw,options,blink,typing,send)
        if special:
            sel=-1
            if kind in ('记录','网页','帖子') and .68<r<.89 and len(p['rows'])>=2 and any(s in p['rows'][-1] for s in ('随附旧页','方小川','［原帖已删除］','余项按原表号','无门','未带旧页','暂保原状')):sel=len(p['rows'])-1
            lid=(sel,0 if aud else phase,r<.82 if full else False)
            if layer is not None and lid==lastFull:arr[:]=layer
            else:
                if full and r<.82:
                    box(0,0,540,960,'0c2039',0,int(116*min(1,r*6)))
                    dock(f,True,r)
                else:dock(f,False,r,sel)
                layer=arr.copy();lastFull=lid
            if aud:
                line(82,125,82+405*r,125,'fbd487',4)
                g.c.drawCircle(82+405*r,125,4,ink('fff2b2'))
            if kind=='扫描' and r<.07:box(15,75,510,316*(1-r/.07),'ffffff',0,210)
        cursor(x,y,down)
        yield True
def picture_stills(ep,ids):
    a=np.empty((1920,1080,4),np.uint8);init(a)
    qs,_,_=schedule(ep)
    for local,k in ids:
        q=next(q for q in qs if q['f']['local']==local and (q['typ']==k or not k))
        for i,_ in enumerate(shot(a,q)):
            if i>=q['n']*.61:break
        g.surface.makeImageSnapshot().resize(540,960).save(str(WORK/f'S{ep}-{local}.png'),sk.kPNG)
def movie(ep):
    start=time.time()
    qs,sound,dur=schedule(ep)
    tag=f'{ep:02d}'
    a=np.empty((1920,1080,4),np.uint8);init(a)
    temp=WORK/(tag+'-v.tmp.mp4')
    out=av.open(str(temp),'w')
    stream=out.add_stream(os.getenv('MOVIE_CODEC','h264_nvenc'),rate=FPS)
    cc=stream.codec_context;cc.width=1080;cc.height=1920;cc.pix_fmt='yuv420p'
    if cc.name=='libx264' and os.getenv('MOVIE_THREADS'):
        cc.thread_count=int(os.environ['MOVIE_THREADS'])
    cc.options={'preset':'p3','rc':'vbr','cq':'16','b':'0','g':'96','bf':'2'} if cc.name=='h264_nvenc' else {'preset':'veryfast','crf':'16','g':'96'}
    cc.bit_rate=0
    num=0;old=None;codes=[]
    for q in qs:
        codes.append((num,q['typ'],q['f']['local'],q.get('e',{}).get('body','')))
        for change in shot(a,q):
            if change is not False:
                old=av.VideoFrame.from_numpy_buffer(a,format='bgra').reformat(format='yuv420p')
            old.pts=num
            for pkt in stream.encode(old):out.mux(pkt)
            num+=1
        if num//2400 != (num-q['n'])//2400:print('render',tag,num,round(time.time()-start,1),flush=True)
    for pkt in stream.encode():out.mux(pkt)
    out.close()
    assert num==round(dur*FPS)
    temp.replace(WORK/(tag+'-v.mp4'))
    (WORK/(tag+'.json')).write_text(json.dumps(dict(n=num,t=dur,fx=sound,cuts=codes),ensure_ascii=False),'utf8')
    print(tag,num,round(dur,3),round(time.time()-start,1),flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:movie(int(arg))
