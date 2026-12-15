// Multi-retailer prices: best (lowest in-stock) price drives the row and the total, details list every store, single-store parts are unchanged.
// Usage: node test-multi.js [baseUrl]   (default http://localhost:8123/index.html)
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const fs = require('fs');
const base = process.argv[2] || 'http://localhost:8123/index.html';
let failed = 0;
const assert = (c, m) => { if (!c) { failed++; console.error('FAIL:', m); } else console.log('ok  ', m); };
const real = JSON.parse(fs.readFileSync('data/prices.json', 'utf8'));
const t = iso => '2026-12-11T14:00:00Z';
const off = (retailer, price, inStock, status = 'ok', extra = {}) => ({retailer, url: 'https://' + retailer.toLowerCase().replace(/\W/g, '') + '.test/p', price, regular: null, inStock, checkedAt: t(), status, note: status === 'ok' ? null : 'x', ...extra});
function fake() {
  const d = JSON.parse(JSON.stringify(real));
  const offers = [off('Alpha', 15.95, true, 'ok', {baseline: true}), off('Bravo', 14.20, true), off('Charlie', 12.00, false, 'ok', {regular: 16.99}), off('Delta', null, null, 'blocked')];
  d.parts['pmag30'] = {url: offers[1].url, checkedAt: t(), price: 14.20, regular: null, inStock: true, status: 'ok', note: null, offers, bestRetailer: 'Bravo'};
  d.parts['bcm-grip-mod3'] = {url: 'https://bravocompanyusa.com/bcm-grip-mod-3-black/', checkedAt: t(), price: 19.95, regular: null, inStock: true, status: 'ok', note: null};   // old format
  d.parts['magpul-moe-sl'] = {url: 'https://a.test/x', checkedAt: t(), price: 66.45, regular: null, inStock: true, status: 'ok', note: null,
    offers: [off('Alpha', 66.45, true, 'ok', {baseline: true}), off('Echo', null, null, 'unavailable')]};   // two stores, only one readable
  return d;
}
(async () => {
  const b = await chromium.launch({executablePath: '/usr/bin/google-chrome', args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']});
  const errs = [];
  async function open(prices, vp = {width: 1440, height: 900}) {
    const ctx = await b.newContext({viewport: vp}); const p = await ctx.newPage();
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/favicon|prices\.json|history\.json/.test(m.text())) errs.push(m.text()); });
    if (prices) await p.route('**/data/prices.json', r => r.fulfill({contentType: 'application/json', body: JSON.stringify(prices)}));
    await seedStarter(b, p, base);
    await p.goto(base); await p.evaluate(() => localStorage.clear()); await p.reload();
    await p.waitForFunction(() => typeof liveState !== 'undefined' && liveState !== 'loading', {timeout: 15000}); await p.waitForTimeout(800);
    return p;
  }
  const show = (p, slot, id) => p.evaluate(([slot, id]) => { pickPart(slot, id); secTab = stepOf(slot); activeSlot = slot; infoOpen = ''; renderAll(); }, [slot, id]);
  const vis = (p, sel) => p.evaluate(sel => { const e = document.querySelector(sel); return !!e && e.checkVisibility() && e.getClientRects().length > 0; }, sel);

  // ---- synthetic data: 4 stores for the magazine, an old-format entry, a two-store entry with one unreadable store ----
  let p = await open(fake());
  await show(p, 'mag', 'pmag30');
  const row = await p.evaluate(() => ({pick: document.querySelector('.slot[data-slot="mag"] .opt.on .p').innerText.replace(/\s+/g, ' '), total: total(), live: live('pmag30').price}));
  assert(/^\$14\.20/.test(row.pick) && /4 stores|3 stores/.test(row.pick), 'option row shows the lowest in-stock price with a store count: ' + row.pick);
  assert(/3 stores/.test(row.pick), 'store count counts only readable prices (3 of 4): ' + row.pick);
  assert(row.live === 14.20, 'live() = the best offer ($14.20), not the cheaper out-of-stock $12.00');
  const expected = await p.evaluate(() => totalOf(sel, included, false) - byId['pmag30'].price + 14.20 - CAT.slots.reduce((t, s) => { const id = sel[s.id], q = id && byId[id]; if (!q || id === 'pmag30') return t; if (included?.[s.id] && byId[included[s.id]]?.includes?.some(i => i.slot === s.id && i.part === id)) return t; const e = live(id); return t + (e ? q.price - e.price : 0); }, 0));
  assert(Math.abs(row.total - expected) < 0.005, 'the total uses the lowest price: ' + row.total.toFixed(2) + ' vs ' + expected.toFixed(2));
  await p.click('.slot[data-slot="mag"] .opt.on .info'); await p.waitForTimeout(200);
  const d = await p.evaluate(() => { const rows = [...document.querySelectorAll('.det .offer')]; return {n: rows.length, best: rows.filter(r => r.classList.contains('best')).map(r => r.innerText.replace(/\s+/g, ' ')), first: rows[0]?.innerText.replace(/\s+/g, ' '),
    hrefs: rows.map(r => r.getAttribute('href')), last: rows[rows.length - 1]?.innerText.replace(/\s+/g, ' '), head: document.querySelector('.det .dh')?.innerText, text: rows.map(r => r.innerText.replace(/\s+/g, ' ')),
    newtab: rows.every(r => r.target === '_blank' && /noopener/.test(r.rel))}; });
  assert(d.n === 4, 'details list all 4 stores: ' + d.n);
  assert(d.best.length === 1 && /Bravo/.test(d.best[0]) && /Lowest/i.test(d.best[0]) && /\$14\.20/.test(d.best[0]), 'exactly one store highlighted as Lowest (Bravo $14.20): ' + d.best);
  assert(/Bravo/.test(d.first), 'the lowest store is listed first: ' + d.first);
  assert(d.hrefs[0] === 'https://bravo.test/p' && d.newtab, 'the lowest store is linked (new tab, noopener)');
  assert(d.text.some(x => /Charlie/.test(x) && /\$12\.00/.test(x) && /Out of stock/.test(x) && !/Lowest/i.test(x)), 'cheaper out-of-stock store is listed but not highlighted: ' + d.text.join(' | '));
  assert(/Delta/.test(d.last) && /not readable/.test(d.last), 'a blocked store is listed as not readable, last: ' + d.last);
  assert(/Where to buy · 3 stores/i.test(d.head), 'section heading: ' + d.head);
  const kv = await p.evaluate(() => document.querySelector('.det .kv').innerText.replace(/\s+/g, ' '));
  assert(/Price now \$14\.20/.test(kv) && /MSRP \$15\.95/.test(kv), 'Price now / MSRP rows still show: ' + kv);
  // collapsed slot row: price + hint, no clutter
  await p.evaluate(() => { activeSlot = ''; renderAll(); });
  const rowTxt = await p.evaluate(() => document.querySelector('.slot[data-slot="mag"] .slot-h .pr').innerText.replace(/\s+/g, ' '));
  assert(/^\$14\.20 3 stores$/.test(rowTxt), 'slot row shows the best price plus "3 stores": ' + rowTxt);
  const sum = await p.evaluate(() => { showTab('list'); return [...document.querySelectorAll('#pane-list tbody tr')].find(r => /PMAG 30/.test(r.innerText))?.innerText.replace(/\s+/g, ' '); });
  assert(/\$14\.20/.test(sum || ''), 'Summary tab uses the lowest price too: ' + sum);

  // ---- old format and single-store parts look exactly as before ----
  await p.evaluate(() => { showTab('build'); }); await show(p, 'grip', 'bcm-grip-mod3'); await p.click('.slot[data-slot="grip"] .opt.on .info'); await p.waitForTimeout(150);
  const one = await p.evaluate(() => ({hint: !!document.querySelector('.slot[data-slot="grip"] .opt.on .stores'), panel: !!document.querySelector('.det .offers'), heading: [...document.querySelectorAll('.det .dh')].map(e => e.innerText)}));
  assert(!one.hint && !one.panel && !/Where to buy/i.test(one.heading.join()), 'old-format part: no store hint, no Where to buy panel: ' + JSON.stringify(one));
  await show(p, 'stock', 'magpul-moe-sl'); await p.evaluate(() => { activeSlot = 'stock'; renderAll(); }); await p.click('.slot[data-slot="stock"] .opt.on .info'); await p.waitForTimeout(150);
  const two = await p.evaluate(() => ({hint: !!document.querySelector('.slot[data-slot="stock"] .opt.on .stores'), rows: document.querySelectorAll('.det .offer').length, head: document.querySelector('.det .dh')?.innerText, dim: !!document.querySelector('.det .offer.dim')}));
  assert(!two.hint && two.rows === 2 && two.dim && /1 store$/i.test(two.head), 'one readable store of two: no "N stores" hint, both listed, unreadable one dimmed: ' + JSON.stringify(two));
  await p.context().close();

  // ---- mobile: details fit ----
  p = await open(fake(), {width: 390, height: 844});
  await show(p, 'mag', 'pmag30'); await p.click('.slot[data-slot="mag"] .opt.on .info'); await p.waitForTimeout(300);
  const m = await p.evaluate(() => ({over: document.documentElement.scrollWidth - innerWidth, offerOver: [...document.querySelectorAll('.det .offer')].some(r => r.scrollWidth > r.clientWidth + 1)}));
  assert(m.over <= 1 && !m.offerOver, 'mobile: store lines fit without sideways scrolling: ' + JSON.stringify(m));
  await p.context().close();

  // ---- the real committed data ----
  let bad = [], multi = 0;
  for (const [id, e] of Object.entries(real.parts)) {
    if (!Array.isArray(e.offers)) continue; multi++;
    const ok = e.offers.filter(o => o.status === 'ok' && o.price > 0), pool = ok.filter(o => o.inStock !== false), best = (pool.length ? pool : ok).sort((a, b) => a.price - b.price)[0];
    if (best ? (e.price !== best.price || e.status !== 'ok') : e.status === 'ok') bad.push(id);
    for (const k of ['retailer', 'url', 'price', 'regular', 'inStock', 'checkedAt', 'status', 'note']) if (!e.offers.every(o => k in o)) bad.push(id + ':' + k);
  }
  assert(multi > 0 && bad.length === 0, `real data: ${multi} multi-store parts, top-level price = lowest in-stock offer everywhere ${bad.join(',')}`);
  p = await open(null);
  const cnt = await p.evaluate(() => Object.keys(LIVE.parts).filter(id => offersOf(id).length).length);
  assert(cnt === multi, 'the page reads the real multi-store entries: ' + cnt);
  await p.context().close();

  assert(!errs.length, 'no page errors: ' + errs.join(' | '));
  await b.close();
  if (failed) { console.error(failed + ' check(s) failed'); process.exit(1); }
  console.log('test-multi PASS');
})().catch(e => { console.error(e); process.exit(1); });
