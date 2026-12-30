// Sight-height details and magnifier riser guidance on a phone.
// Usage: node test-sight-height.js [pageUrl]
const { chromium } = require('playwright-core');
const path = require('path');
const assert = require('assert');
const base = process.argv[2] || 'file://' + path.resolve(__dirname, 'index-offline.html');
const expected = {
 "aimpoint-pro-lrp":["1.535", "Take the magnifier's riser off for this sight.", "about 0.09 in above"],
 "aimpoint-pro-fast":["2.26", "The magnifier is", "about 0.54 in too low"],
 "holosun-510c":["1.41", "Take the magnifier's riser off for this sight.", "about 0.04 in below"],
 "holosun-he510c-gr":["1.41", "Take the magnifier's riser off for this sight.", "about 0.04 in below"],
 "eotech-exps3-0":["1.725", "Use the magnifier's riser with this sight.", "Both sit at 1.725 in."],
 "eotech-exps2-0":["1.725", "Use the magnifier's riser with this sight.", "Both sit at 1.725 in."],
 "aimpoint-t2":["1.535", "Take the magnifier's riser off for this sight.", "about 0.09 in above"],
 "sig-romeo5":["1.41", "Take the magnifier's riser off for this sight.", "about 0.04 in below"],
 "pa-slx-1x-microprism":["1.1–2.075", "Take the magnifier's riser off for this sight.", "about 0.09 in above"],
 "holosun-aems":["1.63", "Use the magnifier's riser with this sight.", "about 0.10 in below"],
 "sig-romeo4t-pro":["1.41", "Take the magnifier's riser off for this sight.", "about 0.04 in below"]
};
(async () => {
 const b = await chromium.launch({executablePath:'/usr/bin/google-chrome', args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
 try {
  const p = await b.newPage({viewport:{width:390,height:844}, deviceScaleFactor:2, isMobile:true, hasTouch:true});
  const errs=[];
  p.on('pageerror', e=>errs.push(e.message));
  await p.goto(base);
  await p.waitForFunction(()=>typeof renderAll==='function' && typeof CAT!=='undefined');
  await p.waitForTimeout(1000);
  await p.evaluate(()=>{
   window.__setHeightBuild=(optic,magnifier,mount,slot)=>{
    applyPreset('Starter build'); migrateIncludes(sel,included); sanitizeBundles();
    delete sel.optic; delete sel.magnifier; delete sel.mount;
    if(optic) sel.optic=optic;
    if(magnifier) sel.magnifier=magnifier;
    if(mount) sel.mount=mount;
    activeSlot=''; infoOpen='';
    renderAll(); showTab('build');
    if(slot) selectSlot(slot);
    infoOpen=slot==='optic' ? optic : '';
    renderSlots(checkBuild());
   };
  });
  const optics=await p.evaluate(()=>CAT.parts.optic.filter(o=>!o.spec.incOnly).map(o=>({
   id:o.id, one:o.spec.type==='reddot'||o.spec.type==='reflex'||(o.spec.type==='prism'&&(o.spec.mag??opticMag(o))===1)
  })));
  assert.deepStrictEqual(optics.filter(o=>o.one).map(o=>o.id).sort(),Object.keys(expected).sort(),'every non-magnified optic is covered');
  for(const o of optics){
   const r=await p.evaluate(id=>{
    __setHeightBuild(id,'eotech-g33',null,'optic');
    const e=document.querySelector('#slots [data-det="'+id+'"]');
    const h=e&&e.querySelector('.sight-height');
    return {exists:!!e,text:h?h.innerText:'',visible:!!h&&h.getClientRects().length>0,
     overflow:document.documentElement.scrollWidth>innerWidth+1,
     clipped:!!h&&(h.scrollWidth>h.clientWidth+1||h.getBoundingClientRect().right>innerWidth+1)};
   },o.id);
   assert(r.exists,o.id+' details exist');
   if(!o.one){assert.equal(r.text,'',o.id+' magnified optic left unchanged');continue;}
   assert(r.visible,o.id+' height visible');
   assert(r.text.includes('Sight height: '+expected[o.id][0]+' in above the rail'),o.id+': '+r.text);
   assert(r.text.includes('Measured from the top of the rail to the center of the sight.'),o.id+' explanation');
   if(o.id.includes('510c')) assert(r.text.includes('1.66 in (approx)'),o.id+' spacer approx');
   if(o.id==='sig-romeo4t-pro') assert(r.text.includes('1.63 in'),o.id+' second height');
   if(o.id==='pa-slx-1x-microprism') assert(r.text.includes('Eight included mount setups, from 1.1 to 2.075 in. Ships at 1.41 in; the 3D view shows 1.535 in.'),o.id+' mount setups');
   assert(!r.overflow&&!r.clipped,o.id+' phone overflow');
   console.log('DETAIL '+o.id+': '+r.text.replace(/\n/g,' / '));
  }
  let pairs=0;
  for(const mg of ['eotech-g33','eotech-g45']) for(const id of Object.keys(expected)){
   const mounts=id.includes('510c')?[null,'holosun-510c-spacer']:[null];
   for(const mt of mounts){
    const r=await p.evaluate(([id,mg,mt])=>{
     __setHeightBuild(id,mg,mt,'magnifier');
     const els=[...document.querySelectorAll('#warns .mag-height')];
     return {count:els.length,text:els.map(e=>e.innerText.replace(/\s+/g,' ')).join(' '),
      visible:els.length===1&&els[0].getClientRects().length>0&&getComputedStyle(els[0]).visibility!=='hidden',
      warn:checkBuild().some(w=>w.title==='Magnifier sits below this sight'),
      overflow:document.documentElement.scrollWidth>innerWidth+1,
      clipped:els.some(e=>e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().right>innerWidth+1)};
    },[id,mg,mt]);
    const e=mt?['1.66',"Use the magnifier's riser with this sight.",'With the 510C Spacer, the sight sits about 0.07 in below the magnifier (approx).']:expected[id];
    assert.equal(r.count,1,id+' one magnifier line');
    assert(r.visible,id+' magnifier line visible');
    assert(r.text.includes(e[1])&&r.text.includes(e[2]),[mg,id,mt,r.text].join(' | '));
    assert.equal(r.warn,id==='aimpoint-pro-fast',id+' warning');
    if(mt) assert(r.text.includes('(approx)'),id+' approx offset');
    if(id==='pa-slx-1x-microprism') assert(r.text.includes('The 3D view shows the 1.535 in setting')&&r.text.includes('1.41 in is the closer match'),id+' setting choice');
    if(id==='aimpoint-pro-fast') assert(r.text.includes('2.26 in magnifier mount'),id+' needed height');
    assert(!r.overflow&&!r.clipped,id+' phone overflow');
    pairs++;
    if(mg==='eotech-g33') console.log('PAIR '+id+(mt?' + spacer':'')+': '+r.text);
   }
  }
  const spacer=await p.evaluate(()=>detHTML(byId['holosun-510c-spacer'],'mount'));
  assert(spacer.includes('Added height:</b> 0.25 in (approx)'),'spacer details');
  for(const c of [['eotech-exps3-0',null],[null,'eotech-g33'],['vortex-se16','eotech-g45'],['trijicon-acog-ta31','eotech-g33']]){
   const n=await p.evaluate(([o,m])=>{__setHeightBuild(o,m,null,'');return document.querySelectorAll('.mag-height').length;},c);
   assert.equal(n,0,'no guidance for '+c.join('/'));
  }
  assert.deepStrictEqual(errs,[],'page errors');
  console.log('PASS: '+Object.keys(expected).length+' sights, '+pairs+' magnifier pairs at 390 px');
} finally {await b.close();}
})().catch(e=>{console.error(e);process.exit(1);});
