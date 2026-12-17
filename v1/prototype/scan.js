// 节奏扫描：按剧内时间每 0.2s 截一张小图，供 scan_static.py 找"画面静止"的段落
const fs=require('fs'), path=require('path'), puppeteer=require('puppeteer-core');
const HTML=path.resolve(__dirname,'查无此户-桌面原型.html');
const OUT=path.resolve(__dirname,'out','scan'); const STEP=Number(process.argv[2]||0.2);
(async()=>{
  fs.rmSync(OUT,{recursive:true,force:true}); fs.mkdirSync(OUT,{recursive:true});
  const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:'new'});
  const p=await b.newPage();
  await p.setViewport({width:1080,height:1920,deviceScaleFactor:0.25});
  await p.goto('file:///'+HTML.replace(/\\/g,'/')+'?t=0&clean=1&raw=1');
  await p.evaluate(async()=>{ window.__noBlink=true; await document.fonts.ready; });
  const end=await p.evaluate(()=>window.RAW_END||window.EP_END);
  const sc=await p.$('#screen'); let n=0;
  for(let t=0;t<end;t+=STEP,n++){
    await p.evaluate(tt=>window.renderRaw?window.renderRaw(tt):window.renderAt(tt),t);
    await sc.screenshot({path:path.join(OUT,String(n).padStart(5,'0')+'.png')});
  }
  fs.writeFileSync(path.join(OUT,'meta.json'),JSON.stringify({step:STEP,n,end}));
  await b.close(); console.log('frames',n);
})();
