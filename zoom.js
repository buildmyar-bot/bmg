// Hi-res close-up of each option in a slot's compare view: node zoom.js <html> <outdir> <slot,...> [az] [el]
const { chromium } = require('playwright-core');
(async () => {
  const [html, out, slots, az='0', el='0.18'] = process.argv.slice(2);
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const ctx = await b.newContext({viewport:{width:1500,height:1000}});
  await ctx.route('**/*', r => r.request().url().startsWith('file://') ? r.continue() : r.abort());
  const p = await ctx.newPage(); const errs = [];
  p.on('console', m => { if (['error','warning'].includes(m.type())) errs.push(m.text()); }); p.on('pageerror', e => errs.push('PAGEERROR '+e.message));
  await p.goto('file://' + html); await p.evaluate(()=>localStorage.clear()); await p.reload(); await p.waitForTimeout(2500);
  await p.addStyleTag({content:'.side,#side,aside,.panel{display:none!important} #view{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;z-index:5} #view > *:not(canvas){display:none!important}'});
  await p.waitForTimeout(800);
  for (const slot of slots.split(',')) {
    await p.evaluate(s => window.__ar15.compare(s), slot); await p.waitForTimeout(600);
    const n = await p.evaluate(() => window.__ar15dbg.show.children.filter(c => !c.isSprite).length);
    for (let i = 0; i < n; i++) {
      const id = await p.evaluate(([i, az, el]) => { const {THREE, camera, controls, show} = window.__ar15dbg;
        const items = show.children.filter(c => !c.isSprite); show.children.forEach(c => c.visible = c === items[i]);
        const bx = new THREE.Box3().setFromObject(items[i]), c = bx.getCenter(new THREE.Vector3()), sz = bx.getSize(new THREE.Vector3());
        const half = Math.max(sz.x / camera.aspect, sz.y) * 0.62, d = half / Math.tan(THREE.MathUtils.degToRad(camera.fov/2)) + sz.z/2;
        controls.target.copy(c); camera.position.set(c.x + d*Math.sin(az), c.y + d*el, c.z + d*Math.cos(az)); controls.update();
        let id; items[i].traverse(o => { if (o.isMesh && !id) id = o.userData.id; }); return id; }, [i, +az, +el]);
      await p.waitForTimeout(500);
      await p.screenshot({path:`${out}/${slot}-${id}.png`});
    }
  }
  console.log('ERRORS', errs); await b.close();
})();
