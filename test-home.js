// First-screen (homepage) rules. Usage: node test-home.js [baseUrl]   (default http://localhost:8123/index.html)
// ?home=auto runs the real rules even in an automated browser; without it automated browsers skip the first screen.
const { chromium } = require('playwright-core');
const base = process.argv[2] || 'http://localhost:8123/index.html';
const assert = (c, m) => { if (!c) { console.error('FAIL:', m); process.exitCode = 1; } else console.log('ok  ', m); };
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [], hosts = new Set();
  async function open(ctx, qs, hash = '') {
    const p = await ctx.newPage();
    p.on('pageerror', e => errs.push(e.message));
    p.on('request', r => { const u = new URL(r.url()); if (/^https?:$/.test(u.protocol)) hosts.add(u.host); });
    await p.goto(base.replace(/[?#].*$/, '') + qs + hash); await p.waitForTimeout(3500);
    return p;
  }
  const homeShown = p => p.evaluate(() => getComputedStyle(document.querySelector('#home')).display !== 'none' && document.documentElement.classList.contains('home-on'));
  const state = p => p.evaluate(() => ({ sel: localStorage.getItem('ar15.selection'), entered: localStorage.getItem('bmg.entered'), hash: location.hash, tab: document.querySelector('.tabs button.on')?.dataset.tab, inert: document.querySelector('header').inert, shared: window.__share?.viewingShared, canvas: !!document.querySelector('#view canvas') }));

  // 1. fresh visitor sees the first screen; nothing is saved yet
  let ctx = await b.newContext({viewport:{width:1440,height:900}});
  let p = await open(ctx, '?home=auto');
  assert(await homeShown(p), 'fresh visitor sees the first screen');
  let s = await state(p);
  assert(s.sel === null && s.entered === null, 'nothing saved while the first screen is up: ' + JSON.stringify([s.sel, s.entered]));
  assert(s.inert === true, 'builder is inert behind the first screen');
  assert(await p.evaluate(() => document.querySelectorAll('#home [data-enter]').length) === 10, '3 nav links + nav button + 2 CTAs + 4 tiles are all section links');
  const hrefs = await p.evaluate(() => [...document.querySelectorAll('#home a')].map(a => a.getAttribute('href')));
  assert(hrefs.every(h => ['#builder', '#guide', '#saved'].includes(h)), 'home links only point at real sections: ' + [...new Set(hrefs)]);
  // 2. CTA opens the builder and saves the session
  await p.click('#startBuilding'); await p.waitForTimeout(800);
  s = await state(p);
  assert(!(await homeShown(p)) && s.inert === false && s.canvas, 'CTA opens the builder');
  assert(s.entered === '1' && s.sel === '{}' && s.hash === '#builder', 'session saved after entering (a first-time visitor starts with an empty build): ' + JSON.stringify([s.sel, s.hash]));
  assert(await p.evaluate(() => Object.keys(sel).length === 0 && !document.querySelector('#emptyStage').hidden && $('#total').textContent === '$0.00'), 'CTA lands on the empty builder: no parts, $0 total, empty-state prompt shown');
  assert(await p.evaluate(() => document.querySelector('#total').textContent.startsWith('$') && document.querySelector('#slots .slot')), 'builder rendered after CTA');
  const shareUrl = await p.evaluate(() => __share.shareUrl());
  // 3. logo goes back to the first screen
  await p.click('[data-home]'); await p.waitForTimeout(300);
  assert(await homeShown(p), 'logo returns to the first screen');
  await p.close();
  // 4. returning visitor (saved session) skips it
  p = await open(ctx, '?home=auto');
  assert(!(await homeShown(p)), 'returning visitor with a saved session goes straight to the builder');
  await p.close(); await ctx.close();
  // 5. shared link in a fresh browser skips it and shows the shared build
  ctx = await b.newContext({viewport:{width:1440,height:900}});
  p = await open(ctx, '?home=auto', '#' + shareUrl.split('#')[1]);
  s = await state(p);
  assert(!(await homeShown(p)) && s.shared === true, 'shared link skips the first screen and loads the shared build');
  await p.close(); await ctx.close();
  // 6. section hashes skip it and open the right tab
  for (const [h, tab] of [['#guide', 'guide'], ['#saved', 'saves'], ['#builder', 'build']]) {
    ctx = await b.newContext({viewport:{width:1440,height:900}});
    p = await open(ctx, '?home=auto', h); s = await state(p);
    assert(!(await homeShown(p)) && s.tab === tab, h + ' opens the builder on ' + tab + ' (tab=' + s.tab + ')');
    await p.close(); await ctx.close();
  }
  // 7. nav link on the first screen
  ctx = await b.newContext({viewport:{width:390,height:844}, isMobile:true, hasTouch:true});
  p = await open(ctx, '?home=auto');
  assert(await homeShown(p), 'mobile fresh visitor sees the first screen');
  assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no horizontal overflow on mobile first screen');
  await p.tap('#home .h-strip a[href="#guide"]'); await p.waitForTimeout(600);
  s = await state(p);
  assert(!(await homeShown(p)) && s.tab === 'guide' && s.hash === '#guide', 'tile opens the guide tab');
  assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'no horizontal overflow on mobile builder');
  await p.close(); await ctx.close();
  // 8. automated browsers skip it by default (what the other suites rely on); ?home=1 forces it
  ctx = await b.newContext({viewport:{width:1440,height:900}});
  p = await open(ctx, ''); assert(!(await homeShown(p)), 'no param + automation: straight to the builder'); await p.close();
  p = await open(ctx, '?home=1'); assert(await homeShown(p), '?home=1 forces the first screen'); await p.close(); await ctx.close();
  // 9. offline: only same-origin requests (fonts/images are embedded)
  assert([...hosts].every(h => /^(localhost|127\.0\.0\.1)(:\d+)?$/.test(h)), 'only same-origin requests: ' + [...hosts]);
  assert(errs.length === 0, 'no page errors ' + JSON.stringify(errs));
  await b.close();
})();
