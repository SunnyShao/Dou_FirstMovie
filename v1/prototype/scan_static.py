import json,sys,os
from PIL import Image, ImageChops, ImageStat
d='out/scan'; m=json.load(open(d+'/meta.json')); st=m['step']
prev=None; diffs=[]
for i in range(m['n']):
    im=Image.open(f'{d}/{i:05d}.png').convert('L')
    # 遮掉右下时钟与迅点进度，它们的变化不算"有事发生"
    w,h=im.size
    im.paste(0,(int(w*0.80),int(h*0.955),w,h)); im.paste(0,(int(w*0.62),int(h*0.06),w,int(h*0.13)))
    if prev is not None:
        df=ImageChops.difference(im,prev); bb=df.point(lambda v:255 if v>10 else 0).getbbox()
        diffs.append(0 if bb is None else (bb[2]-bb[0])*(bb[3]-bb[1]))
    else: diffs.append(1)
    prev=im
json.dump(diffs,open(d+'/diffs.json','w'))
# 静止段：连续 diff==0
runs=[]; a=None
for i,v in enumerate(diffs):
    if v==0 and a is None: a=i
    if v!=0 and a is not None: runs.append((a,i)); a=None
if a is not None: runs.append((a,len(diffs)))
tot=0
for a,b in runs:
    L=(b-a)*st
    if L>=float(sys.argv[1] if len(sys.argv)>1 else 0.8):
        tot+=L; print(f'{(a-1)*st:7.1f} -> {(b-1)*st:7.1f}   static {L:4.1f}s')
print('total static >=thr:',round(tot,1))
