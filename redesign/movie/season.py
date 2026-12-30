"""Build a local player and a gap-free chaptered MP4 from finished renders."""
from pathlib import Path
import json,re,subprocess,imageio_ffmpeg,os
root=Path(__file__).resolve().parent
out=Path(os.getenv('MOVIE_OUT',root.parent/'out')).resolve()
work=out/'work'
src=(root.parent/'全季无旁白试读.html').read_text('utf8')
book=json.loads(re.search(r'const \{episodes,frames,cast\}=(.*?);</script>',src)[1])
ff=imageio_ffmpeg.get_ffmpeg_exe()
season=out/'查无此户-全季.mp4'
def timing(n):
    s=round(n/24)
    return f'{s//3600:02}:{s//60%60:02}:{s%60:02}'
def records():
    begin=0
    for ep,e in enumerate(book['episodes'],1):
        tag=f'{ep:02}'
        m=json.loads((work/(tag+'.json')).read_text('utf8'))
        n=m['n'];title=e['title']
        assert n>=24*300
        yield dict(ep=tag,title=title,file=tag+'-'+title+'.mp4',n=n,len=timing(n)[3:],start=begin)
        begin+=n

def compile_video(items,audio_only=False):
    txt=[';FFMETADATA1','title=查无此户 · 全季','comment=虚构故事，含 AI 生成画面与音乐。']
    for i in items:
        txt.extend(['[CHAPTER]','TIMEBASE=1/24',f"START={i['start']}",f"END={i['start']+i['n']}",f"title={i['ep']} {i['title']}"])
    (work/'season.meta').write_text('\n'.join(txt)+'\n','utf8')
    args=[ff,'-hide_banner','-nostdin','-v','error','-y']
    for name,suffix in [('video','-v.mp4'),('audio','.wav')]:
        path=work/(name+'.ffconcat')
        lines=['ffconcat version 1.0']
        for i in items:
            p=work/(i['ep']+suffix)
            if not (audio_only and name=='video'):assert p.is_file(),p
            lines.extend(['file '+p.name,'duration %.9f'%(i['n']/24)])
        path.write_text('\n'.join(lines)+'\n','utf8',newline='\n')
        if name=='video':
            args+=['-f','concat','-safe','1','-i',path.name]
    audio=work/'season.m4a'
    if not audio.is_file() or any((work/(i['ep']+'.wav')).stat().st_mtime_ns>audio.stat().st_mtime_ns for i in items):
        staging=work/'audio.tmp.m4a'
        subprocess.run([ff,'-hide_banner','-nostdin','-v','error','-y','-f','concat','-safe','1','-i','audio.ffconcat','-c:a','aac','-b:a','160k','-ar','48000','-ac','2',str(staging)],cwd=work,check=True)
        staging.replace(audio)
    if audio_only:return
    args+=['-i',audio.name]
    tmp=work/'season.tmp.mp4'
    args+=['-f','ffmetadata','-i','season.meta','-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c','copy','-movflags','+faststart',str(tmp)]
    subprocess.run(args,cwd=work,check=True)
    tmp.replace(season)
    print('Season',season.stat().st_size,flush=True)

def sound_cues(i):
    script=json.loads((work/(i['ep']+'.json')).read_text('utf8'))
    names=dict(theme='轻听响起轻柔的吉他和琴声',themeEnd='那首曲子又响起来',chair='椅子挪动',door='门锁响动',
               pipe='金属当的一声',seep='水声',metal='金属轻响',ring='电话响',
               headset='耳机搁下',curtain='帘子被拉动',jingle='钥匙碰在一起')
    # Mirror the onsets in mix.py. Reveal each new part only when it is audible.
    patterns={
        'firsttwo':[(0,'咚'),(.29,'咚　咚')],
        'old':[(0,'咚'),(.29,'咚　咚'),(.69,'咚　咚　擦铁声'),(.96,'咚　咚　擦铁声　咚——')],
        'live':[(0,'咚'),(.34,'咚　咚'),(1.08,'咚　咚　　咚——')],
        'pair':[(0,'当'),(.30,'当　当')],
        'four':[(0,'当'),(.23,'当　当'),(.50,'当　当　当'),(1.19,'当　当　当　　当')],
        'fan':[(0,'电机转动'),(1.68,'电机又转了一次'),(3.37,'又短促地响了一下')],
    }
    cues=[]
    def add(at,msg,dur=1.95):
        cues.append([round(at,3),round(at+dur,3),msg])
    last_tap=-10
    for at,k,v in sorted(script['fx']):
        if k in patterns:
            for delta,label in patterns[k]:
                add(at+delta,label,1.55 if k!='fan' else 1.8)
        elif k in names:
            add(at,names[k],2.28)
        elif k=='rustle':
            add(at,'窸窸窣窣的声音',1.5)
        elif k=='switch':
            add(at,'开关轻响',1.35)
        elif k=='tap':
            add(at,'又一敲' if at-last_tap<1 else '轻轻一敲')
            last_tap=at
        elif k=='calc':add(at,'嘀')
    for frame,typ,loc,text in script['cuts']:
        if typ not in ('write','wait'):continue
        at=frame/24
        if i['ep']=='02' and '才拿下来' in text:add(at-.6,names['metal'])
        if i['ep']=='08' and '打你家老占线' in text:add(at-.5,'电话忙音')
        if i['ep']=='10':
            if '录好了　头一下长' in text:
                add(at-.85,'当——')
                add(at-.22,'当——　当')
                add(at+.04,'当——　当　当')
        if i['ep']=='14' and '两道折' in text:add(at,'纸张轻响',1.5)
    cues.sort()
    for before,after in zip(cues,cues[1:]):
        before[1]=min(before[1],after[0])
    return cues
def playlist(items):
    items=[dict(i,sounds=sound_cues(i)) for i in items]
    s=(root/'player.html').read_text('utf-8-sig').replace('/*LIST*/[]',json.dumps(items,ensure_ascii=False)).replace('HH:MM:SS',timing(sum(i['n'] for i in items)))
    (out/'查无此户-全季连播.html').write_text(s,'utf8')
if __name__=='__main__':
    import sys
    items=list(records())
    if '--audio' in sys.argv:
        compile_video(items,True);sys.exit(0)
    if '--html' not in sys.argv:compile_video(items)
    if '--video' not in sys.argv:playlist(items)
