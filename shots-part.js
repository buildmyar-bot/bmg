// node shots-part.js <slot> <out.png> [finishJSON] : compare view of one slot
const { chromium } = require('playwright-core');
(async () => {
  const [slot, out, fin] = process.argv.slice(2);
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1500,height:950}}); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8123/index.html'); await p.evaluate(f => { localStorage.clear(); if (f) localStorage.setItem('ar15.finish', f); }, fin || '');
  await p.reload(); await p.waitForTimeout(3000);
  await p.evaluate(s => window.__ar15.compare(s), slot); await p.waitForTimeout(1200);
  await (await p.$('#view')).screenshot({path: out}); console.log('ERRORS', errs); await b.close();
})();
