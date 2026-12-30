// 在已配置的美术目录中复用 puppeteer-core。仅打开本地读本。
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url')
const assert=require('node:assert/strict')
const pp=require(require.resolve('puppeteer-core',{paths:[path.resolve(__dirname,'../art')]}))
const chrome=[process.env.CHROME_PATH,'C:/Program Files/Google/Chrome/Application/chrome.exe','/usr/bin/chromium','/usr/bin/google-chrome','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].find(x=>x&&fs.existsSync(x))
const url=pathToFileURL(path.resolve(__dirname,'../全季无旁白试读.html'))
;(async()=>{
 assert(chrome,'请用 CHROME_PATH 指向浏览器可执行文件')
 const browser=await pp.launch({executablePath:chrome})
 try{
  const page=await browser.newPage(),errors=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.on('requestfailed',r=>errors.push(r.url()))
  await page.goto(url.href)
  for(const [width,height] of [[1200,800],[983,704],[768,712],[390,844],[320,640]]){
   await page.setViewport({width,height})
   const report=await page.evaluate(()=>{
    const {render,frames}=window.rehearsal, bad=[]
    const get=s=>document.querySelector(s),log=get('.log')
    for(let i=0;i<frames.length;i++){
     render(i)
     const f=frames[i],doc=get('.doc'),m=log.querySelectorAll('.msg')
     function miss(reason){bad.push([f.ep,f.local,reason])}
     if(doc&&doc.scrollHeight>doc.clientHeight+5)miss('资料截断')
     if(f.entries.length&&log.getBoundingClientRect().top-m[m.length-f.entries.length].getBoundingClientRect().top>2)miss('对白截断')
     if(document.documentElement.scrollWidth>innerWidth||get('.private').getBoundingClientRect().right>innerWidth+2)miss('超宽')
     if(get('.draft').scrollHeight>get('.draft').clientHeight+5||get('.draft').textContent!==f.draft)miss('输入框')
     if(f.entries.some((line,j)=>m[m.length-f.entries.length+j].lastChild.textContent!==line.body))miss('消息不符')
     if(Boolean(doc)!==Boolean(f.pop))miss('辅助窗')
    }
    return {width:innerWidth,total:frames.length,bad}
   })
   console.log(report);assert.deepEqual(report.bad,[])
  }
  await page.goto(url.href+'?ep=1&p=1')
  await page.reload()
  await page.keyboard.press('ArrowRight')
  assert.equal(await page.evaluate(()=>rehearsal.position()),1)
  await page.keyboard.press('ArrowLeft')
  await page.click('#bare')
  assert(await page.evaluate(()=>{
   let hits=0
   while(rehearsal.position()!==frames.length-1&&hits++<frames.length){
    rehearsal.step(1)
    if(document.querySelector('.doc')||frames[rehearsal.position()].open)return false
   }
   return hits<frames.length&&document.querySelector('.log').textContent.endsWith('接到了')
  }))
  await page.click('#bare')
  await page.click('#next')
  assert.equal(await page.evaluate(()=>rehearsal.position()),0)
  await page.evaluate(()=>rehearsal.render(frames.findIndex(f=>f.pop?.kind==='照片')))
  await page.click('.doc img')
  assert(await page.evaluate(()=>!document.querySelector('#big').hidden&&document.querySelector('#big img').naturalWidth>0))
  await page.keyboard.press('Escape')
  assert(await page.evaluate(()=>document.querySelector('#big').hidden))
  await page.select('#episode','14')
  await page.keyboard.press('ArrowRight')
  await page.reload()
  assert.equal(await page.evaluate(()=>rehearsal.position()),await page.evaluate(()=>episodes[13].from+1))
  await page.evaluate(()=>{rehearsal.render(episodes[13].to-1);document.querySelector('#speed').value='2'})
  await page.click('#play')
  await page.waitForFunction(()=>document.querySelector('#play').textContent==='自动',{timeout:12000})
  assert.equal(await page.evaluate(()=>document.querySelector('.msg:last-child div').textContent),'接到了')
  assert.deepEqual(errors,[])
  console.log('通过　全季翻屏、私聊过滤、照片、选集、刷新定位、自动播放收尾')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
