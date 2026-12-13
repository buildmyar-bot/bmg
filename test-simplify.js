// Simplified builder UI: More menu, fit warnings only when there is a problem, steps, focus mode, details panel, SBR icon.
// Usage: node test-simplify.js [baseUrl]   (default http://localhost:8123/index.html)
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const base = process.argv[2] || 'http://localhost:8123/index.html';
let failed = 0;
const assert = (c, m) => { if (!c) { failed++; console.error('FAIL:', m); } else console.log('ok  ', m); };
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  const ctx = await b.newContext({viewport:{width:1440,height:900}});
  const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/favicon|prices\.json|history\.json/.test(m.text())) errs.push(m.text()); });
  await seedStarter(b, ctx, base);
  await p.goto(base); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(3000);
  await p.waitForFunction(() => typeof liveState !== 'undefined' && liveState !== 'loading', {timeout: 15000});
  const vis = sel => p.evaluate(sel => { const e = document.querySelector(sel); return !!e && !e.hidden && e.checkVisibility() && e.getClientRects().length > 0; }, sel);   // checkVisibility(): false inside a closed <details>
  const txt = sel => p.evaluate(sel => document.querySelector(sel)?.innerText || '', sel);

  // ---- fresh session opens on the Lower step ----
  const onStep = () => p.evaluate(() => document.querySelector('.steps .step.on')?.dataset.sec);
  const rowsShown = () => p.evaluate(() => [...document.querySelectorAll('#slots .slot')].filter(e => e.getClientRects().length).map(e => e.dataset.slot));
  assert(await onStep() === 'lower' && (await rowsShown()).includes('lower') && !(await rowsShown()).includes('barrel'), 'fresh session opens on the Lower step: ' + await onStep());

  // ---- header: only logo, total and the More button ----
  const hdr = await p.evaluate(() => [...document.querySelectorAll('header button, header [role=button]')].filter(e => !e.hidden && e.getClientRects().length).map(e => e.id || (e.dataset.home !== undefined ? 'logo' : e.className)));
  assert(JSON.stringify(hdr) === JSON.stringify(['logo', 'moreBtn']), 'header shows only the logo and the ⋯ button: ' + hdr);
  assert(/^\$[\d,]+\.\d\d$/.test(await txt('#total')), 'one clear total: ' + await txt('#total'));
  assert(!(await p.evaluate(() => /MSRP|save/i.test(document.querySelector('header').innerText))), 'MSRP / save line is not in the header');
  assert(!(await vis('#warnBadge')), 'Fits badge hidden while everything fits');
  assert(!(await vis('#warns .w, #warns .fitbanner')) && !(await txt('#warns')).includes('No fit problems'), 'no fit banner while everything fits');
  assert(!(await vis('#viewSel')) && !(await vis('#viewHint')) && !(await vis('#resetView')), '3D overlays are gone');

  // ---- More menu ----
  assert(!(await vis('#moreMenu')), 'menu closed by default');
  await p.click('#moreBtn');
  assert(await vis('#moreMenu') && await p.getAttribute('#moreBtn', 'aria-expanded') === 'true', 'menu opens');
  const items = await p.$$eval('#moreMenu .mi, #moreMenu .mg', e => e.map(x => x.innerText.replace(/\s+/g, ' ').trim()));
  for (const w of ['Share this build', 'Save / saved builds', 'Fit check', 'Price details', 'MSRP total', 'You save', 'Live prices', '3D view', 'Reset view', 'Compare parts in 3D']) assert(items.some(i => i.toLowerCase().startsWith(w.toLowerCase())), 'menu has: ' + w);
  const m = await p.evaluate(() => ({msrp: document.querySelector('#menuMsrp').textContent, expect: fmt(totalMsrp()), fit: document.querySelector('#menuFit').textContent, saveVis: !document.querySelector('#menuSaveRow').hidden}));
  assert(m.msrp === m.expect && /No problems/.test(m.fit), 'menu shows MSRP total and fit status: ' + JSON.stringify(m));
  assert(m.saveVis === (await p.evaluate(() => liveState === 'ok' && total() < totalMsrp() - 0.005)), 'You save row shows only when there is a saving');
  await p.keyboard.press('Escape'); assert(!(await vis('#moreMenu')), 'Escape closes the menu');
  await p.click('#moreBtn'); await p.mouse.click(300, 400); assert(!(await vis('#moreMenu')), 'click outside closes the menu');
  await p.click('#moreBtn'); await p.click('[data-menu="saves"]');
  assert(!(await vis('#moreMenu')) && await p.$eval('#pane-saves', e => e.classList.contains('on')), 'Save / saved builds opens the Saved tab and closes the menu');
  await p.click('[data-tab="build"]');
  await p.click('#moreBtn'); await p.click('[data-menu="fit"]'); await p.waitForTimeout(200);
  assert(/No fit problems/.test(await txt('#toast')), 'Fit check with no problems says so');
  await p.click('#moreBtn'); await p.click('#menuCompare'); await p.waitForTimeout(200);
  assert(/Open a part slot first/.test(await txt('#toast')), 'Compare in 3D from the menu asks for an open slot first');
  await p.click('[data-sec="upper"]'); await p.click('[data-toggle="barrel"]');
  await p.click('#moreBtn'); await p.click('#menuCompare'); await p.waitForTimeout(800);
  assert(await vis('#exitCompare') && await p.evaluate(() => scene3d.comparing === 'barrel'), 'Compare in 3D from the menu compares the open slot');
  await p.click('#exitCompare'); await p.waitForTimeout(300);
  await p.click('#moreBtn'); await p.click('#resetView'); assert(!(await vis('#moreMenu')), 'Reset view works from the menu');

  // ---- focus mode: your pick first, one price, other options with a small sort ----
  const fm = await p.evaluate(() => { const s = document.querySelector('.slot.sel'); const o = [...s.querySelectorAll('.opt')];
    const shown = e => e && getComputedStyle(e).display !== 'none';
    return {slot: s.dataset.slot, first: o[0].dataset.pick, firstOn: o[0].classList.contains('on'), groups: [...s.querySelectorAll('.ogrp > span:first-child')].map(e => e.textContent),
      headPrice: shown(s.querySelector('.slot-h .pr')), headName: shown(s.querySelector('.slot-h .cur')), sort: !!s.querySelector('.ogrp select[data-sort]'),
      optText: o.slice(1, 4).map(e => e.innerText.replace(/\s+/g, ' ')), n: o.length}; });
  // true focus mode: every other row (and the Optional parts row) is hidden, with a clear way back
  const focus = await p.evaluate(() => ({shown: [...document.querySelectorAll('#slots .slot')].filter(e => e.getClientRects().length).map(e => e.dataset.slot), fold: !![...document.querySelectorAll('[data-optfold]')].find(e => e.getClientRects().length),
    back: (() => { const e = document.querySelector('.slot.sel .slot-h .back'); return e && e.getClientRects().length ? e.innerText : ''; })()}));
  assert(JSON.stringify(focus.shown) === '["barrel"]' && !focus.fold, 'focus mode: only the open slot is shown: ' + JSON.stringify(focus));
  assert(/Back/.test(focus.back), 'focus mode: a clear Back control is shown: ' + focus.back);
  assert(await vis('.steps'), 'focus mode: the step bar stays so you can switch steps');
  await p.click('.slot.sel .slot-h .back'); await p.waitForTimeout(150);
  const afterBack = await rowsShown();
  assert(afterBack.length > 5 && afterBack.includes('barrel') && afterBack.includes('handguard') && !(await p.evaluate(() => !!document.querySelector('.slot.sel'))), 'Back returns to the full list: ' + afterBack.length + ' rows');
  await p.click('[data-toggle="barrel"]'); await p.keyboard.press('Escape');
  assert((await rowsShown()).length > 5, 'Escape also returns to the list');
  await p.click('[data-toggle="barrel"]'); await p.click('[data-sec="lower"]'); await p.waitForTimeout(150);
  assert(!(await p.evaluate(() => !!document.querySelector('.slot.sel'))) && (await rowsShown()).includes('lower'), 'switching steps leaves focus mode');
  await p.click('[data-sec="upper"]'); await p.click('[data-toggle="barrel"]');
  assert(fm.slot === 'barrel' && fm.first === 'barrel:bcm-16-mid' && fm.firstOn, 'opened slot starts with Your pick: ' + JSON.stringify(fm));
  assert(JSON.stringify(fm.groups) === '["Your pick","Other options"]' && fm.sort, 'groups are Your pick / Other options with a sort control');
  assert(!fm.headPrice && !fm.headName, 'price (and name) are not shown twice while the slot is open');
  assert(fm.optText.every(t => !/MSRP|In stock|Price history|AR-15|1\/2x28/.test(t)), 'option rows show name, brand and price only: ' + fm.optText.join(' | '));
  assert(fm.n === (await p.evaluate(() => CAT.parts.barrel.length)) , 'every barrel is still listed');

  // ---- SBR / NFA icon on barrels under 16" ----
  const nfa = await p.evaluate(() => ({short: [...document.querySelectorAll('[data-slot="barrel"] .opt')].filter(o => o.querySelector('.nfa')).map(o => byId[o.dataset.pick.split(':')[1]].spec.length),
    long: [...document.querySelectorAll('[data-slot="barrel"] .opt')].filter(o => !o.querySelector('.nfa')).map(o => byId[o.dataset.pick.split(':')[1]].spec.length)}));
  assert(nfa.short.length >= 2 && nfa.short.every(l => l < 16) && nfa.long.every(l => l >= 16), 'SBR/NFA icon on exactly the barrels under 16": ' + JSON.stringify(nfa));
  const tip = await p.getAttribute('[data-pick="barrel:bcm-11-5"] .nfa', 'title');
  assert(/short-barreled rifle \(SBR\), an NFA item/.test(tip), 'icon has tooltip text');
  await p.click('[data-pick="barrel:bcm-11-5"] .nfa'); await p.waitForTimeout(150);
  assert(/SBR/.test(await txt('#toast')) && await p.evaluate(() => sel.barrel === 'bcm-16-mid'), 'tapping the icon shows the text (and does not pick the part)');
  await p.click('[data-pick="barrel:bcm-11-5"]'); await p.waitForTimeout(300);
  assert(await vis('.slot[data-slot="barrel"] .slot-h .nfa') || await p.evaluate(() => !!document.querySelector('.slot[data-slot="barrel"] .slot-h .nfa')), 'picked short barrel keeps the icon on its slot row');
  assert(await p.evaluate(() => document.querySelector('.slot[data-slot="barrel"] .opt.on .nfa') !== null), 'icon also on Your pick');
  await p.click('[data-pick="barrel:bcm-16-mid"]');

  // ---- details panel ----
  assert(!(await vis('.det')), 'no details panel until the i is tapped');
  await p.click('[data-pick="barrel:bcm-16-mid"] .info'); await p.waitForTimeout(200);
  const d = await p.evaluate(() => { const e = document.querySelector('.det'); const t = e?.innerText || ''; return {t, watch: !!e?.querySelector('[data-watch]'), maker: !!e?.querySelector('a[href^="http"]'), cmp: !!e?.querySelector('[data-compare="barrel"]'), id: e?.dataset.det}; });
  assert(d.id === 'bcm-16-mid', 'panel opens under the tapped part');
  for (const w of ['Price now', 'MSRP', 'Stock', 'BCM', '16"']) assert(d.t.includes(w), 'details show ' + w);
  assert(/price history/i.test(d.t) && /Lowest seen/i.test(d.t), 'details show price history');
  assert(/−\d+% sale/.test(d.t) === (await p.evaluate(() => salePct(byId['bcm-16-mid']) > 0)), 'sale % shown in details when on sale');
  assert(d.watch && d.maker && d.cmp, 'details have Watch, Maker page, Compare in 3D');
  await p.click('.det [data-watch]'); await p.waitForTimeout(200);
  assert(await p.evaluate(() => !!watch['bcm-16-mid']) && await vis('.det'), 'Watch works from the details panel (panel stays open)');
  await p.click('.det [data-compare="barrel"]'); await p.waitForTimeout(800);
  assert(await vis('#exitCompare'), 'Compare in 3D works from the details panel'); await p.click('#exitCompare'); await p.waitForTimeout(300);
  await p.click('[data-pick="barrel:bcm-16-mid"] .info'); assert(!(await vis('.det')), 'tapping i again closes the panel');
  await p.click('[data-toggle="barrel"]'); assert(!(await p.evaluate(() => !!document.querySelector('.slot.sel'))), 'tapping the open row closes it');

  // ---- steps: ✓ only when every required slot is filled ----
  const st = () => p.evaluate(() => Object.fromEntries([...document.querySelectorAll('.steps .step')].map(e => [e.dataset.sec, {done: e.classList.contains('done'), n: e.querySelector('.n').textContent}])));
  let s = await st();
  assert(s.lower.done && s.lower.n === '✓' && s.upper.done && !s.acc.done && s.acc.n === '3', 'default build: Lower ✓, Upper ✓, Accessories not started: ' + JSON.stringify(s));
  await p.evaluate(() => pickPart('lpk', null)); s = await st();
  assert(!s.lower.done && s.lower.n === '1' && s.upper.done, 'removing a required lower part drops the Lower check');
  await p.evaluate(() => pickPart('lpk', 'at3-lpk-bare')); s = await st(); assert(s.lower.done, 'Lower check returns when refilled');
  await p.evaluate(() => pickPart('barrel', null)); s = await st(); assert(!s.upper.done, 'missing barrel drops the Upper check');
  await p.evaluate(() => pickPart('barrel', 'bcm-16-mid')); s = await st(); assert(s.upper.done, 'Upper check returns');
  await p.evaluate(() => pickPart('suppressor', null)); s = await st(); assert(s.upper.done, 'an empty optional slot does not block the Upper check');
  await p.evaluate(() => pickPart('sling', 'magpul-ms4-qd')); s = await st(); assert(s.acc.done, 'Accessories gets a check once something is picked');
  await p.evaluate(() => pickPart('sling', null));
  // empty optional slots fold into one row
  await p.click('[data-sec="upper"]');
  const fold = await p.evaluate(() => { const f = document.querySelector('[data-optfold="upper"]'); return {text: f?.innerText.replace(/\s+/g, ' '), shown: f && f.getClientRects().length > 0}; });
  assert(fold.shown && /\+ Optional parts/i.test(fold.text) && /suppressor/.test(fold.text), 'one "+ Optional parts" row: ' + fold.text);
  const incl = await p.evaluate(() => document.querySelector('.slot[data-slot="barrelnut"] .pr').innerText.trim());
  assert(incl === 'Included', 'included parts show "Included" instead of $0.00: ' + incl);
  assert(!(await p.evaluate(() => /−\d+%/.test(document.querySelector('#slots').innerText))), 'no discount badges on the slot rows');

  // ---- forced fit problem: banner, header badge, row flags, menu ----
  await p.evaluate(() => { pickPart('muzzle', 'aero-a2'); pickPart('suppressor', 'sf-socom556-rc2'); activeSlot = ''; });
  await p.click('[data-sec="upper"]'); await p.waitForTimeout(200);
  assert(await vis('.fitbanner') && /fit problem/i.test(await txt('.fitbanner')), 'a clear warning banner appears when something does not fit');
  assert(await vis('#warnBadge') && /error/i.test(await txt('#warnBadge')), 'header indicator appears: ' + await txt('#warnBadge'));
  const flags = await p.evaluate(() => [...document.querySelectorAll('.slot .fitflag')].map(e => e.closest('.slot').dataset.slot));
  assert(flags.includes('suppressor'), 'affected rows are flagged: ' + flags);
  assert(await vis('.steps [data-sec="upper"] .dot'), 'the step with the problem gets a dot');
  await p.click('#moreBtn');
  assert(/error/i.test(await txt('#menuFit')), 'menu Fit check lists the problem: ' + await txt('#menuFit'));
  await p.click('[data-menu="fit"]'); assert(await vis('.fitbanner'), 'Fit check jumps to the banner');
  await p.evaluate(() => { pickPart('suppressor', null); pickPart('muzzle', 'aero-a2'); });
  assert(!(await vis('#warnBadge')) && !(await vis('.fitbanner')), 'banner and badge disappear once fixed');

  // ---- other tabs: same header, light tweaks ----
  await p.click('[data-tab="list"]');
  const ls = await p.evaluate(() => ({cols: [...document.querySelectorAll('#pane-list thead th')].map(e => e.textContent), toggle: !!document.querySelector('[data-sumtoggle]'), notesOpen: document.querySelector('#pane-list details.notes')?.open}));
  assert(JSON.stringify(ls.cols) === '["Slot","Part","Now"]' && ls.toggle && !ls.notesOpen, 'Summary: Now column, MSRP behind a toggle, notes folded: ' + JSON.stringify(ls));
  await p.click('[data-sumtoggle]');
  assert(JSON.stringify(await p.$$eval('#pane-list thead th', e => e.map(x => x.textContent))) === '["Slot","Part","Now","MSRP"]', 'Show MSRP adds the MSRP column');
  assert(await vis('#moreBtn') && !(await vis('#shareBtn')), 'More button is in the header on the Summary tab');
  await p.click('[data-tab="guide"]');
  assert((await p.$$eval('ol.guide details.tool', e => e.length)) > 3 && !(await p.$$eval('ol.guide details.tool', e => e.some(x => x.open))), 'Guide: Tools lines are folded');
  await p.click('[data-tab="saves"]');
  assert(!(await vis('#exportWatch')) && await p.evaluate(() => { document.querySelector('#pane-saves details.adv').open = true; return true; }) && await vis('#exportWatch') && await vis('#copyWatch'), 'Saved: JSON export is under Advanced and still works');
  assert(await vis('#saveBuild') && await vis('[data-preset]'), 'Saved: save and presets stay visible');

  // ---- mobile ----
  await p.evaluate(() => { activeSlot = ''; renderAll(); });
  await p.setViewportSize({width:390, height:844}); await p.click('[data-tab="build"]'); await p.waitForTimeout(400);
  const mo = await p.evaluate(() => ({over: document.documentElement.scrollWidth - innerWidth, label: document.querySelector('.steps [data-sec="acc"]').innerText.replace(/\s+/g, ' ').trim(),
    stepsFit: (() => { const n = document.querySelector('.steps'); return n.scrollWidth <= n.clientWidth + 1; })(), sh: getComputedStyle(document.querySelector('.step .c .sh')).display, lg: getComputedStyle(document.querySelector('.step .c .lg')).display}));
  assert(mo.over <= 1 && mo.stepsFit, 'mobile: no overflow, all three steps fit: ' + JSON.stringify(mo));
  assert(/Accessories \(opt\.\)/i.test(mo.label) && mo.sh !== 'none' && mo.lg === 'none', 'mobile: "Accessories (opt.)" stays readable: ' + mo.label);
  await p.click('#moreBtn');
  const mr = await p.$eval('#moreMenu', e => { const r = e.getBoundingClientRect(); return {l: r.left, r: r.right, w: innerWidth}; });
  assert(mr.l >= 0 && mr.r <= mr.w, 'mobile: menu fits on screen: ' + JSON.stringify(mr));
  await p.keyboard.press('Escape');
  await p.click('[data-toggle="barrel"]'); await p.waitForTimeout(300);
  assert(await vis('.slot.sel .opts') && (await p.evaluate(() => document.documentElement.scrollWidth - innerWidth)) <= 1, 'mobile: slot opens without overflow');

  const mfocus = await p.evaluate(() => [...document.querySelectorAll('#slots .slot')].filter(e => e.getClientRects().length).map(e => e.dataset.slot));
  assert(JSON.stringify(mfocus) === '["barrel"]', 'mobile: focus mode shows only the open slot: ' + mfocus);

  // ---- step memory: shared links and section hashes are untouched; returning sessions get their step back ----
  const p2 = await ctx.newPage(); p2.on('pageerror', e => errs.push(e.message));
  const shareHash = '#b=v2;lower=aero-m4e1-lower;trigger=alg-act;lpk=at3-lpk-bare;grip=bcm-grip-mod3;barrel=bcm-16-mid';
  await p2.goto(base + shareHash); await p2.waitForTimeout(2500);
  assert(await p2.evaluate(() => viewingShared === true && sel.barrel === 'bcm-16-mid'), 'a shared #b= link still loads the shared build');
  await p2.goto(base + '#guide'); await p2.reload(); await p2.waitForTimeout(1500);
  assert(await p2.$eval('#pane-guide', e => e.classList.contains('on')), '#guide hash still opens the Guide tab');
  await p2.goto(base + '#builder'); await p2.waitForTimeout(800); await p2.click('[data-sec="acc"]'); await p2.waitForTimeout(200);
  await p2.reload(); await p2.waitForTimeout(2000);
  assert(await p2.evaluate(() => document.querySelector('.steps .step.on')?.dataset.sec) === 'acc', 'returning session reopens on the step it was left on');
  await p2.close();

  // ---- one-time "drag to rotate" tip ----
  assert(!(await p.evaluate(() => !!document.querySelector('#rotateTip') && !document.querySelector('#rotateTip').hidden)), 'tip never shows in automated runs by default');
  const ctx2 = await b.newContext({viewport:{width:1440,height:900}}); const t = await ctx2.newPage(); t.on('pageerror', e => errs.push(e.message));
  const tipVis = () => t.evaluate(() => { const e = document.querySelector('#rotateTip'); return !!e && !e.hidden && e.getClientRects().length > 0; });
  await t.goto(base + '?tip=1'); await t.waitForTimeout(2500);
  assert(!(await tipVis()), 'the tip waits while the canvas is empty');
  await t.evaluate(() => pickPart('lower', 'psa-lower')); await t.waitForTimeout(800);   // an empty first-visit builder holds the tip back until the first pick
  assert(await tipVis() && /Drag to rotate/.test(await t.innerText('#rotateTip')), 'first visit (?tip=1): "Drag to rotate" tip shows');
  const box = await t.$eval('#view canvas', e => { const r = e.getBoundingClientRect(); return {x: r.x + r.width / 2, y: r.y + r.height / 2}; });
  await t.mouse.move(box.x, box.y); await t.mouse.down(); await t.mouse.move(box.x + 60, box.y + 10); await t.mouse.up(); await t.waitForTimeout(800);
  assert(!(await tipVis()) && await t.evaluate(() => localStorage.getItem('bmg.tip') === '1'), 'dragging the model dismisses the tip and remembers it');
  await t.goto(base + '?tip=1'); await t.reload(); await t.evaluate(() => localStorage.removeItem('bmg.tip')); await t.reload(); await t.waitForTimeout(2000);
  assert(await tipVis(), 'tip shows again once the flag is cleared (test setup)');
  await t.waitForTimeout(8800);
  assert(!(await tipVis()) && await t.evaluate(() => localStorage.getItem('bmg.tip') === '1'), 'tip goes away on its own after a few seconds');
  await t.evaluate(() => localStorage.setItem('bmg.tip', '1')); await t.reload(); await t.waitForTimeout(1500);
  await t.setViewportSize({width:390, height:844}); await t.evaluate(() => localStorage.removeItem('bmg.tip')); await t.reload(); await t.waitForTimeout(2000);
  assert(await tipVis() && /pinch/.test(await t.evaluate(() => [...document.querySelectorAll('#rotateTip span')].find(e => e.getClientRects().length)?.textContent || '')), 'mobile tip says pinch to zoom');
  await ctx2.close();
  // a real (non-automated) first-time visitor gets it without ?tip=1; a returning visitor does not
  const b2 = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-blink-features=AutomationControlled']});
  const r = await (await b2.newContext({viewport:{width:1440,height:900}})).newPage();
  const rvis = () => r.evaluate(() => { const e = document.querySelector('#rotateTip'); return !!e && !e.hidden && e.getClientRects().length > 0; });
  await r.goto(base + '?home=auto'); await r.waitForTimeout(2000);
  assert(!(await rvis()), 'no tip over the first screen'); await r.click('[data-enter]'); await r.waitForTimeout(1500);
  await r.evaluate(() => pickPart('lower', 'psa-lower')); await r.waitForTimeout(800);
  assert(await r.evaluate(() => navigator.webdriver) === false && await rvis(), 'real first-time visitor sees the tip without any flag');
  await r.mouse.wheel(0, 100); await r.mouse.move(700, 300); await r.mouse.down(); await r.mouse.up(); await r.waitForTimeout(900);
  assert(!(await rvis()), 'tip dismissed by interaction');
  await r.reload(); await r.waitForTimeout(2000); assert(!(await rvis()), 'and it does not come back for a returning visitor');
  await b2.close();

  assert(!errs.length, 'no page errors: ' + errs.join(' | '));
  await b.close();
  if (failed) { console.error(failed + ' check(s) failed'); process.exit(1); }
  console.log('test-simplify PASS');
})().catch(e => { console.error(e); process.exit(1); });
