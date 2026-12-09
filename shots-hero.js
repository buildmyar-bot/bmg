// node shots-hero.js <prefix> [finish] : hero renders of the default build (left/right/close) into previews/
// PICK='upper=aero-m4e1-thr,handguard=dd-mfr-15' swaps parts in the default build first
const { chromium } = require('playwright-core');
const pre = process.argv[2] || 'after';
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1500,height:900}}); const errs = [];
  p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8123/index.html'); await p.evaluate(()=>localStorage.clear());
  if (process.argv[3]) await p.evaluate(f => localStorage.setItem('ar15.finish', f), process.argv[3]);
  await p.reload(); await p.waitForTimeout(3500);
  if (process.env.PICK) { await p.evaluate(pk => { for (const kv of pk.split(',')) { const [s, id] = kv.split('='); pickPart(s, id); } }, process.env.PICK); await p.waitForTimeout(2500); }
  await p.evaluate(() => { selectSlot(''); });
  const view = await p.$('#view');
  const cams = {side:[[9,0.5,46],[9,-1.2,0]], close:[[2,1.5,15],[3.5,-1.5,0]], front:[[24,4,16],[14,0,0]], left:[[6,3,-40],[8,-1,0]], full:[[7,0.6,68],[7,-1.6,0]], fullL:[[7,0.6,-68],[7,-1.6,0]], rear34:[[-17,4,20],[-3,-2,0]], grip34:[[-3,1,16],[0.5,-2.5,0]]};
  for (const [n,[pos,tgt]] of Object.entries(cams)) {
    await p.evaluate(([pos,tgt]) => { const {camera, controls} = window.__ar15dbg; controls.target.set(...tgt); camera.position.set(...pos); controls.update(); window.__ar15.redraw(); }, [pos,tgt]);
    await p.waitForTimeout(900); await view.screenshot({path:`previews/${pre}-hero-${n}.png`});
  }
  console.log('ERRORS', errs); await b.close();
})();
