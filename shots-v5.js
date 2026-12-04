// v5 screenshots: section tabs (desktop + mobile) and a fully kitted 3D build
const { chromium } = require('playwright-core');
(async () => {
  const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
  const url = process.argv[2] || 'http://localhost:8123/index.html', dir = 'shots-v5/';
  const kit = async p => { await p.click('[data-tab="saves"]'); await p.click('[data-preset="Suppressed kit"]'); await p.click('[data-tab="build"]'); await p.waitForTimeout(1200); };
  const d = await b.newPage({viewport:{width:1400,height:850}});
  await d.goto(url); await d.waitForTimeout(3000); await kit(d);
  await d.click('[data-sec="upper"]'); await d.click('[data-sec="rail"]'); await d.waitForTimeout(500);
  await d.screenshot({path:dir+'tabs-desktop-rail.png'});
  await d.click('[data-sec="lower"]'); await d.waitForTimeout(400); await d.screenshot({path:dir+'tabs-desktop-lower.png'});
  // close 3D views of the kitted rifle
  const cam = async (pos, tgt, file) => { await d.evaluate(([p,t]) => { const {camera, controls} = __ar15dbg; controls.target.set(...t); camera.position.set(...p); controls.update(); }, [pos, tgt]); await d.waitForTimeout(900); await d.screenshot({path:dir+file, clip:{x:0,y:46,width:860,height:600}}); };
  await d.evaluate(() => selectSlot(''));
  await cam([16,9,46], [11,-1.5,0], 'kitted-3d.png');
  await cam([25,6,17], [19,0.2,0], 'kitted-3d-front.png');
  await cam([5,6,12], [4,1.5,0], 'kitted-3d-optic.png');
  await d.close();
  const m = await b.newPage({viewport:{width:390,height:844}, deviceScaleFactor:2});
  await m.goto(url, {timeout:90000}); await m.waitForTimeout(3000); await kit(m);
  await m.evaluate(() => document.querySelector('#secbar').scrollIntoView()); await m.click('[data-sec="upper"]'); await m.click('[data-sec="rail"]'); await m.waitForTimeout(400);
  await m.evaluate(() => document.querySelector('#secbar').scrollIntoView()); await m.waitForTimeout(300);
  await m.screenshot({path:dir+'tabs-mobile-rail.png'});
  await m.evaluate(() => window.scrollTo(0,0)); await m.waitForTimeout(300); await m.screenshot({path:dir+'mobile-top.png'});
  await b.close(); console.log('shots done');
})();
