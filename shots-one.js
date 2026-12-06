// node shots-one.js <slot> <partId> <outPrefix> [angles] : clean studio renders of ONE part (no labels, no rifle) from several angles
// TELE=1 uses a 12-degree lens (near-orthographic, like the maker's product photos)
// STRIPPED=1 hides the installed pins/controls (groups 'lpkParts' / 'upkParts') to match a stripped-receiver product photo
const { chromium } = require('playwright-core');
(async () => {
  const [slot, id, out, only] = process.argv.slice(2);
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1400,height:900}}); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:8123/index.html'); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(2500);
  await p.evaluate(([slot,id]) => { pickPart(slot, id); window.__ar15.compare(slot); }, [slot,id]); await p.waitForTimeout(800);
  // keep only the chosen part, drop labels, center it
  await p.evaluate(([id, STRIP]) => { const {show, camera, controls, THREE} = window.__ar15dbg;
    [...show.children].forEach(c => { let keep = false; c.traverse(o => { if (o.userData?.id === id) keep = true; }); if (!keep) show.remove(c); });
    const m = show.children[0]; if (STRIP) m.traverse(o => { if (o.name === 'lpkParts' || o.name === 'upkParts') o.visible = false; }); m.position.set(0,0,0); m.rotation.set(0,0,0); m.updateMatrixWorld(true);
    const bx = new THREE.Box3().setFromObject(m), c = bx.getCenter(new THREE.Vector3()); m.position.sub(c);
    window.__one = {m, size: bx.getSize(new THREE.Vector3())};
    document.querySelectorAll('#viewSel,#viewHint,#exitCompare,.vtools').forEach(e => e.style.display = 'none');
    document.querySelector('#view').style.background = 'radial-gradient(120% 100% at 50% 40%,#f4f5f7 0%,#d9dce1 100%)'; }, [id, !!process.env.STRIPPED]);
  const view = await p.$('#view');
  const shots = {left:[Math.PI, 0.0, 0], right:[0, 0.0, 0], 'left-3q':[Math.PI - 0.55, 0.28, 0], 'right-3q':[0.55, 0.28, 0], top:[0, 1.25, 0], 'rear-3q':[-0.75, 0.3, 0], bottom:[0, -1.4, 0], 'rear-left':[Math.PI + 0.62, 0.30, 0], 'front-left':[Math.PI - 1.15, 0.22, 0], 'front-right':[1.15, 0.22, 0]};
  const want = only ? only.split(',') : ['left','right','left-3q','right-3q','top'];
  for (const n of want) { const [ry,rx] = shots[n];
    await p.evaluate(([ry,rx,TELE]) => { const {camera, controls} = window.__ar15dbg; const {m, size} = window.__one;
      m.rotation.set(0, 0, 0); const tele = TELE ? 32/12 : 1; if (TELE) { camera.fov = 12; camera.updateProjectionMatrix(); }   // TELE=1: long lens, like product photos
      const d = Math.max(size.x, size.y*1.7)*2.15*tele;
      controls.target.set(0,0,0); camera.position.set(Math.sin(ry)*d*Math.cos(rx), Math.sin(rx)*d, Math.cos(ry)*d*Math.cos(rx)); camera.lookAt(0,0,0); controls.update(); window.__ar15.redraw(); }, [ry,rx,!!process.env.TELE]);
    await p.waitForTimeout(700); await view.screenshot({path:`${out}-${n}.png`});
  }
  console.log('ERRORS', errs); await b.close();
})();
