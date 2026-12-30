"""Sound edit. Stamped events share the picture clock. All foley is procedural.
Use the project's original Sound clip as private listening and as a reprise."""
from pathlib import Path
import os,sys,math,re,subprocess,json,time,wave
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
from functools import lru_cache
import imageio_ffmpeg
root=Path(__file__).resolve().parent
out=Path(os.getenv('MOVIE_OUT',root.parent/'out')).resolve();work=out/'work'
rate=48000
rng=np.random.default_rng(7092)
ff=imageio_ffmpeg.get_ffmpeg_exe()
src=(root.parent/'全季无旁白试读.html').read_text('utf8')
book=json.loads(re.search(r'const \{episodes,frames,cast\}=(.*?);</script>',src)[1])
def a(sec):return np.arange(int(sec*rate),dtype=np.float32)/rate
def env(t,at,dc):return (1-np.exp(-t/at))*np.exp(-t/dc)
def tone(t,hz):return np.sin(t*2*np.pi*hz)
def band(x,f0,f1):
    return sosfilt(butter(2,[f0,f1],fs=rate,btype='band',output='sos'),x).astype('f')
def hiss(t,f0=100,f1=9000):
    return band(rng.standard_normal(t.size,dtype='f'),f0,f1)
def norm(x):
    return x/max(1.e-5,np.max(np.abs(x)))
def resonance(t,base,factors,dc):
    return sum(tone(t,base*k)*env(t,.0008,dc/(1+i*.25))/(1+i*.7) for i,k in enumerate(factors))
def blend(*events):
    length=max(int(start*rate)+len(x) for start,x in events)
    y=np.zeros(length,'f')
    for start,x in events:
        n=int(start*rate);y[n:n+len(x)]+=x
    return y
def space(y):
    return blend((0,y),(.015,y*.12),(.031,y*.075),(.055,y*.05),(.083,y*.036),(.125,y*.018))
def keypress(kind,pitch):
    t=a(.138)
    fund={'key':578,'enter':318,'back':472,'click':1410,'switch':373}.get(kind,580)*pitch
    y=(resonance(t,fund,[1,1.88,3.53,4.7],.0105)*.23+
       hiss(t,800,8600)*env(t,.0002,.005)*.85+
       hiss(t,177,1770)*env(t,.001,.018))
    y=blend((0,y),(.044 if kind!='click' else .024,y*.35))
    return norm(space(y))
def knock(pipe=False,long=False,base=169):
    t=a(.97)
    if pipe:
        ring=resonance(t,418,[1,2.31,3.87,5.17,6.29],.127 if long else .061)
        strike=hiss(t,200,3650)*env(t,.0006,.014)*2
    else:
        ring=resonance(t,base,[1,1.62,2.25,3.91,4.42],.081 if long else .035)
        strike=hiss(t,175,2450)*env(t,.0004,.015)*3.1
    return norm(space(ring+strike))
