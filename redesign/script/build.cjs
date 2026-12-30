// 从逐集源稿编出纯本地读本、排演计时清单及逐镜索引。
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict')
const read=f=>fs.readFileSync(path.join(__dirname,f),'utf8').replace(/^\uFEFF/,'').replace(/\r/g,'')
const save=(f,t)=>fs.writeFileSync(path.join(__dirname,f),t,'utf8')
const two=n=>String(n).padStart(2,'0')
const clock=t=>two(Math.floor(t/60))+':'+two(Math.floor(t%60))
const cast={遥:'阿遥',满:'小满',王:'小王办保险',罗:'罗姨',顾:'顾宁',周:'周末不睡',赵:'赵明诚',值:'交接值班',何:'老何',验:'现场核验组',许:'小川小姨',窗:'县服务窗'}
const mainCast='遥满王罗顾'
const eps=[], story=[], segments=[], proof=[], turns=[]
let segment, prevDate='',prevM=-1,lastWho
for (let file of fs.readdirSync(__dirname).filter(f=>/^\d\d\.md$/.test(f)).sort()){
 const lines=read(file).trim().split('\n')
 const ep={n:eps.length+1,from:story.length,sec:0,words:0,dialogue:0,messages:0,drafts:0,windows:0,places:[],start:segments.length+1,notes:[]}
 eps.push(ep)
 const die=(at,msg)=>{throw new Error(file+' 行'+at+' '+msg)}
 let scene,notes=[],pop=null,firstInScene=false,lastDraft=''
 for(const [num,raw] of lines.entries()){
  const ln=num+1,line=raw.trim()
  if(!line)continue
  if(line.startsWith('# ')){
   assert.equal(line.slice(2,4),two(ep.n));ep.title=line.slice(5);continue
  }
  if(line.startsWith('## ')){
   assert.equal(line.slice(3,5),two(segments.length+1))
   segment={n:segments.length+1,name:line.slice(6),ep:ep.n,index:story.length,local:story.length-ep.from+1,ln}
   segments.push(segment);scene=null;continue
  }
  if(line.startsWith('! ')){notes.push(line.slice(2));continue}
  if(line.startsWith('@')){
   const m=line.match(/^@(\d{4}) (\d{2})(\d{2}) (..)$/)
   if(!m)die(ln,'场次格式')
   const [,date,h,min,pair]=m, start=+h*60+ +min
   if(!mainCast.includes(pair[0])||pair[0]===pair[1]||!cast[pair[1]])die(ln,pair)
   if(date<prevDate||date===prevDate&&start<prevM||min>=60||h>=24)die(ln,'倒走')
   prevM=start;prevDate=date;firstInScene=true;pop=null;lastDraft=''
   const prior=turns.at(-1)
   const rows=(prior?.date===date&&prior?.start===start)?prior.rows:[]
   scene={date,start,pair,rows};if(!rows.length)turns.push(scene);if(!ep.places.includes(pair[0]))ep.places.push(pair[0]);continue
  }
  if(line==='-'){pop=null;continue}
  if(!scene)die(ln,'缺少场次')
  const frame={idx:story.length,ep:ep.n,local:story.length-ep.from+1,seg:segment.n,date:scene.date,pair:scene.pair,ln,entries:[],draft:'',sec:0,offset:ep.sec}
  if(notes.length)ep.notes.push([frame.local,notes.join(' ')]);notes=[]
  const size=str=>Array.from(str.replace(/\s/g,'')).length
  if(line[0]==='='){
   let [head,...rows]=line.substring(1).split('|'),cut=head.indexOf(' '),kind=head.slice(0,cut),title=head.slice(cut+1)
   if(!['文件','网页','扫描','搜索','照片','记录','记事','帖子','音乐'].includes(kind)||!title||!rows.length&&kind!=='照片')die(ln,head)
   pop={kind,title,rows}
   frame.open=true;ep.windows++
   const count=size(title+rows.join(''))
   ep.words+=count
   const remain=lines.slice(ln).find(s=>s.trim()&&!s.startsWith('!'))
   const persists=remain&&/^[遥满王罗顾周赵值何验许窗~]/.test(remain)
   const dataChars=size(rows.join(''))+Math.ceil(size(title)*.55)
   frame.sec=kind==='照片'||title.includes('接收完成')?5.8:
     title.includes('接收文件')?3.75:Math.min(persists?6.45:8.2,Math.max(3.5,1.25+dataChars/6.7))
   proof.push({...pop,ep:ep.n,local:frame.local,idx:frame.idx,seg:segment.n})
  }else{
   for(const part of line.split('|')){
    if(part[0]==='~'){
     frame.draft=part.slice(1)
     if(lastDraft!==frame.draft){ep.drafts++;frame.sec+=.95+size(frame.draft)/4.0}
     continue
    }
    if(!scene.pair.includes(part[0])||part[1]!==' '||!part.slice(2))die(ln,'检查发言人 '+part)
    const who=part[0],body=part.slice(2),count=size(body)
    const sec=(who===scene.pair[0]?1.1+count/3.75:1.2+count/5.9)
    frame.entries.push({who,body,sec});frame.sec+=sec;ep.words+=count;ep.dialogue+=count;ep.messages++
   }
  }
  if(firstInScene&&lastWho!==scene.pair&&!frame.open)frame.sec+=1.1
  lastWho=scene.pair;firstInScene=false;lastDraft=frame.draft
  if(pop)frame.pop=pop
  assert(frame.sec>0,'空镜 '+file+' '+ln)
  ep.sec+=frame.sec;story.push(frame);scene.rows.push(frame)
 }
 assert(!notes.length)
 ep.to=story.length-1;ep.end=segments.length;ep.count=ep.to-ep.from+1
 console.log(two(ep.n),ep.start,ep.end,ep.count,ep.messages,ep.dialogue,ep.words,clock(ep.sec))
}
assert.equal(segments.length,40)
for(const [i,scene] of turns.entries()){
 const next=turns[i+1]
 const cap=next?.date===scene.date?(next.start-scene.start)*60:3600
 let time=0
 const total=scene.rows.reduce((t,f)=>t+f.sec,0)
 const timing=cap>0?Math.min(1.28,(cap-1)/total):1
 for(let row of scene.rows){
  const fmt=t=>clock(scene.start+Math.floor(t*timing/60))+':'+two(Math.floor(t*timing)%60)
  const duration=row.entries.reduce((n,e)=>n+e.sec,0)
  time+=row.sec-duration
  for(let e of row.entries){time+=e.sec;e.time=fmt(time)}
  row.time=fmt(time)
 }
}
// 守住因果顺序，别把输入框里的话泄给另一个人。
assert.equal(eps.length,14)
assert.deepEqual([...new Set(story.map(f=>f.pair[0]))].sort(),[...mainCast].sort())
for(const f of story){
 if(f.idx){const last=story[f.idx-1];assert(last.date+last.time<=f.date+f.time,'时间倒退 '+f.idx)}
 assert(f.entries.every(e=>f.pair.includes(e.who)))
}
const messages=story.flatMap(f=>f.entries.map(e=>({...e,ep:f.ep,idx:f.idx,pair:f.pair})))
const msg=(ep,s)=>{let hit=messages.find(m=>m.ep===ep&&m.body.includes(s));assert(hit,ep+'缺少 '+s);return hit}
const card=(ep,s)=>{let hit=proof.find(p=>p.ep===ep&&[p.title,...p.rows].join(' ').includes(s));assert(hit,'缺资料 '+s);return hit}
function sequence(...points){for(let i=1;i<points.length;i++)assert(points[i].idx>points[i-1].idx,'检查顺序 '+JSON.stringify(points[i]))}
sequence(msg(1,'303没开'),card(1,'原分户'),msg(1,'没给没给'),msg(1,'门打不开'),card(1,'IMG_0417.JPG'),msg(1,'水壶往里'))
assert(msg(1,'借她电脑').time < msg(1,'303没开').time)
sequence(msg(1,'借她电脑'),msg(1,'我妈围裙兜里'),msg(1,'我妈比你妈先回来'))
sequence(msg(2,'有人说一人一联'),msg(2,'底下有个摆渡快照'),card(2,'摆渡快照 · 2008'))
sequence(card(3,'三月分户对联'),msg(3,'照三月的数试算'),card(3,'当月分摊异议'))
sequence(card(5,'仅301'),msg(5,'正式单得整层一起改'),msg(5,'勾回去才让点'),card(5,'08:14 已签发'))
sequence(msg(6,'开的语音先关了'),msg(6,'响一声电话'),msg(6,'我给王姨响一声'),msg(6,'你让她开油烟机'),msg(6,'关的时候手滑又按着了'))
assert.equal(msg(6,'你让她开油烟机').pair,'遥满')
sequence(card(13,'303 暂挂到 302'),card(13,'301 暂挂到 302'),msg(13,'那你们晚上呢'),card(13,'余项 0'))
sequence(card(14,'303 待回话'),card(14,'303 · 当事人确认'),msg(14,'我的名字跟你俩一样大了'),card(14,'303 已核'))
sequence(msg(2,'把壶盖翻过来'),msg(2,'里头黑了一块'),msg(2,'熬药糊的'))
const report=story.find(f=>f.ep===2&&f.draft.includes('值班室'))
assert.equal(report.pair,'满遥')
assert(!messages.some(m=>m.body===report.draft))
sequence(report,msg(2,'那三把是都交了'),msg(2,'让302点收齐'),card(2,'我没跟他说门'))
assert.equal(messages.filter(e=>e.body==='红胶布那把收到了，就一把').length,1)
assert(msg(3,'红胶布那把收到').time.startsWith('21:11'))
sequence(msg(3,'别敲咱那个'),msg(3,'红胶布那把收到'),card(3,'维17-6'),msg(5,'你先领'),card(5,'实收 3 把'),msg(8,'把我拿掉'),msg(9,'小川是谁'))
sequence(card(10,'西边管响'),card(10,'21:16'),card(11,'由本人指定303'),card(11,'内侧可应答'),card(11,'过时不候'),card(12,'背面收讫'))
sequence(card(13,'冻结'),msg(13,'齐了'),card(13,'余项 0'),msg(14,'写个歪的七'),msg(14,'两道折'),msg(14,'一个七'),msg(14,'我写的七'),msg(14,'你自己看一遍'),card(14,'11:47'),card(14,'未交一把'),card(14,'误列项勾销'),card(14,'20:51'),msg(14,'接到了'))
assert.equal(messages.at(-1).body,'接到了')
sequence(card(6,'家属问法.doc'),msg(11,'那套问法是我让值班室发的'),card(14,'停用乙2'),msg(14,'没删'))
sequence(msg(14,'两道折'),msg(14,'一个七'),card(14,'纸条.jpg'),msg(14,'我写的七'))
sequence(msg(5,'签发前我给你打电话'),msg(5,'好　我先出门'),card(5,'08:14 已签发'),msg(5,'电话都没响'),msg(11,'也没打啊'))
sequence(msg(9,'敲四下'),card(9,'西字第27号'),msg(10,'小川他小姨'),card(10,'新澜网'))
sequence(msg(13,'只办完一家的时候'),card(13,'10:47'),card(13,'余项 0'))
sequence(msg(14,'看我给她写什么'),msg(14,'写个歪的七'),card(14,'303 待回话'),msg(14,'我在'),msg(14,'回了　比'),card(14,'303 已核'),card(14,'11:47'))
const seconds=t=>t.split(':').reduce((s,x)=>s*60+Number(x),0)
const recSpan=seconds(msg(10,'你怎么又敲').time)-seconds(msg(10,'录音开了').time)
assert(recSpan>0&&recSpan<=23,'管边录音不能超过23秒')
for(const p of proof){
 if(p.title==='试算 · 只办完第一张')assert(story[p.idx].time>='10:47:00')
 if(p.title==='当月分摊异议 · 回拨')assert(story[p.idx].time>='21:04:00')
}
assert(proof.filter(p=>p.kind==='照片').every(p=>p.title==='IMG_0417.JPG'))
for(const e of eps)assert(e.sec>=300,'试读预排不足五分钟，重排 '+e.title)
const htmlData=JSON.stringify({episodes:eps.map(({title,sec,count,to,from})=>({title,sec,count,to,from})),frames:story,cast},(k,v)=>typeof v==='number'?Math.round(v*1000)/1000:v).replaceAll('<','\\u003c')
save('../全季无旁白试读.html',`<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>查无此户 · 全季无旁白试读</title>
<base href="./art/"><link rel="stylesheet" href="ui.css"><link rel="stylesheet" href="../script/read.css">
<div id="case">
<div id="top"><strong>查无此户</strong><span class="me" id="machine"></span><span id="desc"></span>
<select id="episode" aria-label="选择剧集"></select><label id="bareLabel"><input id="bare" type="checkbox">只看私聊</label></div>
<main></main>
<div id="controls"><button id="prev">上一屏</button><input type="range" id="position" min="1" value="1" aria-label="本集进度">
<span id="read"></span><span id="tip"></span><select id="speed" aria-label="试读速度"><option value=".75">0.75×</option><option selected value="1">1.0×</option><option value="1.25">1.25×</option><option value="1.5">1.5×</option><option value="2">2.0×</option></select><button id="play">自动</button><button id="next">下一屏</button></div>
</div><div id="big" role="button" tabindex="0" aria-label="收起资料" hidden></div>
<script>const u=new URL(location.href);u.hash='oo';history.replaceState(null,'',u)</script>
<script src="ui.js"></script>
<script>const {episodes,frames,cast}=${htmlData};</script><script src="../script/player.js"></script></html>`)
const link=(ep,n=1)=>'../全季无旁白试读.html?ep='+ep+'&p='+n
const sum=k=>eps.reduce((s,e)=>s+e[k],0)
const m=['# 《查无此户》全季对白与排演索引','','本页由 build.cjs 生成。修改同目录下 01.md 至 14.md 后重新构建。','',
'共 '+eps.length+' 集，'+segments.length+' 段，'+sum('messages')+' 条已发消息，'+sum('drafts')+' 条独立草稿，'+proof.length+' 次打开或更新资料。只统计新增字句。预排总长约 '+Math.round(sum('sec')/60)+' 分钟。','',
'|剧本|对应原段|试读|私聊条数|私聊字数|可见字数|预排时长|','|---|---|---|---:|---:|---:|---:|',
...eps.map(e=>'|['+two(e.n)+' '+e.title+']('+two(e.n)+'.md)|'+two(e.start)+(e.end===e.start?'':'–'+two(e.end))+'|['+e.count+' 屏]('+link(e.n)+')|'+e.messages+'|'+e.dialogue+'|'+e.words+'|'+clock(e.sec)+'|'),'',
'预排单条按本机 1.1 秒加每秒 3.75 字，对方 1.2 秒加每秒 5.9 字。资料单独阅读按字数和下一屏是否留窗计时，照片 5.8 秒。另计切换会话与未发草稿，隔夜或离机用跳切。实际时长见[成片核对](../out/成片核对.md)。','',
'**含剧透**　下列段号用于从旧分镜定位新场次，内容以新剧本为准。','',
'|段|集与屏|开场时间|主机|','|---|---|---|---|',
...segments.map(g=>{const f=story[g.index];return '|'+two(g.n)+' '+g.name+'|['+two(f.ep)+' · '+two(f.local)+']('+link(f.ep,f.local)+')|'+f.date+' '+f.time+(f.idx===0?'（昨晚的消息）':'')+'|'+cast[f.pair[0]]+'|'}),'',
'## 逐集排演清单','','每行对应一次翻屏。预排位置从本集零时起算。页面展示左端是辅助窗，空白时仅看对话。具体台词在对应源稿行。']
for(const e of eps){
 m.push('','### '+two(e.n)+' '+e.title,'','|屏|预排|主机与对象|辅助窗|源稿行|','|---|---|---|---|---|')
 for(const f of story.slice(e.from,e.to+1))m.push('|['+f.local+']('+link(f.ep,f.local)+')|'+clock(f.offset)+'|'+[...f.pair].map(k=>cast[k]).join(' → ')+'|'+(f.open?f.pop.kind+' · '+f.pop.title:f.pop?'沿用':'')+'|'+f.ln+'|')
}
save('README.md',m.join('\n')+'\n')

