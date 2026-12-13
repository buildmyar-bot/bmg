const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  for (const [name, vp] of [['screenshot', {width:1400,height:850}], ['screenshot-mobile', {width:390,height:844}]]) {
    const p = await b.newPage({viewport: vp});
    p.on('console', m => { if (m.type()==='error' || m.type()==='warning') errs.push(name+': '+m.text()); });
    p.on('pageerror', e => errs.push(name+' PAGEERROR: '+e.message));
    await seedStarter(b, p, 'file:///workspace/ar15-builder/index.html');
    await p.goto('file:///workspace/ar15-builder/index.html');
    await p.waitForTimeout(3500);
    if (name === 'screenshot') {
      // exercise: pick 11.5 barrel -> warnings, watch toggle, then back
      await p.click('[data-sec="upper"]'); await p.click('[data-toggle="barrel"]'); await p.click('[data-pick="barrel:bcm-11-5"]');
      await p.evaluate(s => { secTab = slotSec(s); activeSlot = ''; renderAll(); }, 'muzzle').then(() => p.click('[data-toggle="muzzle"]')); await p.click('[data-pick="muzzle:sf-warcomp-762"]', {timeout:5000});
      const w = await p.$$eval('.w', els => els.map(e => e.innerText.split('\n')[0]));
      console.log('WARNINGS:', w);
      await p.evaluate(s => { secTab = slotSec(s); activeSlot = ''; renderAll(); }, 'trigger').then(() => p.click('[data-toggle="trigger"]')); await p.click('[data-pick="trigger:geissele-ssae"] .info'); await p.click('[data-watch="geissele-ssae"]'); await p.click('[data-tab="saves"]'); await p.click('#saveBuild'); console.log('SAVED', await p.evaluate(()=>Object.keys(JSON.parse(localStorage.getItem('ar15.builds')))));
      await p.click('[data-tab="saves"]'); await p.click('[data-preset="Starter build"]');
      await p.click('[data-tab="guide"]'); console.log('GUIDE steps', await p.$$eval('ol.guide li', l => l.length));
      await p.click('[data-tab="build"]');
      // click canvas center to test raycast
      await p.mouse.click(420, 425);
      await p.waitForTimeout(800);
      console.log('TOTAL', await p.textContent('#total'), 'BADGE', await p.textContent('#warnBadge'), 'SEL', await p.evaluate(() => activeSlot));
      console.log('WATCH', await p.evaluate(() => localStorage.getItem('ar15.watch')));
    }
    if (name==='screenshot') { await p.evaluate(()=>localStorage.clear()); await p.reload(); await p.waitForTimeout(3500); }
    await p.screenshot({path:`/workspace/ar15-builder/${name}.png`});
  }
  console.log('ERRORS:', errs);
  await b.close();
})();