def build():
    bank={}
    for k,level in [('key',.105),('click',.123),('enter',.174),('switch',.18),('back',.123)]:
        bank[k]=[keypress(k,.83+.06*j)*level for j in range(7)]
    t=a(.42)
    # A single short, original glassy double tap for incoming messages.
    high=tone(t,1023+16*np.exp(-t/.017))+.32*tone(t,2047)+.08*tone(t,2911)
    low=tone(t,762)+.28*tone(t,1537)
    pop=blend((0,high*env(t,.004,.042)),(.085,low*env(t,.0031,.074)*.92))
    bank['msg']=norm(space(pop))*.110
    bank['transfer']=norm(space(blend((0,pop),(.19,pop[::-1].copy()[:9000]),(.29,high*env(t,.004,.08)))))*.17
    bank['calc']=norm(tone(t,1730)*env(t,.002,.05))*.1
    bank['boot']=norm((tone(t,454)+.4*tone(t,916))*env(t,.011,.083))*.092
    t=a(2)
    rough=hiss(t,960,4900)*(.45+.41*tone(t,101))*env(t,.025,.07)
    scrape=norm(rough+.08*tone(t,1320+165*t)*env(t,.016,.059)+hiss(t,390,1120)*env(t,.025,.09))
    short=knock();long=knock(long=True,base=152)
    pipe=knock(True);large=knock(True,True)
    bank.update(tap=short*.48,pipe=pipe*.32,metal=large*.31)
    bank['pair']=blend((0,pipe*.4),(.30,pipe*.34))
    bank['firsttwo']=blend((0,short*.44),(.29,short*.378))
    bank['old']=blend((0,bank['firsttwo']),(.69,scrape*.30),(.96,long*.53),(.967,large*.17))
    bank['live']=blend((0,short*.43),(.34,short*.354),(1.08,long*.49))
    bank['four']=blend((0,pipe*.31),(.23,pipe*.34),(.50,pipe*.28),(1.19,large*.32))
    bank['jingle']=norm(space(sum(resonance(np.maximum(t-delay,0),fr,[1,1.98,2.88],.096) for delay,fr in [(0,1410),(.018,2150),(.13,2880),(.22,1004),(.26,1690),(.37,1826)])))*.21
    bank['door']=blend((0,short*.23),(.125,bank['jingle']*.31),(.31,knock(long=True,base=106)*.45),(.39,short*.2))
    bank['headset']=blend((0,knock(long=True,base=214)*.22),(.099,short*.13))
    bank['ring']=norm((tone(t,475)+tone(t,586))*(.54+.42*tone(t,24))*env(t,.015,.53))*.16
    bank['rustle']=norm(hiss(t,1300,8800)*(env(t,.05,.11)+env(np.maximum(0,t-.15),.058,.091))*(.5+.3*tone(t,52.11)))*.14
    bank['chair']=norm(1.8*hiss(t,86,640)*env(t,.023,.19)+.8*scrape+.044*tone(t,195+93*t)*env(t,.05,.22))*.25
    bank['curtain']=norm(hiss(t,125,2000)*(.29+.25*tone(t,24))*env(t,.19,.23))*.19
    t=a(4.1)
    motor=norm(hiss(t,80,1800)+tone(t,105+.2*t)*.082)
    for start,duration in [(0,1.38),(1.68,1.43),(3.37,.45)]:
        u=t-start
        if not start:fan=np.zeros_like(t)
        fan+=motor*np.clip(np.minimum(u/.14,(duration-u)/.23),0,1)
    bank['fan']=fan*.14
    water=hiss(t,460,2900)*(.65+.15*tone(t,1.87)+.05*tone(t,9))
    for sec in [.14,.39,.83,1.2,1.27,2.02,2.33,3.01]:
        u=np.maximum(0,t-sec)
        water+=tone(u,rng.integers(460,1220)+u*1050)*env(u,.001,.024)*.49
    bank['seep']=norm(water*np.minimum(1,t/.3)*np.minimum(1,(4.1-t)/.6))*.15
    song=root/'media'/'靠窗的位置.wav'
    if not song.exists():song=next((out/'sound').glob('*.wav'))
    sr,x=wavfile.read(song)
    if x.ndim==2:x=x.astype('f').mean(axis=1)
    if sr!=rate:x=resample_poly(x,rate,sr)
    x=norm(x.astype('f'))
    bank['theme']=norm(band(x,180,7900))*.189
    bank['themeEnd']=x*.22
    return bank
