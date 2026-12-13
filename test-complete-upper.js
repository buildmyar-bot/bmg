// Headless check of complete uppers (includes engine on the upper slot). Usage: node test-complete-upper.js [baseUrl]
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const base = process.argv[2] || 'http://localhost:8123/index.html';
const assert = (cond, msg) => { if (!cond) throw new Error('FAIL: ' + msg); };
const UPPERS = {
  'bcm-urg-16-mid-mcmr15':   {barrel:'bcm-16-mid', handguard:'bcm-mcmr-15', muzzle:'bcm-a2-fh', host:'BCM'},
  'bcm-urg-bfh-16-mid-mcmr15':{barrel:'bcm-bfh-16-mid', handguard:'bcm-mcmr-15', muzzle:'bcm-a2-fh', host:'BCM'},
  'bcm-urg-14-5-mid-mcmr13': {barrel:'bcm-14-5-mid', handguard:'bcm-mcmr-13', muzzle:'bcm-a2-fh', host:'BCM', warn:/Short-barreled/},
  'bcm-urg-11-5-mcmr10':     {barrel:'bcm-11-5', handguard:'bcm-mcmr-10', muzzle:'bcm-a2-fh', host:'BCM', warn:/Short-barreled/},
  'aero-urg-m4e1-rone':      {barrel:'aero-16-mid-556', handguard:'aero-r-one-15', host:'Aero Precision'},
  'dd-urg-ddm4v7':           {barrel:'dd-16-gov', handguard:'dd-mfr-15', muzzle:'dd-fs', bcg:'dd-bcg', charging:'dd-grip-n-rip', host:'Daniel Defense'},
};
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
  await p.click('[data-tab="build"]');
  const st = () => p.evaluate(() => ({sel: JSON.parse(localStorage.getItem('ar15.selection')), incl: JSON.parse(localStorage.getItem('ar15.included')||'{}'), spare: JSON.parse(localStorage.getItem('ar15.spare')||'{}'),
    total: document.querySelector('#total').textContent, badge: document.querySelector('#warnBadge').textContent, warns: document.querySelector('#warns').textContent,   // textContent: info notes are folded <details>
    tags: [...document.querySelectorAll('.incl')].map(e => e.textContent), glFail: getComputedStyle(document.querySelector('#glFail')).display}));
  const out = {};
  for (const [id, exp] of Object.entries(UPPERS)) {
    await p.evaluate((id) => pickPart('upper', id), id);
    await p.waitForTimeout(500);
    const s = await st();
    assert(s.sel.upper === id, id + ' not selected');
    for (const slot of ['barrel','handguard','muzzle','bcg','charging']) if (exp[slot]) {
      assert(s.sel[slot] === exp[slot], `${id}: ${slot} should be ${exp[slot]}, got ${s.sel[slot]}`);
      assert(s.incl[slot] === id, `${id}: ${slot} should be included by host, got ${s.incl[slot]}`);
    }
    for (const slot of ['bcg','charging','muzzle']) if (!exp[slot]) assert(s.incl[slot] !== id, `${id}: ${slot} must not be marked included`);
    assert(s.tags.some(t => new RegExp('Included with ' + exp.host + ' upper','i').test(t)), id + ' missing "Included with ... upper" tag: ' + s.tags.join('|'));
    assert(!/error/i.test(s.badge), id + ' has fit errors: ' + s.badge + ' / ' + s.warns.slice(0,300));
    if (exp.warn) assert(exp.warn.test(s.warns), id + ' should show warning ' + exp.warn);
    else assert(!/Short-barreled/.test(s.warns), id + ' should not show an NFA warning');
    assert(s.glFail === 'none', id + ' 3D failed');
    out[id] = {total: s.total, badge: s.badge, tags: s.tags.length};
  }
  // Shot: BCM complete upper auto-filled
  await p.evaluate(() => pickPart('upper','bcm-urg-16-mid-mcmr15')); await p.waitForTimeout(1200);
  await p.evaluate(s => { secTab = slotSec(s); activeSlot = ''; renderAll(); }, 'handguard').then(() => p.click('[data-toggle="handguard"]')).catch(()=>{});
  await p.screenshot({path:'shots-upper/bcm-complete-upper.png'});
  // Switching complete uppers clears the old host's parts
  await p.evaluate(() => pickPart('upper','aero-urg-m4e1-rone')); await p.waitForTimeout(400);
  let s = await st();
  assert(s.sel.barrel === 'aero-16-mid-556' && s.sel.handguard === 'aero-r-one-15', 'aero fill');
  assert(!s.sel.muzzle, 'BCM muzzle should be cleared when moving to Aero URG (no muzzle included), got ' + s.sel.muzzle);
  assert(!s.incl.muzzle, 'muzzle included flag should be cleared');
  // swap a part: user muzzle is fine; swap handguard on Aero URG
  await p.evaluate(() => { pickPart('muzzle','aero-a2'); pickPart('handguard','bcm-mcmr-15'); }); await p.waitForTimeout(400);
  s = await st();
  assert(s.sel.handguard === 'bcm-mcmr-15' && !s.incl.handguard, 'swap handguard failed');
  assert(s.spare.handguard?.partId === 'aero-r-one-15', 'spare handguard should be R-ONE: ' + JSON.stringify(s.spare));
  assert(/Swapped a part of the complete upper/.test(s.warns), 'swap info missing');
  assert(s.incl.barrel === 'aero-urg-m4e1-rone', 'barrel should stay included');
  await p.click('[data-tab="guide"]');
  let guide = await p.evaluate(() => [...document.querySelectorAll('ol.guide li')].map(li => li.innerText));
  assert(guide.some(t => t.startsWith('Complete upper already assembled')), 'guide: complete upper step missing');
  assert(guide.some(t => t.startsWith('Handguard') && /spare and not refunded/.test(t)), 'guide: handguard step with spare note missing');
  assert(!guide.some(t => t.startsWith('Barrel and gas system')), 'guide should skip barrel step');
  // DD URG: BCG + charging handle are included, guide skips that step
  await p.evaluate(() => pickPart('upper','dd-urg-ddm4v7')); await p.waitForTimeout(400);
  guide = await p.evaluate(() => [...document.querySelectorAll('ol.guide li')].map(li => li.innerText));
  assert(!guide.some(t => t.startsWith('Bolt carrier group and charging handle')), 'DD: BCG step should be skipped');
  await p.click('[data-tab="list"]');
  const list = await p.evaluate(() => document.querySelector('#pane-list').textContent);   // textContent: the price notes are folded into <details>
  assert(/Included with Daniel Defense upper/.test(list) && /already includes the assembled barrel/.test(list), 'DD: list tag/note missing');
  // Non-BCG complete upper warns when no BCG/charging handle is picked
  await p.click('[data-tab="build"]');
  await p.evaluate(() => { pickPart('upper','bcm-urg-16-mid-mcmr15'); pickPart('bcg',null); pickPart('charging',null); }); await p.waitForTimeout(400);
  s = await st();
  assert(/does not include a bolt carrier group or a charging handle/.test(s.warns), 'missing BCG/CH info: ' + s.warns.slice(0,400));
  // Share link round trip with a complete upper + a swap
  await p.evaluate(() => { pickPart('upper','dd-urg-ddm4v7'); pickPart('muzzle','bcm-comp-mod4'); pickPart('optic','vortex-se18'); }); await p.waitForTimeout(400);
  const sh = await p.evaluate(() => ({url: window.__share.shareUrl(), payload: window.__share.encodeBuild(window.__share.currentBuild()), cur: window.__share.currentBuild()}));
  assert(/inc=/.test(sh.payload) && /sp=muzzle:dd-fs/.test(sh.payload), 'payload should carry inc= and sp=: ' + sh.payload);
  const round = await p.evaluate((pl) => window.__share.decodeBuild(pl), sh.payload);
  const srt = o => JSON.stringify(Object.entries(o).sort());
  assert(srt(round.included) === srt(sh.cur.included) && round.spare.muzzle?.partId === 'dd-fs', 'decode mismatch: ' + JSON.stringify(round));
  const p2 = await b.newPage({viewport:{width:1400,height:900}});
  p2.on('pageerror', e => errs.push('P2 PAGEERROR: '+e.message));
  await p2.goto(base); await p2.waitForTimeout(1500); await p2.evaluate(() => localStorage.clear());
  await p2.goto(base + '#' + sh.url.split('#')[1]); await p2.waitForTimeout(3500);
  const got = await p2.evaluate(() => ({sel: window.__share.currentBuild().sel, included: window.__share.currentBuild().included, spare: window.__share.currentBuild().spare, viewing: window.__share.viewingShared, notices: window.__share.notices, tags: [...document.querySelectorAll('.incl')].map(e => e.textContent)}));
  assert(got.viewing && got.sel.upper === 'dd-urg-ddm4v7' && got.sel.muzzle === 'bcm-comp-mod4' && got.included.barrel === 'dd-urg-ddm4v7' && !got.included.muzzle, 'shared view wrong: ' + JSON.stringify(got));
  assert(got.tags.some(t => /Included with Daniel Defense upper/.test(t)), 'shared view tags: ' + got.tags.join('|'));
  await p2.screenshot({path:'shots-upper/shared-complete-upper.png'});
  console.log(JSON.stringify(out, null, 1));
  console.log('SHARE', sh.url);
  console.log('ERRORS:', JSON.stringify(errs));
  if (errs.length) process.exit(2);
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
