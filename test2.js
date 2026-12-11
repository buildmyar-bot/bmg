const { chromium } = require('playwright-core');
const fs = require('fs');
const HTML = fs.readFileSync('/workspace/ar15-builder/index.html');
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  async function run(label, vp, url, setup) {
    const ctx = await b.newContext({viewport: vp});
    const errs = [], reqs = [], blocked = [];
    await ctx.route('**/*', r => {
      const u = r.request().url();
      if (u === 'http://local.test/index.html') return r.fulfill({body: HTML, contentType: 'text/html'});
      if (u === 'http://local.test/host.html') return r.fulfill({contentType:'text/html', body:'<body style="margin:0"><iframe sandbox="allow-scripts" src="http://local.test/index.html" style="border:0;width:100vw;height:100vh"></iframe></body>'});
      if (u === 'file:///workspace/ar15-builder/index.html') return r.continue();
      blocked.push(u); return r.abort();
    });
    const p = await ctx.newPage();
    p.on('console', m => { if (['error','warning'].includes(m.type())) errs.push(m.text()); });
    p.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
    p.on('request', r => reqs.push(r.url().slice(0,80)));
    await p.goto(url); await p.waitForTimeout(3000);
    const f = url.endsWith('host.html') ? p.frames()[1] : p.mainFrame();
    const st = await f.evaluate(() => ({canvas: !!document.querySelector('#view canvas'), fail: getComputedStyle(document.querySelector('#glFail')).display,
      total: document.querySelector('#total').textContent}));
    // pick a part + save a build (exercises storage fallback in sandbox)
    await f.click('[data-sec="upper"]'); await f.click('[data-toggle="barrel"]'); await f.click('[data-pick="barrel:bcm-11-5"]'); await f.click('[data-tab="saves"]'); await f.click('#saveBuild');
    const saved = await f.$$eval('.saved', e => e.length);
    if (setup) await setup(p, f);
    console.log(label, JSON.stringify({...st, savedBuilds: saved, requests: [...new Set(reqs)], blocked, errors: errs}));
    await ctx.close();
  }
  if (process.argv[2]==='file') { await run('FILE:// (net blocked)', {width:1200,height:800}, 'file:///workspace/ar15-builder/index.html'); await b.close(); return; }
  await run('NETWORK-BLOCKED desktop', {width:1400,height:850}, 'http://local.test/index.html', async (p, f) => {
    await f.click('[data-preset="Starter build"]'); await f.click('[data-tab="build"]');
    await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(3000);
    await p.mouse.click(420, 425); await p.waitForTimeout(500);
    console.log('raycast select ->', await p.evaluate(() => activeSlot));
    await p.reload(); await p.waitForTimeout(3000);
    await p.screenshot({path:'/workspace/ar15-builder/screenshot.png'});
  });
  await run('NETWORK-BLOCKED mobile', {width:390,height:844}, 'http://local.test/index.html', async p => { await p.evaluate(()=>localStorage.clear()); await p.reload(); await p.waitForTimeout(3000); await p.screenshot({path:'/workspace/ar15-builder/screenshot-mobile.png'}); });
  await run('SANDBOXED IFRAME', {width:1200,height:800}, 'http://local.test/host.html');
  await run('FILE://', {width:1200,height:800}, 'file:///workspace/ar15-builder/index.html');
  await b.close();
})();
