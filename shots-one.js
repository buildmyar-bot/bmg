// node shots-one.js <slot> <partId> <outPrefix> : clean studio renders of ONE part (no labels, no rifle) from several angles
const { chromium } = require('playwright-core');
(async () => {
  const [slot, id, out] = process.argv.slice(2);
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1400,height:900}}); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8123/index.html'); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(2500);
  await p.evaluate(([slot,id]) => { pickPart(slot, id); window.__ar15.compare(slot); }, [slot,id]); await p.waitForTimeout(800);
  // keep only the chosen part, drop labels, center it
  await p.evaluate(id => { const {show, camera, controls, THREE} = window.__ar15dbg;
    [...show.children].forEach(c => { let keep = false; c.traverse(o => { if (o.userData?.id === id) keep = true; }); if (!keep) show.remove(c); });
    const m = show.children[0]; m.position.set(0,0,0); m.rotation.set(0,0,0); m.updateMatrixWorld(true);
    const bx = new THREE.Box3().setFromObject(m), c = bx.getCenter(new THREE.Vector3()); m.position.sub(c);
    window.__one = {m, size: bx.getSize(new THREE.Vector3())};
    document.querySelectorAll('#viewSel,#viewHint,#exitCompare,.vtools').forEach(e => e.style.display = 'none');
    document.querySelector('#view').style.background = 'radial-gradient(120% 100% at 50% 40%,#f4f5f7 0%,#d9dce1 100%)'; }, id);
  const view = await p.$('#view');
  const shots = {left:[Math.PI, 0.0, 0], right:[0, 0.0, 0], 'left-3q':[Math.PI - 0.55, 0.28, 0], 'right-3q':[0.55, 0.28, 0], top:[0, 1.25, 0]};
  for (const [n,[ry,rx]] of Object.entries(shots)) {
    await p.evaluate(([ry,rx]) => { const {camera, controls} = window.__ar15dbg; const {m, size} = window.__one;
      m.rotation.set(0, 0, 0); const d = Math.max(size.x, size.y*1.7)*2.15;
      controls.target.set(0,0,0); camera.position.set(Math.sin(ry)*d*Math.cos(rx), Math.sin(rx)*d, Math.cos(ry)*d*Math.cos(rx)); camera.lookAt(0,0,0); controls.update(); window.__ar15.redraw(); }, [ry,rx]);
    await p.waitForTimeout(700); await view.screenshot({path:`${out}-${n}.png`});
  }
  console.log('ERRORS', errs); await b.close();
})();
