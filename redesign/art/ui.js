const main=document.querySelector('main')
const mode=location.hash.slice(1)||'desktop', ime=mode==='ime', scene=ime?'oo':mode
onhashchange=()=>location.reload()
const glyph={
paper:'<path fill="white" d="M5 1H21L27 7V30H5Z"/><path stroke="#437093" d="M8 9H22M8 13H22M8 17H22M8 21H22"/><path fill="#f3b92e" d="M10 27L27 9L30 12L13 29L9 30Z"/>',
sound:'<path fill="#fff" d="M3 12H9L16 5V27L9 20H3Z"/><path fill="none" stroke="white" stroke-width="2" d="M19 11Q24 16 19 21M22 7Q31 16 22 25M25 4Q36 16 25 28"/>',
folder:'<path fill="#fca62b" d="M2 26V6H13L16 9H29V26Z"/><path fill="white" d="M5 10H28V23H5Z"/><path fill="url(#gold)" d="M2 27L5 13H31L28 27Z"/>',
pc:'<path fill="#b8cbd6" d="M11 28L14 21H18L21 28Z"/><rect x="2" y="3" width="28" height="21" rx="1" fill="#465768"/><path fill="url(#sky)" d="M4 5H28V21H4Z"/><path d="M7 28H25" stroke-width="2"/>',
bin:'<path fill="#defaff" fill-opacity=".8" d="M5 5Q16 1 27 5L24 28Q16 32 8 28Z"/><ellipse cx="16" cy="6" rx="11" ry="3" fill="#96bbd0"/><path fill="#238fde" d="M10 21L13 15L15 18L14 20H20L18 17L16 18L16 12L22 14L20 15L23 21L21 24H12Z"/>',
web:'<circle cx="16" cy="16" r="14" fill="url(#sky)"/><path stroke="white" fill="none" d="M3 12H29M3 20H29M16 2Q1 16 16 30Q31 16 16 2V30"/><path fill="#ffb926" d="M1 24L31 6L20 25L17 17Z"/>',
oo:'<path fill="url(#sky)" d="M4 23C-11 -4 40 -6 28 22Q23 29 13 27L5 31L7 25Z"/><g fill="white"><ellipse cx="11" cy="15" rx="5" ry="7"/><ellipse cx="22" cy="15" rx="5" ry="7"/></g><path stroke="#105083" stroke-width="3" d="M12 13V18M21 13V18"/>',
play:'<circle cx="16" cy="16" r="14" fill="url(#sky)"/><circle cx="16" cy="16" r="11" fill="url(#gold)"/><path fill="white" d="M12 8L24 16L12 24Z"/>',
mail:'<rect x="2" y="6" width="28" height="20" fill="#ecf9ff"/><path fill="#b3dcfa" d="M2 26L16 12L30 26ZM2 6L16 18L30 6Z"/>',
note:'<path fill="url(#gold)" d="M3 4H29V22L21 29H3Z"/><path fill="white" d="M21 29V22H29Z"/><path d="M7 10H23M7 14H23M7 18H17"/>',
find:'<path stroke-width="6" d="M4 29L15 18"/><circle cx="20" cy="12" r="10" fill="url(#sky)" stroke-width="3"/>',
star:'<path fill="url(#gold)" d="M16 1L20 11L31 12L23 19L25 30L16 24L6 30L9 19L1 12L12 11Z"/>',
pic:'<path fill="white" d="M2 4H30V28H2Z"/><path fill="url(#sky)" d="M5 7H27V25H5Z"/><path fill="#8cd438" d="M5 25L12 13L18 19L23 15L27 25Z"/>',
person:'<path fill="url(#sky)" d="M3 29Q3 15 16 15T29 29Z"/><circle fill="url(#gold)" cx="16" cy="10" r="8"/>',
smile:'<circle cx="16" cy="16" r="14" fill="url(#gold)"/><path fill="none" stroke="#803604" stroke-width="2" d="M11 9V14M21 9V14M8 18Q16 30 24 18"/>',
video:'<path fill="url(#gold)" d="M6 29L12 19H20L26 29Z"/><circle cx="16" cy="13" r="12" fill="#e7f3ff"/><circle cx="16" cy="13" r="8" fill="url(#sky)"/><circle cx="16" cy="13" r="4" fill="#143855"/>',
mic:'<path stroke="#447397" stroke-width="5" d="M4 29L20 11"/><circle cx="21" cy="10" r="9" fill="url(#sky)"/>',
home:'<path fill="#fff5dd" d="M6 12H26V28H6Z"/><path fill="#f88136" d="M1 15L16 2L31 15H25L16 8L7 15Z"/><path fill="#5999c6" d="M13 18H19V28H13Z"/>',
calc:'<rect x="5" y="1" width="22" height="30" rx="2" fill="#b9d4eb"/><path fill="white" d="M8 4H24V11H8Z"/><path stroke-dasharray="4 2" stroke-width="3" stroke="#345c77" d="M8 15H24M8 20H24M8 25H24"/>',
cut:'<path stroke="#acb1be" stroke-width="3" d="M2 2L20 22M30 2L12 22"/><g fill="none" stroke="#ca4233" stroke-width="3"><circle cx="9" cy="24" r="5"/><circle cx="23" cy="24" r="5"/></g>',
boat:'<g stroke="none"><path fill="#00766d" d="M16 1L4 21H16ZM0 22Q16 26 32 19Q22 36 0 22"/><path fill="#e68523" d="M18 5L28 18L18 20Z"/></g>'
}
const icon=(key,n=16)=>'<svg width="'+n+'" height="'+n+'" viewBox="0 0 32 32" stroke="#245075" stroke-width=".7" class="icon">'+glyph[key]+'</svg>'
const faces=['','','pear','rain']
const face=n=>'<i class="face '+faces[n]+'"></i>'
const buttons='<div class="controls"><b>–</b><b>□</b><b>×</b></div>'
main.innerHTML='<svg style="position:absolute;width:0;height:0"><defs><linearGradient id="sky" x2=".25" y2="1"><stop stop-color="white"/><stop offset=".4" stop-color="#46d6fa"/><stop offset="1" stop-color="#0054ba"/></linearGradient><linearGradient id="gold" x2=".25" y2="1"><stop stop-color="#fffedf"/><stop offset=".45" stop-color="#ffdc46"/><stop offset="1" stop-color="#e87c09"/></linearGradient></defs></svg>'+

