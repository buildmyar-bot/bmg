// Systematic overlap audit: builds every catalog part into a rifle (AR-15 and AR-10 lowers) and checks, for every pair of
// parts that should NOT interpenetrate, whether surface points of one lie inside the other's solid volume.
// Method: sample each mesh's vertices + triangle centroids (world space), drop points that clipToLower hides (mag/trigger/stock/grip
// inside the lower's walls), then ray-parity test (3 axes, majority vote) against every mesh of the other part; depth = shortest
// escape distance along +-x/y/z. Intended nesting (barrel in upper, suppressor over muzzle, ...) is listed in NEST below.
// Usage: node test-clip.js [baseUrl] [--json out.json] [--only slot1,slot2] [--plat ar15|ar10]
const { chromium } = require('playwright-core');
const args = process.argv.slice(2);
// Lazy web build (index.html + models/): models load asynchronously, so this synchronous audit would measure the procedural
// stand-ins for models not loaded yet (and file:// can't fetch them). When the self-contained build exists, audit that instead:
// it embeds the same model bytes, so the real models are measured.
const fs0 = require('fs'), path0 = require('path');
const offline = path0.join(__dirname, 'index-offline.html');
const base = args.find(a => /^https?:|^file:/.test(a)) || (fs0.existsSync(offline) ? 'file://' + offline : 'http://localhost:8123/index.html');
const opt = k => { const i = args.indexOf('--' + k); return i >= 0 ? args[i + 1] : null; };
const TOL = 0.03;      // inches: penetration shallower than this is contact / z-fight, not clipping
const MIN_PTS = 2;     // at least this many sampled points must be inside

// Pairs that are meant to overlap (nesting / insertion). Everything else must stay clear.
const NEST = [
  'upper|barrel','upper|bcg','upper|charging','upper|handguard','barrel|handguard','barrel|muzzle','barrel|suppressor','muzzle|suppressor',
  'barrel|bcg','bcg|charging','lower|bcg','stock|bcg','bcg|handguard','barrel|gasblock','barrel|gastube','upper|gastube','upper|gasblock','handguard|gasblock',
  'handguard|gastube','handguard|barrelnut','upper|barrelnut','barrel|barrelnut','barrel|washer','muzzle|washer','suppressor|washer','gasblock|gastube',
  'handguard|washer','barrelnut|gasblock','barrelnut|gastube','light|lightmount','optic|mount','lower|upper','upper|mount','upper|optic','upper|magnifier','upper|buis','upper|buisf',
  'lower|selector','lower|lpk','stock|lpk','lower|grip_internal',
  // hidden-inside-receiver insertions (fully enclosed by the opaque upper/lower, never visible)
  'trigger|upper','trigger|bcg','mag|upper','mag|bcg','mag|barrel','barrel|charging','qd|sling',
  'lower|trigger','lower|mag',   // fire-control group and magazine sit inside the lower's walls; clipToLower hides what is outside the cavity
  'qd|stock','qd|bufftube','qd|bcg','charging|mount','charging|optic','buis|charging',   // charging-handle shaft runs inside the rail slab, hidden      // ASAP plate is a collar around the buffer tube
  'buis|handguard','buisf|handguard','laser|handguard','mount|handguard','optic|handguard',   // clamp bases wrap the Picatinny rail they sit on (<=0.11")
].map(s => s.split('|').sort().join('|'));
// Known, explained leftovers: "slotA|slotB|partId" (partId = the subject part). Keep this list short and justified.
// Key: "subjectSlot|otherSlot|partId" or "...|direction". Only the all-accessories config may have an entry here.
const KNOWN = {
  // A rear BUIS and a red dot both want the rear of the top rail; the model keeps the optic where its mount puts it and the sight at the rear.
  'full|buis|FULL|buis in optic': 'rear BUIS and optic share the rear top-rail stretch (real builds offset the sight 45 degrees or run it in front of the optic)',
  'full|buis|FULL|optic in buis': 'same overlap, seen from the optic side',
  // Aero M4E1 (Blender model): its magwell is drawn where the real one is (centre x 5.19), so the oversized AR-10 PMAG reaches the trigger when forced into this AR-15 lower.
  'mag|trigger|pmag20-lr|trigger in mag': 'AR-10 magazine in an AR-15 lower (not a real combination)',
};
// Aero M4E1 (Blender model): the real tang slopes down 33 degrees; real grips have an angled pocket that wraps it, the app grips have a level top at y -1.95.
const KNOWN_RULE = f => (f.dir === 'lower in grip' || f.dir === 'grip in lower') && f.at && f.at[1] < -2.05 && f.at[0] > 0.3 && f.at[0] < 2.1 && f.max <= 0.45
  ? 'M4E1 sloped grip tang sits in the grip pocket (real grips wrap it)' : null;

