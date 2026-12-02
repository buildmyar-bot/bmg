const { chromium } = require('playwright-core');
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const ctx = await b.newContext({viewport:{width:1400,height:850}});
  await ctx.route('**/*', r => r.request().url().startsWith('file:///workspace/ar15-builder/index.html') ? r.continue() : r.abort());
  const p = await ctx.newPage(); const errs = [];
  p.on('console', m => { if (['error','warning'].includes(m.type())) errs.push(m.text()); }); p.on('pageerror', e => errs.push('PAGEERROR '+e.message));
  await p.goto('file:///workspace/ar15-builder/index.html'); await p.evaluate(()=>localStorage.clear()); await p.reload(); await p.waitForTimeout(3000);
  const view = await p.$('#view');
  await p.screenshot({path:'screenshot.png'});
  const slots = (process.argv[2]||'handguard,optic,stock,mag,grip,charging,muzzle,upper,lower,barrel,trigger,bcg').split(',');
  for (const s of slots) { await p.evaluate(s => window.__ar15.compare(s), s); await p.waitForTimeout(700); await view.screenshot({path:`closeup-${s}.png`}); }
  await p.evaluate(() => window.__ar15.exitCompare());
  console.log('ERRORS', errs); await b.close();
})();
