// Empty start: a first-time visitor gets an empty builder with prompts; returning visitors and shared links keep their builds.
// Usage: node test-empty.js [baseUrl]   (default http://localhost:8123/index.html)
const { chromium } = require('playwright-core');
const base = process.argv[2] || 'http://localhost:8123/index.html';
let failed = 0;
const assert = (c, m) => { if (!c) { failed++; console.error('FAIL:', m); } else console.log('ok  ', m); };
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  const newPage = async (vp = {width:1440, height:900}, ctx) => { ctx = ctx || await b.newContext({viewport: vp}); const p = await ctx.newPage();
    p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/favicon|prices\.json|history\.json/.test(m.text())) errs.push(m.text()); }); return [ctx, p]; };
  const st = p => p.evaluate(() => ({n: Object.keys(sel).length, total: $('#total').textContent, stage: !$('#emptyStage').hidden, nudge: $('#nudge').innerText.replace(/\s+/g, ' '),
    banner: !!document.querySelector('.fitbanner'), badge: !$('#warnBadge').hidden, warns: checkBuild().length, share: $('#shareBtn').disabled, meshes: __ar15dbg.gun.children.length}));

  // ---- 1. first visit: empty canvas ----
  let [ctx, p] = await newPage();
  await p.goto(base); await p.waitForTimeout(3000);
  let s = await st(p);
  assert(s.n === 0 && s.total === '$0.00', 'first visit: nothing selected, total $0.00: ' + JSON.stringify([s.n, s.total]));
  assert(s.stage && /Start with a lower receiver/i.test(await p.innerText('#emptyStage')) && await p.isVisible('#emptyStart'), 'empty state in the 3D area prompts for a lower receiver with a button');
  assert(s.meshes === 0, '3D scene has no rifle parts');
  assert(!s.banner && !s.badge && s.warns === 0, 'no compatibility warnings for an empty build');
  assert(s.share === true, 'share is disabled until a part is picked');
  assert((await p.$$eval('#slots .slot .cur', e => e.map(x => x.innerText).filter(Boolean))).every(t => /Choose|None/i.test(t)) && (await p.$$eval('#slots .slot .cur', e => e.filter(x => /Choose/.test(x.innerText)).length)) >= 12, 'empty required slots read "Choose…"');
  assert(!(await p.isVisible('#rotateTip')), 'no rotate tip over an empty canvas');
  assert((await p.evaluate(() => localStorage.getItem('ar15.selection'))) === '{}', 'saved selection key stays ar15.selection (empty)');
  // other tabs handle an empty build
  await p.click('[data-tab="list"]'); const sum = await p.innerText('#pane-list');
  assert(/Nothing picked yet/.test(sum) && /\$0\.00/.test(sum), 'Summary: empty note and $0.00 total');
  await p.click('[data-tab="guide"]'); assert(/appears here once you pick parts/.test(await p.innerText('#pane-guide')), 'Guide: friendly empty message');
  await p.click('[data-tab="saves"]'); await p.fill('#buildName', 'x'); await p.click('#saveBuild');
  assert(await p.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('ar15.builds') || '{}')).length === 0), 'Save current is refused for an empty build');
  await p.evaluate(() => { const id = Object.keys(byId)[0]; watch[id] = new Date().toISOString(); renderAll(); delete watch[id]; renderAll(); });
  await p.click('[data-tab="build"]');

  // ---- 2. pick flow with prompts ----
  await p.click('#emptyStart'); await p.waitForTimeout(400);
  assert(await p.evaluate(() => activeSlot === 'lower' && $('#slots').classList.contains('focus')), 'the button opens the Lower slot');
  await p.click('[data-pick^="lower:"]:not(.on)'); await p.waitForTimeout(900);
  s = await st(p);
  assert(s.n === 1 && !s.stage && s.meshes > 0, 'first pick: empty state gone, lower drawn in 3D');
  assert(/pick a trigger/i.test(s.nudge) && /Choose/i.test(s.nudge) && /1 of 9 main parts/.test(s.nudge), 'prompt after the first pick points at the next main part: ' + s.nudge);
  assert(!s.banner && s.warns === 0, 'a partial build shows no "not picked yet" fit errors');
  assert(s.share === false && s.total !== '$0.00', 'share enabled and total updates');
  await p.click('[data-nudge-go]'); await p.waitForTimeout(400);
  assert(await p.evaluate(() => activeSlot === 'trigger'), 'the prompt button opens the next slot (trigger)');
  await p.click('[data-pick^="trigger:"]:not(.on)'); await p.waitForTimeout(700);
  s = await st(p); assert(/pick a stock/i.test(s.nudge) && /2 of 9 main parts/.test(s.nudge), 'prompt moves on after each pick, skipping the small parts: ' + s.nudge);
  // 3D: parts that sit on a missing receiver get a faint outline instead of floating
  await p.evaluate(() => { sel = {}; included = {}; spare = {}; pickPart('stock', 'magpul-moe-sl'); pickPart('mag', 'pmag30'); }); await p.waitForTimeout(800);
  assert(await p.evaluate(() => __ar15dbg.gun.children.some(o => o.isLineSegments)), 'stock + mag without a lower: outline placeholder drawn for the lower');
  await p.evaluate(() => { sel = {}; included = {}; spare = {}; pickPart('lower', 'psa-lower'); pickPart('trigger', 'alg-act'); }); await p.waitForTimeout(500);
  // dismiss + persistence
  await p.click('[data-nudge-x]'); assert((await st(p)).nudge === '', 'prompt can be dismissed');
  await p.reload(); await p.waitForTimeout(3000);
  s = await st(p);
  assert(s.n === 2 && !s.stage && s.nudge === '', 'reload keeps the picked parts and the dismissed prompt: ' + JSON.stringify([s.n, s.stage, s.nudge]));
  assert(await p.evaluate(() => localStorage.getItem('bmg.nudge') === '1'), 'dismissal stored under its own key (bmg.nudge)');

  // ---- 3. complete the core parts: prompts end; later removals are real errors ----
  await p.evaluate(() => { applyPreset('Starter build'); activeSlot = ''; renderAll(); });
  s = await st(p);
  assert(s.nudge === '' && !s.banner, 'with every required part picked there is no prompt and no error');
  assert(await p.evaluate(() => localStorage.getItem('bmg.core') === '1'), 'core-complete remembered');
  await p.evaluate(() => { pickPart('barrel', null); activeSlot = ''; renderAll(); });
  assert((await st(p)).banner && /Missing barrel/i.test(await p.innerText('#warns')), 'once the build was complete, removing a required part is a visible fit error');

  // ---- 4. start over + example ----
  await p.evaluate(() => localStorage.setItem('ar15.builds', JSON.stringify({keep: {sel: {lower: 'psa-lower'}, included: {}, spare: {}, at: 1}})));
  p.once('dialog', d => d.accept());
  await p.click('#moreBtn'); await p.click('#startOver'); await p.waitForTimeout(800);
  s = await st(p);
  assert(s.n === 0 && s.stage && s.total === '$0.00' && s.warns === 0, 'Start over clears the build and shows the empty state');
  assert(await p.evaluate(() => localStorage.getItem('bmg.core') === null && localStorage.getItem('bmg.nudge') === null && !!JSON.parse(localStorage.getItem('ar15.builds')).keep), 'Start over resets the prompts but keeps saved builds');
  await p.click('#emptyExample'); await p.waitForTimeout(900);
  s = await st(p); assert(s.n > 10 && !s.stage && s.total !== '$0.00', 'the example link loads the full example build');
  await ctx.close();


  // ---- 4b. prompts cover the 9 main parts only; camera frames what is picked ----
  [ctx, p] = await newPage();
  await p.goto(base); await p.waitForTimeout(3000);
  const fr = () => p.evaluate(() => __ar15.framing);
  const settle = async () => { for (let i = 0; i < 40 && (await fr()).moving; i++) await p.waitForTimeout(150); await p.waitForTimeout(250); };
  const full = (await fr()).dist;
  const MAIN = {lower: 'psa-lower', trigger: 'alg-act', stock: 'magpul-moe-sl', mag: 'pmag30', upper: 'aero-m4e1-thr', barrel: 'bcm-16-mid', handguard: 'bcm-mcmr-13', bcg: 'aero-bcg', charging: 'bcm-ch-mod4'};
  const dists = [], asked = [];
  for (let i = 0; i < 12; i++) {
    const nx = await p.evaluate(() => document.querySelector('[data-nudge-go]')?.dataset.nudgeGo || (hasParts() ? '' : 'lower'));
    if (!nx) break;
    asked.push(nx);
    await p.evaluate(([slot, id]) => { pickPart(slot, id); activeSlot = ''; renderAll(); }, [nx, MAIN[nx]]);
    await settle(); dists.push(Math.round((await fr()).dist));
  }
  assert(asked.join() === Object.keys(MAIN).join(), 'the prompt walks the 9 main parts in order: ' + asked.join());
  assert(!asked.some(x => /castle|endplate|bufferspring|buffer$|bufftube|gas|barrelnut|lpk|washer/.test(x)), 'no prompts for the small parts');
  s = await p.evaluate(() => ({nudge: $('#nudge').innerText, left: requiredLeft().map(x => x.id), banner: !!document.querySelector('.fitbanner'), warns: checkBuild().filter(w => w.level !== 'info').length}));
  assert(s.nudge === '' && s.left.length > 0, 'prompt is gone once the main parts are picked while small required parts are still open: ' + JSON.stringify(s.left));
  assert(!s.banner && s.warns === 0, 'still no "not picked yet" errors while the build is being put together');
  assert(s.left.includes('lpk') && s.left.includes('castlenut'), 'the full required list is still tracked for the fit checks');
  // camera: lone lower fills the view, bigger sets frame wider, a complete build keeps the full-rifle view
  assert(dists[0] < full * 0.55, `a lone lower is framed close (${dists[0]} vs full ${Math.round(full)})`);
  assert(dists.every((d, i) => i === 0 || d >= dists[i - 1] - 1) && dists[dists.length - 1] > dists[0] * 1.5, 'framing widens as parts are added: ' + dists.join(' '));
  await p.evaluate(() => { applyPreset('Starter build'); activeSlot = ''; renderAll(); }); await settle();
  assert(Math.abs((await fr()).dist - full) < full * 0.02, 'a complete build keeps the full-rifle view');
  await p.evaluate(() => { sel = {}; included = {}; spare = {}; pickPart('lower', 'aero-m4e1-lower'); activeSlot = ''; renderAll(); }); await settle();
  const fill = await p.evaluate(() => { const {THREE, camera, gun} = __ar15dbg, box = new THREE.Box3(); gun.traverse(o => { if (o.isMesh) box.expandByObject(o); });
    const pts = []; for (const x of [box.min.x, box.max.x]) for (const y of [box.min.y, box.max.y]) for (const z of [box.min.z, box.max.z]) pts.push(new THREE.Vector3(x, y, z).project(camera));
    const w = Math.max(...pts.map(q => q.x)) - Math.min(...pts.map(q => q.x)); return {w: w / 2, inside: pts.every(q => Math.abs(q.x) <= 1 && Math.abs(q.y) <= 1)}; });
  assert(fill.w > 0.5 && fill.w < 0.95 && fill.inside, 'a lone lower fills a good part of the view and stays fully inside it: ' + JSON.stringify(fill));
  // rotate controls still work and the camera is not yanked back
  const box = await p.$eval('#view canvas', e => { const r = e.getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2}; });
  const az = () => p.evaluate(() => __ar15dbg.controls.getAzimuthalAngle());
  const az0 = await az();
  await p.mouse.move(box.x, box.y); await p.mouse.down(); await p.mouse.move(box.x + 120, box.y + 20, {steps: 6}); await p.mouse.up(); await p.waitForTimeout(1000);
  const az1 = await az(); assert(Math.abs(az1 - az0) > 0.2, 'dragging still rotates the model: ' + az0.toFixed(2) + ' -> ' + az1.toFixed(2));
  await p.evaluate(() => { pickPart('grip', 'bcm-grip-mod3'); activeSlot = ''; renderAll(); }); await settle();
  assert(Math.abs((await az()) - az1) < 0.15, 'adding a part keeps the angle the visitor rotated to');
  await p.evaluate(() => __ar15.reset()); await settle();
  assert((await fr()).moving === false && (await fr()).dist < full * 0.55, 'Reset view returns to the framing of the picked parts');
  await ctx.close();

  // ---- 5. returning visitor keeps the saved build (existing keys) ----
  [ctx, p] = await newPage();
  await p.addInitScript(() => { localStorage.setItem('bmg.reset', 'empty-start-1'); if (localStorage.getItem('ar15.selection') === null) localStorage.setItem('ar15.selection', JSON.stringify({lower: 'aero-m4e1-lower', trigger: 'alg-act'})); });
  await p.goto(base); await p.waitForTimeout(3000);
  s = await st(p);
  assert(s.n === 2 && !s.stage && /^\$/.test(s.total) && s.total !== '$0.00', 'returning visitor: saved selection loads as before');
  await ctx.close();

  // ---- 6. shared link still loads its build, and does not overwrite saved data ----
  [ctx, p] = await newPage();
  await p.goto(base + '#b=v2;lower=aero-m4e1-lower;trigger=alg-act;lpk=at3-lpk-bare;grip=bcm-grip-mod3;barrel=bcm-16-mid'); await p.waitForTimeout(3000);
  s = await st(p);
  assert(await p.evaluate(() => viewingShared === true && sel.barrel === 'bcm-16-mid') && s.n === 5 && !s.stage, 'shared link loads the shared build (no empty state)');
  assert(await p.evaluate(() => localStorage.getItem('ar15.selection') === null || localStorage.getItem('ar15.selection') === '{}'), 'shared build is not saved over the visitor\'s own data');
  await ctx.close();

  // ---- 7. first screen: Start building lands on the empty builder; tip waits for the first pick ----
  [ctx, p] = await newPage();
  await p.goto(base + '?home=auto&tip=1'); await p.waitForTimeout(3000);
  assert(await p.evaluate(() => document.documentElement.classList.contains('home-on')), 'first-time visitor sees the first screen');
  await p.click('#startBuilding'); await p.waitForTimeout(1200);
  s = await st(p); assert(s.n === 0 && s.stage, 'Start building opens the empty builder');
  assert(!(await p.isVisible('#rotateTip')), 'rotate tip is held back while empty');
  await p.evaluate(() => pickPart('lower', 'psa-lower')); await p.waitForTimeout(800);
  assert(await p.isVisible('#rotateTip'), 'rotate tip appears after the first pick');
  await ctx.close();

  // ---- 8. phone layout ----
  [ctx, p] = await newPage({width: 390, height: 844});
  await p.goto(base); await p.waitForTimeout(3000);
  const m = await p.evaluate(() => { const r = document.querySelector('#emptyStage .es').getBoundingClientRect(), v = document.querySelector('#view').getBoundingClientRect();
    return {fits: r.left >= v.left && r.right <= v.right && r.top >= v.top && r.bottom <= v.bottom, sw: document.documentElement.scrollWidth, btn: !!document.querySelector('#emptyStart').offsetParent}; });
  assert(m.fits && m.sw <= 390 && m.btn, 'phone: empty-state card fits inside the 3D area, no sideways scroll: ' + JSON.stringify(m));
  await p.click('#emptyStart'); await p.waitForTimeout(500);
  await p.click('[data-pick^="lower:"]:not(.on)'); await p.waitForTimeout(800);
  const nm = await p.evaluate(() => { const r = document.querySelector('#nudge .nd')?.getBoundingClientRect(); return r ? {w: Math.round(r.width), sw: document.documentElement.scrollWidth} : null; });
  assert(nm && nm.w <= 390 && nm.sw <= 390, 'phone: next-step prompt fits: ' + JSON.stringify(nm));
  await ctx.close();


  // ---- 9. one-time reset for people who visited before the empty start ----
  const OLD = {sel: {lower: 'aero-m4e1-lower', trigger: 'alg-act', barrel: 'bcm-16-mid'}, builds: {mine: {sel: {lower: 'psa-lower'}, included: {}, spare: {}, at: 1}}, watch: {'bcm-pnt': '2026-12-01T00:00:00Z'}};
  const seedOld = async c => c.addInitScript(old => { if (sessionStorage.getItem('seeded')) return; sessionStorage.setItem('seeded', '1');   // seed once per tab, not on every load
    localStorage.setItem('ar15.selection', JSON.stringify(old.sel)); localStorage.setItem('ar15.included', '{}'); localStorage.setItem('ar15.spare', '{}');
    localStorage.setItem('ar15.builds', JSON.stringify(old.builds)); localStorage.setItem('ar15.watch', JSON.stringify(old.watch));
    for (const k of ['bmg.step', 'bmg.tip', 'bmg.core', 'bmg.nudge']) localStorage.setItem(k, k === 'bmg.step' ? 'upper' : '1'); localStorage.setItem('bmg.entered', '1'); }, OLD);
  [ctx, p] = await newPage(); await seedOld(ctx);
  await p.goto(base); await p.waitForTimeout(3000);
  let rs = await p.evaluate(() => ({n: Object.keys(sel).length, stage: !$('#emptyStage').hidden, flag: localStorage.getItem('bmg.reset'), core: localStorage.getItem('bmg.core'), nudge: localStorage.getItem('bmg.nudge'), tip: localStorage.getItem('bmg.tip'),
    step: localStorage.getItem('bmg.step'), builds: Object.keys(JSON.parse(localStorage.getItem('ar15.builds') || '{}')), watch: Object.keys(JSON.parse(localStorage.getItem('ar15.watch') || '{}')), sel: localStorage.getItem('ar15.selection')}));
  assert(rs.n === 0 && rs.stage && rs.flag === 'empty-start-1', 'one-time reset: an old saved selection becomes the empty start on the first load: ' + JSON.stringify([rs.n, rs.stage, rs.flag]));
  assert(rs.core === null && rs.nudge === null && rs.tip === null && (rs.step === null || rs.step === 'lower'), 'one-time reset clears the step, tip and prompt state: ' + JSON.stringify([rs.step, rs.tip, rs.core, rs.nudge]));
  assert(rs.builds.join() === 'mine' && rs.watch.join() === 'bcm-pnt', 'one-time reset keeps saved builds and watch tags');
  await p.evaluate(() => { pickPart('lower', 'psa-lower'); }); await p.waitForTimeout(500);
  await p.reload(); await p.waitForTimeout(2500);
  rs = await p.evaluate(() => ({n: Object.keys(sel).length, lower: sel.lower, flag: localStorage.getItem('bmg.reset')}));
  assert(rs.n === 1 && rs.lower === 'psa-lower' && rs.flag === 'empty-start-1', 'second load: the build stays put (the reset runs only once)');
  await ctx.close();
  // a shared link still loads its build, and the flag is set anyway
  [ctx, p] = await newPage(); await seedOld(ctx);
  await p.goto(base + '#b=v2;lower=aero-m4e1-lower;trigger=alg-act;lpk=at3-lpk-bare;grip=bcm-grip-mod3;barrel=bcm-16-mid'); await p.waitForTimeout(3000);
  rs = await p.evaluate(() => ({shared: viewingShared, barrel: sel.barrel, flag: localStorage.getItem('bmg.reset'), saved: localStorage.getItem('ar15.selection'), builds: Object.keys(JSON.parse(localStorage.getItem('ar15.builds') || '{}')).join()}));
  assert(rs.shared && rs.barrel === 'bcm-16-mid' && rs.flag === 'empty-start-1' && rs.saved === null && rs.builds === 'mine', 'shared link: loads its build, flag set, old selection cleared, saved builds kept: ' + JSON.stringify(rs));
  await ctx.close();

  assert(errs.length === 0, 'no page errors: ' + JSON.stringify(errs.slice(0, 3)));
  await b.close();
  console.log(failed ? `test-empty FAIL (${failed})` : 'test-empty PASS');
  process.exit(failed ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
