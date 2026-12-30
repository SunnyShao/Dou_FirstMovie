"""Encode in parallel. Only output files that pass verification become deliverables."""
import concurrent.futures as jobs
import json,os,sys,subprocess,time
from pathlib import Path
from season import records,work,out,compile_video,playlist

def draw(ep):
    import render
    render.movie(ep)
    return ep
def soundtrack(eps):
    from cut import schedule
    from mix import mix
    for ep in eps:
        cuts,fx,t=schedule(ep)
        n=0;codes=[]
        for q in cuts:
            codes.append([n,q['typ'],q['f']['local'],q.get('e',{}).get('body','')])
            n+=q['n']
        manifest=dict(n=n,t=t,fx=fx,cuts=codes)
        wav,_=mix(ep,manifest)
        (work/f'{ep:02d}.sound.json').write_text(json.dumps(manifest,ensure_ascii=False),'utf8')
        print('mix',ep,n,flush=True)

def finish(ep):
    from mix import mux
    from verify import episode
    tag=f'{ep:02d}'
    script=json.loads((work/(tag+'.json')).read_text('utf8'))
    assert script==json.loads((work/(tag+'.sound.json')).read_text('utf8'))
    mux(ep,work/(tag+'.wav'),script)
    from season import book
    episode(dict(n=script['n'],ep=tag,file=tag+'-'+book['episodes'][ep-1]['title']+'.mp4'))
def long_mix():
    from season import book
    items=[];start=0
    for j,e in enumerate(book['episodes'],1):
        n=json.loads((work/f'{j:02d}.sound.json').read_text('utf8'))['n']
        items.append(dict(ep=f'{j:02d}',title=e['title'],n=n,start=start))
        start+=n
    compile_video(items,True)
    print('Long mix complete',flush=True)
def build():
    from verify import check_season
    work.mkdir(exist_ok=True,parents=True)
    eps=[10,1,5,14,2,9,3,7,11,12,6,4,13,8]
    with jobs.ProcessPoolExecutor(int(os.environ.get('MOVIE_WORKERS',3))) as pool,jobs.ProcessPoolExecutor(1) as sound,jobs.ThreadPoolExecutor(2) as mux:
        screen=[pool.submit(draw,i) for i in eps]
        sound.submit(soundtrack,eps).result()
        audio=sound.submit(long_mix)
        checks=[mux.submit(finish,f.result()) for f in jobs.as_completed(screen)]
        audio.result()
        for done in checks:done.result()
    items=list(records())
    compile_video(items);playlist(items);check_season(items)
    print('Production complete',flush=True)
if __name__=='__main__':build()
