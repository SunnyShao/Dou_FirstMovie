const path=require('path'),fs=require('fs'),puppeteer=require('puppeteer-core');
(async()=>{
  const b=await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:'new'});
  const p=await b.newPage();
  await p.goto('file:///'+path.resolve(__dirname,'查无此户-桌面原型.html').replace(/\\/g,'/')+'?t=0');
  const d=await p.evaluate(()=>({snd:window.EP_SND,end:window.EP_END}));
  fs.writeFileSync(path.join(__dirname,'snd.json'),JSON.stringify(d));
  console.log(d.snd.length,'events, end',d.end);
  await b.close();
})();