// 整季横读本。制作提示只放在此稿，绝不写入试读数据。
const d=['# 查无此户 · 全季聊天剧本','','2009 年春，松岚县二号楼。陆遥想把一把备用钥匙还给隔壁的陈满。走到隔壁，她找不到插钥匙的地方。','',
'每组标题先写当下的电脑，再写私聊对象。正常署名是已发消息，斜体是未发的输入框。引文是屏上可读的原字。方括号内的场面调度给制作组看。剧情推进不需要朗读调度。','',
'本文件从 [逐集源稿](script/README.md) 生成。按每屏前的编号可以进入本地排演。下方含完整结局。']
for(const ep of eps) {
 d.push('','## 第 '+two(ep.n)+' 集　'+ep.title,'','[从本集第一屏试读](全季无旁白试读.html?ep='+ep.n+')　·　[编辑源稿](script/'+two(ep.n)+'.md)')
 let prev=null
 for(const f of story.slice(ep.from,ep.to+1)){
  const [me,other]=f.pair
  if(!prev||prev.pair!==f.pair||prev.date!==f.date||prev.seg!==f.seg||parseInt(f.time.slice(0,2))*60+parseInt(f.time.slice(3,5))-parseInt(prev.time.slice(0,2))*60-parseInt(prev.time.slice(3,5))>=3){
   d.push('','### '+Number(f.date.slice(0,2))+' 月 '+Number(f.date.slice(2))+' 日 '+f.time.slice(0,5)+'　'+cast[me]+'的电脑 · '+cast[other]+(f.date==='0416'?'　昨晚的记录':'')) 
  }
  const cue=ep.notes.find(r=>r[0]===f.local)
  if(cue)d.push('','〔'+cue[1]+'〕')
  const tick='['+two(f.local)+'](全季无旁白试读.html?ep='+f.ep+'&p='+f.local+')'
  const lines=f.entries.map(e=>'**'+cast[e.who]+'**　'+e.body)
  if(f.draft)lines.push('*输入框　'+f.draft+'*')
  if(f.open){
   const p=f.pop
   d.push('','> '+tick+'　**'+p.kind+' · '+p.title+'**',...p.rows.map(r=>'> '+r+'<br>'))
   if(p.kind==='照片')d.push('','![王姐拍的楼道](movie/media/hall.png)')
   if(p.title.includes('接收完成'))d.push('','![手心里的钥匙](movie/media/key.png)')
  }else d.push('',tick+'　'+lines.join('<br>\n'))
  prev=f
 }
}
save('../全季聊天剧本.md',d.join('\n')+'\n')
