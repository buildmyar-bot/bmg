// node shots-one.js <slot> <partId> <outPrefix> [angles] : clean studio renders of ONE part (no labels, no rifle) from several angles
// TELE=1 uses a 12-degree lens (near-orthographic, like the maker's product photos)
// STRIPPED=1 hides the installed pins/controls (groups 'lpkParts' / 'upkParts') to match a stripped-receiver product photo
const { chromium } = require('playwright-core');
(async () => {
  const [slot, id, out, only] = process.argv.slice(2);
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:1400,height:900}, deviceScaleFactor: +process.env.DSF || 1}); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('http://127.0.0.1:' + (process.env.PORT || 8123) + '/index.html'); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(2500);
  await p.evaluate(([slot,id]) => { pickPart(slot, id); window.__ar15.compare(slot); }, [slot,id]); await p.waitForTimeout(800);
  // keep only the chosen part, drop labels, center it
  await p.evaluate(([id, STRIP]) => { const {show, camera, controls, THREE} = window.__ar15dbg;
    [...show.children].forEach(c => { let keep = false; c.traverse(o => { if (o.userData?.id === id) keep = true; }); if (!keep) show.remove(c); });
    const m = show.children[0]; if (STRIP) m.traverse(o => { if (o.name === 'lpkParts' || o.name === 'upkParts') o.visible = false; }); m.position.set(0,0,0); m.rotation.set(0,0,0); m.updateMatrixWorld(true);
    const bx = new THREE.Box3().setFromObject(m), c = bx.getCenter(new THREE.Vector3()); m.position.sub(c);
    m.traverse(o => { if (o.isMesh) o.material = o.material.clone(); });   // drop the lower-interior clip shader (the part sits at world 0 here, inside the lower's clip volumes)
    window.__one = {m, size: bx.getSize(new THREE.Vector3())};
    document.querySelectorAll('#viewSel,#viewHint,#exitCompare,.vtools').forEach(e => e.style.display = 'none');
    document.querySelector('#view').style.background = 'radial-gradient(120% 100% at 50% 40%,#f4f5f7 0%,#d9dce1 100%)'; }, [id, !!process.env.STRIPPED]);
  if (process.env.CUTREG) await p.evaluate((r) => { const [x0,x1,y0,y1] = r.split(',').map(Number); window.__one.m.traverse(o => { if (!o.isMesh || o.material.name !== 'polymer' || o.geometry.attributes.position.count < 2000) return; const P = o.geometry.attributes.position, I = o.geometry.index; const keep = [], red = [];
      for (let t = 0; t < I.count; t += 3) { const a=I.getX(t), b=I.getX(t+1), c=I.getX(t+2); const x=(P.getX(a)+P.getX(b)+P.getX(c))/3, y=(P.getY(a)+P.getY(b)+P.getY(c))/3; const inR = x>x0&&x<x1&&y>y0&&y<y1; (inR ? red : keep).push(a,b,c); }
      console.log('removed tris', red.length/3); o.geometry.setIndex(keep); }); window.__ar15.redraw(); }, process.env.CUTREG);
  if (process.env.NORMALMAT) await p.evaluate((NM) => { const T = window.__ar15dbg.THREE; window.__one.m.traverse(o => { if (o.isMesh && o.material.name === 'polymer') o.material = (NM==='lambert' ? new T.MeshLambertMaterial({color:0x888888, side:T.DoubleSide}) : NM==='std' ? new T.MeshStandardMaterial({color:0x888888, roughness:0.7, side:T.DoubleSide}) : NM==='stdfront' ? new T.MeshStandardMaterial({color:0x888888, roughness:0.7}) : new T.MeshNormalMaterial({side: T.DoubleSide})); }); window.__ar15.redraw(); }, process.env.NORMALMAT);
  if (process.env.NOSHADOW) await p.evaluate(() => { window.__one.m.traverse(o => { if (o.isMesh) { o.receiveShadow = false; o.castShadow = false; o.material.needsUpdate = true; } }); window.__ar15.redraw(); });
  if (process.env.NOENV) await p.evaluate(() => { window.__one.m.traverse(o => { if (o.isMesh) { o.material.envMapIntensity = 0; o.material.needsUpdate = true; } }); window.__ar15.redraw(); });
  if (process.env.MATFIX) await p.evaluate((mf) => { window.__one.m.traverse(o => { if (o.isMesh && o.material.name === 'polymer') { const m = o.material.clone(); if (mf.includes('nobump')) { m.bumpMap = null; } if (mf.includes('rough')) m.roughness = 0.7; if (mf.includes('single')) m.side = 0; if (mf.includes('envoff')) m.envMapIntensity = 0; m.needsUpdate = true; o.material = m; } }); window.__ar15.redraw(); }, process.env.MATFIX);
  if (process.env.HIDE_ALL) await p.evaluate(() => { window.__one.m.visible = false; window.__ar15.redraw(); });
  if (process.env.HIDE_SRC) await p.evaluate(h => window.__one.m.traverse(o => { if (o.userData?.src === h) o.visible = false; }), process.env.HIDE_SRC);
  if (process.env.LIST) console.log(await p.evaluate(() => { const o=[]; window.__one.m.traverse(n => { if (n.isMesh) { const b=new window.__ar15dbg.THREE.Box3().setFromObject(n); o.push((n.material.name||n.material.type)+' '+n.geometry.attributes.position.count+' '+b.min.toArray().map(v=>v.toFixed(2))+' / '+b.max.toArray().map(v=>v.toFixed(2))); } }); return o.join('\n'); }));
  const view = await p.$('#view');
  const shots = {left:[Math.PI, 0.0, 0], right:[0, 0.0, 0], 'left-3q':[Math.PI - 0.55, 0.28, 0], 'right-3q':[0.55, 0.28, 0], top:[0, 1.25, 0], 'rear-3q':[-0.75, 0.3, 0], bottom:[0, -1.4, 0], 'rear-left':[Math.PI + 0.62, 0.30, 0], 'front-left':[Math.PI - 1.15, 0.22, 0], 'front-right':[1.15, 0.22, 0], 'low-right':[0.6, -0.35, 0], front:[Math.PI/2, 0.0, 0], rear:[-Math.PI/2, 0.0, 0], pfl:[Math.PI - 0.87, 0.30, 0], pfr:[0.87, 0.30, 0], prl:[Math.PI + 0.87, 0.30, 0], prr:[-0.87, 0.30, 0]};
  const want = only ? only.split(',') : ['left','right','left-3q','right-3q','top'];
  if (process.env.BISECT) { const N = await p.evaluate(() => { let i=0; window.__one.m.traverse(n => { if (n.isMesh) n.userData.bi = i++; }); return i; });
    await p.evaluate(() => { const {camera, controls} = window.__ar15dbg; const {size} = window.__one; const d = Math.max(size.x, size.y*1.7)*2.15*(32/12); camera.fov = 12; camera.updateProjectionMatrix(); controls.target.set(0,0,0); camera.position.set(0,0,-d); camera.lookAt(0,0,0); controls.update(); });
    for (let k=0;k<N;k++) { await p.evaluate(k => { window.__one.m.traverse(n => { if (n.isMesh) n.visible = n.userData.bi !== k; }); window.__ar15.redraw(); }, k); await p.waitForTimeout(300); await view.screenshot({path:`${out}-bi${k}.png`}); }
    console.log('N', N); await b.close(); return; }
  for (const n of want) { const [ry,rx] = shots[n];
    await p.evaluate(([ry,rx,TELE]) => { const {camera, controls} = window.__ar15dbg; const {m, size} = window.__one;
      m.rotation.set(0, 0, 0); const tele = TELE ? 32/12 : 1; if (TELE) { camera.fov = 12; camera.updateProjectionMatrix(); }   // TELE=1: long lens, like product photos
      const d = Math.max(size.x, size.y*1.7)*2.15*tele;
      controls.target.set(0,0,0); camera.position.set(Math.sin(ry)*d*Math.cos(rx), Math.sin(rx)*d, Math.cos(ry)*d*Math.cos(rx)); camera.lookAt(0,0,0); controls.update(); window.__ar15.redraw(); }, [ry,rx,!!process.env.TELE]);
    await p.waitForTimeout(700); await view.screenshot({path:`${out}-${n}.png`});
  }
  console.log('ERRORS', errs); await b.close();
})();
