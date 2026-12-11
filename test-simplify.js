// Simplified builder UI: More menu, fit warnings only when there is a problem, steps, focus mode, details panel, SBR icon.
// Usage: node test-simplify.js [baseUrl]   (default http://localhost:8123/index.html)
const { chromium } = require('playwright-core');
const base = process.argv[2] || 'http://localhost:8123/index.html';
let failed = 0;
const assert = (c, m) => { if (!c) { failed++; console.error('FAIL:', m); } else console.log('ok  ', m); };
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const errs = [];
  const ctx = await b.newContext({viewport:{width:1440,height:900}});
  const p = await ctx.newPage();
  p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error' && !/favicon|prices\.json|history\.json/.test(m.text())) errs.push(m.text()); });
  await p.goto(base); await p.evaluate(() => localStorage.clear()); await p.reload(); await p.waitForTimeout(3000);
  await p.waitForFunction(() => typeof liveState !== 'undefined' && liveState !== 'loading', {timeout: 15000});
  const vis = sel => p.evaluate(sel => { const e = document.querySelector(sel); return !!e && !e.hidden && e.checkVisibility() && e.getClientRects().length > 0; }, sel);   // checkVisibility(): false inside a closed <details>
  const txt = sel => p.evaluate(sel => document.querySelector(sel)?.innerText || '', sel);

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
  await p.click('[data-toggle="barrel"]');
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

  assert(!errs.length, 'no page errors: ' + errs.join(' | '));
  await b.close();
  if (failed) { console.error(failed + ' check(s) failed'); process.exit(1); }
  console.log('test-simplify PASS');
})().catch(e => { console.error(e); process.exit(1); });
