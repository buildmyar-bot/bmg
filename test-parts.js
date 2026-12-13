// Headless checks for the fit-critical slots (gas system, lower parts kit, buffer system, barrel nut, washer).
// Usage: node test-parts.js [baseUrl]
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const base = process.argv[2] || 'http://localhost:8123/index.html';
const assert = (cond, msg) => { if (!cond) throw new Error('FAIL: ' + msg); };
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  const p = await b.newPage({viewport:{width:1400,height:900}});
  p.on('console', m => { if (m.type()==='error' || m.type()==='warning') errs.push('console '+m.type()+': '+m.text()); });
  p.on('pageerror', e => errs.push('PAGEERROR: '+e.message));
  await seedStarter(b, p, base);
  await p.goto(base); await p.waitForTimeout(3000);
  await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(3000);
  const W = () => p.evaluate(() => checkBuild().map(w => w.level + ':' + w.title));
  const S = () => p.evaluate(() => ({sel: {...sel}, inc: {...included}, spare: JSON.parse(JSON.stringify(spare)), badge: document.querySelector('#warnBadge').textContent, badgeHidden: document.querySelector('#warnBadge').hidden, total: document.querySelector('#total').textContent}));
  const has = (w, x) => w.includes(x);

  // 1. catalog: slots and counts
  const cat = await p.evaluate(() => Object.fromEntries(['gasblock','gastube','lpk','bufftube','buffer','bufferspring','castlenut','endplate','barrelnut','washer'].map(s => [s, {real: CAT.parts[s].filter(x => !x.spec.incOnly).length, inc: CAT.parts[s].filter(x => x.spec.incOnly).length}])));
  console.log('COUNTS', JSON.stringify(cat));
  for (const [s, c] of Object.entries(cat)) assert(c.real >= 3, s + ' needs 3+ real parts');
  const bad = await p.evaluate(() => Object.values(byId).filter(x => !x.spec.incOnly && ['gasblock','gastube','lpk','bufftube','buffer','bufferspring','castlenut','endplate','barrelnut','washer'].includes(x.slot) && (!/^https:\/\//.test(x.url) || !(x.price > 0))).map(x => x.id));
  assert(!bad.length, 'parts without url/price: ' + bad);
  const gbTag = await p.evaluate(() => CAT.parts.gasblock.filter(x => !x.spec.incOnly).every(x => typeof x.spec.adj === 'boolean') && CAT.parts.gasblock.filter(x => x.spec.adj).length);
  assert(gbTag >= 5, 'gas blocks need adj tags + several adjustable: ' + gbTag);

  // 2. Starter build fits and the kit auto-fills
  let s = await S(), w = await W();
  assert(s.badge === 'Fits' && s.badgeHidden && !w.some(x => /^(error|warn)/.test(x)), 'starter should fit: ' + s.badge + ' ' + w);
  assert(s.sel.buffer === 'aero-buf-carbine' && s.inc.buffer === 'aero-enh-kit' && s.inc.bufferspring === 'aero-enh-kit', 'Aero kit includes buffer + spring: ' + JSON.stringify(s.inc));
  assert(s.inc.barrelnut === 'bcm-mcmr-13' && /barrel nut/.test(await p.evaluate(() => byId[sel.barrelnut].name)), 'handguard includes barrel nut');
  const t0 = await p.evaluate(() => total());
  assert(Math.abs(t0 - await p.evaluate(() => CAT.slots.reduce((a, sl) => a + (part(sl.id) && !bundled(sl.id, sel[sl.id]) ? unitPrice(part(sl.id)) : 0), 0))) < 0.005, 'total excludes included parts');

  // 3. required-part warnings, Fits off
  await p.evaluate(() => pickPart('lpk', null)); w = await W(); s = await S();
  assert(has(w, 'error:Missing lower parts kit') && /error/.test(s.badge) && !s.badgeHidden, 'stripped lower with no LPK: ' + w + s.badge);
  await p.evaluate(() => pickPart('lpk', 'at3-lpk-bare'));
  await p.evaluate(() => { for (const x of ['bufftube','castlenut','endplate','buffer','bufferspring']) pickPart(x, null); }); w = await W();
  assert(has(w, 'error:No buffer system'), 'no buffer system: ' + w);
  await p.evaluate(() => pickPart('bufftube', 'kak-bt-carbine')); w = await W();
  assert(has(w, 'error:Buffer system incomplete'), 'buffer system incomplete: ' + w);
  await p.evaluate(() => { pickPart('bufftube', 'aero-enh-kit'); pickPart('castlenut', 'aero-castle'); pickPart('endplate', 'bcm-endplate'); });
  await p.evaluate(() => { pickPart('gasblock', null); pickPart('gastube', null); }); w = await W(); s = await S();
  assert(has(w, 'error:No gas block or gas tube') && /error/.test(s.badge) && !s.badgeHidden, 'bare barrel: ' + w);
  await p.evaluate(() => pickPart('gasblock', 'bcm-gb-750')); w = await W(); assert(has(w, 'error:Missing gas tube'), 'missing tube only: ' + w);
  await p.evaluate(() => pickPart('gastube', 'bcm-gt-mid')); w = await W(); assert(!w.some(x => /^error/.test(x)), 'gas system complete: ' + w);
  await p.evaluate(() => pickPart('barrelnut', null)); w = await W(); assert(has(w, 'error:Missing barrel nut'), 'barrel nut missing: ' + w);
  await p.evaluate(() => pickPart('barrelnut', 'aero-bn-std')); w = await W(); assert(!has(w, 'error:Missing barrel nut'), 'barrel nut picked');
  await p.evaluate(() => pickPart('muzzle', 'aero-a2')); await p.evaluate(() => pickPart('washer', null)); w = await W();
  assert(has(w, 'warn:No crush washer or shims'), 'washer warn: ' + w);
  await p.evaluate(() => pickPart('washer', 'aero-crush'));

  // 4. compatibility
  await p.evaluate(() => pickPart('gastube', 'bcm-gt-carbine')); w = await W(); assert(has(w, 'error:Gas tube length mismatch'), 'carbine tube on mid gas: ' + w);
  await p.evaluate(() => pickPart('gastube', 'bcm-gt-mid'));
  await p.evaluate(() => pickPart('gasblock', 'bcm-gb-625')); w = await W(); assert(has(w, 'error:Gas block size mismatch'), '.625 block on .750 journal: ' + w);
  await p.evaluate(() => pickPart('barrel', 'bcm-16-mid-elw-bfh')); w = await W(); assert(!has(w, 'error:Gas block size mismatch'), '.625 barrel + .625 block ok: ' + w);
  await p.evaluate(() => { pickPart('barrel', 'bcm-16-mid'); pickPart('gasblock', 'bcm-gb-750'); });
  await p.evaluate(() => { pickPart('bufftube', 'luth-commercial'); pickPart('buffer', 'aero-buf-carbine'); pickPart('bufferspring', 'aero-spring-carbine'); }); w = await W(); assert(has(w, 'error:Mil-spec vs commercial tube'), 'commercial tube + mil-spec stock: ' + w);
  await p.evaluate(() => pickPart('bufftube', 'kak-bt-a5')); w = await W(); assert(has(w, 'error:Buffer does not match the tube') || has(w, 'error:Spring does not match the tube') , 'a5 tube + carbine buffer: ' + w);
  await p.evaluate(() => { pickPart('buffer', 'vltor-a5h1'); pickPart('bufferspring', 'aero-spring-rifle'); }); w = await W(); assert(!w.some(x => /^error/.test(x)), 'A5 system ok: ' + w);
  await p.evaluate(() => { pickPart('bufftube', 'kak-bt-a2'); pickPart('buffer', 'aero-buf-rifle'); }); w = await W(); assert(has(w, 'error:Buffer tube does not match the stock'), 'rifle tube on collapsible stock: ' + w);
  await p.evaluate(() => { pickPart('stock', 'aero-a2-stock'); }); w = await W(); assert(!has(w, 'error:Buffer tube does not match the stock'), 'A2 stock + rifle tube ok: ' + w);
  await p.evaluate(() => { pickPart('stock', 'magpul-moe-sl'); pickPart('bufftube', 'aero-enh-kit'); }); w = await W(); assert(!w.some(x => /^(error|warn)/.test(x)), 'back to fit: ' + w);

  // 5. suppressor + gas block adjustable/fixed
  await p.evaluate(() => { pickPart('muzzle', 'sf-socom-3prong'); pickPart('suppressor', 'sf-socom556-rc2'); }); w = await W();
  assert(has(w, 'info:Suppressor with a fixed gas block'), 'fixed block + suppressor note: ' + w);
  await p.evaluate(() => pickPart('gasblock', 'sa-agb-750')); w = await W();
  assert(!w.some(x => /Suppressor with a fixed gas block/.test(x)) && !w.some(x => /^(error|warn)/.test(x) && /gas/i.test(x)), 'adjustable block + suppressor: no warning: ' + w);
  await p.evaluate(() => { pickPart('suppressor', null); pickPart('barrel', 'bcm-11-5'); pickPart('gastube', 'bcm-gt-carbine'); }); w = await W();
  assert(has(w, 'info:Short barrel: consider a heavier buffer'), 'short barrel buffer note: ' + w);
  await p.evaluate(() => { pickPart('barrel', 'bcm-16-mid'); pickPart('gastube', 'bcm-gt-mid'); pickPart('gasblock', 'bcm-gb-750'); });

  // 6. UI: tabs, tags, sort
  await p.click('[data-tab="build"]'); await p.click('[data-sec="upper"]');
  await p.evaluate(() => { activeSlot = ''; renderAll(); document.querySelector('[data-slot="gasblock"] .slot-h').click(); });   // open the Gas block slot
  await p.waitForTimeout(300);
  const tags = await p.evaluate(() => Object.fromEntries([...document.querySelectorAll('[data-slot="gasblock"] .opt[data-pick]')].filter(o => o.querySelector('.tag')).map(o => [o.dataset.pick.split(':')[1], o.querySelector('.tag').textContent])));
  assert(tags['sa-agb-750'] === 'Adjustable' && tags['bcm-gb-750'] === 'Fixed' && tags['seekins-select-750'] === 'Adjustable', 'card tags: ' + JSON.stringify(tags));
  await p.click('[data-pick="gasblock:sa-agb-750"] .info');   // specs live in the details panel now
  const spec = await p.evaluate(() => document.querySelector('[data-det="sa-agb-750"] .specs').textContent);
  assert(/Adjustable/.test(spec) && /\.750"/.test(spec), 'spec line: ' + spec);
  await p.evaluate(() => { slotSort.gasblock = 'adjustable'; renderAll(); });
  const order = await p.evaluate(() => [...document.querySelectorAll('[data-slot="gasblock"] .opt[data-pick]:not(.on)')].map(o => o.dataset.pick.split(':')[1]).filter(Boolean));   // the pick is listed separately as Your pick
  const firstFixed = await p.evaluate(o => o.findIndex(id => !byId[id].spec.adj), order), lastAdj = await p.evaluate(o => o.map(id => !!byId[id].spec.adj).lastIndexOf(true), order);
  assert(lastAdj < firstFixed, 'Adjustable first sort: ' + order);
  await p.evaluate(() => { slotSort.gasblock = 'price-asc'; renderAll(); });
  // included-only parts stay out of the picker unless selected
  const hiddenPseudo = await p.evaluate(() => [...document.querySelectorAll('.opt[data-pick]')].some(o => /:inc-/.test(o.dataset.pick) && !o.classList.contains('on')));
  assert(!hiddenPseudo, 'included-only parts listed in picker');

  // 7. complete lower: everything fills, then swap
  await p.evaluate(() => pickPart('lower', 'bcm-lower')); s = await S(); w = await W();
  for (const sl of ['lpk','bufftube','buffer','bufferspring','castlenut','endplate','trigger','grip','stock']) assert(s.inc[sl] === 'bcm-lower', 'bcm-lower includes ' + sl + ': ' + JSON.stringify(s.inc));
  assert(!w.some(x => /^error/.test(x)), 'complete lower: no errors: ' + w);
  await p.evaluate(() => pickPart('bufftube', 'kak-h2-kit')); s = await S(); w = await W();
  assert(s.inc.buffer === 'kak-h2-kit' && s.inc.castlenut === 'kak-h2-kit' && s.spare.bufftube && !w.some(x => /^error/.test(x)), 'swap tube to H2 kit: ' + JSON.stringify(s));
  await p.evaluate(() => pickPart('lower', 'aero-m4e1-lower')); s = await S();
  assert(!s.inc.lpk && s.sel.lpk == null, 'leaving complete lower clears its parts: ' + JSON.stringify(s.inc));

  // 8. complete uppers: gas system, barrel nut (nested), washer
  await p.evaluate(() => pickPart('upper', 'bcm-urg-16-mid-mcmr15')); s = await S(); w = await W();
  assert(s.inc.gasblock === 'bcm-urg-16-mid-mcmr15' && s.inc.gastube === 'bcm-urg-16-mid-mcmr15' && s.inc.barrelnut === 'bcm-mcmr-15' && s.inc.washer === 'bcm-urg-16-mid-mcmr15', 'BCM URG fills gas system, nested nut, washer: ' + JSON.stringify(s.inc));
  assert(!w.some(x => /^(error|warn)/.test(x) && /gas|nut|washer/i.test(x)), 'BCM URG: no fit problems on gas/nut/washer: ' + w);
  await p.evaluate(() => pickPart('handguard', 'bcm-mcmr-13')); s = await S();
  assert(s.inc.barrelnut === 'bcm-mcmr-13', 'swap handguard re-includes nut: ' + JSON.stringify(s.inc));
  await p.evaluate(() => pickPart('upper', 'aero-urg-m4e1-rone')); s = await S();
  assert(s.inc.gasblock === 'aero-urg-m4e1-rone' && s.inc.barrelnut === 'aero-r-one-15' && !s.inc.washer, 'Aero URG: ' + JSON.stringify(s.inc));
  await p.evaluate(() => pickPart('upper', 'aero-m4e1-enh')); s = await S();
  assert(s.inc.barrelnut === 'aero-m4e1-enh' || s.sel.barrelnut, 'Enhanced upper includes the nut or a nut is chosen');
  await p.evaluate(() => { pickPart('upper', 'aero-m4e1-thr'); pickPart('muzzle', 'bcm-comp-mod0'); }); s = await S();
  assert(s.inc.washer === 'bcm-comp-mod0', 'BCM comp includes crush washer: ' + JSON.stringify(s.inc));
  await p.evaluate(() => pickPart('muzzle', 'bcm-a2-fh')); w = await W();
  assert(has(w, 'warn:No crush washer or shims') || s.inc.washer, 'A2 FH does not include a washer');

  // 9. old links and share round trip
  const v1 = 'v1;lower=bcm-lower;upper=bcm-urg-16-mid-mcmr15;stock=bcm-stock-mod0;grip=bcm-grip-mod4;trigger=bcm-pnt;barrel=bcm-16-mid;handguard=bcm-mcmr-15;muzzle=bcm-a2-fh;bcg=bcm-bcg;charging=bcm-ch-mod4;mag=pmag30-window;inc=grip,stock,trigger,barrel,handguard,muzzle';
  const dec = await p.evaluate(pl => decodeBuild(pl), v1);
  assert(dec.sel.lpk === 'inc-lpk-bcm-lower' && dec.sel.gasblock && dec.sel.barrelnut && dec.included.bufftube === 'bcm-lower' && dec.notices.length === 1, 'old link migrates: ' + JSON.stringify(dec));
  await p.evaluate(() => { applyPreset('Starter build'); renderAll(); });
  const pay = await p.evaluate(() => encodeBuild(currentBuild())); assert(/gasblock=/.test(pay) && /bufftube=/.test(pay), 'new slots in payload');
  const rt = await p.evaluate(pl => { const d = decodeBuild(pl); return {sel: d.sel, n: d.notices}; }, pay);
  assert(rt.n.length === 0, 'new-format link has no migration notice: ' + rt.n);
  const cur = await p.evaluate(() => ({...sel})); assert(JSON.stringify(Object.entries(rt.sel).sort()) === JSON.stringify(Object.entries(cur).sort()), 'round trip sel');

  // 10. list + guide
  await p.evaluate(() => applyPreset('Starter build'));
  await p.evaluate(() => renderAll());
  await p.click('[data-tab="list"]');
  const list = await p.evaluate(() => document.querySelector('#pane-list').innerText);
  for (const t of ['Lower parts kit', 'Buffer tube', 'Buffer spring', 'Castle nut', 'End plate', 'Gas block', 'Gas tube', 'Barrel nut', 'Crush washer']) assert(list.includes(t), 'list row ' + t);
  assert(/Fixed/.test(list), 'list shows gas block type');
  await p.click('[data-tab="guide"]');
  const guide = await p.evaluate(() => document.querySelector('#pane-guide').innerText);
  assert(/Lower parts kit/.test(guide) && /castle nut/i.test(guide) && /gas block/i.test(guide) && /barrel nut/i.test(guide) && /crush washer/i.test(guide), 'guide covers new parts');

  console.log('ERRORS:', JSON.stringify(errs));
  await b.close();
  if (errs.length) process.exit(2);
  console.log('OK parts tests passed');
})().catch(e => { console.error(e); process.exit(1); });