'<aside></aside>'
const apps=[['folder','我的文档'],['pc','我的电脑'],['web','网上邻居'],['bin','回收站'],['oo','OO2009',1],['web','网窗浏览器',1],['play','轻听音乐',1],['game','同桌棋牌',1],['folder','三月票据']]
glyph.game='<g transform="rotate(-17 15 16)"><rect x="3" y="3" width="16" height="24" rx="2" fill="#eff9ff"/><path fill="#161b29" d="M11 6L6 14H15Z"/></g><g transform="rotate(15 19 19)"><rect x="12" y="5" width="16" height="24" rx="2" fill="white"/><path fill="#d82323" d="M20 23Q8 9 20 13Q32 9 20 23" stroke="none"/></g>'
if(scene=='notes'||scene=='web')apps.push(['pic','IMG_0417.JPG'],['paper','问罗姨.txt'])
main.querySelector('aside').innerHTML=apps.map(([k,s,link],i)=>'<div class="'+(link?'shortcut':'')+'" style="grid-area:'+(i<8?i+1:1+i-8)+' / '+(i<8?1:2)+'">'+icon(k,35)+s+'</div>').join('')
const audio=scene=='music'||scene=='oo'
const time=['desktop','music','menu'].includes(scene)?'15':scene=='notes'?'39':scene=='web'?'48':'16'