const PAGE = function(){
  const {THREE, gun} = window.__ar15dbg;
  const ray = new THREE.Raycaster();
  const AX = [new THREE.Vector3(1,0,0), new THREE.Vector3(0,1,0), new THREE.Vector3(0,0,1)];
  const NEG = AX.map(a => a.clone().negate());
  const CLIP = {mag:1, trigger:1, stock:1, grip:1};
  const SKIP_SLOTS = {lpk:1, bufftube:1, buffer:1, bufferspring:1, castlenut:1, endplate:1, barrelnut:1};   // only drawn when selected (hidden otherwise)
  function lowerK(){ return part('lower')?.spec.platform === 'ar10' ? 1.12 : 1; }
  function clipped(p, k){   // JS copy of the clipToLower fragment test (view3d.js)
    const b = p; p = {x: p.x, y: p.y + 0.15*k, z: p.z};   // lower-group frame (pins at -0.72; the group sits 0.15" lower)
    const mx = window.__ar15dbg.magX?.() ?? 5.62;   // per-lower magwell centre (MODELS.frames)
    const [fr, ff] = window.__ar15dbg.magFoot?.() ?? [1.90, 1.90];
    const magBand = p.y < -0.48*k*0 - 0.48*k && p.y > -2.92*k && p.x > (mx - fr)*k && p.x < (mx + ff)*k && Math.abs(p.z) < 0.95*k;
    const zIn = p.y > -1.02*k ? 0.40*k : 0.51*k;
    if (magBand && !(Math.abs(p.x - mx*k) < 1.22*k && Math.abs(p.z) < zIn)) return true;
    const bufBand = p.x > -0.85*k && p.x < 0.35*k && Math.abs(b.y) < 0.80*k && Math.abs(p.z) < 0.80*k;
    if (bufBand && !(Math.hypot(b.y, p.z) < 0.52*k)) return true;
    const trgBand = p.y < -0.55*k && p.y > -1.58*k && p.x > 1.70*k && p.x < 4.55*k && Math.abs(p.z) < 0.58*k;
    if (trgBand && !(Math.abs(p.z) < 0.22*k)) return true;
    const grpBand = p.y < -0.55*k && p.y > -1.55*k && p.x > 0.80*k && p.x < 2.20*k && Math.abs(p.z) < 0.55*k;
    if (grpBand && !(Math.abs(p.z) < 0.22*k)) return true;
    return false;
  }
  function collect(){
    gun.updateMatrixWorld(true); const by = {};
    gun.traverse(o => { if (!o.isMesh || !o.userData.slot || o.visible === false) return;
      const m = o.material; if (m.transparent || o.userData.baseTransparent || (m.map && m.depthWrite === false)) return;
      if (SKIP_SLOTS[o.userData.slot]) return;
      m.side = THREE.DoubleSide; o.geometry.boundingBox || o.geometry.computeBoundingBox();
      o.userData.wb = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
      (by[o.userData.slot] ||= []).push(o); });
    return by;
  }
  function samples(mesh, cap){
    const g = mesh.geometry, pos = g.attributes.position, idx = g.index, out = [], v = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
    const n = idx ? idx.count / 3 : pos.count / 3, step = Math.max(1, Math.floor(n / cap));
    for (let t = 0; t < n; t += step) {
      const i0 = idx ? idx.getX(t*3) : t*3, i1 = idx ? idx.getX(t*3+1) : t*3+1, i2 = idx ? idx.getX(t*3+2) : t*3+2;
      a.fromBufferAttribute(pos, i0).applyMatrix4(mesh.matrixWorld); b.fromBufferAttribute(pos, i1).applyMatrix4(mesh.matrixWorld); c.fromBufferAttribute(pos, i2).applyMatrix4(mesh.matrixWorld);
      out.push(a.clone()); v.copy(a).add(b).add(c).multiplyScalar(1/3); out.push(v.clone());
    }
    return out;
  }
  const hits = (mesh, o, d) => { ray.set(o, d); const h = ray.intersectObject(mesh, false); const u = []; for (const x of h) if (!u.length || Math.abs(x.distance - u[u.length-1]) > 1e-4) u.push(x.distance); return u; };
  function inside(mesh, p){    // returns penetration depth or 0
    const bb = mesh.userData.wb; if (!bb.containsPoint(p)) return 0;
    let votes = 0, depth = 1e9;
    for (let i = 0; i < 3; i++) { const h = hits(mesh, p, AX[i]); if (h.length % 2 === 1) { votes++; depth = Math.min(depth, h[0]); } }
    if (votes < 2) return 0;
    for (let i = 0; i < 3; i++) { const h = hits(mesh, p, NEG[i]); if (h.length) depth = Math.min(depth, h[0]); }
    return depth;
  }
  function pairTest(ms, ns, k, cap){   // points of ms inside any mesh of ns
    let n = 0, max = 0, ex = null, tested = 0;
    for (const A of ms) for (const B of ns) {
      if (!A.userData.wb.intersectsBox(B.userData.wb)) continue;
      for (const p of samples(A, cap)) {
        if (!B.userData.wb.containsPoint(p)) continue;
        if (CLIP[A.userData.slot] && clipped(p, k)) continue;   // A's fragment is discarded
        if (CLIP[B.userData.slot] && clipped(p, k)) continue;   // B's fragment is discarded at p, so nothing of B is visible there
        tested++; const d = inside(B, p);
        if (d > 0) { n++; if (d > max) { max = d; ex = [+p.x.toFixed(2), +p.y.toFixed(2), +p.z.toFixed(2)]; } }
      }
    }
    return {n, max, ex};
  }
  function audit(subject, tol, minPts, nest, onlySubject){
    const by = collect(), k = lowerK(), res = [], slots = Object.keys(by);
    for (const s of slots) { if (onlySubject && s !== subject) continue;
      for (const o of slots) { if (o === s) continue;
        const key = [s, o].sort().join('|'); if (nest.includes(key)) continue;
        if (!onlySubject && s > o) continue;
        const ab = pairTest(by[s], by[o], k, 220);
        const ba = pairTest(by[o], by[s], k, 220);
        for (const [dir, r] of [[s + ' in ' + o, ab], [o + ' in ' + s, ba]]) if (r.n >= minPts && r.max >= tol) res.push({a: s, b: o, dir, n: r.n, max: +r.max.toFixed(3), at: r.ex});
      } }
    return res;
  }
  const PLAT = {
    ar15: {lower:'aero-m4e1-lower', upper:'aero-m4e1-thr', barrel:'bcm-16-mid', handguard:'bcm-mcmr-13', muzzle:'aero-a2', stock:'magpul-moe-sl', grip:'bcm-grip-mod3', trigger:'alg-act',
           mag:'pmag30-window', bcg:'bcm-bcg', charging:'bcm-ch-mod4', selector:'radian-talon', gasblock:'bcm-gb-750', gastube:'bcm-gt-mid', washer:'aero-crush'},
    ar10: {lower:'aero-m5-lower', upper:'aero-m5-upper', barrel:'aero-m5-16', handguard:'bcm-mcmr-15', muzzle:'sf-warcomp-762', stock:'magpul-moe-sl', grip:'bcm-grip-mod3', trigger:'alg-act',
           mag:'pmag30-window', bcg:'bcm-bcg', charging:'bcm-ch-mod4', selector:'radian-talon', gasblock:'bcm-gb-750', gastube:'bcm-gt-mid', washer:'aero-crush'},
  };
  const COMP = {light:{lightmount:'arisaka-inline-mlok'}, lightmount:{light:'modlite-okw'}, switch:{light:'modlite-okw'}, optic:{mount:null}, mount:{optic:'holosun-510c'}, qd:{sling:'magpul-ms4-qd'}, sling:{qd:'magpul-mlok-qd'}, buis:{buisf:null}};
  const ids = slot => CAT.parts[slot].map(p => p.id);
  const RAIL = ['optic','mount','buis','buisf','light','lightmount','switch','laser','foregrip','qd','railcover','sling'];
  const LOWERATT = ['grip','trigger','selector','stock','mag'];
  const UPPERATT = ['charging','bcg','mount','optic','buis','buisf'];
  function setCfg(plat, extra){ sel = {...PLAT[plat], ...extra}; included = {}; spare = {}; scene3d.rebuild(); }
  function jobs(plat, only){
    const J = [];   // {slot, id, extra}
    const add = (slot, id, extra) => J.push({slot, id, extra: {...(COMP[slot] || {}), ...extra, [slot]: id}});
    const all = CAT.slots.map(s => s.id).filter(s => !SKIP_SLOTS[s]);
    for (const s of all) for (const id of ids(s)) add(s, id, {});
    for (const s of RAIL) for (const h of ids('handguard')) for (const id of ids(s)) add(s, id, {handguard: h});
    for (const s of LOWERATT) for (const l of ids('lower')) for (const id of ids(s)) add(s, id, {lower: l});
    for (const s of UPPERATT) for (const u of ids('upper')) for (const id of ids(s)) add(s, id, {upper: u});
    for (const m of ids('muzzle')) for (const id of ids('suppressor')) add('suppressor', id, {muzzle: m});
    return only ? J.filter(j => only.includes(j.slot)) : J;
  }
  window.__clip = {
    count: (plat, only) => jobs(plat, only).length,
    run(plat, from, to, only){
      const J = jobs(plat, only).slice(from, to), out = [];
      for (const j of J) { setCfg(plat, j.extra);
        for (const f of audit(j.slot, TOL_, MINP_, NEST_, true)) out.push({plat, id: j.id, slot: j.slot, ctx: Object.fromEntries(Object.entries(j.extra).filter(([k]) => ['handguard','lower','upper','muzzle'].includes(k))), ...f}); }
      return out;
    },
    full(plat){   // everything at once: catches accessory-vs-accessory overlaps
      setCfg(plat, {optic:'holosun-510c', mount:'unity-fast-lpvo' , light:'modlite-okw', lightmount:'arisaka-inline-mlok', switch:'unity-axon', laser:'holosun-le221-gr', foregrip:'magpul-handstop-mlok', qd:'magpul-mlok-qd', railcover:'magpul-mlok-cover-t1', sling:'magpul-ms4-qd', buis:'kac-45-offset', buisf:null, suppressor:'sf-socom556-rc2', muzzle:'sf-socom-3prong'});
      return audit(null, TOL_, MINP_, NEST_, false).map(f => ({plat, id: 'FULL', slot: 'full', ctx: {}, ...f}));
    },
    // every grip on every lower: top face must bear on the lower's tang pad (y = -2.10*k in the rifle) with no gap and no sink-in
    seating(plat){
      const out = [];
      for (const l of ids('lower')) for (const g of ids('grip')) { setCfg(plat, {lower: l, grip: g});
        const k = lowerK(), by = collect(); let top = -1e9;   // highest grip surface under the tang pad: ray down at x 1.1/1.3/1.5, off-centre (clear of the screw)
        for (const x of [1.1, 1.3, 1.5]) for (const z of [-0.3, 0.3]) { ray.set(new THREE.Vector3(x*k, 1, z), new THREE.Vector3(0, -1, 0)); const h = ray.intersectObjects(by.grip || [], false); if (h.length && h[0].point.y > top) top = h[0].point.y; }
        const gap = +(top - (-2.10*k)).toFixed(3);   // tang pad -1.95 in the lower frame, 0.15 lower in the rifle
        if (Math.abs(gap) > 0.02) out.push({lower: l, grip: g, gap}); }
      return out;
    },
    setCfg,
  };
};

