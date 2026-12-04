// Contact sheets + before/after shots for the grip seating / overlap-audit fixes.
// Usage: node shots-clip.js [afterUrl] [beforeUrl]   (before = an older index.html, e.g. git show 8ad0163:index.html > /workspace/bmg-work/before.html)
const { chromium } = require('playwright-core');
const fs = require('fs');
const after = process.argv[2] || 'http://localhost:8123/index.html';
const before = process.argv[3] || 'file:///workspace/bmg-work/before.html';
const dir = 'shots-overlap/'; fs.mkdirSync(dir, {recursive:true});
const BASE = {lower:'aero-m4e1-lower', upper:'aero-m4e1-thr', barrel:'bcm-16-mid', handguard:'bcm-mcmr-13', muzzle:'aero-a2', stock:'magpul-moe-sl', grip:'bcm-grip-mod3', trigger:'alg-act', mag:'pmag30-window', bcg:'bcm-bcg', charging:'bcm-ch-mod4', selector:'radian-talon', gasblock:'bcm-gb-750', gastube:'bcm-gt-mid', washer:'aero-crush'};
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  async function open(url, w = 640, h = 480) {
    const p = await b.newPage({viewport:{width:w, height:h}}); await p.goto(url, {timeout:90000}); await p.waitForTimeout(2500);
    await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(2500);
    await p.evaluate(([w, h]) => { const {renderer, camera} = window.__ar15dbg; renderer.setSize(w, h, false); camera.aspect = w/h; camera.fov = 22; camera.updateProjectionMatrix(); window.__W = w; window.__H = h; }, [w, h]);
    return p; }
  // cam: target [x,y,z], dir [dx,dy,dz] (unit-ish), dist
  async function snap(p, cfg, cam, file, plat) {
    await p.evaluate(([cfg, cam, plat]) => { const {camera, controls} = window.__ar15dbg;
      sel = {...cfg}; if (plat === 'ar10') { sel.lower = 'aero-m5-lower'; sel.upper = 'aero-m5-upper'; sel.barrel = 'aero-m5-16'; } included = {}; spare = {}; scene3d.rebuild();
      controls.target.set(...cam.t); camera.position.set(cam.t[0] + cam.d[0]*cam.r, cam.t[1] + cam.d[1]*cam.r, cam.t[2] + cam.d[2]*cam.r); controls.update(); }, [cfg, cam, plat || 'ar15']);
    await p.waitForTimeout(400);
    const url = await p.evaluate(() => { const {renderer, camera, gun, controls} = window.__ar15dbg; controls.update(); renderer.render(gun.parent, camera); return renderer.domElement.toDataURL('image/png'); });
    fs.writeFileSync(dir + file, Buffer.from(url.split(',')[1], 'base64')); }
  const SIDE = {t:[1.6,-1.5,0], d:[0,0,1], r:20}, TQ = {t:[1.6,-1.5,0], d:[-0.75,0.35,0.7], r:20}, REAR = {t:[-0.3,0.3,0], d:[-1,0.3,0.35], r:14};
  const pa = await open(after);
  const grips = await pa.evaluate(() => CAT.parts.grip.map(g => g.id));
  // contact sheets: each grip on the lower, side + 3/4 (AR-15 lower; AR-10 lower for the scaled frame)
  for (const plat of ['ar15', 'ar10']) {
    const cells = [];
    for (const g of grips) for (const [nm, cam] of [['side', SIDE], ['tq', TQ]]) { const f = `cell-${plat}-${g}-${nm}.png`; await snap(pa, {...BASE, grip: g}, plat === 'ar10' ? {...cam, t:[cam.t[0]*1.12, cam.t[1]*1.12, 0], r:cam.r*1.12} : cam, f, plat); cells.push([g, nm, f]); }
    const html = `<body style="margin:0;background:#222;color:#eee;font:12px sans-serif"><div style="display:grid;grid-template-columns:repeat(4,1fr);gap:2px">` + grips.map(g => ['side','tq'].map(nm => `<div style="position:relative"><img style="width:100%;display:block" src="file://${process.cwd()}/${dir}cell-${plat}-${g}-${nm}.png"><span style="position:absolute;left:4px;top:2px;background:#000a;padding:1px 4px">${g} ${nm}</span></div>`).join('')).join('') + `</div></body>`;
    fs.writeFileSync(dir + `sheet-${plat}.html`, html);
    const s = await b.newPage({viewport:{width:2560, height:1000}}); await s.goto('file://' + process.cwd() + '/' + dir + `sheet-${plat}.html`); await s.waitForTimeout(1500);
    await s.screenshot({path: dir + `contact-grips-${plat}.png`, fullPage:true}); await s.close();
    for (const [g, nm, f] of cells) fs.unlinkSync(dir + f); fs.unlinkSync(dir + `sheet-${plat}.html`);
  }
  await pa.close();
  // before / after of the worst offenders
  const cases = [
    ['grip-mod3', {grip:'bcm-grip-mod3'}, SIDE], ['grip-mod3-tq', {grip:'bcm-grip-mod3'}, TQ], ['grip-psa', {grip:'inc-grip-psa-lpk-classic'}, TQ], ['grip-moe', {grip:'magpul-moe-grip'}, TQ],
    ['charging-rear', {charging:'radian-raptor'}, REAR],
    ['light-clamp', {handguard:'aero-r-one-12-7', light:'cloud-rein2'}, {t:[16,0,0.8], d:[0.2,0.4,1], r:22}],
    ['switch-light', {handguard:'geissele-mk16-9', light:'modlite-okw', lightmount:'arisaka-inline-mlok', switch:'unity-axon'}, {t:[12,0,1], d:[0.2,0.35,1], r:20}],
    ['muzzle-15in', {handguard:'dd-mfr-15', barrel:'dd-16-gov', muzzle:'dd-fs'}, {t:[21,0,0], d:[0.3,0.3,1], r:16}],
    ['asap', {qd:'magpul-asap-qd'}, {t:[-0.6,0,0.4], d:[-0.7,0.3,0.7], r:12}],
  ];
  for (const [url, tag] of [[before, 'before'], [after, 'after']]) {
    const p = await open(url, 900, 600);
    for (const [name, extra, cam] of cases) await snap(p, {...BASE, ...extra}, cam, `${tag}-${name}.png`);
    await p.close(); }
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