bank=build()
def mix(ep,script=None):
    global rng
    rng=np.random.default_rng(7092+ep)
    suf='%02d'%ep
    if script is None:script=json.loads((work/(suf+'.json')).read_text('utf8'))
    n=script['n']*rate//24
    mix=np.zeros(n,'f')
    def put(s,x,gain):
        start=int(rate*s);stop=min(n,start+len(x))
        if stop>start:mix[start:stop]+=x[:stop-start]*gain
    gen=np.random.default_rng(ep*123)
    # Consistent low indoor sound instead of continuous suspense music.
    for start in range(0,n,rate*12):
        t=a(12.5)
        low=(.0023*tone(t,98+ep*.13)+.0009*tone(t,196+ep*.26))*(.74+.22*tone(t,.19))
        room=low+.031*hiss(t,90,620)+.003*hiss(t,650,7500)
        if ep<=3:room+=.007*hiss(t,900,5400)*(.64+.23*tone(t,.17))
        put(start/rate,room*np.clip(np.minimum(t,12.5-t)*2,0,1),1)
    for s,key,level in script['fx']:
        x=bank[key]
        if isinstance(x,list):x=x[gen.integers(len(x))]
        if key=='theme':
            # Same source comes through the earphones in fragments after screen time cuts.
            put(0+x.size/rate+s, x, .2)
            put(82, x,.18)
            stop=next(at for at,k,_ in script['fx'] if k=='headset')
            put(stop-len(x)/rate, x*np.minimum(1,(len(x)-np.arange(len(x)))/(.12*rate)),.42)
        if key in ('key','msg'):level*=gen.uniform(.76,1.06)
        put(s,x,level)
    # Story-specific sounds timed off the actual edit.
    for frame,typ,loc,text in script['cuts']:
        at=frame/24
        if typ not in ('write','wait'):continue
        if ep==2 and '才拿下来' in text:put(at-.6,bank['metal'],.42)
        if ep==4 and '喊你妈那句' in text:put(at,bank['click'],.6)
        if ep==8 and '打你家老占线' in text:
            tt=a(.30);beep=tone(tt,450)*.045*np.clip(np.minimum(tt,.30-tt)*30,0,1)
            put(at-.5,beep,.9);put(at+.17,beep,.9)
        if ep==10 and '录好了　头一下长' in text:put(at-.85,blend((0,bank['metal']),(.63,bank['pipe']),(.89,bank['pipe'])),.7)
        if ep==14 and '两道折' in text:put(at,bank['rustle'],.61)
    mix[:rate]*=np.linspace(0,1,rate,dtype='f')
    mix[-rate*3:]*=np.linspace(1,0,3*rate,dtype='f')
    # Gentle limiting keeps the evidence knocks louder than keypresses.
    mix=np.tanh(mix*2.05)*.98
    target=work/(suf+'.wav')
    wavfile.write(target,rate,(mix*32767).astype('<i2'))
    return target,script
def assemble(ep):
    return mux(ep,*mix(ep))
def mux(ep,wav,manifest):
    tag=f'{ep:02d}'
    title=book['episodes'][ep-1]['title']
    dest=out/f'{tag}-{title}.mp4';tmp=work/(tag+'-mux.mp4')
    subprocess.run([ff,'-v','error','-y','-i',str(work/(tag+'-v.mp4')),'-i',str(wav),'-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-ac','2','-movflags','+faststart','-metadata','title=查无此户 · '+tag+' '+title,'-metadata','comment=虚构故事，含AI生成的场景道具及配乐。',str(tmp)],check=True)
    for attempt in range(45):
        try:
            tmp.replace(dest)
            break
        except PermissionError:
            if attempt==44:raise
            time.sleep(1)
    print('finished',ep,dest.name,round(manifest['t'],3),dest.stat().st_size,flush=True)
if __name__=='__main__':
    todo=list(map(int,sys.argv[1:])) or list(range(1,15))
    deadline=time.time()+1800
    while todo and time.time()<deadline:
        for ep in todo[:]:
            if (work/f'{ep:02d}.json').is_file() and (work/f'{ep:02d}-v.mp4').is_file():
                assemble(ep);todo.remove(ep)
        if todo:time.sleep(3)
    if todo:raise SystemExit('Waiting for video: '+str(todo))
