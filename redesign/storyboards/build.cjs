// 从唯一的分镜文本生成离线审读本和索引，不读取第一版或联网。
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8').replace(/\r/g,'')
const write=(name,s)=>fs.writeFileSync(path.join(__dirname,name),s.trim()+'\n')
const pad=i=>String(i).padStart(2,'0')
const titles=read('../02-四十集推演.md').split('\n').filter(l=>/^\|\d\d /.test(l)).map(l=>l.split('|')[1].split(' · ')[0])
const paths=fs.readdirSync(__dirname).filter(x=>/^\d\d-.*\.md$/.test(x)).sort()
const list=paths.map((file,i)=>{
 const source=read(file),id=pad(i+1),title=source.split('\n')[0].slice(2)
 assert.equal(title,titles[i]);assert.equal(file,title.replace(' ','-')+'.md')
 const [time,person]=source.split('\n')[2].split('　')
 const rows=source.split('\n').filter(x=>/^\|\d\d-/.test(x)).map((x,k)=>{
  const row=x.slice(1,-1).split('|')
  assert.equal(row.length,4,x);assert(!/[〔〕]/.test(row[3].replace(/〔[^〔〕]+〕/g,'')),x);assert.equal(row[0],id+'-'+pad(k+1));assert(row.every(x=>x.trim()))
  return row
 })
 assert(rows.length>=9);assert(person.endsWith('的电脑'))
 const [ask,rule]=source.split('\n').filter(x=>x.startsWith('**')).map(x=>x.split('　')[1])
 const stops=source.split('\n').filter(x=>x.startsWith('**试读停点**')).map(x=>{
  const parts=x.split('　'),[,shot,question,check]=parts
  assert.equal(parts.length,4,x)
  const idx=rows.findIndex(r=>r[0]===shot)
  assert(idx>=0&&question&&check,x)
  return {idx,question,check}
 })
 assert(stops.length&&stops.every((s,i)=>!i||s.idx>stops[i-1].idx),file)
 assert(ask&&rule);return {id,title,file,time,who:person.replace('的电脑',''),ask,rule,rows,stops}
})
assert.equal(list.length,40)
const arcs=['01 一把钥匙','07 一天之差','12 谁替谁领','17 两道求救','22 少了一行','29 谁签了字','36 各自回家']
const tracks={
 '红胶布与三把钥匙':'01-03 01-06 03-07 06-07 12-06 12-09 34-04 34-10 35-04 35-06 35-07 35-09 39-11 40-03',
 '七元与三扇门':'01-09 04-09 05-09 09-11 10-06 12-02 12-08 13-07 21-08 22-04 36-08 37-10 38-06 39-07',
 '听见的究竟是谁':'01-05 05-08 06-01 07-04 07-10 08-06 18-08 19-04 26-08 27-05 27-06 36-07 38-09 39-01 40-10',
 '赵明诚与216':'01-06 02-13 03-10 11-09 12-06 15-08 16-04 30-02 31-06 31-08 32-03 32-10 33-04 34-05 35-09 40-08',
 '304的三个人':'05-11 18-10 19-04 22-10 23-07 24-07 25-07 26-04 27-10 28-07 29-05 30-06 36-10 37-06 40-06',
 '王姐与儿子':'01-14 07-08 08-02 10-04 11-07 12-07 13-10 14-06 14-08 21-04 26-06 29-02 33-05',
 '满的联络与自救':'02-09 06-07 13-04 18-02 21-07 22-07 23-04 24-01 25-03 26-07 27-01 28-01 29-02 30-01 31-04 32-01 33-08 34-01 35-10 36-06 37-05 38-02 39-05 40-03',
 '追查领取期限':'11-04 11-05 11-06 11-09 12-04 15-07 20-03 32-10 33-01 33-02 33-03 33-04 33-05',
 '三次递纸':'17-07 18-04 22-06 22-08 22-09 22-10 23-01 23-04 23-07 23-09 29-07 37-02 38-08 39-01 39-03 39-04 39-05 39-09',
 '谁在等回话':'01-05 06-04 06-05 12-05 18-02 18-09 19-10 20-06 27-10 28-07 28-08 28-09 29-01 32-05 38-10 39-06 40-08 40-10 40-11',
 '救满为什么要查旧案':'13-08 15-05 21-06 22-03 22-06 23-07 24-07 24-08 25-07 28-03 28-07 28-10 29-05 30-02 30-08 35-08 35-09 35-10 36-04 36-07 36-08 38-06 39-07',
 '试读停点':list.flatMap(e=>e.stops.map(s=>e.rows[s.idx][0])).join(' '),
 '每集最后一镜':list.map(e=>e.rows.at(-1)[0]).join(' ')
}
const shots=list.flatMap(e=>e.rows)
for(const route of Object.values(tracks))for(const id of route.split(' '))assert(shots.some(r=>r[0]===id),id)
const groups=read('../05-全季校核.md').split('\n').map(l=>/^\| (\d\d(?:-\d\d)?) \|/.exec(l)?.[1]).filter(Boolean)
assert.deepEqual(groups.flatMap(label=>{
 const [a,b=a]=label.split('-').map(Number)
 return Array.from({length:b-a+1},(_,i)=>pad(a+i))
}),list.map(e=>e.id),'合读顺序应覆盖所有分镜且无重复')
let index='# 第二版全季分镜\n\n[全季故事 · 十章连读](../全季分镜审读.html#story)　[从第一集分段试读](../全季分镜审读.html#trial-01)　[打开离线审读本](../全季分镜审读.html)　[通读前先看连续性约定](../05-全季校核.md)　[回到第二版](../README.md)\n\n全季精修第二轮，含 '+list.length+' 份分镜，'+shots.length+' 组，'+list.flatMap(e=>e.stops).length+' 个试读停点。每集的试读问题和核对要点供主创使用，不进入正片。表头时刻为剧内时间。行内按从左至右、从上至下逐个动作表演。每个镜组包含多个鼠标、键盘、读屏或离机动作。末组留给 20 至 40 秒的结尾变化，读完即切，合并时去掉中间切黑。对白引号内为拟上屏原句，口述或座机另标。人名简写只供制作组使用。\n\n'
for (const ep of list){
 const arc=arcs.find(a=>a.startsWith(ep.id))
 if(arc)index+='\n## '+arc.slice(3)+'\n\n|分镜|电脑|剧内时间|镜组|这一集先问什么|\n|---|---|---|---|---|\n'
 index+='|['+ep.title+']('+ep.file+')|'+ep.who+'|'+ep.time+'|'+ep.rows.length+'|'+ep.ask+'|\n'
}
index+='\n## 反向读法\n\n按镜号在审读本中跳转。先用「每集最后一镜」看问题是否越来越具体，再逐条看每份证据何时出现、谁能拿到。\n\n'
for(const [key,ids] of Object.entries(tracks))index+='- **'+key+'**　'+ids.split(' ').map(x=>'['+x+'](../全季分镜审读.html#'+x+')').join(' → ')+'\n'
index+='\n## 排片实验\n\n参照[合读接法和必留镜头](../05-全季校核.md)先逐份计读。低于五分钟时，优先试相邻合读，以下只给剪辑候选，不能据此认定已经达到五分钟。单独达到时保留原切点。\n\n'+groups.join('　')+'\n\n编辑全季故事、逐集总纲、校核或分镜源稿后，运行 node redesign/storyboards/build.cjs 更新目录和审读本。脚本校验全季标题、文件、列数、镜号和路径。\n'
write('README.md',index)
const manuscript=read('../01-全季设计.md')
const storyText=manuscript.split('## 全季故事\n')[1].split('\n---\n')[0].trim()
const firstShots=['01','02','07','13','17','22','28','29','36','40']
const chapters=storyText.split(/^### /m).slice(1).map((section,i)=>{
 const [title,...body]=section.trim().split(/\n\n+/)
 assert(title&&body.length&&firstShots[i])
 return {title,body,first:firstShots[i]}
})
assert.equal(chapters.length,firstShots.length)
assert.equal(chapters.at(-1).body.at(-1),'> 接到了')
const data=JSON.stringify({list,arcs,tracks,chapters}).replaceAll('<','\\u003c')
write('../全季分镜审读.html',read('reader.template').replace('/*DATA*/',()=>data))
console.log(list.length+' 份分镜 / '+shots.length+' 镜组 / '+list.flatMap(e=>e.stops).length+' 处试读 / '+Object.keys(tracks).length+' 条线索')
