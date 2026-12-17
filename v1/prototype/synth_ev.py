# 事件音轨：把 snd.json 里的事件合成成一条 mono PCM，交给 ffmpeg 与底噪混合
import json, math, random, struct, wave, array
SR=44100
d=json.load(open('snd.json',encoding='utf-8'))
END=d['end']; N=int(END*SR)
buf=array.array('f',bytes(4*N))
random.seed(7)

def put(i,v):
    if 0<=i<N: buf[i]+=v

def env(i0,n,a,dcy):
    out=[]
    for k in range(n):
        t=k/SR
        g=1.0
        if t<a: g=t/a
        g*=math.exp(-t/max(1e-4,dcy))
        out.append(g)
    return out

def tone(t0,f,dur,vol,dcy=None,kind='sine'):
    i0=int(t0*SR); n=int(dur*SR); g=env(i0,n,0.004,dcy or dur*0.6)
    ph=0.0
    for k in range(n):
        ph+=2*math.pi*f/SR
        s=math.sin(ph)
        if kind=='square': s=0.7 if s>0 else -0.7
        put(i0+k,s*g[k]*vol)

def noise(t0,dur,vol,cut,dcy=None,seed=1):
    rnd=random.Random(seed); i0=int(t0*SR); n=int(dur*SR); g=env(i0,n,0.002,dcy or dur*0.5)
    lp=0.0; a=min(1.0,2*math.pi*cut/SR)
    for k in range(n):
        lp+=(rnd.uniform(-1,1)-lp)*a
        put(i0+k,lp*g[k]*vol)

def msg(t0):
    tone(t0,1318,0.075,0.10,0.05,'square')
    tone(t0+0.085,1760,0.085,0.085,0.055,'square')

def click(t0): noise(t0,0.03,0.16,4200,0.012,seed=int(t0*100))
def leave(t0):
    noise(t0,0.45,0.30,300,0.35,seed=int(t0*7))
    noise(t0+0.95,0.16,0.16,900,0.07,seed=int(t0*11))
def thud(t0):
    tone(t0,46,1.5,0.34,0.55)
    noise(t0,0.5,0.14,180,0.25,seed=int(t0*13))
def knock(t0,long=False):
    noise(t0,0.34 if long else 0.15,0.85 if long else 0.62,long and 380 or 620,long and 0.10 or 0.06,seed=int(t0*17))
    tone(t0,92 if long else 118,0.30 if long else 0.12,0.22 if long else 0.15,long and 0.10 or 0.05)

for t,k in d['snd']:
    if k=='msg': msg(t)
    elif k=='click': click(t)
    elif k=='leave': leave(t)
    elif k=='thud': thud(t)
    elif k=='knock':
        knock(t,False); knock(t+0.34,False); knock(t+1.25,True)

# 归一 + 淡入淡出
peak=max(1e-6,max(abs(v) for v in buf))
g=0.72/peak
for i in range(N):
    t=i/SR; f=1.0
    if t<0.8: f=t/0.8
    if t>END-4.0: f=max(0.0,(END-t)/4.0)
    buf[i]*=g*f
w=wave.open('ev.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(struct.pack('<%dh'%N,*[int(max(-1,min(1,v))*32000) for v in buf])); w.close()
print('ev.wav',round(N/SR,1),'s peak',round(peak,3))
