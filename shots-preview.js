// Usage: node shots-preview.js <prefix>  -> previews/<prefix>-desktop.png, -mobile.png, -closeup-*.png
const { chromium } = require('playwright-core');
const pre = process.argv[2] || 'after';
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  for (const [name, vp] of [['desktop', {width:1440,height:900}], ['mobile', {width:390,height:844, deviceScaleFactor:2}]]) {
    const p = await b.newPage({viewport: vp});
    p.on('pageerror', e => errs.push(name+' '+e.message));
    p.on('console', m => { if (m.type()==='error') errs.push(name+': '+m.text()); });
    await p.goto('http://127.0.0.1:8123/index.html'); await p.evaluate(()=>localStorage.clear()); await p.reload();
    await p.waitForTimeout(4500);
    await p.screenshot({path:`previews/${pre}-${name}.png`});
    if (name==='mobile') await p.screenshot({path:`previews/${pre}-mobile-full.png`, fullPage:true});
    if (name==='desktop') {
      const view = await p.$('#view');
      for (const s of ['lower','upper','handguard','muzzle']) { await p.evaluate(s => window.__ar15.compare(s), s); await p.waitForTimeout(900); await view.screenshot({path:`previews/${pre}-closeup-${s}.png`}); }
      await p.evaluate(() => window.__ar15.exitCompare());
    }
    await p.close();
  }
  console.log('ERRORS', errs); await b.close();
})();
