'use strict'
;(()=>{
const $=s=>document.querySelector(s), text=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;')
const dialog=$('.private'),log=$('.private .log'),draft=$('.draft'),tray=$('.tray').innerHTML
const slip=document.createElement('section');slip.className='slip';main.appendChild(slip)
const epMenu=$('#episode'),progress=$('#position'),bare=$('#bare'),speed=$('#speed'),big=$('#big')
const z=n=>String(n).padStart(2,'0'), asTime=t=>z(Math.floor(t/60))+':'+z(Math.floor(t%60))
const actors={遥:'陆遥',满:'陈满',王:'王姐',罗:'罗玉芬',顾:'顾宁'}
const sign={遥:'慢慢来。',满:'下雨了。。。',王:'有事请留言',罗:'抄表请报门号',顾:'修电脑请先说哪里坏了',周:'玩两盘就睡',值:'二号楼　轮值',赵:'厂后勤　216'}
const folders={遥:'三月票据',满:'我的录音',王:'保单',罗:'三月留根',顾:'维修记录'}
const photos={遥:'pear',满:'rain'}
const avatar=k=>photos[k]?face(photos[k]):'<i class="face plain p'+k+'">'+(k==='周'?'♠':k)+'</i>'
const titles={扫描:'图片查看器',网页:'网窗',照片:'图片查看器',帖子:'网窗',搜索:'网窗',记事:'记事本',文件:'我的电脑',记录:'OO2009',音乐:'轻听'}
const skins={扫描:'scanned',网页:'sheetpage',帖子:'archive',搜索:'searchres',记事:'notes',文件:'local',记录:'record',音乐:'trackinfo'}
const appIcons={扫描:'pic',照片:'pic',网页:'web',帖子:'web',搜索:'web',记事:'paper',文件:'folder',记录:'oo',音乐:'play'}
const historyByPair=new Map()
for(const f of frames){
 const id=[...f.pair].sort().join('')
 if(!historyByPair.has(id))historyByPair.set(id,[])
 const h=historyByPair.get(id)
 f.recent=h.slice(-22)
 for(const m of f.entries){m.date=f.date;h.push(m)}
}
for(let i=1;i<=episodes.length;i++)epMenu.add(new Option(z(i)+'　'+episodes[i-1].title,i))
let at=0,playing=false,timer=0,revealed=0
function showPop(p){
 main.classList.toggle('hasSlip',!!p)
 if(!p){slip.replaceChildren();return}
 const {kind,title,rows}=p, label=text(title),isPic=kind==='照片'||title.includes('接收完成'),isSearch=kind==='搜索'&&!title.includes('快照')
 const photo=kind==='照片'?'<img src="../movie/media/hall.png" alt="王姐从301门口拍下的楼道">':'<img src="../movie/media/key.png" alt="手心里的钥匙">'
 const tool=titles[kind]==='网窗'?'后退　前进　刷新　│　网窗　　收藏夹　　工具':kind==='记录'?'消息记录　　查找　　导出　　日期':kind==='记事'?'文件(F)　编辑(E)　格式(O)　查看(V)　帮助(H)':'文件　　编辑　　查看　　工具　　帮助'
 const details=rows.map((v,i)=>{
  if(v==='收讫　③ 左半印'||v==='收讫　③ 合印'){
   const full=v.endsWith('合印')
   return '<div class="billpair '+(full?'joined':'half')+'" aria-label="'+v+'"><div class="billstub">甲　302</div><div class="seal">③</div>'+(full?'<div class="billstub">乙　303</div>':'')+'</div>'
  }
  if(i===0&&isSearch)return '<div class="r searchbar">'+icon('boat',34)+'<b>摆渡</b><span>'+text(v)+'</span></div>'
  const style=(kind==='网页'&&i===0||kind==='帖子'&&i===0?' rowtitle':'')+(v.includes('查无此户')&&kind==='网页'?' hit':'')
  return '<div class="r'+style+'">'+text(v).replaceAll('回查（划去）','<del>回查</del>').replace('●　　绿铅笔','<span style="color:#259644">●</span>')+'</div>'
 }).join('')
 const payload=isPic?photo+'<div class="caption">　◀　　▶　　　－　　＋　　　　适合窗口</div>':'<div class="toolrow">'+tool+'</div><div class="paper '+skins[kind]+(title.includes('快照')?' snapshot':'')+'">'+details+'</div>'
 slip.innerHTML='<div class="cap"><b>×</b>'+label+'　-　'+titles[kind]+'</div><div class="doc" role="button" tabindex="0" aria-label="放大资料">'+payload+'</div>'
 const enlarge=()=>{
  pause()
  big.innerHTML=isPic?photo:'<article class="paper"><b>'+label+'</b>'+rows.map(text).join('<br>')+'</article>'
  big.hidden=false;big.focus()
 }
 $('.doc').onclick=enlarge
 $('.doc').onkeydown=e=>{if(e.key==='Enter'){e.preventDefault();enlarge()}}
}
function render(index,n=Infinity){
 at=Math.max(0,Math.min(frames.length-1,index))
 const f=frames[at],ep=episodes[f.ep-1], [me,other]=f.pair,p=bare.checked?null:f.pop
 revealed=Math.min(n,f.entries.length)
 big.hidden=true
 showPop(p)
 const sent=f.entries.slice(0,revealed)
 const stamp=sent.at(-1)?.time||f.time
 const old=f.date==='0416'
 const desk=$('aside'),files=[['folder',folders[me]]]
 if(me==='遥'&&f.seg>=2)files.push(['pic','IMG_0417.JPG'])
 if(me==='遥'&&(f.seg>3||f.seg===3&&f.offset>=frames.find(r=>r.pop?.title==='问罗姨.txt').offset))files.push(['paper','问罗姨.txt'])
 if(me==='满'&&f.seg>=19)files.push(['paper','今晚轮班.txt'])
 if(me==='罗'&&f.seg>=15)files.push(['folder','017'])
 if(me==='王'&&f.seg>=14)files.push(['paper','家属问法.doc'])
 while(desk.children.length>8)desk.lastChild.remove()
 files.forEach(([k,label],i)=>desk.insertAdjacentHTML('beforeend','<div style="grid-area:'+(i+1)+' / 2">'+icon(k,35)+label+'</div>'))
 $('header').innerHTML=avatar(other)+'<div><strong>'+cast[other]+'</strong>　'+icon('star',12)+'<br><span class="sign">'+(sign[other]||'我在线上')+'</span></div>'
 $('.portraits .face').outerHTML=avatar(other)
 $('.profile .face').outerHTML=avatar(me)
 $('.profile div').innerHTML='<b>●</b> ▾　'+cast[me]+'　[在线]<br>　'+(sign[me]||'')
 $('.friend.f0').innerHTML=avatar(other)+'<div>'+cast[other]+'<br><span>'+(sign[other]||'')+'</span></div>'
 let last=''
 log.innerHTML=[...f.recent,...sent].map(m=>{
   let day=last===m.date?'':'<div class="date">2009-'+m.date.slice(0,2)+'-'+m.date.slice(2)+'</div>'
   last=m.date
   return day+'<div class="msg"><span class="'+(m.who===me?'mine':'')+'">'+cast[m.who]+'　'+m.time+'</span><div>'+text(m.body)+'</div></div>'
 }).join('')
 draft.textContent=revealed===f.entries.length||f.draft===frames[at-1]?.draft?f.draft:''
 draft.appendChild(document.createElement('i'))
 log.scrollTop=log.scrollHeight
 const t=old?'20:15':stamp.slice(0,5),music=(f.ep===1&&t<'20:21')||f.date==='0516'
 const app=p?task(appIcons[p.kind],text(p.title),true):''
 const musicTab=music&&p?.kind!=='音乐'?task('play','轻听 - '+(f.ep===1&&t>'20:18'?'晚班车':'靠窗的位置'),false):''
 $('footer').innerHTML='<b>开始</b>'+musicTab+task('oo',cast[other],!p)+app+'<div class="tray">'+tray.replace(/20:\d\d/,t)+'</div>'
 $('#machine').textContent=actors[me]+'的电脑'
 $('#desc').textContent=(old?'04.17':f.date.slice(0,2)+'.'+f.date.slice(2))+'　'+t+'　·　无旁白试读'
 epMenu.value=f.ep;progress.max=ep.count;progress.value=f.local
 $('#read').textContent=f.local+'/'+ep.count
 $('#tip').textContent=asTime(f.offset)+' / '+asTime(ep.sec)
 $('#prev').disabled=at===0
 $('#next').textContent=at===frames.length-1?'回开头':at===ep.to?'下一集':'下一屏'
 const loc=new URL(location.href);loc.hash='oo';loc.searchParams.set('ep',f.ep);loc.searchParams.set('p',f.local)
 history.replaceState(null,'',loc)
}
function jump(dir){
 let j=at+dir
 if(bare.checked)while(frames[j]?.open)j+=dir
 return j>=frames.length?0:Math.max(j,0)
}
function pause(){clearTimeout(timer);playing=false;$('#play').textContent='自动'}
function schedule(){
 clearTimeout(timer)
 if(!playing)return
 const f=frames[at],pending=revealed<f.entries.length
 const seconds=f.entries.length===0?f.sec:(f.entries[revealed-1]?.sec||1)+(pending?0:f.sec-f.entries.reduce((a,e)=>a+e.sec,0))
 timer=setTimeout(()=>{
  if(pending)render(at,revealed+1)
  else if(at===episodes[f.ep-1].to)return pause()
  else render(jump(1),1)
  schedule()
 },Math.max(700,1000*seconds/Number(speed.value)))
}
function play(){if(playing){pause();return}playing=true;$('#play').textContent='暂停';schedule()}
function step(dir){pause();render(jump(dir))}
$('#next').onclick=()=>step(1);$('#prev').onclick=()=>step(-1)
$('#play').onclick=play;speed.onchange=()=>{speed.blur();schedule()}
bare.onchange=()=>{pause();render(at)}
epMenu.onchange=()=>{pause();render(episodes[epMenu.value-1].from);epMenu.blur()}
progress.oninput=()=>{pause();render(episodes[epMenu.value-1].from+Number(progress.value)-1)}
big.onclick=()=>big.hidden=true
addEventListener('keydown',e=>{
 if(!big.hidden){if(['Escape',' ','Enter'].includes(e.key)){e.preventDefault();big.hidden=true};return}
 if(e.target.tagName==='SELECT'||e.target===bare&&e.key===' ')return
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'||e.key===' '){e.preventDefault();step(e.key==='ArrowLeft'?-1:1)}
 if(e.key==='p'||e.key==='P')play()
})
addEventListener('resize',()=>log.scrollTop=log.scrollHeight)
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
const q=new URLSearchParams(location.search),current=episodes[Number(q.get('ep'))-1]||episodes[0]
render(current.from+Math.min(current.count,Math.max(1,parseInt(q.get('p'))||1))-1)
window.rehearsal={render,frames,episodes,step,position:()=>at}
})()
