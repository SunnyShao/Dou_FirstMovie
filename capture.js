// 逐帧导出：node capture.js [fps] [起始秒] [结束秒]
// 依赖：npm i puppeteer-core ；系统已装 Chrome；合成需 ffmpeg
// 输出：out/ep01/00000.png ...，然后运行脚本末尾打印的 ffmpeg 命令
const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer-core');

const FPS = Number(process.argv[2] || 30);
const HTML = path.resolve(__dirname, '查无此户-桌面原型.html');
const OUT = path.resolve(__dirname, 'out', 'ep01');
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  await page.goto('file:///' + HTML.replace(/\\/g, '/'));

  // 关掉预览台：屏幕铺满 1080×1920，停掉自动播放
  await page.addStyleTag({ content: `
    body{padding:0!important;display:block!important;background:#000!important}
    #bar{display:none!important}
    #device{width:1080px!important;height:1920px!important;border-radius:0!important;box-shadow:none!important}
    #screen{transform:none!important}` });
  await page.evaluate(() => { window.__frozen = true; });
  await page.evaluate(() => { document.getElementById('pp').click(); }); // 暂停播放循环

  const end = await page.evaluate(() => window.EP_END);
  const t0 = Number(process.argv[3] || 0);
  const t1 = Number(process.argv[4] || end);
  const screen = await page.$('#screen');
  let n = 0;
  for (let t = t0; t < t1; t += 1 / FPS, n++) {
    await page.evaluate(tt => window.renderAt(tt), t);
    await screen.screenshot({ path: path.join(OUT, String(n).padStart(5, '0') + '.png') });
    if (n % FPS === 0) process.stdout.write(`\r${t.toFixed(1)} / ${t1}s`);
  }
  await browser.close();
  console.log(`\n共 ${n} 帧。合成：`);
  console.log(`ffmpeg -framerate ${FPS} -i out/ep01/%05d.png -c:v libx264 -crf 16 -pix_fmt yuv420p ep01.mp4`);
})();
