// Test helper: the builder now opens EMPTY for a first-time visitor. Most suites were written against the old default
// (the Starter build), so they seed it the way a returning visitor would have it saved: ar15.selection / ar15.included / ar15.spare.
// Usage: await seedStarter(browser, page_or_context, url)   (call before the first goto; it re-seeds after localStorage.clear() + reload)
async function seedStarter(browser, target, url) {
  const c = await browser.newContext(); const p = await c.newPage();
  await p.goto(url); await p.waitForTimeout(1500);
  const seed = await p.evaluate(() => { applyPreset('Starter build'); migrateIncludes(sel, included); sanitizeBundles(); return {sel, included, spare}; });
  await c.close();
  await target.addInitScript(s => { try {
    localStorage.setItem('bmg.reset', 'empty-start-1');   // already past the one-time reset
    if (localStorage.getItem('ar15.selection') === null) {
      localStorage.setItem('ar15.selection', JSON.stringify(s.sel)); localStorage.setItem('ar15.included', JSON.stringify(s.included)); localStorage.setItem('ar15.spare', JSON.stringify(s.spare)); }
  } catch (e) {} }, seed);
  return seed;
}
module.exports = {seedStarter};