(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport:{width:900,height:600}});
  const errs = []; p.on('pageerror', e => errs.push('PAGEERROR: ' + e.message));
  await p.goto(base); await p.waitForTimeout(3000);
  await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(3000);
  const src = `(${PAGE.toString().replace(/TOL_/g, TOL).replace(/MINP_/g, MIN_PTS).replace(/NEST_/g, JSON.stringify(NEST))})()`;
  await p.evaluate(src);
  const only = opt('only') ? opt('only').split(',') : null, plats = opt('plat') ? [opt('plat')] : ['ar15', 'ar10'];
  const all = [];
  for (const plat of plats) {
    const n = await p.evaluate(([pl, o]) => window.__clip.count(pl, o), [plat, only]);
    console.log(plat, 'configs:', n);
    const step = 25;
    for (let i = 0; i < n; i += step) { const r = await p.evaluate(([pl, a, c, o]) => window.__clip.run(pl, a, c, o), [plat, i, i + step, only]); all.push(...r); if (i % 250 === 0) process.stdout.write(plat + ' ' + i + '/' + n + ' findings ' + all.length + '\n'); }
    if (!only) all.push(...await p.evaluate(pl => window.__clip.full(pl), plat));
  }
  // grip seating assertion
  const seatBad = [];
  for (const plat of plats) if (!only || only.includes('grip')) seatBad.push(...(await p.evaluate(pl => window.__clip.seating(pl), plat)).map(x => ({plat, ...x})));
  if (seatBad.length) console.log('GRIP SEATING (top vs tang pad, in):', seatBad.length, 'bad, e.g.', JSON.stringify(seatBad.slice(0, 6)));
  // summarise by subject slot + other slot
  const sum = {};
  for (const f of all) { const k = `${f.plat} ${f.slot} vs ${f.a === f.slot ? f.b : f.a}`; (sum[k] ||= {parts: new Set(), max: 0, worst: null}); sum[k].parts.add(f.id); if (f.max > sum[k].max) { sum[k].max = f.max; sum[k].worst = f; } }
  for (const [k, v] of Object.entries(sum).sort()) console.log(k.padEnd(34), String(v.parts.size).padStart(4), 'parts  max depth', v.max, ' e.g.', v.worst.id, JSON.stringify(v.worst.ctx), v.worst.dir, 'n=' + v.worst.n, 'at', JSON.stringify(v.worst.at));
  if (opt('json')) require('fs').writeFileSync(opt('json'), JSON.stringify(all, null, 1));
  const kn = f => { const o = f.a === f.slot ? f.b : f.a, k = `${f.slot}|${o}|${f.id}`; return KNOWN[k] || KNOWN[k + '|' + f.dir] || KNOWN_RULE(f); };
  const unexpected = all.filter(f => !kn(f));
  console.log('ERRORS:', JSON.stringify(errs), ' findings:', all.length, ' unexpected:', unexpected.length, ' grip seating issues:', seatBad.length);
  await b.close();
  if (errs.length || unexpected.length || seatBad.length) process.exit(1);
  console.log('OK no unexpected overlaps');
})().catch(e => { console.error(e); process.exit(1); });
