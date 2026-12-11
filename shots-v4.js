// Screenshots for the simplify review: node shots-v4.js after|before  (after = http://localhost:8123, before = http://localhost:8124 built from main)
const { chromium } = require('playwright-core');
const which = process.argv[2] || 'after';
const base = which === 'before' ? 'http://localhost:8124/index.html' : 'http://localhost:8123/index.html';
const out = 'previews/site-v4/' + which + '-';
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  async function page(vp, q = '') {
    const ctx = await b.newContext({viewport: vp, deviceScaleFactor: 1}); const p = await ctx.newPage();
    await p.goto(base + q); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(q ? 2200 : 3500);
    if (q) return p;
    await p.waitForFunction(() => typeof liveState !== 'undefined' && liveState !== 'loading', {timeout: 15000});
    await p.waitForTimeout(800); return p;
  }
  const closeAll = p => p.evaluate(() => { activeSlot = ''; renderAll(); selectSlot(''); });
  const D = {width:1440, height:900};
  let p = await page(D);
  if (which === 'after') { await p.waitForTimeout(300); await p.screenshot({path: out + 'd-lower.png'}); await p.click('[data-sec="upper"]'); }   // fresh sessions open on Lower now
  await closeAll(p); await p.waitForTimeout(500); await p.screenshot({path: out + 'd-default.png'});
  await p.click('[data-toggle="barrel"]'); await p.waitForTimeout(600); await p.screenshot({path: out + 'd-slot.png'});
  if (which === 'before') await p.click('[data-pick="barrel:bcm-16-mid"] summary'); else await p.click('[data-pick="barrel:bcm-16-mid"] .info');
  await p.waitForTimeout(500); await p.screenshot({path: out + 'd-details.png'});
  if (which === 'after') { await closeAll(p); await p.click('#moreBtn'); await p.waitForTimeout(300); await p.screenshot({path: out + 'd-more.png'}); await p.keyboard.press('Escape'); }
  await closeAll(p);
  await p.evaluate(() => { pickPart('muzzle', 'aero-a2'); pickPart('suppressor', 'sf-socom556-rc2'); activeSlot = ''; renderAll(); selectSlot(''); });
  await p.waitForTimeout(500); await p.evaluate(() => document.querySelector('#pane-build').scrollTop = 0); await p.screenshot({path: out + 'd-fit.png'});
  await p.evaluate(() => { pickPart('suppressor', null); });
  await p.click('[data-tab="list"]'); await p.waitForTimeout(400); await p.screenshot({path: out + 'd-summary.png'});
  await p.context().close();
  if (which === 'after') {   // one-time rotate tip (forced with ?tip=1 because automated browsers never get it)
    p = await page(D, '?tip=1'); await p.click('[data-sec="upper"]'); await p.waitForTimeout(200); await p.screenshot({path: out + 'd-tip.png'}); await p.context().close();
    p = await page({width:390, height:844}, '?tip=1'); await p.click('[data-sec="upper"]'); await p.waitForTimeout(200); await p.screenshot({path: out + 'm-tip.png'}); await p.context().close();
  }
  const M = {width:390, height:844};
  p = await page(M); if (which === 'after') await p.click('[data-sec="upper"]'); await closeAll(p); await p.waitForTimeout(400); await p.screenshot({path: out + 'm-builder.png'});
  await p.click('[data-toggle="barrel"]'); await p.waitForTimeout(700);
  if (which === 'before') await p.evaluate(() => window.scrollTo(0, document.querySelector('.slot[data-slot="barrel"]').getBoundingClientRect().top + scrollY - (document.querySelector('#view').offsetHeight + 64)));
  await p.waitForTimeout(400); await p.screenshot({path: out + 'm-slot.png'});
  await b.close();
})();
