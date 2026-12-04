const { chromium } = require('playwright-core');
(async () => {
  const url = process.argv[2] || 'http://localhost:8123/index.html';
  const dir = 'shots-d60/';
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1400,height:850}});
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if (m.type() === 'error' && !/favicon|prices|history/.test(m.text())) errs.push(m.text()); });
  await p.goto(url, {timeout:90000}); await p.waitForTimeout(2000);
  await p.evaluate(() => { localStorage.clear(); });
  await p.reload(); await p.waitForTimeout(3000);
  await p.click('[data-tab="saves"]');
  await p.click('[data-preset="Starter build"]');
  await p.click('[data-tab="build"]');
  await p.waitForTimeout(400);

  const mags = ['pmag-d60','pmag30','pmag30-window','pmag40','pmag20','pmag10','lancer-l5awm'];
  const clip = {x:0,y:46,width:860,height:700};
  const shot = async (pos, tgt, file) => {
    await p.evaluate(([pos,tgt]) => { const {camera, controls} = __ar15dbg; controls.target.set(...tgt); camera.position.set(...pos); controls.update(); }, [pos, tgt]);
    await p.waitForTimeout(600);
    await p.screenshot({path: dir+file, clip});
  };

  for (const id of mags) {
    await p.evaluate(id => { secTab = 'lower'; pickPart('mag', id); }, id);
    await p.waitForTimeout(800);
    const prefix = id === 'pmag-d60' ? 'd60' : 'mag-'+id;
    await shot([5.8, -3.0, 12], [5.6, -3.6, 0], prefix+'-side-close.png');
    await shot([14, 1, 13], [6.5, -3.8, 0], prefix+'-threequarter.png');
    await shot([5.6, -12, 0.4], [5.6, -2.2, 0], prefix+'-underside.png');
    if (id === 'pmag-d60') {
      await shot([5.5, -1.5, 22], [5.5, -3.4, 0], 'd60-side.png');
    }
  }
  // PMAG 30 vs D-60 side-by-side later; also a buffer/trigger side close on the starter (d60 last)
  await p.evaluate(() => pickPart('mag','pmag-d60'));
  await p.waitForTimeout(600);
  await shot([3.2, -1.2, 10], [3.0, -1.4, 0], 'd60-trigger-side.png');
  await shot([0.5, 0.2, 9], [0.0, -0.2, 0], 'd60-buffer-side.png');

  console.log('ERRS', errs);
  await b.close();
  if (errs.length) process.exit(1);
})().catch(e => { console.error(e); process.exit(1); });