const mark=''
const task=(k,t,active)=>'<span class="'+(active?'active':'')+'">'+icon(k,17)+' '+t+'</span>'
main.insertAdjacentHTML('beforeend','<footer><b>'+mark+'开始</b><div class="quick">'+icon('pc')+icon('web')+icon('play')+'</div>'+
(audio?task('play','轻听 - 靠窗的位置',scene=='music'):'')+
(scene=='notes'?task('oo','OO2009')+task('oo','交接值班')+task('paper','问罗姨.txt - 记事本',true):(scene=='oo'?task('oo','OO2009')+task('oo','二号楼居民群 (1)')+task('oo','小满',true):scene=='web'?task('oo','OO2009')+task('web','摆渡搜索 - 网窗',true):''))+
'<div class="tray">中　'+icon('sound')+' '+icon('pc')+' '+(icon('oo'))+'　20:'+time+'</div></footer>')
if(scene=='boot')main.innerHTML='<img class=boot src=reference/start.jpg>'
if(scene=='menu'){
const items=(names,icons)=>names.map((s,i)=>'<div>'+icon(icons[i],28)+s+'</div>').join('')
main.insertAdjacentHTML('beforeend','<section class="start"><header>'+face(2)+'陆遥</header><div class="apps">'+items(['网窗浏览器','电子邮件','OO2009','记事本','计算器','画图','轻听音乐','写字板'],['web','mail','oo','note','calc','pic','play','paper'])+'<strong>所有程序(P)　▶</strong></div><div class="links">'+items(['我的文档','我最近的文档　▸','图片收藏','我的音乐','我的电脑','控制面板','打印机和传真','帮助和支持','搜索','运行…'],['folder','paper','pic','play','pc','calc','paper','web','find','pc'])+'</div><div class="logout"><b>➜</b> 注销(L)　 <b><svg width="14" height="14" viewBox="0 0 16 16"><path d="M8 0V8 M5 3A6 6 0 1 0 11 3" fill="none" stroke="white" stroke-width="2"/></svg></b> 关闭计算机(U)</div></section>')
}
const showCard='<div class="showcard"></div>'
const draft=ime?'我戴<span class="anchor"><div class="ime"><div>er&#39;ji<i></i><em>摆渡搜索</em></div><b>1.耳机</b> 2.二级 3.耳际 4.二极 5.耳疾 ◂ ▸</div></span>':'我戴耳机'
if(scene=='oo'||scene=='notes'){
const rows=['你给我的这把能开你家','还在你那吧','在。你过来拿。','红胶布的','我给你写个满字行了吧','写大点 我妈晚上回来得拿走','两短一长 知道啦']
if(ime)rows.pop()
const chat=rows.map((s,i)=>{
let me=i==2||i==4
return (i==1?'<div class="date">2009-04-17</div>':'')+'<div class="msg"><span class="'+(me?'mine':'')+'">'+(me?'阿遥':'小满')+'　'+['22:31:08','20:15:39','20:15:43','20:15:46','20:15:53','20:16:00','20:16:06'][i]+'</span><div>'+s+'</div></div>'
}).join('')
const tool=(names,n=17,sep=' ' )=>names.split(' ').map(k=>icon(k,n)).join(sep)
const friends=['小满','晓芸','阿良','小白'].map((s,i)=>'<div class="friend f'+i+'">'+(i==0?face(3):i==1?'<div class=flower>✿</div>':icon(i==2?'person':'pic',40))+'<div>'+s+'<br><span>'+['下雨了。。。','明天休息 ^_^','在外地',''][i]+'</span></div></div>').join('')
main.insertAdjacentHTML('beforeend','<section class="blue panel">'+buttons+'<b class="brand">OO2009</b><div class="profile">'+face(2)+'<div><b>●</b> ▾　阿遥　[我在线上]<br>　慢慢来。</div><i class="sun"></i></div><div class="mail">'+icon('mail')+'<em>'+icon('oo')+' 1　'+icon('pic')+'</em></div><div class="search">查找联系人、群、讨论组 <em>◀　▾</em></div><div class="tabs">'+tool('person oo mail star',20,'')+'</div><div class="buddies"><div class="rail">'+icon('person',23)+icon('star',18)+'</div><article>▼ 常用联系人 [2/4]'+friends+'<p>▶ 我的好友 [8/35]</p><p>▶ 同学 [3/16]</p><p>▶ 家人 [0/3]</p><p>▶ 陌生人 [0/1]</p><p>▶ 黑名单 [0/0]</p></article></div><div class="bottom">'+icon('oo',33)+'　⚙　'+icon('sound')+'　'+icon('find')+' 查找</div></section>'+
'<section class="blue private">'+buttons+'<header>'+face(3)+'<div><strong>小满</strong>　'+icon('star',12)+'<br>下雨了。。。</div></header><div class="actions">'+tool('video mic folder pc mail person',24,' ▾　')+' ▾　»</div><div class="portraits">'+face(3)+showCard+'</div><div class="left"><div class="tip">ⓘ 交谈中请勿轻信汇款、中奖信息，勿轻易拨打陌生电话。</div><div class="log">'+chat+'</div><div class="tools"><b>A</b>　'+tool('smile pic note folder cut',16,'　')+' ▾　│ '+icon('mail')+' 消息记录 ▾</div><div class="draft">'+draft+'<i></i></div><div class="send"><span>关闭(C)</span><span>发送(S)　│ ▾</span></div></div></section>')
}
if(scene=='web'){
const link=s=>s.split(' ').map(t=>'<a>'+t+'</a>').join('　')
main.insertAdjacentHTML('beforeend','<section class="browser">'+buttons+'<div class="title">'+icon('web')+' 摆渡搜索 - 网窗</div><div class="address"><b>➜</b><b>➜</b> ▾ <div>'+icon('boat')+' http://www.dukou.example/ <em>▾　│ <strong>⟳</strong> │ <strong>×</strong></em></div><div><em>'+icon('find')+' ▾</em>摆渡搜索</div></div><div class="bar">'+icon('star',18)+' 收藏夹 │<span>'+icon('boat')+' 摆渡搜索 - 网页　　×</span><i></i><em>'+icon('home')+' ▾　'+icon('mail')+'　'+icon('pc')+' ▾　页面(P) ▾　安全(S) ▾　工具(O) ▾　❔</em></div><div class="page"><div class="login">'+link('登录')+'　|　'+link('注册')+'</div><div class="logo">'+icon('boat',72)+'摆渡</div><div class="nav">'+link('新闻')+'　<b>网页</b>　'+link('摆渡吧 问问 MP3 图片 视频')+'</div><div class="query"><div>松岚棉纺厂　钥匙交接登记须知<i></i></div><button>摆渡一下</button><span>'+link('设置 高级')+'</span></div><div class="more">'+link('空间 网址导航 更多>>')+'</div><div class="home">'+link('把摆渡设为主页')+'</div>'+link('加入摆渡推广 关于摆渡 联系我们')+'<p>©2009 摆渡　使用摆渡前必读</p></div><div class="status">完成<em>│ '+icon('web',14)+' 互联网　　　　　　　　　│ '+icon('find',12)+' 100% ▾　◢</em></div></section>')
}
main.dataset.scene=scene;main.dataset.mode=mode
main.insertAdjacentHTML('beforeend','<svg class="cursor" width="16" height="22"><path stroke="#141414" fill="white" d="M1 1V17L5 13L8 20L11 19L8 12H14Z"/></svg>')

