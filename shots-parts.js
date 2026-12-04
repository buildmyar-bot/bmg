const { chromium } = require('playwright-core');
(async () => {
  const url = process.argv[2] || 'http://localhost:8123/index.html';
  const dir = 'shots-parts/';
  require('fs').mkdirSync(dir, {recursive:true});
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const shot = async (page, file) => { await page.waitForTimeout(700); await page.screenshot({path: dir+file}); };
  const open = (page, slot) => page.evaluate(s => { const el = document.querySelector('[data-slot="' + s + '"]'); if (!el.classList.contains('open') && !el.classList.contains('sel')) el.querySelector('.slot-h').click(); el.scrollIntoView({block:'start'}); }, slot);
  const toWarns = page => page.evaluate(() => document.querySelector('#warns').scrollIntoView({block:'start'}));
  const go = async (page, sec, slot) => { await page.evaluate(([sec, slot]) => { activeSlot = slot; showSection(sec); scene3d?.highlight(); }, [sec, slot]); await page.waitForTimeout(500); await open(page, slot); };

  for (const [name, vp] of [['desktop', {width:1400, height:900}], ['mobile', {width:390, height:844}]]) {
    const d = await b.newPage({viewport: vp});
    await d.goto(url, {timeout:90000}); await d.waitForTimeout(2000);
    await d.evaluate(() => localStorage.clear()); await d.reload(); await d.waitForTimeout(2500);
    // 1. stripped lower with no parts kit and no buffer system
    await d.evaluate(() => { for (const s of ['lpk','bufftube','castlenut','endplate','buffer','bufferspring']) pickPart(s, null); pickPart('gasblock', null); pickPart('gastube', null); });
    await go(d, 'lower', 'lpk');
    await toWarns(d); await shot(d, name + '-stripped-lower-warnings.png');
    await go(d, 'upper', 'gasblock');
    await toWarns(d); await shot(d, name + '-bare-barrel-warnings.png');
    // 2. gas block cards (Adjustable / Fixed) sorted adjustable first
    await d.evaluate(() => applyPreset('Starter build'));
    await d.evaluate(() => { slotSort.gasblock = 'adjustable'; renderAll(); });
    await go(d, 'upper', 'gasblock');
    await shot(d, name + '-gas-blocks-adjustable.png');
    // 3. complete build, everything filled
    await d.evaluate(() => { applyPreset('Suppressed kit'); });
    await go(d, 'lower', 'bufftube');
    await shot(d, name + '-complete-lower-tab.png');
    await go(d, 'upper', 'gasblock');
    await shot(d, name + '-complete-upper-tab.png');
    await d.click('[data-tab="list"]'); await d.waitForTimeout(400);
    await shot(d, name + '-complete-parts-list.png');
    // 4. suppressor + fixed block note
    await d.evaluate(() => { applyPreset('Suppressed kit'); pickPart('gasblock', 'bcm-gb-750'); });
    await d.click('[data-tab="build"]'); await go(d, 'upper', 'gasblock');
    await d.evaluate(() => document.querySelectorAll('#warns details').forEach(x => { if (/fixed gas block/i.test(x.textContent)) x.open = true; }));
    await toWarns(d); await shot(d, name + '-suppressor-fixed-block-note.png');
    // 5. mismatch errors
    await d.evaluate(() => { applyPreset('Starter build'); pickPart('gastube', 'bcm-gt-carbine'); pickPart('gasblock', 'bcm-gb-625'); pickPart('bufftube', 'luth-commercial'); });
    await go(d, 'upper', 'gastube');
    await toWarns(d); await shot(d, name + '-mismatch-errors.png');
    if (name === 'desktop') {
      // 3D: gas system and buffer system visible when selected
      await d.evaluate(() => { applyPreset('Suppressed kit'); });
      await go(d, 'upper', 'gasblock'); await shot(d, 'desktop-3d-gas-block.png');
      await d.evaluate(() => { applyPreset('Starter build'); });
      await go(d, 'lower', 'buffer'); await shot(d, 'desktop-3d-buffer.png');
      await go(d, 'lower', 'castlenut'); await shot(d, 'desktop-3d-castle-nut.png');
      await go(d, 'upper', 'barrelnut'); await shot(d, 'desktop-3d-barrel-nut.png');
      await go(d, 'upper', 'washer'); await shot(d, 'desktop-3d-washer.png');
      await d.evaluate(() => { scene3d.compare('gasblock'); }); await shot(d, 'desktop-3d-compare-gas-blocks.png');
      await d.evaluate(() => { scene3d.exitCompare(); scene3d.compare('buffer'); }); await shot(d, 'desktop-3d-compare-buffers.png');
    }
    await d.close();
  }
  await b.close();
  console.log('shots-parts written');
})().catch(e => { console.error(e); process.exit(1); });
