"""Simulate one forward pass. No previous-episode knowledge or pausing is assumed for reading.
The reading budget is a review heuristic, not the result of an audience study.
"""
from collections import Counter
from functools import lru_cache
import math
import json
import sys
from cut import FPS,book,schedule,shot_time,draft_read_time,last_line_time
from paint import wrap
from season import sound_cues,work

@lru_cache(None)
def height(text,doc):
    s=23 if doc else 24
    return 34+len(wrap(text,s,455 if doc else 342,530,True))*(s+6)

def on_screen(q):
    if q['typ'] in ('machine','switch','open','end'):return set()
    # Same dimensions and bottom alignment as paint.chatlog. Discard cut-off lines.
    doc=q['doc']
    bottom=(647 if doc else 644)-6
    top=(486 if doc else 229)-2
    visible=set()
    for idx,rec in enumerate(reversed(q['h'][-11:]),1):
        bottom-=height(rec[3],doc)
        if bottom<top:break
        visible.add(tuple(rec))
        # A date separator is placed immediately above the first message of a day.
        ix=len(q['h'])-idx
        if ix and q['h'][ix-1][1]!=rec[1]:bottom-=32
    return visible

def pass_one(ep,export=False):
    seq,fx,t=schedule(ep)
    if export:
        m=json.loads((work/f'{ep:02}.json').read_text('utf8'))
        cues=sound_cues({'ep':f'{ep:02}'})
        assert len(m['cuts'])==len(seq)
        for at,k,_ in fx:
            if k in ('old','firsttwo','live','four','fan'):
                current=[s for a,b,s in cues if a<=round(at,3)<b]
                assert len(current)==1 and current[0]==dict(old='咚',live='咚',firsttwo='咚',four='当',fan='电机转动')[k],(ep,at,current)
                if k=='old':
                    assert any(a==round(at+.69,3) and '擦铁声' in s for a,b,s in cues)
                if k=='fan':
                    assert any(a==round(at+3.37,3) and '短促' in s for a,b,s in cues)
    visible=[on_screen(q) for q in seq]
    n=0
    clock=''
    available=0
    fast=[]
    stats=Counter()
    for ix,q in enumerate(seq):
        f=q['f'];mode=q['typ'];e=q.get('e',{})
        if export:
            assert m['cuts'][ix]==[n,mode,f['local'],e.get('body','')]
        at=n/FPS
        n+=q['n']
        stamp=('0417' if f['date']=='0416' else f['date'])+shot_time(q)[:5]
        assert clock<=stamp,(ep,at,clock,stamp)
        clock=stamp
        if mode in ('machine','switch'):
            assert not q['prev'],(ep,'draft in another chat')
            stats['switches']+=1
            continue
        if mode=='draft':
            stats['drafts']+=1
            s=f['draft']
            # Compute the actual first frame with the whole phrase visible using render.shot.
            first=math.ceil((len(q['ct'])-1)/len(q['ct'])/1.1*q['typing_frames']-.5)
            full=q['n']-first
            for z in seq[ix+1:]:
                if z['typ'] in ('write','draft','erase','machine','switch','end') or z['prev']!=s:break
                full+=z['n']
            assert full/FPS>=draft_read_time(s)-1/FPS,(ep,at,s,full)
            continue
        if mode not in ('settle','memory'):continue
        assert q['h'][-1][0]==e['who']
        key=(e['who'],f['date'],e['time'],e['body'])
        assert key in visible[ix],(ep,at,'missing line',key)
        until=ix+1
        while until<len(seq) and key in visible[until]:until+=1
        end=seq[until]['t'] if until<len(seq) else t
        start=seq[ix-1]['t'] if mode=='settle' and seq[ix-1]['typ']=='write' else at
        chars=len(''.join(e['body'].split()))
        # Give new lines a 0.45 s eye shift, then six non-space characters/second.
        finish=max(available,start)+.45+chars/6
        if finish>end+1/FPS:fast.append((ep,round(at,2),e['body'],round(finish-end,2)))
        available=finish
        if seq[ix+1]['typ'] in ('switch','machine'):
            assert q['n']+0.51>=FPS*last_line_time(e,f['pair'][0]),(ep,at,key)
            stats['before_switch']+=1
        stats['messages']+=1
    if export:assert n==m['n']
    stats['frames']=n
    return stats,fast

def run(exports):
    totals=Counter()
    flags=[]
    for ep in range(1,len(book['episodes'])+1):
        counts,reading=pass_one(ep,exports)
        totals+=counts
        flags.extend(reading)
    print(dict(totals))
    print('Lines to review:',len(flags))
    for item in flags:print(item)
    return flags

if __name__=='__main__':sys.exit(bool(run('--exports' in sys.argv)))
