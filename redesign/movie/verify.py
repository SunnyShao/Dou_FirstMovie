"""Full episode decode and chapter/frame identity check for the long cut."""
from season import *
import av,os,time,hashlib,sys
from fractions import Fraction
def elementary(path,items):
    # Ignore AVC parameter sets inserted by FFmpeg's concat demuxer.
    with av.open(str(path)) as mp:
        video=mp.streams.video[0];audio=mp.streams.audio[0]
        assert video.codec_context.name=='h264' and audio.codec_context.name=='aac'
        assert video.average_rate==Fraction(24,1),(path,video.average_rate)
        assert (video.codec_context.width,video.codec_context.height)==(1080,1920)
        assert video.codec_context.pix_fmt=='yuv420p'
        assert audio.codec_context.sample_rate==48000 and audio.codec_context.channels==2
        n=sum(i['n'] for i in items)
        assert video.frames==n
        assert abs(video.duration*video.time_base-n/24)<.001
        assert abs(audio.duration*audio.time_base-n/24)<.023
        assert video.start_time==0 and audio.start_time in (None,0)
        if len(items)>1:
            chap=mp.chapters()
            assert len(chap)==len(items)
            for i,c in zip(items,chap):
                assert abs(float(c['start']*c['time_base'])-i['start']/24)<.002,c
                assert i['title'] in c['metadata']['title']
        pts=bytearray(n);h=hashlib.sha256();idx=0;offset=0;hashes=[]
        for packet in mp.demux(video):
            if packet.pts is None:continue
            f=packet.pts*video.time_base*24
            assert f.denominator==1 and 0<=f<n and not pts[int(f)],(path,f)
            pts[int(f)]=1
            data=bytes(packet);p=0
            while p<len(data):
                size=int.from_bytes(data[p:p+4],'big')
                assert 0<size<=len(data)-p-4
                if data[p+4]&31 in (1,5):h.update(data[p:p+4+size])
                p+=size+4
            offset+=1
            if offset==items[idx]['n']:
                hashes.append(h.hexdigest());idx+=1;offset=0;h=hashlib.sha256()
        assert all(pts) and len(hashes)==len(items)
        return hashes
def decode(path,total):
    args=[ff,'-nostdin','-v','error','-xerror']
    hw=['-hwaccel','cuda','-hwaccel_output_format','cuda'] if os.environ.get('MOVIE_DECODE','auto')!='cpu' else []
    tail=['-i',str(path),'-map','0:v','-map','0:a','-progress','pipe:1','-f','null','-']
    r=subprocess.run(args+hw+tail,capture_output=True)
    if r.returncode and hw:r=subprocess.run(args+['-threads','6']+tail,capture_output=True)
    assert r.returncode==0,r.stderr[-1024:]
    count=int(re.findall(r'^frame=(\d+)',r.stdout.decode(),re.M)[-1])
    assert count==total,(path,count,total)
def episode(i):
    p=out/i['file']
    hashes=elementary(p,[i])
    decode(p,i['n'])
    mark={'picture':hashes[0],'mp4':hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),'size':p.stat().st_size}
    (work/(i['ep']+'.ok')).write_text(json.dumps(mark),'utf8')
    print('decoded',i['ep'],i['n'],flush=True)
def episodes(items,watch):
    deadline=time.time()+1200
    while items:
        for i in items[:]:
            p=out/i['file']
            if watch and (not p.exists() or p.stat().st_mtime_ns<Path(__file__).with_name('refresh.py').stat().st_mtime_ns):continue
            episode(i)
            items.remove(i)
        if not items:break
        assert time.time()<deadline,items
        time.sleep(1)
def check_season(items):
    hashes=elementary(season,items)
    subprocess.run([ff,'-nostdin','-v','error','-xerror','-i',str(season),'-map','0:a','-f','null','-'],check=True)
    for i,h in zip(items,hashes):
        ok=json.loads((work/(i['ep']+'.ok')).read_text('utf8'))
        assert ok['picture']==h,i
        p=out/i['file']
        assert ok['mp4']==hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),i
    write_report(items)
    print('Season picture, audio and chapters OK',flush=True)
def write_report(items):
    total=sum(i['n'] for i in items)
    files=[out/i['file'] for i in items]+[season]
    s=['# 查无此户 · 成片核对','',f"全 {len(items)} 集，共 {total:,} 帧，合辑时长 {timing(total)}。时间显示取最近整秒，章节按原始帧号定位。",'',
       '[打开连播页](查无此户-全季连播.html) · [打开全季合辑](查无此户-全季.mp4)','',
       '分集全部通过画面、声音逐集完整解码。合辑逐帧核对图像编码内容与分集相同，音轨完整解码。章节标题和起点已核对。',
       '分辨率 1080 × 1920，恒定 24 帧，H.264 / YUV 4:2:0，AAC 双声道 48 kHz。每个文件的音画时长差均小于一帧。','',
       '|集数|片名|时长|合辑起点|帧数|大小|','|---:|---|---:|---:|---:|---:|']
    for i,p in zip(items,files):
        s.append(f"|{i['ep']}|[{i['title']}]({p.name})|{i['len']}|{timing(i['start'])}|{i['n']:,}|{p.stat().st_size/1e6:.1f} MB|")
    s+=['','本报告由成片文件自动核对生成。范围限于文件与编码，另有抽帧、抽听和浏览器播放检查。','',
        '## 素材说明','',
        '这是虚构故事。桌面与软件为年代风格重绘，楼道、钥匙和壁纸为 AI 生成场景图。音乐为项目生成曲段，环境声与操作音为程序合成。人物对话在屏幕上呈现。']
    (out/'成片核对.md').write_text('\n'.join(s)+'\n','utf8')
    (out/'SHA256.txt').write_text(''.join(hashlib.file_digest(p.open('rb'),'sha256').hexdigest()+'  '+p.name+'\n' for p in files),'utf8')
if __name__=='__main__':
    if '--season' not in sys.argv:episodes(list(records()),'--watch' in sys.argv)
    if '--episodes' not in sys.argv:check_season(list(records()))
