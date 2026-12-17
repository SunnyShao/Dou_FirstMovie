const path=require('path'),{pathToFileURL}=require('url'),pp=require('../../prototype/node_modules/puppeteer-core');
(async()=>{
const browser=await pp.launch({executablePath:process.env.CHROME||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
try{
const page=await browser.newPage();
page.on('pageerror',console.error);
await page.setViewport({width:1280,height:800});
await page.goto(pathToFileURL(path.join(__dirname,'wall.html')).href);
await page.screenshot({path:path.join(__dirname,'wall-302.png'),fullPage:true});
for(const [width,height] of [[1280,800],[1024,768]]){
for(const id of ['boot','desktop','menu','oo','ime','music','notes','web']){
await page.setViewport({width,height,deviceScaleFactor:1});
await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href+'?'+width+id+'#'+id);
await page.evaluate(async()=>{await document.fonts.ready; await Promise.all(['reference/bliss.jpg','reference/start.jpg','reference/qq09.jpg','faces.png'].map(src=>{let i=new Image;i.src=src;return i.decode()}))});
await page.screenshot({path:path.join(__dirname,id+'-'+width+'.png')});
}
}
}finally{await browser.close()}
})()
