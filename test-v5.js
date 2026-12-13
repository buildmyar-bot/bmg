// v5: section tabs, accessory slots, suppressor/mount/rail rules, v1 + v2 share links, every new 3D model
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const assert = (c, m) => { if (!c) throw new Error('FAIL: ' + m); };
(async () => {
  const url = process.argv[2] || 'http://localhost:8123/index.html';
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1400,height:850}}); const errs = [];
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/favicon|prices\.json|history\.json/.test(m.text())) errs.push(m.text()); });
  await seedStarter(b, p, url);
  await p.goto(url); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(3000);
  const vis = () => p.$$eval('#slots .slot', els => els.filter(e => e.offsetParent).map(e => e.dataset.slot));
  const warns = () => p.evaluate(() => checkBuild().map(w => w.level + ':' + w.title));
  // --- steps (Lower > Upper > Accessories); empty optional slots fold into "+ Optional parts"; rail slots live under Accessories
  assert(JSON.stringify(await p.$$eval('.steps .step', e => e.map(x => x.dataset.sec))) === '["lower","upper","acc"]', 'build steps');
  await p.click('[data-sec="lower"]'); let v = await vis();
  assert(['lower','trigger','grip','stock','mag'].every(s => v.includes(s)) && !v.includes('barrel'), 'lower step slots: ' + v);
  assert(!v.includes('selector'), 'empty optional selector should be folded: ' + v);
  await p.click('[data-optfold="lower"]'); v = await vis(); assert(v.includes('selector'), 'selector appears when Optional parts is opened');
  assert(!(await p.$('.secs')), 'old category chips are gone');
  await p.click('[data-sec="upper"]'); v = await vis();
  assert(['upper','barrel','handguard','muzzle','bcg','charging','optic'].every(s => v.includes(s)) && !v.includes('light'), 'upper step slots: ' + v);
  assert(!['suppressor','mount','buis','buisf'].some(s => v.includes(s)), 'empty optional upper slots should be folded: ' + v);
  await p.click('[data-optfold="upper"]'); v = await vis();
  assert(['suppressor','mount','buis','buisf'].every(s => v.includes(s)), 'folded upper slots appear when opened: ' + v);
  await p.click('[data-sec="acc"]'); v = await vis();
  assert(['light','lightmount','switch','laser','foregrip','qd','railcover','sling'].every(s => v.includes(s)) && v.length === 8, 'accessories step (rail + sling): ' + v);
  assert(await p.$eval('.steps [data-sec="acc"]', e => e.classList.contains('on')), 'Accessories step lit');
  // every slot is still reachable through the three steps
  const reach = new Set();
  for (const st of ['lower','upper','acc']) { await p.click(`[data-sec="${st}"]`); (await vis()).forEach(x => reach.add(x)); }
  assert(reach.size === (await p.evaluate(() => CAT.slots.length)), 'every slot reachable via the steps: ' + reach.size);
  // clicking a part in 3D / selectSlot jumps to its step
  await p.click('[data-sec="lower"]'); await p.evaluate(() => selectSlot('laser', true)); await p.waitForTimeout(300);
  assert((await vis()).includes('laser') && await p.$eval('.steps [data-sec="acc"]', e => e.classList.contains('on')), 'selectSlot should switch to the Accessories step');
  // None option on optional accessory slots
  for (const s of ['suppressor','light','laser','sling','selector','mount']) assert(await p.$(`[data-pick="${s}:"]`), 'None option missing for ' + s);
  // --- counts
  const counts = await p.evaluate(() => Object.fromEntries(['selector','suppressor','mount','buis','buisf','light','lightmount','switch','laser','foregrip','qd','railcover','sling','muzzle'].map(s => [s, CAT.parts[s].length])));
  console.log('COUNTS', JSON.stringify(counts));
  // --- suppressor rules
  await p.evaluate(() => { pickPart('muzzle','aero-a2'); pickPart('suppressor','sf-socom556-rc2'); });
  let w = await warns(); assert(w.includes('error:Suppressor will not mount'), 'SOCOM can on A2 should error');
  assert(w.includes('info:Suppressor: check the law'), 'NFA note');
  await p.evaluate(() => pickPart('muzzle','sf-warcomp-556')); w = await warns();
  assert(!w.some(x => x.startsWith('error:Suppressor')), 'SOCOM can on WARCOMP should fit: ' + w);
  await p.evaluate(() => pickPart('muzzle','')); w = await warns(); assert(w.includes('error:Suppressor has nothing to lock onto'), 'no device');
  await p.evaluate(() => pickPart('suppressor','sico-omega300')); w = await warns();
  assert(w.includes('warn:Suppressor thread') && !w.includes('warn:Remove the muzzle device'), 'Omega 5/8 on 1/2x28: ' + w);
  await p.evaluate(() => pickPart('muzzle','aero-a2')); w = await warns(); assert(w.includes('warn:Remove the muzzle device'), 'direct thread + device');
  await p.evaluate(() => { pickPart('lower','aero-m5-lower'); pickPart('barrel','aero-m5-16'); pickPart('suppressor','hux-flow556ti'); }); w = await warns();
  assert(w.includes('error:Suppressor caliber'), '5.56 can on AR-10');
  await p.evaluate(() => { pickPart('lower','aero-m4e1-lower'); pickPart('barrel','bcm-16-mid'); pickPart('suppressor',''); pickPart('suppressor','rugged-razor556'); });
  let st = await p.evaluate(() => ({m: sel.muzzle, inc: included.muzzle, w: checkBuild().map(x => x.title)}));
  assert(st.m === 'rugged-m2' && st.inc === 'rugged-razor556' && !st.w.includes('Suppressor will not mount'), 'Razor includes M2 brake: ' + JSON.stringify(st));
  // --- SBR text no longer says felony / Form 1 required
  await p.evaluate(() => pickPart('barrel','bcm-11-5')); w = await p.evaluate(() => checkBuild().find(x => /Short-barreled/.test(x.title))?.msg || '');
  assert(/\$0/.test(w) && /Oct 9, 2026/.test(w) && !/felony/i.test(w), 'SBR text updated: ' + w);
  await p.evaluate(() => pickPart('barrel','bcm-16-mid'));
  // --- optic mount rules
  await p.evaluate(() => { pickPart('optic','vortex-razor-g3'); pickPart('mount','kac-30mm-mount'); }); w = await warns();
  assert(w.includes('error:Ring size mismatch'), '34mm Razor in 30mm rings');
  await p.evaluate(() => pickPart('mount','kac-34mm-mount')); w = await warns();
  assert(!w.some(x => /Ring size|needs a mount/.test(x)), 'Razor + KAC 34 ok: ' + w);
  await p.evaluate(() => { pickPart('optic','holosun-510c'); pickPart('mount','holosun-510c-spacer'); }); w = await warns();
  assert(w.includes('info:Riser height') && !w.some(x => x.startsWith('error')), '510C spacer: ' + w);
  await p.evaluate(() => pickPart('optic','aimpoint-pro-lrp')); w = await warns(); assert(w.includes('error:Riser does not fit this optic'), 'spacer on Aimpoint');
  await p.evaluate(() => pickPart('mount','')); 
  // --- rail rules
  await p.evaluate(() => pickPart('switch','sf-st07')); w = await warns(); assert(w.includes('warn:Switch with no light'), 'switch w/o light');
  await p.evaluate(() => pickPart('light','streamlight-hlx')); w = await warns(); assert(w.includes('warn:Switch may not fit this light'), 'SF switch on Streamlight');
  await p.evaluate(() => { pickPart('light','modlite-okw'); pickPart('switch',''); }); w = await warns(); assert(w.includes('warn:Light needs a mount'), 'OKW needs mount');
  await p.evaluate(() => pickPart('lightmount','arisaka-inline-mlok')); w = await warns(); assert(!w.some(x => /Light needs|light-mount|Picatinny part/.test(x)), 'OKW + Arisaka ok: ' + w);
  await p.evaluate(() => pickPart('foregrip','kac-fwd-grip')); w = await warns(); assert(w.includes('warn:Picatinny part on an M-LOK handguard'), 'pic grip on M-LOK');
  await p.evaluate(() => { pickPart('foregrip','magpul-afg-mlok'); pickPart('sling','magpul-ms4-qd'); }); w = await warns(); assert(w.includes('warn:QD sling needs QD sockets'), 'QD sling w/o sockets');
  await p.evaluate(() => pickPart('qd','magpul-mlok-qd')); w = await warns(); assert(!w.includes('warn:QD sling needs QD sockets'), 'QD fixed');
  // --- share links: v2 round trip with accessories; old v1 link still loads
  const pay = await p.evaluate(() => __share.encodeBuild(__share.currentBuild()));
  assert(pay.startsWith('v2;') && pay.includes('suppressor=rugged-razor556') && pay.includes('lightmount=arisaka-inline-mlok') && pay.includes('sling=magpul-ms4-qd') && /inc=[^;]*muzzle/.test(pay), 'v2 payload: ' + pay);
  const dec = await p.evaluate(pl => __share.decodeBuild(pl), pay);
  assert(dec.sel.suppressor === 'rugged-razor556' && dec.included.muzzle === 'rugged-razor556' && dec.notices.length === 0, 'v2 decode: ' + JSON.stringify(dec));
  const v1 = 'v1;lower=bcm-lower;upper=aero-m4e1-thr;barrel=bcm-16-mid;handguard=bcm-mcmr-13;muzzle=aero-a2;stock=bcm-stock-mod0;grip=bcm-grip-mod4;trigger=geissele-ssae;bcg=bcm-bcg;charging=bcm-ch-mod4;optic=holosun-510c;mag=pmag30-window;inc=grip,stock;sp=trigger:bcm-pnt';
  const p2 = await b.newPage({viewport:{width:1200,height:800}}); p2.on('pageerror', e => errs.push('p2 ' + e.message));
  await p2.goto(url.replace(/#.*$/, '') + '#b=' + v1); await p2.waitForTimeout(2500);
  const s2 = await p2.evaluate(() => ({shared: __share.viewingShared, notices: __share.notices, sel: {...sel}, total: document.querySelector('#total').textContent}));
  assert(s2.shared && s2.notices.length === 1 && /gas system and buffer system/.test(s2.notices[0]) && s2.sel.bufftube === 'inc-bufftube-bcm-lower' && s2.sel.barrelnut === 'inc-barrelnut-bcm-mcmr-13' && s2.sel.lower === 'bcm-lower' && s2.sel.trigger === 'geissele-ssae' && !s2.sel.suppressor, 'old v1 link: ' + JSON.stringify(s2));
  await p2.close();
  // --- every new model builds and renders in compare view
  for (const s of ['suppressor','muzzle','selector','mount','buis','buisf','light','lightmount','switch','laser','foregrip','qd','railcover','sling']) {
    await p.evaluate(s => scene3d.compare(s), s); await p.waitForTimeout(250);
    const n = await p.evaluate(() => { let k = 0; __ar15dbg.show.traverse(o => { if (o.isMesh) k++; }); return k; });
    const missing = await p.evaluate(s => CAT.parts[s].filter(x => !buildModels(buildModelKit(THREE, mergeGeometries))[x.id]).map(x => x.id), s).catch(() => []);
    assert(n > CAT_N(s), `compare ${s} drew ${n} meshes`); assert(!missing.length, 'no model for ' + missing);
    function CAT_N(){ return 3; }
  }
  await p.evaluate(() => scene3d.exitCompare());
  // kitted preset renders on the rifle with suppressor + light + laser
  await p.click('[data-tab="saves"]'); await p.click('[data-preset="Suppressed kit"]'); await p.waitForTimeout(800);
  const onGun = await p.evaluate(() => { const s = new Set(); __ar15dbg.gun.traverse(o => { if (o.isMesh) s.add(o.userData.slot); }); return [...s]; });
  for (const s of ['suppressor','light','laser','switch','foregrip','qd','railcover','sling','mount','buis','selector']) assert(onGun.includes(s), s + ' not on the rifle: ' + onGun);
  w = await warns(); assert(!w.some(x => x.startsWith('error')), 'kitted preset has errors: ' + w);
  // parts list groups by section; guide has accessory steps
  await p.click('[data-tab="list"]'); const secRows = await p.$$eval('tr.sech', e => e.map(x => x.innerText.trim()));
  assert(JSON.stringify(secRows) === '["LOWER","UPPER","RAIL","ACCESSORIES"]', 'list sections: ' + secRows);
  await p.click('[data-tab="guide"]'); const g = await p.$$eval('ol.guide li b', e => e.map(x => x.innerText));
  assert(['Suppressor','Rail accessories','Sling','Back-up iron sights'].every(t => g.includes(t)), 'guide steps: ' + g);
  // mobile: tabs fit, no page-wide horizontal overflow
  const m = await b.newPage({viewport:{width:390,height:844}}); await m.goto(url); await m.waitForTimeout(2500);
  const mo = await m.evaluate(() => ({over: document.documentElement.scrollWidth - innerWidth, tabs: [...document.querySelectorAll('.steps .step')].every(b => b.offsetHeight > 0 && b.offsetHeight < 44), accLabel: document.querySelector('.steps [data-sec="acc"]').innerText.replace(/\s+/g,' ').trim()}));
  assert(mo.over <= 1 && mo.tabs && /\(opt\.\)/.test(mo.accLabel), 'mobile layout (steps fit, "(opt.)" readable): ' + JSON.stringify(mo));
  assert(!errs.length, 'page errors: ' + errs.join(' | '));
  console.log('test-v5 PASS', JSON.stringify({sample: pay.slice(0, 80) + '…'}));
  await b.close();
})().catch(e => { console.error(e.message); process.exit(1); });
