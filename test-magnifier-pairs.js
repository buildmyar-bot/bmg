// Magnifier height pairs: every G33/G45 with every non-magnified optic and each riser that fits it.
// Usage: node test-magnifier-pairs.js [pageUrl]
const { chromium } = require('playwright-core');
const base = process.argv[2] || 'file://' + require('path').resolve(__dirname, 'index-offline.html');
const assert = (cond, msg) => { if (!cond) throw new Error('FAIL: ' + msg); };
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  try {
    const p = await b.newPage({viewport:{width:1200,height:800}});
    const errs = [];
    p.on('pageerror', e => errs.push(e.message));
    await p.goto(base); await p.waitForTimeout(3000);
    const out = await p.evaluate(() => {
      const THREE = window.__ar15dbg.THREE;
      const nonMag = CAT.parts.optic.filter(o => !o.spec.incOnly && (o.spec.type === 'reddot' || o.spec.type === 'reflex' || (o.spec.type === 'prism' && (o.spec.mag ?? opticMag(o)) === 1)));
      const mags = CAT.parts.magnifier.filter(m => !m.spec.incOnly);
      const risers = CAT.parts.mount.filter(m => m.spec.kind === 'riser');
      const rows = [];
      const lensMid = (root, re) => {
        let lo = Infinity, hi = -Infinity;
        root.traverse(x => {
          if (!x.isMesh) return;
          const ms = Array.isArray(x.material) ? x.material : [x.material];
          const name = ms.map(m => m && m.name).join('+');
          if (!re.test(name)) return;
          const bb = new THREE.Box3().setFromObject(x);
          lo = Math.min(lo, bb.min.y); hi = Math.max(hi, bb.max.y);
        });
        return lo < Infinity ? (lo + hi) / 2 - 1.17 : null;
      };
      for (const mg of mags) for (const o of nonMag) {
        const mounts = [null, ...risers.filter(r => r.spec.fits.includes(o.id))];
        for (const mt of mounts) {
          sel = {lower:'aero-m4e1-lower', upper:'aero-m4e1-thr', barrel:'bcm-16-mid', handguard:'bcm-mcmr-15', magnifier: mg.id, optic: o.id};
          if (mt) sel.mount = mt.id;
          included = {}; spare = {}; renderAll();
          const gun = window.__ar15dbg.gun; gun.updateMatrixWorld(true);
          const roots = {};
          gun.children.forEach(c => c.traverse(x => { if (x.userData.slot && !roots[x.userData.slot]) roots[x.userData.slot] = c; }));
          const setup = magnifierSetup({optic: part('optic'), mount: part('mount')});
          const magAxis = roots.magnifier ? lensMid(roots.magnifier, /glass|lens|coat/i) : null;
          const warns = checkBuild().filter(w => w.title === 'Magnifier sits below this sight').map(w => w.title);
          const ob = roots.optic ? new THREE.Box3().setFromObject(roots.optic) : null;
          rows.push({
            mag: mg.id, optic: o.id, mount: mt ? mt.id : '',
            axis: o.spec.axis, adds: mt ? mt.spec.adds : 0,
            pos: setup.pos, magAxis: setup.axis, offset: setup.offset, taller: setup.taller,
            modelMagAxis: magAxis === null ? null : +magAxis.toFixed(3),
            warn: warns.length > 0,
            opticY: ob ? +(ob.min.y).toFixed(3) : null,
            opticTop: ob ? +(ob.max.y).toFixed(3) : null
          });
        }
      }
      return {mags: mags.map(m => m.id), optics: nonMag.map(o => o.id), rows, low: MAG_POS.low, riser: MAG_POS.riser};
    });
    console.log('MAGS', out.mags.join(','));
    console.log('OPTICS', out.optics.join(','));
    console.log('LOW', out.low.toFixed(4), 'RISER', out.riser);
    const mid = (out.low + out.riser) / 2;
    let fails = 0;
    for (const r of out.rows) {
      const h = r.axis + r.adds;
      const expectPos = Math.abs(h - out.low) < Math.abs(h - out.riser) ? 'low' : 'riser';
      const expectAxis = expectPos === 'low' ? out.low : out.riser;
      const expectOff = +(h - expectAxis).toFixed(3);
      const expectWarn = h > out.riser + 0.15;
      const ok = r.pos === expectPos && Math.abs(r.offset - expectOff) < 0.002 && r.warn === expectWarn && r.modelMagAxis !== null && Math.abs(r.modelMagAxis - expectAxis) < 0.01;
      if (!ok) fails++;
      console.log((ok ? 'OK ' : 'BAD') + ' ' + [r.mag, r.optic, r.mount || '-', 'real ' + h.toFixed(3), r.pos, 'off ' + r.offset, 'modelMag ' + r.modelMagAxis, r.warn ? 'warn' : 'nowarn', 'opticY ' + r.opticY].join(' | '));
    }
    assert(out.rows.length === out.mags.length * (out.optics.length + 2), 'pair count ' + out.rows.length);
    assert(!fails, fails + ' pair mismatches');
    assert(!errs.length, 'page errors: ' + errs.join('; '));
    console.log('PAIRS', out.rows.length, 'midpoint', mid.toFixed(3));
    console.log('PASS');
  } finally { await b.close(); }
})().catch(e => { console.error(e); process.exit(1); });
