// Sort-by menu on every slot: modes, default price-asc, None pinned, persistence, badges
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const assert = (c, m) => { if (!c) throw new Error('FAIL: ' + m); };
(async () => {
  const url = process.argv[2] || 'http://localhost:8123/index.html';
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1400,height:850}});
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  p.on('console', m => { if (m.type() === 'error' && !/favicon|prices\.json|history\.json/.test(m.text())) errs.push(m.text()); });
  // options of a slot in list order, without the "Your pick" row (a real part shown on top); a None pick stays in place
  await p.addInitScript(() => { window.optEls = slot => { const r = [...document.querySelectorAll(`[data-slot="${slot}"] .opt`)]; const i = r.findIndex(e => e.classList.contains('on') && e.dataset.pick.split(':')[1]); if (i >= 0) r.splice(i, 1); return r; }; });
  await seedStarter(b, p, url);
  await p.goto(url, {timeout:90000});
  await p.evaluate(() => { localStorage.clear(); });
  await p.reload(); await p.waitForTimeout(2000);

  const setSort = async (slot, mode, sec) => {
    await p.evaluate(({slot, sec}) => {
      secTab = sec || slotSec(slot);
      activeSlot = slot;
      renderAll();
      document.querySelector(`[data-sort="${slot}"]`)?.scrollIntoView({block:'center'});
    }, {slot, sec});
    await p.selectOption(`[data-sort="${slot}"]`, mode, {force:true});
  };

  const slots = await p.evaluate(() => CAT.slots.map(s => s.id));
  // every slot has a sort menu with the three common options
  for (const s of slots) {
    const opts = await p.$$eval(`[data-sort="${s}"] option`, els => els.map(e => ({v:e.value, t:e.textContent})));
    assert(opts.length >= 3, s + ' missing sort menu');
    assert(opts.some(o => o.v === 'price-asc' && o.t === 'Price low to high'), s + ' missing price-asc');
    assert(opts.some(o => o.v === 'price-desc' && o.t === 'Price high to low'), s + ' missing price-desc');
    assert(opts.some(o => o.v === 'discount' && o.t === 'Biggest discount'), s + ' missing discount');
    assert(opts.some(o => o.v === 'brand' && o.t === 'Brand A-Z'), s + ' missing brand');
    assert(opts.some(o => o.v === 'featured' && o.t === 'Featured'), s + ' missing featured');
  }
  const extra = {
    barrel:['length','Length'], handguard:['length','Length'], suppressor:['length','Length'],
    muzzle:['length','Length'], stock:['length','Length'], light:['length','Length'],
    mag:['capacity','Capacity'], optic:['mag','Magnification'], mount:['height','Height'],
    trigger:['stages','Stages'], selector:['throw','Throw'], upper:['length','Length'], sling:['points','Points'],
  };
  for (const [s, [v, label]] of Object.entries(extra)) {
    const opts = await p.$$eval(`[data-sort="${s}"] option`, els => els.map(e => ({v:e.value, t:e.textContent})));
    assert(opts.some(o => o.v === v && o.t === label), s + ' missing ' + label);
  }
  const gripOpts = await p.$$eval('[data-sort="grip"] option', els => els.map(e => e.value));
  assert(!gripOpts.includes('length') && !gripOpts.includes('capacity'), 'grip should not have a dimension sort');

  // default is price low to high, and lists are actually sorted that way (None first on optional)
  const def = await p.evaluate(() => CAT.slots.map(s => ({id:s.id, selected: document.querySelector(`[data-sort="${s.id}"]`).value, defaultSort: DEFAULT_SORT})));
  assert(def.every(s => s.selected === 'price-asc' && s.defaultSort === 'price-asc'), 'default should be price-asc: ' + JSON.stringify(def.filter(s => s.selected !== 'price-asc')));

  const barrelPrices = await p.evaluate(() => {
    const ids = optEls('barrel').map(e => e.dataset.pick.split(':')[1]);
    return ids.map(id => unitPrice(byId[id]));
  });
  const barrelSorted = barrelPrices.slice().sort((a,b) => a-b);
  assert(JSON.stringify(barrelPrices) === JSON.stringify(barrelSorted), 'barrel not price-asc: ' + barrelPrices);

  const supIds = await p.evaluate(() => optEls('suppressor').map(e => e.dataset.pick.split(':')[1]));
  assert(supIds[0] === '', 'None should be first on suppressor, got ' + supIds[0]);
  const supPrices = await p.evaluate(() => optEls('suppressor').slice(1).map(e => unitPrice(byId[e.dataset.pick.split(':')[1]])));
  assert(JSON.stringify(supPrices) === JSON.stringify(supPrices.slice().sort((a,b)=>a-b)), 'suppressor parts not price-asc after None');

  // Biggest discount: largest % off first, then no-discount / no-live-price by price-asc; None stays first
  await p.waitForFunction(() => typeof liveState !== 'undefined' && liveState !== 'loading', {timeout:15000});
  await setSort('barrel', 'discount', 'upper');
  const disc = await p.evaluate(() => {
    const rows = optEls('barrel').map(e => {
      const p = byId[e.dataset.pick.split(':')[1]];
      return {id:p.id, amt:discountAmt(p), price:unitPrice(p), badge:salePct(p)};
    });
    const expected = rows.slice().sort((a,b) => (b.amt - a.amt) || (a.price - b.price));
    const saleFirst = rows.findIndex(r => r.amt === 0);
    const lastSale = saleFirst === -1 ? rows.length - 1 : saleFirst - 1;
    return {rows, ok: JSON.stringify(rows.map(r => r.id)) === JSON.stringify(expected.map(r => r.id)),
      hasSale: rows.some(r => r.amt > 0), firstAmt: rows[0]?.amt, saleFirst, lastSaleAmt: lastSale >= 0 ? rows[lastSale].amt : null};
  });
  assert(disc.hasSale, 'need at least one barrel on sale to test discount sort: ' + JSON.stringify(disc.rows));
  assert(disc.ok, 'barrel discount sort failed: ' + JSON.stringify(disc.rows));
  assert(disc.firstAmt > 0, 'first barrel should be discounted');

  await setSort('suppressor', 'discount', 'upper');
  const supDisc = await p.evaluate(() => {
    const ids = optEls('suppressor').map(e => e.dataset.pick.split(':')[1]);
    const rows = ids.slice(1).map(id => ({id, amt:discountAmt(byId[id]), price:unitPrice(byId[id])}));
    const expected = rows.slice().sort((a,b) => (b.amt - a.amt) || (a.price - b.price));
    return {none: ids[0], ok: JSON.stringify(rows.map(r => r.id)) === JSON.stringify(expected.map(r => r.id))};
  });
  assert(supDisc.none === '', 'None should stay first on suppressor discount sort');
  assert(supDisc.ok, 'suppressor discount sort failed');

  // Brand A-Z
  await setSort('barrel', 'brand', 'upper');
  const brands = await p.evaluate(() => optEls('barrel').map(e => e.querySelector('.s').textContent.split(' · ')[0]));
  const brandsSorted = brands.slice().sort((a,b) => a.localeCompare(b, undefined, {sensitivity:'base'}));
  assert(JSON.stringify(brands) === JSON.stringify(brandsSorted), 'barrel brand sort failed: ' + brands);

  // Length on barrels
  await setSort('barrel', 'length', 'upper');
  const lens = await p.evaluate(() => optEls('barrel').map(e => byId[e.dataset.pick.split(':')[1]].spec.length));
  assert(JSON.stringify(lens) === JSON.stringify(lens.slice().sort((a,b)=>a-b)), 'barrel length sort failed: ' + lens);

  // Capacity on mags
  await setSort('mag', 'capacity', 'lower');
  const caps = await p.evaluate(() => optEls('mag').map(e => byId[e.dataset.pick.split(':')[1]].spec.rounds));
  assert(JSON.stringify(caps) === JSON.stringify(caps.slice().sort((a,b)=>a-b)), 'mag capacity sort failed: ' + caps);

  // Magnification on optics: None first, then 1x dots, then 3x, then 6/8/10
  await setSort('optic', 'mag', 'upper');
  const mags = await p.evaluate(() => optEls('optic').map(e => {
    const id = e.dataset.pick.split(':')[1];
    return id ? opticMag(byId[id]) : 'NONE';
  }));
  assert(mags[0] === 'NONE', 'optic None not first: ' + mags);
  const nums = mags.slice(1);
  assert(JSON.stringify(nums) === JSON.stringify(nums.slice().sort((a,b)=>a-b)), 'optic mag sort failed: ' + nums);

  // selected part stays highlighted after sort; sale badge and watch still render
  await p.evaluate(() => { secTab = 'upper'; activeSlot = 'barrel'; pickPart('barrel','bcm-11-5'); });
  await setSort('barrel', 'price-desc', 'upper');
  assert(await p.$('[data-pick="barrel:bcm-11-5"].on'), 'selected barrel lost .on after sort');
  const hasPrice = await p.$('[data-pick="barrel:bcm-11-5"] .p');
  assert(hasPrice, 'price block missing on selected part');

  // included tag still works (complete lower bundles trigger)
  await p.evaluate(() => { secTab = 'lower'; showSection('lower'); pickPart('lower','bcm-lower'); });
  const incl = await p.locator('[data-pick="trigger:bcm-pnt"] .incl, [data-slot="trigger"] .incl').count();
  assert(incl > 0, 'included badge missing after sort/render');

  // persistence
  const stored = await p.evaluate(() => JSON.parse(localStorage.getItem('ar15.sort')));
  assert(stored.barrel === 'price-desc', 'barrel sort not saved: ' + JSON.stringify(stored));
  assert(stored.mag === 'capacity', 'mag sort not saved');
  assert(stored.optic === 'mag', 'optic sort not saved');
  await p.reload(); await p.waitForTimeout(2000);
  const after = await p.evaluate(() => ({
    barrel: document.querySelector('[data-sort="barrel"]').value,
    mag: document.querySelector('[data-sort="mag"]').value,
    optic: document.querySelector('[data-sort="optic"]').value,
    lens: optEls('barrel').map(e => unitPrice(byId[e.dataset.pick.split(':')[1]])),
  }));
  assert(after.barrel === 'price-desc', 'barrel sort not restored: ' + after.barrel);
  assert(after.mag === 'capacity' && after.optic === 'mag', 'other slots not restored');
  const desc = after.lens.slice().sort((a,b)=>b-a);
  assert(JSON.stringify(after.lens) === JSON.stringify(desc), 'restored barrel list not price-desc');

  // share link does not include sort
  const hash = await p.evaluate(() => { try { return encodeBuild(currentBuild()); } catch(e) { return 'ERR '+e; } });
  assert(!/sort=/.test(hash) && (hash.startsWith('v2;') || hash.startsWith('v1;')), 'share payload looks wrong: ' + hash);

  // mobile: sort control visible and not overflowing
  await p.setViewportSize({width:390, height:844});
  await p.evaluate(() => { secTab = 'upper'; activeSlot = 'barrel'; showSection('upper'); });
  const box = await p.$eval('[data-slot="barrel"] [data-sort]', el => {
    const r = el.getBoundingClientRect(), aside = document.querySelector('aside').getBoundingClientRect();
    return {w:r.width, h:r.height, left:r.left, right:r.right, asideRight:aside.right, visible: r.width>0 && r.height>=32};
  });
  assert(box.visible, 'mobile sort select not visible: ' + JSON.stringify(box));
  assert(box.right <= box.asideRight + 1, 'mobile sort select overflows aside: ' + JSON.stringify(box));

  assert(!errs.length, 'page errors: ' + errs.join(' | '));
  console.log('test-sort PASS', {slots: slots.length, extras: Object.keys(extra), default: 'price-asc'});
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
