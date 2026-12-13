// Headless check of the live-price UI. Usage: node test-live.js [baseUrl]   (default http://localhost:8123/index.html)
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const base = process.argv[2] || 'http://localhost:8123/index.html';
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  const p = await b.newPage({viewport:{width:1400,height:900}});
  p.on('console', m => { if (m.type()==='error' || m.type()==='warning') errs.push('console '+m.type()+': '+m.text()); });
  p.on('pageerror', e => errs.push('PAGEERROR: '+e.message));
  p.on('requestfailed', r => errs.push('REQFAILED: '+r.url()));
  p.on('response', r => { if (r.status() >= 400) errs.push('HTTP '+r.status()+' '+r.url()); });
  await seedStarter(b, p, base);
  await p.goto(base); await p.waitForTimeout(4000);
  const out = {};
  out.total = await p.textContent('#total'); out.totalMsrp = await p.textContent('#menuMsrp');   // MSRP total + live-price line live in the More menu now
  out.pbar = await p.textContent('#menuLive');
  out.saleBadgesInList = await p.$$eval('.sale-b', e => e.length);
  // open the barrel slot and a details block
  await p.click('[data-sec="upper"]'); await p.click('[data-toggle="barrel"]'); await p.click('[data-pick="barrel:bcm-16-mid"] .info').catch(e => out.detailsErr = String(e).slice(0,80));   // details panel: price history, sale, MSRP
  out.detailsHasHistory = await p.evaluate(() => /Price history/.test(document.querySelector('[data-det="bcm-16-mid"]')?.textContent || ''));
  await p.screenshot({path:'shots-live/'+(process.argv[3]||'build')+'-barrel-sales.png'});
  out.barrelStillSelected = await p.evaluate(() => JSON.parse(localStorage.getItem('ar15.selection')).barrel);
  // watch two parts then view watch tab
  for (const id of ['bcm-16-mid','bcm-mcmr-13','geissele-ssae','magpul-prs-g3']) await p.evaluate(id => { activeSlot = byId[id].slot; secTab = stepOf(activeSlot); infoOpen = id; renderSlots(checkBuild()); document.querySelector(`[data-watch="${id}"]`)?.click(); }, id).catch(()=>{});
  await p.click('[data-tab="saves"]'); await p.waitForTimeout(300);
  out.watching = await p.$$eval('.saved.hot', e => e.length);
  await p.screenshot({path:'shots-live/'+(process.argv[3]||'build')+'-watch-tab.png'});
  await p.click('[data-tab="list"]'); await p.waitForTimeout(300);
  out.listCols = await p.$$eval('#pane-list thead th', e => e.map(x => x.textContent));
  await p.screenshot({path:'shots-live/parts-list.png'});
  await p.click('[data-tab="build"]'); await p.evaluate(() => { activeSlot = 'barrel'; secTab = 'upper'; infoOpen = 'bcm-16-mid'; renderSlots(checkBuild()); }); await p.click('[data-compare="barrel"]'); await p.waitForTimeout(1500);
  out.compareVisible = await p.isVisible('#exitCompare');
  await p.screenshot({path:'shots-live/compare.png'});
  await p.click('#exitCompare'); await p.waitForTimeout(500);
  await p.click('[data-tab="guide"]'); out.guideSteps = await p.$$eval('ol.guide li', l => l.length);
  console.log(JSON.stringify(out, null, 1)); console.log('ERRORS:', JSON.stringify(errs));
  await b.close();
})();
