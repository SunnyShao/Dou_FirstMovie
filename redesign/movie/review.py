"""Seek the actual MP4s and decode proof frames. Does not alter the movies."""
from season import out,work,book
from pathlib import Path
import av,json,sys
import numpy as np
import skia
def still(c,s,sec,w=360):
    frame=round(sec*24)
    c.seek(max(0,int((frame-.5)/24/s.time_base)),stream=s)
    f=next(fr for fr in c.decode(s) if round(float(fr.pts*fr.time_base)*24)>=frame)
    return f.reformat(width=w,height=w*16//9,format='bgra').to_ndarray()
def samples(ep,sections=None,w=360):
    p=next(out.glob(f'{ep:02d}-*.mp4'))
    m=json.loads((work/f'{ep:02d}.json').read_text('utf8'))
    if not sections:
        proofs=[(t2-t,t,local) for (t,typ,local,_),(t2,*z) in zip(m['cuts'],m['cuts'][1:]) if typ=='proof']
        secs=[1.95]+[ (t+d*.70)/24 for d,t,i in (proofs[len(proofs)//2],proofs[-1])]+[m['t']-(6.05 if ep==14 else 4.6)]
    else:secs=sections
    with av.open(str(p)) as c:
        s=c.streams.video[0];s.codec_context.thread_count=4
        row=np.hstack([still(c,s,sec,w) for sec in secs])
    return row
def grid(a,b):
    outpath=work/f'view{a}-{b}.png'
    dat=np.vstack([samples(ep,w=270) for ep in range(a,b+1)])
    skia.Surface(dat).makeImageSnapshot().save(str(outpath),skia.kPNG)
if __name__=='__main__':
    if sys.argv[1]=='grid':grid(*map(int,sys.argv[2:]))
    else:
        ep=int(sys.argv[1])
        data=samples(ep,list(map(float,sys.argv[2:])),w=432)
        skia.Surface(data).makeImageSnapshot().save(str(work/f'check{ep}.png'),skia.kPNG)
