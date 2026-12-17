// 分段导出：node export.js [fps] [起] [止] [输出文件]
// 帧以 JPEG 管道直接送进 ffmpeg，不落盘；各段参数一致，可用 concat 拼接
const path=require('path'),{spawn}=require('child_process');
const puppeteer=require('puppeteer-core');
const FF=require('ffmpeg-static');
const FPS=Number(process.argv[2]||24);
const t0=Number(process.argv[3]||0), t1=Number(process.argv[4]||352);
const OUT=path.resolve(process.argv[5]||path.join(__dirname,'..','out','seg.mp4'));
const HTML=path.resolve(__dirname,'查无此户-桌面原型.html');
const CHROME='C:/Program Files/Google/Chrome/Application/chrome.exe';
(async()=>{
  const b=await puppeteer.launch({executablePath:CHROME,headless:'new',
    args:['--force-color-profile=srgb','--font-render-hinting=none','--disable-lcd-text',
          '--disable-background-timer-throttling','--disable-renderer-backgrounding']});
  const p=await b.newPage();
  await p.setViewport({width:1080,height:1920,deviceScaleFactor:1});
  await p.goto('file:///'+HTML.replace(/\\/g,'/')+'?t=0&clean=1');
  await p.evaluate(async()=>{ window.__noBlink=true; if(document.fonts) await document.fonts.ready; });
  const sc=await p.$('#screen');
  const ff=spawn(FF,['-y','-f','image2pipe','-framerate',String(FPS),'-i','-',
    '-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-r',String(FPS),
    '-g',String(FPS*2),'-movflags','+faststart',OUT],{stdio:['pipe','inherit','inherit']});
  const done=new Promise(r=>ff.on('close',r));
  const total=Math.round((t1-t0)*FPS); let n=0; const tStart=Date.now();
  for(let i=0;i<total;i++){
    await p.evaluate(tt=>window.renderAt(tt),t0+i/FPS);
    const buf=await sc.screenshot({type:'jpeg',quality:95,optimizeForSpeed:true});
    if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r));
    if(++n%120===0){
      const el=(Date.now()-tStart)/1000, eta=el/n*(total-n);
      process.stdout.write(`\r${(t0+i/FPS).toFixed(0)}s  ${n}/${total}  ${(n/el).toFixed(1)}fps  eta ${(eta/60).toFixed(1)}min   `);
    }
  }
  ff.stdin.end(); const code=await done; await b.close();
  console.log(`\n${path.basename(OUT)} ${n} 帧 ffmpeg=${code}`);
})();
