const { chromium } = require('playwright-core');
(async () => {
  const url = process.argv[2] || 'http://localhost:8123/index.html';
  const dir = 'shots-sort/';
  const {mkdirSync} = require('fs'); mkdirSync(dir, {recursive:true});
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const shot = async (page, file, clip) => { await page.waitForTimeout(400); await page.screenshot({path: dir+file, ...(clip?{clip}:{}) }); };

  // desktop
  const d = await b.newPage({viewport:{width:1400,height:900}});
  await d.goto(url, {timeout:90000}); await d.waitForTimeout(2000);
  await d.evaluate(() => { localStorage.clear(); });
  await d.reload(); await d.waitForTimeout(2500);
  await d.click('[data-tab="saves"]');
  await d.click('[data-preset="Starter build"]');
  await d.click('[data-tab="build"]');
  await d.evaluate(() => { secTab = 'upper'; activeSlot = 'barrel'; showSection('upper'); });
  await d.waitForTimeout(400);
  await shot(d, 'desktop-barrel-price.png');
  await d.selectOption('[data-sort="barrel"]', 'length');
  await shot(d, 'desktop-barrel-length.png');
  await d.selectOption('[data-sort="barrel"]', 'discount');
  await shot(d, 'desktop-barrel-discount.png');
  await d.evaluate(() => { secTab = 'lower'; activeSlot = 'mag'; showSection('lower'); });
  await d.selectOption('[data-sort="mag"]', 'capacity');
  await shot(d, 'desktop-mag-capacity.png');
  await d.evaluate(() => { secTab = 'upper'; activeSlot = 'optic'; showSection('upper'); });
  await d.selectOption('[data-sort="optic"]', 'mag');
  await shot(d, 'desktop-optic-mag.png');
  await d.close();

  // mobile
  const m = await b.newPage({viewport:{width:390,height:844}});
  await m.goto(url, {timeout:90000}); await m.waitForTimeout(2500);
  await m.evaluate(() => { localStorage.clear(); secTab = 'upper'; activeSlot = 'barrel'; showSection('upper'); renderAll(); });
  await m.waitForTimeout(500);
  // scroll the barrel slot into view in the aside
  await m.evaluate(() => document.querySelector('[data-slot="barrel"]')?.scrollIntoView({block:'start'}));
  await shot(m, 'mobile-barrel-price.png');
  await m.selectOption('[data-sort="barrel"]', 'length');
  await m.evaluate(() => document.querySelector('[data-slot="barrel"]')?.scrollIntoView({block:'start'}));
  await shot(m, 'mobile-barrel-length.png');
  await m.evaluate(() => { secTab = 'lower'; activeSlot = 'mag'; showSection('lower'); });
  await m.selectOption('[data-sort="mag"]', 'capacity');
  await m.evaluate(() => document.querySelector('[data-slot="mag"]')?.scrollIntoView({block:'start'}));
  await shot(m, 'mobile-mag-capacity.png');
  await m.close();
  await b.close();
  console.log('shots-sort written');
})().catch(e => { console.error(e); process.exit(1); });
