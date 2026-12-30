"""Build message, interaction and audio timeline directly from the approved reading copy."""
from paint import *
from pypinyin import lazy_pinyin,Style
import jieba,logging,collections
jieba.setLogLevel(logging.ERROR)
FPS=24
def readhistory():
    groups=collections.defaultdict(list)
    for f in book['frames']:
        h=groups[''.join(sorted(f['pair']))]
        f['history']=h[-12:]
        for e in f['entries']:
            h.append((e['who'],f['date'],e['time'],e['body']))
readhistory()
han=re.compile('[一-鿿]+')
candidates={'man':['满','慢','曼','蛮','瞒'],'de':['的','得','地','德'],'ni':['你','呢','泥','拟'],'shi':['是','时','事','市'],'qi':['七','起','去','期','气'],'jia':['家','加','佳','假'],'men':['门','们','闷'],'yao':['遥','要','药','摇'],'er ji':['耳机','二级','耳际'],'shui fei':['水费','税费'],'zai':['在','再','载'],'kai':['开','凯','楷'],'deng':['等','灯','登'],'hu':['户','湖','胡','壶'],'guo':['过','国','果'],'li':['里','离','李','理'],'jie':['接','姐','借','解']}
for f in book['frames']:
    for e in f['entries']:
        for part in han.findall(e['body']):
            for ch,py in zip(part,lazy_pinyin(part)):
                l=candidates.setdefault(py,[])
                if ch not in l:l.append(ch)
@lru_cache(3000)
def tokens(s):
    pieces=[]
    for word in jieba.lcut(s,HMM=False):
        if han.fullmatch(word):
            for i in range(0,len(word),3):
                w=word[i:i+3];py=' '.join(lazy_pinyin(w))
                pieces.append((w,py))
        else:pieces.extend((a,'') for a in word)
    if ''.join(k for k,v in pieces)!=s:raise ValueError(s)
    return pieces
def composition(s):
    done='';states=[('', '',())]
    for word,py in tokens(s):
        if py:
            alt=[word]+[t for t in candidates.get(py,[]) if t!=word]
            if len(alt)<3:alt+=candidates.get(py.split()[0],[])[:3]
            for m in np.linspace(min(len(py),2),len(py),min(3,math.ceil(len(py)/2)),dtype=int):
                states.append((done,py[:m],tuple(list(dict.fromkeys(alt))[:5])))
        done+=word;states.append((done,'',()))
    return states
def draft_read_time(s):
    # Allow a complete, unsent thought to register before the first Backspace.
    return min(1.65,.55+.072*len(s.strip()))

def last_line_time(e,me):
    count=len(''.join(e['body'].split()))
    # The sender has been composing in view. Incoming lines first appear all at once.
    if me==e['who']:return min(2.25,1.02+.061*count)
    # A long last reply disappears completely on the following desktop.
    # Leave time to read the tail of the second line before showing the buddy list.
    return .82+count/6 if count>=16 else .67+count/6.65

def shot_time(q):
    f=q['f']
    if f['date']=='0416':return '20:15'
    first=f['entries'][0]['time'] if f['entries'] else f['time']
    if q['typ'] in ('open','machine','switch','erase','listen'):return first
    return q.get('e',{}).get('time',f['time'])

