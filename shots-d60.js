const { chromium } = require('playwright-core');
(async () => {
  const url = process.argv[2] || 'http://localhost:8123/index.html';
  const dir = 'shots-d60/';
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1400,height:850}});
  const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto(url, {timeout:90000}); await p.waitForTimeout(3000);
  await p.evaluate(() => { localStorage.clear(); });
  await p.reload(); await p.waitForTimeout(3000);
  await p.click('[data-tab="saves"]');
  await p.click('[data-preset="Starter build"]');
  await p.click('[data-tab="build"]');
  await p.waitForTimeout(400);
  await p.evaluate(() => { secTab = 'lower'; pickPart('mag','pmag-d60'); });
  await p.waitForTimeout(1200);
  const ok = await p.evaluate(() => ({id: sel.mag, warns: checkBuild().filter(w => w.level !== 'info').map(w => w.title), hasModel: !!__ar15dbg.gun.children.find(c => { let f=false; c.traverse(o=>{ if(o.userData&&o.userData.id==='pmag-d60') f=true; }); return f; })}));
  console.log('state', ok);
  await p.evaluate(() => selectSlot('mag'));
  const shot = async (pos, tgt, file, clip) => {
    await p.evaluate(([pos,tgt]) => { const {camera, controls} = __ar15dbg; controls.target.set(...tgt); camera.position.set(...pos); controls.update(); }, [pos, tgt]);
    await p.waitForTimeout(800);
    const opt = {path: dir+file};
    if (clip) opt.clip = clip;
    await p.screenshot(opt);
  };
  const clip = {x:0,y:46,width:860,height:700};
  // side (camera on +z, looking at the right side of the rifle — same as feat01)
  await shot([5.5, -1.5, 22], [5.5, -3.4, 0], 'd60-side.png', clip);
  // front: pulled back so the full cap and tower are in frame
  await shot([18, -3.5, 0.2], [8.0, -4.8, 0], 'd60-front.png', clip);
  // rear: below the grip, looking forward at the rear cap
  await shot([2.2, -11, 0.2], [4.3, -5.8, 0], 'd60-rear.png', clip);
  // 3/4 (front-right, similar to Magpul catalog hero)
  await shot([14, 1, 13], [6.5, -3.8, 0], 'd60-threequarter.png', clip);
  // tighter side close-up of magwell, drum and grip
  await shot([5.8, -3.0, 12], [5.6, -3.6, 0], 'd60-side-close.png', clip);
  // compare view of magazines
  await p.evaluate(() => scene3d.compare('mag'));
  await p.waitForTimeout(1500);
  await p.screenshot({path: dir+'d60-compare.png'});
  console.log('ERRS', errs);
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
