// One-off: render the default rifle to og-image.png (1200x630).
const { chromium } = require('playwright-core');
const path = require('path');
const base = process.argv[2] || 'http://localhost:8123/index.html';
const out = process.argv[3] || path.join(__dirname, '..', 'og-image.png');
(async () => {
  const browser = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await browser.newPage({viewport:{width:1200,height:630}, deviceScaleFactor:1});
  await p.goto(base); await p.waitForTimeout(4000);
  await p.evaluate(() => {
    document.querySelector('header')?.style.setProperty('display','none');
    document.querySelector('#shareBar')?.style.setProperty('display','none');
    document.querySelector('aside')?.style.setProperty('display','none');
    document.querySelector('#viewHint')?.style.setProperty('display','none');
    document.querySelector('#viewSel')?.style.setProperty('display','none');
    const main = document.querySelector('main');
    if (main) { main.style.gridTemplateColumns = '1fr'; main.style.gridTemplateRows = '1fr'; }
    const view = document.querySelector('#view');
    if (view) { view.style.minHeight = '630px'; view.style.height = '100%'; }
    window.dispatchEvent(new Event('resize'));
  });
  await p.waitForTimeout(1500);
  await p.locator('#view').screenshot({path: out, type:'png'});
  await browser.close();
  console.log('wrote', out);
})().catch(e => { console.error(e); process.exit(1); });
