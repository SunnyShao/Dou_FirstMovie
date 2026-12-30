const path=require('node:path'),fs=require('node:fs')
const pp=require(require.resolve('puppeteer-core',{paths:[path.join(__dirname,'../art')]}))
;(async()=>{
const browser=await pp.launch({executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe'})
try{
 const p=await browser.newPage()
 const src=fs.readFileSync(path.join(__dirname,'../art/ui.js'),'utf8')
 const glyphs=src.slice(src.indexOf('const glyph'),src.indexOf('const face'))+src.match(/glyph.game=.+/)[0]
 const defs=src.match(/<defs>.*?<\/defs>/)[0]
 const keys=await p.evaluate((s)=>Function(s+';return Object.keys(glyph)')(),glyphs)
 await p.setViewport({width:768,height:96*Math.ceil(keys.length/8)})
 await p.setContent('<style>body{margin:0;display:grid;grid-template-columns:repeat(8,96px);grid-auto-rows:96px}.icon{filter:drop-shadow(1px 2px 1px #152e5d66);margin:5px}</style><svg width="0" height="0" style="position:absolute">'+defs+'</svg><script>'+glyphs+';document.body.insertAdjacentHTML("beforeend",Object.keys(glyph).map(k=>icon(k,86)).join(""))</script>')
 await p.screenshot({path:path.join(__dirname,'media/icons.png'),omitBackground:true})
 fs.writeFileSync(path.join(__dirname,'media/icons.json'),JSON.stringify(keys));console.log(keys)
}finally{await browser.close()}
})()
