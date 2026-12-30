"""Render a picture-only revision, reusing the previous mix if the cut is identical."""
import sys,json
from season import ff,subprocess,out,work,book
import render
def refresh(i):
    tag=f'{i:02d}'
    dest=out/(tag+'-'+book['episodes'][i-1]['title']+'.mp4')
    old=json.loads((work/(tag+'.json')).read_text('utf8'))
    render.movie(i)
    fresh=json.loads((work/(tag+'.json')).read_text('utf8'))
    if fresh!=old:
        from mix import assemble
        return assemble(i)
    tmp=work/(tag+'-tmp.mp4')
    subprocess.run([ff,'-nostdin','-v','error','-y','-i',str(work/(tag+'-v.mp4')),'-i',str(dest),'-map','0:v','-map','1:a','-c','copy','-map_metadata','1','-movflags','+faststart',str(tmp)],check=True)
    tmp.replace(dest)
    print('refresh',tag,dest.stat().st_size,flush=True)
if __name__=='__main__':
    for i in sys.argv[1:]:refresh(int(i))
