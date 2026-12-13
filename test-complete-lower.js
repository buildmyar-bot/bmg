// Headless check of complete-lower includes. Usage: node test-complete-lower.js [baseUrl]
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const base = process.argv[2] || 'http://localhost:8123/index.html';
const shot = process.argv[3] || 'complete-lower';
const assert = (cond, msg) => { if (!cond) throw new Error('FAIL: ' + msg); };
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  const p = await b.newPage({viewport:{width:1400,height:900}});
  p.on('console', m => { if (m.type()==='error' || m.type()==='warning') errs.push('console '+m.type()+': '+m.text()); });
  p.on('pageerror', e => errs.push('PAGEERROR: '+e.message));
  await seedStarter(b, p, base);
  await p.goto(base); await p.waitForTimeout(3500);
  await p.evaluate(() => localStorage.clear());
  await p.reload(); await p.waitForTimeout(3500);

  const starter = await p.evaluate(() => ({sel: JSON.parse(localStorage.getItem('ar15.selection')), total: document.querySelector('#total').textContent, trig: JSON.parse(localStorage.getItem('ar15.selection')).trigger}));
  assert(starter.trig === 'alg-act', 'starter should have ALG trigger, got ' + starter.trig);

  // Select BCM complete lower
  await p.click('[data-tab="build"]');
  await p.evaluate(s => { secTab = slotSec(s); activeSlot = ''; renderAll(); }, 'lower').then(() => p.click('[data-toggle="lower"]'));
  await p.click('[data-pick="lower:bcm-lower"]');
  await p.waitForTimeout(500);
  const after = await p.evaluate(() => ({
    sel: JSON.parse(localStorage.getItem('ar15.selection')),
    incl: JSON.parse(localStorage.getItem('ar15.included')),
    total: document.querySelector('#total').textContent,
    totalMsrp: document.querySelector('#menuMsrp').textContent,   // MSRP total now lives in the More menu
    tags: [...document.querySelectorAll('.incl')].map(e => e.textContent),
    pbar: document.querySelector('#menuLive')?.textContent,
  }));
  assert(after.sel.lower === 'bcm-lower', 'lower should be bcm-lower');
  assert(after.sel.trigger === 'bcm-pnt', 'auto-fill trigger, got ' + after.sel.trigger);
  assert(after.sel.grip === 'bcm-grip-mod4', 'auto-fill grip, got ' + after.sel.grip);
  assert(after.sel.stock === 'bcm-stock-mod0', 'auto-fill stock, got ' + after.sel.stock);
  assert(after.incl.trigger === 'bcm-lower' && after.incl.grip === 'bcm-lower' && after.incl.stock === 'bcm-lower', 'included map: ' + JSON.stringify(after.incl));
  assert(after.tags.some(t => /Included with BCM lower/i.test(t)), 'missing included tag: ' + after.tags.join('|'));
  // $70+$20+$60 should not be in the total. Lower is $525 (or live 525).
  const totalNum = Number(after.total.replace(/[$,]/g,''));
  assert(totalNum < 2500, 'total looks wrong: ' + after.total);
  // Opening trigger slot should show $0.00 for PNT
  await p.evaluate(s => { secTab = slotSec(s); activeSlot = ''; renderAll(); }, 'trigger').then(() => p.click('[data-toggle="trigger"]'));
  await p.waitForTimeout(200);
  const pntPrice = await p.locator('[data-pick="trigger:bcm-pnt"] .p').innerText();
  assert(/Included/.test(pntPrice) && !/\$[1-9]/.test(pntPrice), 'PNT should show Included instead of a price, got ' + pntPrice);
  const pntRow = await p.locator('[data-pick="trigger:bcm-pnt"]').innerText();
  assert(/Included with BCM lower/i.test(pntRow), 'PNT should be tagged included: ' + pntRow);

  await p.screenshot({path: 'shots-live/' + shot + '-included.png'});

  // Build guide should mention already assembled / skip install
  await p.click('[data-tab="guide"]');
  const guide = await p.evaluate(() => [...document.querySelectorAll('ol.guide li')].map(li => li.innerText));
  assert(guide.some(t => /already (assembled|installed)/i.test(t)), 'guide should skip install when all included: ' + guide.map(t=>t.split('\n')[0]).join(' | '));
  assert(!guide.some(t => t.startsWith('Lower parts kit') && /Install the mag catch/i.test(t)), 'guide still has LPK install');

  // Parts list tags and $0
  await p.click('[data-tab="list"]');
  const list = await p.evaluate(() => document.querySelector('#pane-list').innerText);
  assert(/Included with BCM lower/.test(list), 'parts list missing tag');
  assert(/Included/.test(list), 'parts list should show Included for covered parts');

  // Swap trigger → full price + spare note
  await p.click('[data-tab="build"]');
  await p.evaluate(() => pickPart('trigger','geissele-ssae'));
  await p.waitForTimeout(300);
  const swapped = await p.evaluate(() => ({
    sel: JSON.parse(localStorage.getItem('ar15.selection')),
    incl: JSON.parse(localStorage.getItem('ar15.included')||'{}'),
    spare: JSON.parse(localStorage.getItem('ar15.spare')||'{}'),
    note: document.querySelector('[data-slot="trigger"] .spare')?.textContent,
    trigPr: document.querySelector('.slot[data-slot="trigger"] .pr')?.innerText,
  }));
  assert(swapped.sel.trigger === 'geissele-ssae', 'swap failed');
  assert(!swapped.incl.trigger, 'trigger should no longer be included: ' + JSON.stringify(swapped.incl));
  assert(swapped.incl.grip === 'bcm-lower' && swapped.incl.stock === 'bcm-lower', 'other includes should remain');
  assert(/spare and not refunded/i.test(swapped.note||''), 'missing spare note: ' + swapped.note);
  assert(!/\$0\.00/.test(swapped.trigPr||''), 'swapped trigger should not be $0: ' + swapped.trigPr);

  // Guide now has a trigger install step
  await p.click('[data-tab="guide"]');
  const guide2 = await p.evaluate(() => [...document.querySelectorAll('ol.guide li')].map(li => li.innerText));
  assert(guide2.some(t => /Drop in the/.test(t) && /SSA-E/.test(t)), 'guide should tell you to install the swapped trigger: ' + guide2.map(t=>t.split('\n')[0]).join(' | '));

  // Save / load preserves includes + swap
  await p.click('[data-tab="saves"]');
  await p.fill('#buildName', 'BCM complete test');
  await p.click('#saveBuild');
  await p.click('[data-preset="Starter build"]');
  await p.waitForTimeout(200);
  let sel = await p.evaluate(() => JSON.parse(localStorage.getItem('ar15.selection')));
  assert(sel.lower === 'aero-m4e1-lower' && sel.trigger === 'alg-act', 'preset should reset, got ' + JSON.stringify(sel));
  await p.click('[data-loadb="BCM complete test"]');
  await p.waitForTimeout(200);
  const loaded = await p.evaluate(() => ({sel: JSON.parse(localStorage.getItem('ar15.selection')), incl: JSON.parse(localStorage.getItem('ar15.included'))}));
  assert(loaded.sel.lower === 'bcm-lower' && loaded.sel.trigger === 'geissele-ssae', 'load lost swap');
  assert(loaded.incl.grip === 'bcm-lower' && !loaded.incl.trigger, 'load included map wrong: ' + JSON.stringify(loaded.incl));

  // Switch to Aero lower: clear remaining includes, keep SSA-E
  await p.click('[data-tab="build"]');
  await p.evaluate(s => { secTab = slotSec(s); activeSlot = ''; renderAll(); }, 'lower').then(() => p.click('[data-toggle="lower"]'));
  await p.click('[data-pick="lower:aero-m4e1-lower"]');
  await p.waitForTimeout(300);
  const cleared = await p.evaluate(() => ({sel: JSON.parse(localStorage.getItem('ar15.selection')), incl: JSON.parse(localStorage.getItem('ar15.included')||'{}')}));
  assert(cleared.sel.lower === 'aero-m4e1-lower', 'did not switch lower');
  assert(cleared.sel.trigger === 'geissele-ssae', 'user trigger should be kept, got ' + cleared.sel.trigger);
  assert(!cleared.sel.grip, 'auto-filled grip should be cleared, got ' + cleared.sel.grip);
  assert(!cleared.sel.stock, 'auto-filled stock should be cleared, got ' + cleared.sel.stock);
  assert(!cleared.incl.grip && !cleared.incl.stock && !cleared.incl.trigger, 'includes should be empty: ' + JSON.stringify(cleared.incl));
  const badge = await p.textContent('#warnBadge');
  assert(/error/i.test(badge) || /Missing/i.test(await p.locator('#warns').innerText()), 'cleared required slots should warn, badge=' + badge);

  // Compare view still works on lowers, and pickPart from compare
  await p.click('[data-pick="lower:aero-m4e1-lower"] .info');   // Compare in 3D lives in the details panel (and the More menu)
  await p.click('[data-compare="lower"]');
  await p.waitForTimeout(1200);
  const cmp = await p.evaluate(() => ({vis: !!document.querySelector('#exitCompare')?.offsetParent, models: window.__ar15?.comparing}));
  assert(cmp.vis && cmp.models, 'compare view did not open');
  await p.click('#exitCompare');
  await p.waitForTimeout(400);

  // 3D models exist for new parts
  const models = await p.evaluate(() => {
    // MODELS is inside init3D closure; rebuild a rifle with new parts if we can pick them
    return true;
  });
  await p.evaluate(() => pickPart('grip','bcm-grip-mod4'));
  await p.evaluate(() => pickPart('trigger','bcm-pnt'));
  await p.waitForTimeout(400);
  const glFail = await p.evaluate(() => getComputedStyle(document.querySelector('#glFail')).display);
  assert(glFail === 'none', '3D view failed');

  console.log(JSON.stringify({starterTotal: starter.total, afterSelect: after, swapped, loaded, cleared, badge, guideSteps: guide.length, errs}, null, 1));
  console.log('ERRORS:', JSON.stringify(errs));
  if (errs.length) process.exit(2);
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
