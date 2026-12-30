const path = require('path');
const {pathToFileURL}=require('url');
const pp=require('../art/node_modules/puppeteer-core');
const assert=require('node:assert/strict');
const url=pathToFileURL(path.join(process.env.MOVIE_OUT||path.join(__dirname,'../out'),'查无此户-全季连播.html')).href;
(async()=>{
  const browser=await pp.launch({headless:true,executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  const errors=[];
  try{
    const page=await browser.newPage();
    page.on('pageerror',x=>errors.push(String(x)));
    await page.setViewport({width:1280,height:860});
    await page.goto(url+'?ep=1');
    await page.waitForFunction(()=>video.readyState>=2&&video.videoHeight>0);
    assert.equal(await page.$$eval('nav button',b=>b.length),14);
    await page.click('#toggle');
    await page.waitForFunction(()=>video.currentTime>.25&&!video.paused);
    await page.click('#cc');
    await page.evaluate(()=>{video.currentTime=3.53});
    await page.waitForFunction(()=>caption.mode=='showing'&&caption.activeCues?.length===1);
    await page.screenshot({path:path.join(__dirname,'../out/work/player.png')});
    await page.evaluate(()=>{video.currentTime=video.duration-.35});
    await page.waitForFunction(()=>slot===1&&video.readyState>=2&&!video.paused);
    await page.click('#auto');
    await page.click('nav button:nth-child(9)');
    await page.waitForFunction(()=>slot===8&&video.readyState>=2&&!video.paused);
    await page.evaluate(()=>{video.currentTime=video.duration-.4});
    await page.waitForFunction(()=>video.ended&&slot===8);
    await page.click('nav button:nth-child(14)');
    await page.waitForFunction(()=>slot===13&&video.readyState>=2&&!video.paused);
    await page.evaluate(()=>{video.currentTime=487.8});
    await page.waitForFunction(()=>video.currentTime>=488&&!video.seeking);
    await page.evaluate(()=>{video.pause()});
    await page.goto(url);
    await page.waitForFunction(()=>slot===13&&video.currentTime>485);
    await page.setViewport({width:390,height:844,isMobile:true});
    await page.waitForFunction(()=>video.readyState>=2);
    await page.screenshot({path:path.join(__dirname,'../out/work/mobile.png')});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),true);
    await page.click('#again');
    await page.waitForFunction(()=>video.currentTime<3&&!video.paused);
    for(let i=0;i<14;i++){
      await page.evaluate((i)=>choose(i),i);
      await page.waitForFunction(()=>video.readyState>=2&&video.videoWidth===1080&&video.videoHeight===1920&&!video.error&&Math.abs(video.duration-episodes[slot].n/24)<.08);
    }
    await page.goto(url+'?ep=11&t=98');
    await page.waitForFunction(()=>slot===10&&video.readyState>=2&&!video.seeking&&Math.abs(video.currentTime-98)<.2);
    // Check what a silent viewer can actually read at each beat. A full description
    // at the first knock would reveal the extra scrape before it happened.
    const sounds = [
      [3, 'old', [[.13,'咚'],[.54,'咚　咚'],[.77,'咚　咚　擦铁声'],[1.24,'咚　咚　擦铁声　咚——']]],
      [6, 'fan', [[.4,'电机转动'],[2.2,'电机又转了一次'],[3.58,'又短促地响了一下']]],
      [14,'live',[[.15,'咚'],[.82,'咚　咚'],[1.32,'咚　咚　　咚——']]]
    ];
    const fs=require('node:fs'),base=path.dirname(require('node:url').fileURLToPath(url));
    for(const [ep,id,points] of sounds){
      const timing=JSON.parse(fs.readFileSync(path.join(base,'work',String(ep).padStart(2,'0')+'.json'),'utf8'));
      const onset=timing.fx.find(v=>v[1]===id)[0];
      await page.evaluate(n=>{cc.checked=true;choose(n,false)},ep-1);
      await page.waitForFunction(()=>video.readyState>=2&&caption.mode==='showing');
      for(const [offset,label] of points){
        const target=onset+offset;
        await page.evaluate(t=>{video.currentTime=t},target);
        await page.waitForFunction(t=>!video.seeking&&video.readyState>=2&&Math.abs(video.currentTime-t)<.04,{},target);
        await page.waitForFunction(s=>caption.activeCues?.length===1&&caption.activeCues[0].text===s,{timeout:4500},label);
        if(ep===3&&offset>1)await page.screenshot({path:path.join(__dirname,'../out/work/silent-playback.png')});
      }
    }
    assert.deepEqual(errors,[]);
    console.log('OK: 14 files, metadata, play, sound captions, autoplay on/off, manual select, resume, replay, mobile layout, timestamp links.');
  }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