def schedule(ep):
    cuts=[];sfx=[];time=0;pos=(344,777);active=None;draft='';lastdate=None;pop=None
    def fx(t,name,v=1.):sfx.append((t,name,v))
    def add(typ,dur,**kw):
        nonlocal time,pos
        target=kw.get('tar',pos)
        item=dict(f=f,h=h[:],typ=typ,n=max(2,round(dur*FPS)),t=time,doc=doc,pos=pos,prev=draft,**kw)
        cuts.append(item);pos=target;time+=item['n']/FPS
        return item
    frames=[f for f in book['frames'] if f['ep']==ep]
    f=frames[0];doc=False;h=f['history']
    add('open',5.2 if ep==1 else 3.2,tar=(329,302))
    fx(.35 if ep>1 else 1.4,'boot',.65)
    if ep==1:fx(3.19,'theme')
    for index,f in enumerate(frames):
        nxt=frames[index+1] if index+1<len(frames) else None
        me,contact=f['pair'];h=f['history'][:];doc=bool(f.get('pop'))
        old=f['date']=='0416'
        switch=active and active!=f['pair']
        if switch or lastdate and f['date']!=lastdate:
            draft=''
            if active[0]!=me or lastdate!=f['date'] and lastdate!='0416':
                add('machine',1.75,tar=(310,311))
            elif switch:
                fx(time+.25,'click',.82)
                add('switch',.78,tar=(308,934))
        lastdate=f['date'];active=f['pair']
        if f.get('open'):
            p=f['pop'];k=p['kind'];name=p['title']
            length=max(f['sec'],5.1 if '管边.wav' in name else 3.8)
            if '接收文件' in name:
                fx(time+.26*length,'click');fx(time+.81*length,'transfer');fx(time+.94*length,'click')
            elif '水费查询' in name:
                fx(time+.10*length,'click')
                for x in ([.22] if '302' in p['rows'][0] else [.075,.155,.235]):fx(time+x*length,'key')
                fx(time+length*.325,'click')
            elif name.startswith('演示 ·') and '☑' in p['rows'][0]:
                if '仅301' in p['rows'][-1]:fx(time+.27*length,'click')
                fx(time+.53*length,'click')
            elif not (k=='照片' and ep==1):fx(time+.17,'click')
            if k=='照片' and ep==4 or '接收完成' in name:fx(time+.05,'transfer')
            if k=='记事' and '发来' not in name:
                for u in np.arange(.5,f['sec']*.56,.19):fx(time+u,'key',.52)
            if k=='搜索' and '快照' not in name:
                for u in np.arange(.1,f['sec']*.33,.127):fx(time+u,'key',.76)
                fx(time+f['sec']*.40,'click')
            if audiofile(p):fx(time+.42,'click')
            if '发给妈妈' in name:fx(time+2,'old')
            if '试敲18' in name and '停止' in str(p['rows']):
                fx(time+1.4,'tap');fx(time+2.1,'pipe')
            if '晚场废段' in name:fx(time+1,'old',.7)
            if '留言02' in name:fx(time+.8,'firsttwo',.8)
            if '管边.wav' in name:fx(time+.7,'pair');fx(time+2.1,'old')
            if '正单补发02' in name and '预览' not in name:
                length=max(length,5.3)
                fx(time+.72,'pair',.68);fx(time+2.12,'old',.79)
            if '轻听 · 本地录音' in name:
                length=max(length,5.3)
                fx(time+.85,'pair',.61);fx(time+2.25,'old',.75)
            if k=='音乐':fx(time+.5,'themeEnd')
            add('proof',length,tar=(470,376))
            continue
        for e in f['entries']:
            s=e['body'];mine=e['who']==me
            if draft and mine:
                fx(time,'back',.65);add('erase',min(.76,.16+.04*len(draft)))
                draft=''
            if ep==1 and s=='你人呢':fx(time,'headset')
            if ep==1 and '我说我家' in s:fx(time+.3,'click',.3)
            if ep==1 and s.startswith('那我现在'):fx(time+.25,'rustle',.4)
            if ep==1 and s=='你拿的是红的吧':fx(time,'chair');fx(time+1.1,'pair',.47)
            if ep==1 and s.startswith('我拿笔'):fx(time+1,'jingle')
            if ep==2 and s.startswith('刚拿下来'):fx(time+.05,'metal',.47)
            if ep==2 and s=='先黑了':fx(time+.02,'switch')
            if ep==2 and '你把壶盖翻' in s:fx(time,'rustle',.33)
            if ep==2 and s.startswith('帘子后头'):fx(time,'curtain')
            if ep==2 and s=='她给我打电话了':fx(time-.99,'ring')
            if ep==3 and s=='楼道窗！':
                fx(time-.25,'old',1.12);add('listen',1.32)
            if ep==3 and s=='回去了没':
                fx(time+.05,'tap');fx(time+.88,'tap',.76);fx(time+1.70,'jingle');add('listen',2.37)
            if ep==4 and '这两张存好' in s:fx(time,'click')
            if ep==5 and s=='到家没':fx(time-.1,'tap');fx(time+.61,'tap',.68)
            if ep==5 and s.startswith('他进来了'):fx(time,'door')
            if ep==6 and s.startswith('你让她开油烟机'):
                fx(time+.08,'fan');add('listen',3.92)
            if ep==6 and '水从门缝里' in s:fx(time-.45,'seep')
            if ep==7 and s=='干的　是不是楼上漏了':fx(time,'seep')
            if ep==7 and f['draft']=='我听见四下':
                fx(time,'four',.85);add('listen',1.85)
            if ep==7 and s.startswith('她刚给回'):fx(time+.5,'tap')
            if ep==8 and s.startswith('师傅说来不及'):fx(time,'door')
            if ep==9 and ('撕' in s or '碎' in s or '接住了' in s or '裂了' in s):fx(time,'rustle')
            if ep==10 and s.startswith('你们那边'):fx(time,'click')
            if ep==10 and s=='满？':fx(time-1.4,'calc');fx(time-.45,'calc')
            if ep==11 and '折住' in s:fx(time+1.1,'rustle')
            if ep==12 and '翻过来' in s:fx(time+.77,'rustle')
            if ep==13 and s=='翻页了':fx(time-.1,'rustle')
            if ep==13 and s.startswith('哪个又在敲'):
                fx(time,'live');add('listen',1.7)
            if ep==14 and ('松了' in s or '折两次' in s):fx(time+.33,'rustle')
            if ep==14 and '倒着呀' in s:fx(time,'jingle')
            if ep==14 and s.startswith('我家开了'):fx(time-.3,'door')
            if ep==14 and '我听见敲门' in s:
                fx(time-.10,'live');add('listen',1.71)
            if ep==14 and s=='接到你妈了没':
                fx(time+.05,'door');fx(time+.46,'rustle');add('listen',1.56)
            if old:
                h.append((e['who'],f['date'],e['time'],s))
                add('memory',e['sec']*.8,e=e)
                continue
            duration=e['sec']
            if mine:
                tar=(410 if doc else 335,814)
                ct=composition(s)
                before=max(.55,duration*.64)
                for i in range(min(len(ct),int(before*9))):
                    fx(time+.045+i*max(.077,(before-.15)/min(len(ct),int(before*9))),'key',.82)
                add('write',before,e=e,ct=ct,tar=tar)
                fx(time-.05,'enter')
            else:
                tar=(428 if doc else 363,570+int((time*7)%55))
                add('wait',min(1.4,duration*.31),e=e,tar=tar)
                fx(time,'msg',.87 if len(h) and h[-1][0]==contact else 1.)
            h.append((e['who'],f['date'],e['time'],s))
            stay=max(.85,duration-before) if mine else duration-min(1.4,duration*.31)
            if e is f['entries'][-1] and not f['draft'] and nxt and (
                    nxt['pair']!=f['pair'] or nxt['date']!=f['date']):
                stay=max(stay,last_line_time(e,me))
            add('settle',stay,e=e)
        if f['draft'] and f['draft']!=draft:
            s=f['draft'];length=.95+len(s)/4
            for u in np.arange(.05,length*.77,.16):fx(time+u,'key',.7)
            # Type at normal speed. The caret keeps blinking while the writer hesitates.
            ct=composition(s)
            linger=0 if (not nxt or nxt.get('open') or (
                f['pair']==nxt['pair'] and nxt['date']==f['date'] and nxt['entries']
                and nxt['entries'][0]['who']!=me)) else draft_read_time(s)
            add('draft',length+linger,ct=ct,typing_frames=round(length*FPS))
            draft=s
        elif draft and not f['draft']:
            add('erase',.51);draft=''
    add('hold',1.38)
    add('end',3.4 if ep<14 else 5.0)
    return cuts,sfx,time
