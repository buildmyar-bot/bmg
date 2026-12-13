// Headless share-link tests. Usage: node test-share.js [baseUrl]
const { chromium } = require('playwright-core');
const { seedStarter } = require('./test-seed');
const fs = require('fs');
const base = process.argv[2] || 'http://localhost:8123/index.html';
const shotDir = 'shots-share';
const assert = (cond, msg) => { if (!cond) throw new Error('FAIL: ' + msg); };
const canon = v => JSON.stringify(v, (k, val) => {
  if (val && typeof val === 'object' && !Array.isArray(val))
    return Object.fromEntries(Object.keys(val).sort().map(key => [key, val[key]]));
  return val;
});
const same = (a, b) => canon(a) === canon(b);


(async () => {
  fs.mkdirSync(shotDir, {recursive: true});
  const browser = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const ctx = await browser.newContext({viewport:{width:1400,height:900}, permissions:['clipboard-read','clipboard-write']});
  const errs = [];
  await seedStarter(browser, ctx, base);
  const p = await ctx.newPage();
  p.on('console', m => { if (m.type()==='error' || m.type()==='warning') errs.push('console '+m.type()+': '+m.text()); });
  p.on('pageerror', e => errs.push('PAGEERROR: '+e.message));

  await p.goto(base); await p.waitForTimeout(2500);
  await p.evaluate(() => localStorage.clear());
  await p.reload(); await p.waitForTimeout(3000);

  // Share button visible on desktop
  const deskShare = p.locator('#shareBtn');
  assert(!(await deskShare.isVisible()), 'Share should be tucked into the More menu (closed by default)');
  await p.click('#moreBtn');
  assert(await deskShare.isVisible(), 'Share this build should be visible in the More menu on desktop');
  await p.screenshot({path: shotDir + '/share-button-desktop.png'});
  await p.keyboard.press('Escape');
  assert(!(await deskShare.isVisible()), 'Escape closes the More menu');

  // And on a phone-sized viewport
  await p.setViewportSize({width:390, height:844});
  await p.waitForTimeout(200);
  await p.click('#moreBtn');
  assert(await deskShare.isVisible(), 'Share this build should be visible in the More menu on mobile');
  await p.screenshot({path: shotDir + '/share-button-mobile.png'});
  await p.keyboard.press('Escape');
  await p.setViewportSize({width:1400, height:900});

  // Build: BCM complete lower, then swap the trigger (spare PNT, other includes stay)
  await p.evaluate(() => {
    pickPart('lower', 'bcm-lower');
    pickPart('trigger', 'geissele-ssae');
  });
  await p.waitForTimeout(500);

  const built = await p.evaluate(() => ({
    sel: window.__share.currentBuild().sel,
    included: window.__share.currentBuild().included,
    spare: window.__share.currentBuild().spare,
    url: window.__share.shareUrl(),
    payload: window.__share.encodeBuild(window.__share.currentBuild()),
    lsSel: JSON.parse(localStorage.getItem('ar15.selection')),
    lsIncl: JSON.parse(localStorage.getItem('ar15.included')||'{}'),
    lsSpare: JSON.parse(localStorage.getItem('ar15.spare')||'{}'),
    total: document.querySelector('#total').textContent,
    viewing: window.__share.viewingShared,
  }));
  assert(built.sel.lower === 'bcm-lower', 'lower should be bcm-lower');
  assert(built.sel.trigger === 'geissele-ssae', 'swapped trigger, got ' + built.sel.trigger);
  assert(built.sel.grip === 'bcm-grip-mod4' && built.sel.stock === 'bcm-stock-mod0', 'included grip/stock missing');
  assert(built.included.grip === 'bcm-lower' && built.included.stock === 'bcm-lower' && !built.included.trigger, 'included map: ' + JSON.stringify(built.included));
  assert(built.spare.trigger && built.spare.trigger.partId === 'bcm-pnt', 'spare PNT missing: ' + JSON.stringify(built.spare));
  assert(!built.viewing, 'builder should not be in shared-view while composing');
  assert(same(built.lsSel, built.sel), 'composing a build should still persist to localStorage');
  assert(built.payload.startsWith('v2;') && built.payload.includes('lower=bcm-lower') && built.payload.includes('inc=') && built.payload.includes('sp=trigger:bcm-pnt'), 'payload ' + built.payload);
  assert(built.url.includes('#b=v2;'), 'share url should use #b=v2: ' + built.url);
  assert(built.url.length < 1500, 'share url too long: ' + built.url.length + ' ' + built.url);

  // Encode/decode in-page is lossless
  const round = await p.evaluate((payload) => window.__share.decodeBuild(payload), built.payload);
  assert(!round.error, 'decode error: ' + JSON.stringify(round));
  assert(same(round.sel, built.sel), 'decode sel mismatch');
  assert(same(round.included, built.included), 'decode included mismatch: ' + JSON.stringify(round.included));
  assert(round.spare.trigger && round.spare.trigger.partId === 'bcm-pnt' && round.spare.trigger.hostId === 'bcm-lower', 'decode spare: ' + JSON.stringify(round.spare));

  // Click Share → copy toast (no native share sheet in this Chrome)
  await p.click('#moreBtn'); await p.click('#shareBtn');
  assert(!(await deskShare.isVisible()), 'menu closes after choosing Share');
  await p.waitForTimeout(400);
  const toast = await p.evaluate(() => document.querySelector('#toast')?.textContent || document.querySelector('.toast')?.textContent || [...document.querySelectorAll('body *')].find(e => /Link copied/i.test(e.textContent||'') && e.childElementCount < 3)?.textContent);
  // toast function likely uses #toast or a class
  const toastText = await p.evaluate(() => {
    const t = document.querySelector('#toast, .toast, [id*="toast"]');
    return t ? (t.textContent + ' vis=' + getComputedStyle(t).display + '/' + getComputedStyle(t).opacity + ' ' + t.className) : 'NO_TOAST_EL ' + document.body.innerText.slice(0,200);
  });
  assert(/Link copied/i.test(toastText) || /Link copied/i.test(await p.locator('body').innerText()), 'expected Link copied toast, got: ' + toastText);

  const clip = await p.evaluate(() => navigator.clipboard.readText());
  assert(clip.includes('#b=v2;') && clip.includes('lower=bcm-lower') && clip.includes('sp=trigger:bcm-pnt'), 'clipboard: ' + clip);

  // Save this build and share from the saved-row button
  await p.evaluate(() => { document.querySelector('#buildName').value = 'Share test build'; });
  await p.click('[data-tab="saves"]');
  await p.click('#saveBuild');
  await p.waitForTimeout(200);
  assert(await p.locator('[data-shareb="Share test build"]').isVisible(), 'saved build should have a Share button');

  // Snapshot of the visitor's in-progress work (this BCM+swap build) stays in LS
  const inProgress = built.lsSel;

  // Open the share link in a fresh page that already has a different in-progress build
  const p2 = await ctx.newPage();
  const errs2 = [];
  p2.on('console', m => { if (m.type()==='error' || m.type()==='warning') errs2.push('console '+m.type()+': '+m.text()); });
  p2.on('pageerror', e => errs2.push('PAGEERROR: '+e.message));
  await p2.goto(base); await p2.waitForTimeout(1500);
  await p2.evaluate(() => {
    localStorage.setItem('ar15.selection', JSON.stringify({
      lower:'aero-m4e1-lower', upper:'aero-m4e1-thr', barrel:'bcm-16-mid', handguard:'bcm-mcmr-13',
      muzzle:'aero-a2', stock:'magpul-moe-sl', grip:'bcm-grip-mod3', trigger:'alg-act', bcg:'bcm-bcg',
      charging:'bcm-ch-mod4', optic:'holosun-510c', mag:'pmag30-window'
    }));
    localStorage.removeItem('ar15.included');
    localStorage.removeItem('ar15.spare');
  });
  const shareHash = built.url.slice(built.url.indexOf('#'));
  const sharePage = base.replace(/#.*$/, '') + shareHash;
  await p2.goto(sharePage); await p2.waitForTimeout(3500);

  const opened = await p2.evaluate(() => ({
    sel: window.__share.currentBuild().sel,
    included: window.__share.currentBuild().included,
    spare: window.__share.currentBuild().spare,
    viewing: window.__share.viewingShared,
    notices: window.__share.notices,
    lsSel: JSON.parse(localStorage.getItem('ar15.selection')),
    lsIncl: JSON.parse(localStorage.getItem('ar15.included')||'null'),
    banner: document.querySelector('#shareBar')?.innerText,
    bannerOn: document.querySelector('#shareBar')?.classList.contains('on') && !document.querySelector('#shareBar')?.hidden,
    total: document.querySelector('#total').textContent,
    saveBtn: !!document.querySelector('#saveShared'),
    backBtn: getComputedStyle(document.querySelector('#backToMine')).display !== 'none',
  }));
  assert(opened.viewing, 'should be in shared-view');
  assert(opened.bannerOn && /Viewing a shared build/i.test(opened.banner||''), 'banner missing: ' + opened.banner);
  assert(opened.saveBtn, 'Save to my builds button missing');
  assert(opened.backBtn, 'Back to my build should show when the visitor had a current build');
  assert(same(opened.sel, built.sel), 'opened sel mismatch:\n' + JSON.stringify(opened.sel) + '\nvs\n' + JSON.stringify(built.sel));
  assert(same(opened.included, built.included), 'opened included mismatch: ' + JSON.stringify(opened.included));
  assert(opened.spare.trigger && opened.spare.trigger.partId === 'bcm-pnt' && opened.spare.trigger.hostId === 'bcm-lower', 'opened spare: ' + JSON.stringify(opened.spare));
  assert(opened.lsSel.trigger === 'alg-act' && opened.lsSel.lower === 'aero-m4e1-lower', 'must not overwrite the visitor\'s in-progress build: ' + JSON.stringify(opened.lsSel));
  assert(Number(opened.total.replace(/[$,]/g,'')) > 0, 'shared build total should show: ' + opened.total);

  await p2.screenshot({path: shotDir + '/shared-banner.png'});

  // Back to my build restores the in-progress starter and leaves LS alone (same values)
  await p2.click('#backToMine');
  await p2.waitForTimeout(400);
  const back = await p2.evaluate(() => ({
    viewing: window.__share.viewingShared,
    sel: window.__share.currentBuild().sel,
    lsSel: JSON.parse(localStorage.getItem('ar15.selection')),
    bannerOn: document.querySelector('#shareBar')?.classList.contains('on') && !document.querySelector('#shareBar')?.hidden,
    hash: location.hash,
  }));
  assert(!back.viewing && !back.bannerOn, 'banner should hide after Back to my build');
  assert(back.sel.trigger === 'alg-act' && back.sel.lower === 'aero-m4e1-lower', 'back should restore in-progress, got ' + JSON.stringify(back.sel));
  assert(same(back.lsSel, back.sel), 'restored build should match LS');
  assert(!back.hash.startsWith('#b='), 'hash should be cleared: ' + back.hash);

  // Bad / outdated links: unknown part skipped, page stays up, notice shown
  const badUrl = base.replace(/#.*$/, '') + '#b=v1;lower=bcm-lower;trigger=not-a-real-part;grip=bcm-grip-mod4;stock=bcm-stock-mod0;inc=grip,stock';
  await p2.goto(badUrl); await p2.waitForTimeout(2500);
  const bad = await p2.evaluate(() => ({
    viewing: window.__share.viewingShared,
    sel: window.__share.currentBuild().sel,
    notices: window.__share.notices,
    banner: document.querySelector('#shareBar')?.innerText,
    ok: !!document.querySelector('#shareBtn'),
  }));
  assert(bad.ok, 'page broke on a bad part id');
  assert(bad.viewing, 'outdated link should still open in shared-view');
  assert(bad.sel.lower === 'bcm-lower' && !bad.sel.trigger, 'unknown trigger should be skipped, got ' + JSON.stringify(bad.sel));
  assert(bad.notices.some(n => /unknown part|skipped/i.test(n)), 'expected skip notice: ' + JSON.stringify(bad.notices));
  assert(/skipped|unknown/i.test(bad.banner||''), 'banner should mention the skipped part: ' + bad.banner);

  // Completely invalid hash on a fresh load: keep the visitor's build, don't crash
  await p2.goto('about:blank');
  await p2.goto(base.replace(/#.*$/, '') + '#b=not-a-build'); await p2.waitForTimeout(2500);
  const inv = await p2.evaluate(() => ({ viewing: window.__share.viewingShared, ok: !!document.querySelector('#shareBtn'), bannerOn: document.querySelector('#shareBar')?.classList.contains('on') && !document.querySelector('#shareBar')?.hidden }));
  assert(inv.ok && !inv.viewing && !inv.bannerOn, 'invalid link should not enter shared-view or break the page: ' + JSON.stringify(inv));

  // Meta tags
  const meta = await p.evaluate(() => ({
    ogTitle: document.querySelector('meta[property="og:title"]')?.content,
    ogDesc: document.querySelector('meta[property="og:description"]')?.content,
    ogImage: document.querySelector('meta[property="og:image"]')?.content,
    twCard: document.querySelector('meta[name="twitter:card"]')?.content,
    twImage: document.querySelector('meta[name="twitter:image"]')?.content,
  }));
  assert(/BMG/.test(meta.ogTitle||'') && (meta.ogDesc||'').length > 20, 'og title/description missing: ' + JSON.stringify(meta));
  assert(/og-image\.png$/.test(meta.ogImage||''), 'og:image: ' + meta.ogImage);
  assert(meta.twCard === 'summary_large_image' && /og-image\.png$/.test(meta.twImage||''), 'twitter tags: ' + JSON.stringify(meta));

  const allErrs = [...errs, ...errs2].filter(e => !/favicon|og-image/i.test(e));
  // og-image may 404 until we add it and serve it; ignore that
  if (allErrs.length) throw new Error('Console errors:\n' + allErrs.join('\n'));

  console.log('OK share-link tests passed');
  console.log('Example share URL:', clip);
  console.log('Payload length:', built.payload.length);
  console.log('Screenshots:', shotDir + '/share-button-desktop.png, ' + shotDir + '/share-button-mobile.png, ' + shotDir + '/shared-banner.png');
  await browser.close();
})().catch(async e => { console.error(e); process.exit(1); });
