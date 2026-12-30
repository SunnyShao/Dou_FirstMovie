"""Check the link between what was written, what can be seen and what is heard."""
import re,json
from collections import Counter
from pathlib import Path
import paint
from cut import book,schedule,FPS
from season import work,out,timing,sound_cues
import numpy as np

def as_time(n):
    seconds=n//FPS
    return '%02d:%02d'%(seconds//60,seconds%60)

def event_table(ep):
    cues,fx,t=schedule(ep)
    n=0;cuts=[]
    for q in cues:
        cuts.append([n,q['typ'],q['f']['local'],q.get('e',{}).get('body','')])
        n+=q['n']
    return dict(n=n,fx=[list(x) for x in fx],t=t,cuts=cuts)

def read_cards():
    pixels=np.empty((1920,1080,4),np.uint8)
    paint.init(pixels)
    text=paint.txt
    errors=[]
    def bounded(s,x,y,sz=16,k='142338',b=450,ser=False,mw=0,align=0):
        s=s.replace('▰','■').replace('☑','√').replace('▱','□')
        if mw:sz=paint.fit(s,sz,mw,b,ser)
        w=paint.width(s,sz,b,ser)
        if y+sz>409 or x+(1-align)*w>530 or x-w*align<9:errors.append((f['ep'],f['local'],s,x,y,w))
        missing=[v for v in s if not paint.font(sz,b,ser).unicharToGlyph(ord(v))]
        if missing:errors.append((f['ep'],f['local'],'缺字',missing))
        text(s,x,y,sz,k,b,ser,mw,align)
    paint.txt=bounded
    try:
        for f in book['frames']:
            if f.get('open'):paint.dock(f)
    finally:paint.txt=text
    return errors
def check_timing(ep,m):
    rows=[f for f in book['frames'] if f['ep']==ep]
    visible=[txt for frame,typ,loc,txt in m['cuts'] if typ in ('memory','settle')]
    assert visible==[e['body'] for f in rows for e in f['entries']],ep
    assert [loc for _,typ,loc,_ in m['cuts'] if typ=='proof']==[f['local'] for f in rows if f.get('open')],ep
    for f in rows:
        for e in f['entries']:
            body=e['body'];doc=bool(f.get('pop'))
            lines=paint.wrap(body,23 if doc else 24,455 if doc else 342,530,True)
            assert 34+len(lines)*(29 if doc else 30)<(155 if doc else 410)
            assert len(paint.wrap(body,23,461 if doc else 348,510,True))<=3
            assert all(paint.font(23,530,True).unicharToGlyph(ord(ch)) for ch in body),body
    sounds=Counter(k for _,k,v in m['fx'])
    assert sounds['old']=={3:1,4:2,10:3}.get(ep,0),(ep,sounds)
    assert sounds['live']==int(ep in {13,14})
    assert sounds['four']==int(ep==7)
    if ep==7:assert sounds['firsttwo']==1
    if ep==1:assert min(t for t,k,v in m['fx'] if k=='msg')>=next(n for n,ty,_,_ in m['cuts'] if ty=='wait')/24
    for t,k,v in m['fx']:
        if k not in ['old','live','four']:continue
        overlap=[x for x,w,v in m['fx'] if w in ('key','click','msg','enter') and t-.05<x<t+1.42]
        assert not overlap,(ep,k,t,overlap)
    if ep==10:
        pairs=[t for t,k,v in m['fx'] if k=='pair']
        old=[t for t,k,v in m['fx'] if k=='old']
        assert len(pairs)==3 and all(abs(b-a-1.4)<.001 for a,b in zip(pairs,old))
    assert m['n']>=FPS*300
    assert m['cuts'][-1][1]=='end'
    return len(visible)
def check(use_exports=False):
    bad=read_cards()
    assert not bad,bad
    count=0
    for i in range(1,15):
        m=event_table(i)
        count+=check_timing(i,m)
        if use_exports:
            old=json.loads((work/f'{i:02}.json').read_text('utf8'))
            assert old==m,('时间表与剧本不符',i)
            captions=sound_cues({'ep':f'{i:02}'})
            assert all(0<=a<b<=m['t'] for a,b,_ in captions)
    print('OK',len(book['frames']),'screens,',count,'messages,',sum(1 for f in book['frames'] if f.get('open')),'documents')
if __name__=='__main__':
    import sys
    check('--exports' in sys.argv)