if(scene==='music'){
main.insertAdjacentHTML('beforeend','<section class="player">'+buttons+'<b>'+icon('play')+' 轻听音乐　2009</b><div class="lcd"><em>MP3　128 K　STEREO</em>01. 靠窗的位置<br><strong>00:02</strong>　<span>▁▃▅▂▃▇▅▂▅▃▁▅▆▂</span></div><div class="seek"></div><div class="keys"><b>◀◀</b><b>Ⅱ</b><b>■</b><b>▶▶</b>　'+icon('sound',15)+' ▰▰▰▰▱▱</div><div class="playlist">播放列表　　 本地音乐<em>＋　－</em><div><em>03:26</em>01　靠窗的位置</div><p><em>04:02</em>02　晚班车</p><p><em>03:48</em>03　等雨停</p></div></section>')
}
if(scene==='notes'){
const win=main.querySelector('.private')
win.querySelector('header').innerHTML=icon('person',32)+'<div>交接值班<br>二号楼</div>'
win.querySelector('.log').innerHTML='<div class="msg"><span class="mine">阿遥　20:38:11</span><div>那三把是都交了？</div></div><div class="msg"><span>交接值班　20:38:25</span><div>让302点收齐，门就开了。</div></div>'
win.querySelector('.draft').innerHTML=''
win.querySelector('.portraits').remove()
main.querySelector('.panel').remove()
main.insertAdjacentHTML('beforeend','<section class="xp pad">'+buttons+'<header>'+icon('paper')+'　问罗姨.txt - 记事本</header><div>文件(F)　编辑(E)　格式(O)　查看(V)　帮助(H)</div><article>4月17日　问罗姨<br><br>表上写的是应收三把。<br>谁签的实收？<br><br>等等<br>我没跟他说门打不开啊<i></i></article></section>')
}
