/* =====================================================================
   3D MODELS — one function per product id (MODELS[id]).
   Units: inches. Frame: bore axis = +x (muzzle forward), +y up, +z = right side.
   Each model is built in its own local frame (see ANCHORS) and placed by the
   assembler. Dimensions come from maker spec sheets / MIL-STD drawings where
   published (see refs.md); the rest are estimated from product photos.
   v3: bevelled solids, real Picatinny (MIL-STD-1913) and M-LOK slot geometry,
   procedural surface textures, laser-engraved roll marks via canvas decals.
   ===================================================================== */
function buildModelKit(THREE, mergeGeometries){
  const PI = Math.PI;
  /* ---------- procedural textures (generated once, shared, tiny) ---------- */
  const TEX = {};
  const canvasTex = (key, size, draw, rep=1, srgb=false) => { if (TEX[key]) return TEX[key];
    const c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d'); draw(x, size);
    const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep, rep); if (srgb) t.colorSpace = THREE.SRGBColorSpace; return TEX[key] = t; };
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  // fine grain: hard-coat anodize / phosphate are not perfectly uniform
  const grain = (key, base, amp, rep) => canvasTex(key, 128, (x, s) => { const im = x.createImageData(s, s);
    for (let i = 0; i < s*s; i++) { const v = Math.max(0, Math.min(255, base + (rnd() - 0.5) * 2 * amp)); im.data.set([v, v, v, 255], i*4); } x.putImageData(im, 0, 0); }, rep);
  // polymer stipple / TSP texture (used as a bump map)
  const stipple = (key, dots, r0, r1, rep) => canvasTex(key, 128, (x, s) => { x.fillStyle = '#808080'; x.fillRect(0, 0, s, s);
    for (let i = 0; i < dots; i++) { const px = rnd()*s, py = rnd()*s, r = r0 + rnd()*(r1 - r0); const gr = x.createRadialGradient(px, py, 0, px, py, r);
      gr.addColorStop(0, 'rgba(255,255,255,.9)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr;
      for (const [ox, oy] of [[0,0],[s,0],[-s,0],[0,s],[0,-s]]) { x.beginPath(); x.arc(px+ox, py+oy, r, 0, PI*2); x.fill(); } } }, rep);
  // straight knurl / serrations (bump map, lines across u)
  const lines = (key, n, rep) => canvasTex(key, 64, (x, s) => { x.fillStyle = '#000'; x.fillRect(0, 0, s, s); x.fillStyle = '#fff';
    for (let i = 0; i < n; i++) x.fillRect(i*s/n, 0, s/n*0.5, s); }, rep);
  const diamond = (key, rep) => canvasTex(key, 64, (x, s) => { x.fillStyle = '#000'; x.fillRect(0, 0, s, s); x.strokeStyle = '#fff'; x.lineWidth = 3;
    for (let i = -s; i <= 2*s; i += 8) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i + s, s); x.stroke(); x.beginPath(); x.moveTo(i, s); x.lineTo(i + s, 0); x.stroke(); } }, rep);

  // [color, metalness, roughness, opacity?, texture?]
  const FIN = {
    anoBlack:[0x1d1e21,0.22,0.46,null,'grain'], anoBlack2:[0x1a1b1e,0.18,0.58,null,'grain'], anoMachined:[0x24262a,0.4,0.42,null,'grain'],
    anoForged:[0x2f3135,0.3,0.46,null,'grain'],   // Blender-made forged receivers: hard-coat black reads charcoal with a satin sheen (Aero photos)
    ddc:[0x8a7a62,0.3,0.6], cerakoteGrey:[0x5d6063,0.15,0.7],
    polymer:[0x151516,0.0,0.7,null,'stip'], polyMatte:[0x18181a,0,0.9,null,'stip'], gripTex:[0x1c1c1e,0,0.88,null,'tsp'],
    rubber:[0x101010,0,0.95,null,'stip'], softTouch:[0x2a2b2e,0,0.97,null,'tsp'],
    phosphate:[0x2f3034,0.35,0.72,null,'grain'], nitride:[0x151618,0.68,0.36,null,'grain'], dlc:[0x141416,0.75,0.24],
    steel:[0xa9adb2,0.95,0.25], stainless:[0x8e9196,0.9,0.36], titanium:[0x3f4246,0.6,0.45,null,'grain'], alum:[0x9a9ea3,0.85,0.35],
    knurlAlum:[0x8f9398,0.85,0.4,null,'knurl'], knurlBlack:[0x1d1e21,0.45,0.55,null,'knurl'], serrBlack:[0x1d1e21,0.45,0.55,null,'serr'],
    brass:[0xc9a24a,0.9,0.3], copper:[0xb36b3d,0.9,0.35], solar:[0x14203d,0.5,0.12],
    hole:[0x040404,0,1], white:[0xdddddd,0,0.6], lensCoat:[0x1a2238,0.3,0.05],
    glass:[0x9fc8ee,0.2,0.05,0.28], amberLens:[0xd9a441,0.1,0.1,0.45], ember:[0xc4531c,0.25,0.08,0.9], smoke:[0x2b2c30,0.0,0.35,0.58],
    window:[0x3c3d42,0.0,0.3,0.42], ghost:[0x59a8ff,0,0.5,0.18],
    // v30 Vortex Razor HD Gen III burnt bronze (tuned against the maker's product photos) + white dial/scale marks (no digits)
    burntBronze:[0x5c4a45,0.3,0.5,null,'grain'], bronzeKnurl:[0x483a36,0.3,0.55,null,'grain'], dialMark:[0xd6d6d0,0,0.7],
    // Wave 2 (v43) finishes, colors from the approved Blender materials
    purpleCoat:[0x3a1248,0.3,0.08], roseLens:[0x2a0e10,0.1,0.08], r4tLens:[0x0c080b,0.1,0.08], irisLens:[0x14206e,0.25,0.08],
    aemsCharcoal:[0x2b2c2e,0.08,0.6,null,'grain'], aemsCharcoal2:[0x303134,0.08,0.6,null,'grain'], nutMetal:[0x3a3b3e,0.7,0.32],
    lensClear:[0x9fc8ee,0.2,0.05,0.10], expsDial:[0x3b3d40,0.35,0.40], expsDialCenter:[0x626468,0.40,0.34],
    followerOrange:[0xd8430a,0,0.55], followerOlive:[0x5c5e3c,0,0.6],
  };
  const cache = {};
  const M = f => { if (cache[f]) return cache[f]; const d = FIN[f];
    const o = {color:d[0], metalness:d[1], roughness:d[2], side:THREE.DoubleSide};
    if (d[3] != null) Object.assign(o, {transparent:true, opacity:d[3], depthWrite:false});
    if (d[4] === 'grain') o.roughnessMap = grain('grain', 222, 30, 3);
    if (d[4] === 'stip') { o.bumpMap = stipple('stip', 260, 1.2, 2.6, 3); o.bumpScale = 0.6; }
    if (d[4] === 'tsp')  { o.bumpMap = stipple('tsp', 140, 2.5, 4.5, 4); o.bumpScale = 1.6; }
    if (d[4] === 'knurl') { o.bumpMap = diamond('knurl', 6); o.bumpScale = 1.2; }
    if (d[4] === 'serr')  { o.bumpMap = lines('serr', 8, 4); o.bumpScale = 1.2; }
    // PBR: hard-coat anodize and nitride get a thin clear sealed layer (soft sheen over a matte base); polished steel gets crisper reflections
    let m;
    if (/^ano|^nitride$|^dlc$|^phosphate$|^titanium$|^cerakote/.test(f) && THREE.MeshPhysicalMaterial) {
      m = new THREE.MeshPhysicalMaterial({...o, clearcoat: f.startsWith('ano') ? 0.2 : 0.1, clearcoatRoughness: f.startsWith('ano') ? 0.38 : 0.5});
    } else m = new THREE.MeshStandardMaterial(o);
    if (/^(steel|stainless|alum|brass|copper|knurlAlum)$/.test(f)) m.envMapIntensity = 1.25;
    m.name = f;
    return cache[f] = m; };
  const G = () => new THREE.Group();
  const mesh = (g, geo, f, x=0, y=0, z=0, rx=0, ry=0, rz=0) => { const m = new THREE.Mesh(geo, M(f)); m.position.set(x,y,z); m.rotation.set(rx,ry,rz); g.add(m); return m; };
  const box = (g,f,l,h,w,x=0,y=0,z=0,rx=0,ry=0,rz=0) => mesh(g,new THREE.BoxGeometry(l,h,w),f,x,y,z,rx,ry,rz);
  // bevelled box (edge radius r)
  const rbox = (g,f,l,h,w,r,x=0,y=0,z=0,rx=0,ry=0,rz=0) => { const RB = window.RoundedBoxGeometry;
    r = Math.min(r, l/2-1e-3, h/2-1e-3, w/2-1e-3); return mesh(g, RB && r > 0.004 ? new RB(l,h,w,2,r) : new THREE.BoxGeometry(l,h,w), f,x,y,z,rx,ry,rz); };
  // cylinder centered at (x,y,z) along axis; r = rear/bottom radius, r2 = front/top radius
  const cyl = (g,f,r,len,x=0,y=0,z=0,axis='x',seg=28,r2) => { const geo = new THREE.CylinderGeometry(r2 ?? r, r, len, seg);
    if (axis==='x') geo.rotateZ(-PI/2); else if (axis==='z') geo.rotateX(PI/2); return mesh(g,geo,f,x,y,z); };
  // revolve [[x,r],...] around the x axis
  const lathe = (g,f,pts,x0=0,y=0,z=0,seg=40) => { const geo = new THREE.LatheGeometry(pts.map(([x,r]) => new THREE.Vector2(Math.max(r,0.0001), x)), seg); geo.rotateZ(-PI/2); return mesh(g,geo,f,x0,y,z); };
  // revolve around an arbitrary axis ('y' or 'z'): pts [[t,r]] with t along the axis
  const latheAx = (g,f,pts,axis,x=0,y=0,z=0,seg=32) => { const geo = new THREE.LatheGeometry(pts.map(([t,r]) => new THREE.Vector2(Math.max(r,0.0001), t)), seg);
    if (axis==='z') geo.rotateX(PI/2); else if (axis==='x') geo.rotateZ(-PI/2); return mesh(g,geo,f,x,y,z); };
  const shape = (pts, holes=[]) => { const s = new THREE.Shape(pts.map(([a,b]) => new THREE.Vector2(a,b)));
    for (const h of holes) s.holes.push(Array.isArray(h) ? new THREE.Path(h.map(([a,b]) => new THREE.Vector2(a,b))) : h); return s; };
  const circ = (cx,cy,r) => { const p = new THREE.Path(); p.absarc(cx,cy,r,0,PI*2,true); return p; };
  // rounded rectangle path (cx,cy center)
  const rrect = (cx,cy,w,h,r,asShape) => { const p = asShape ? new THREE.Shape() : new THREE.Path(), x0 = cx-w/2, y0 = cy-h/2; r = Math.min(r, w/2, h/2);
    p.moveTo(x0+r,y0); p.lineTo(x0+w-r,y0); p.absarc(x0+w-r,y0+r,r,-PI/2,0); p.lineTo(x0+w,y0+h-r); p.absarc(x0+w-r,y0+h-r,r,0,PI/2);
    p.lineTo(x0+r,y0+h); p.absarc(x0+r,y0+h-r,r,PI/2,PI); p.lineTo(x0,y0+r); p.absarc(x0+r,y0+r,r,PI,PI*1.5); return p; };
  // side silhouette (x,y) extruded across z, centered on z. zs(x,y) optionally scales z (taper).
  const extZ = (g,f,pts,w,z=0,holes=[],bev=0.04,zs) => { const geo = new THREE.ExtrudeGeometry(Array.isArray(pts) ? shape(pts,holes) : pts, {depth:Math.max(w-2*bev,0.01), bevelEnabled:bev>0, bevelThickness:bev, bevelSize:bev, bevelOffset:-bev, bevelSegments:bev>0.08?4:2, curveSegments:16});
    geo.translate(0,0,-(w-2*bev)/2);
    if (zs) { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, p.getZ(i) * zs(p.getX(i), p.getY(i))); }
    return mesh(g,geo,f,0,0,z); };
  // cross-section (z,y) extruded along +x from x0
  const prismX = (pts,len,x0=0,holes=[],bev=0) => { const flip = a => a.map(([z,y]) => [-z,y]);
    const hs = holes.map(h => Array.isArray(h) ? flip(h) : h);
    const geo = new THREE.ExtrudeGeometry(shape(flip(pts),hs), {depth:Math.max(len-2*bev,0.01), bevelEnabled:bev>0, bevelThickness:bev, bevelSize:bev, bevelSegments:2, curveSegments:20});
    geo.rotateY(PI/2); geo.translate(x0+bev,0,0); return geo; };
  const extX = (g,f,pts,len,x0=0,holes=[],bev=0) => mesh(g,prismX(pts,len,x0,holes,bev),f);
  // top view (x,z) extruded down along -y from y0
  const extY = (g,f,pts,thick,y0=0,holes=[],bev=0.03) => { const geo = new THREE.ExtrudeGeometry(Array.isArray(pts) ? shape(pts,holes) : pts, {depth:thick, bevelEnabled:bev>0, bevelThickness:bev, bevelSize:bev, bevelSegments:2});
    geo.rotateX(PI/2); return mesh(g,geo,f,0,y0,0); };
  const merged = (g,f,geos) => geos.length && mesh(g, mergeGeometries(geos.map(q => q.index ? q.toNonIndexed() : q).map(q => { for (const k of Object.keys(q.attributes)) if (!['position','normal','uv'].includes(k)) q.deleteAttribute(k); return q; })), f);

  /* ---------- laser-engraved roll marks: a transparent canvas decal ---------- */
  const decal = (g, w, h, draw, x, y, z, rx=0, ry=0, rz=0, ppi=150) => {
    const c = document.createElement('canvas'); c.width = Math.ceil(w*ppi); c.height = Math.ceil(h*ppi);
    const ctx = c.getContext('2d'); ctx.scale(ppi, ppi); ctx.fillStyle = ctx.strokeStyle = '#c4c8cc'; draw(ctx, w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
    const mat = new THREE.MeshStandardMaterial({map:t, transparent:true, depthWrite:false, metalness:0.55, roughness:0.45, polygonOffset:true, polygonOffsetFactor:-4, polygonOffsetUnits:-4});
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), mat); m.position.set(x,y,z); m.rotation.set(rx,ry,rz); g.add(m); return m; };
  const txt = (ctx, s, x, y, size, opt={}) => { ctx.font = `${opt.weight||700} ${size}px ${opt.font||'Arial, Helvetica, sans-serif'}`; ctx.textAlign = opt.align||'left'; ctx.textBaseline = 'middle';
    if (opt.spacing && 'letterSpacing' in ctx) ctx.letterSpacing = opt.spacing + 'px'; ctx.fillText(s, x, y); if ('letterSpacing' in ctx) ctx.letterSpacing = '0px'; };

  /* ---------- MIL-STD-1913 Picatinny: 0.835" top width, 45° dovetail, 0.206" x 0.118" recoil grooves on 0.394" centers ---------- */
  const RAIL_BASE = [[-0.309,0],[0.309,0],[0.309,0.1],[0.4175,0.205],[0.4175,0.252],[-0.4175,0.252],[-0.4175,0.205],[-0.309,0.1]];
  const RAIL_LUG  = [[-0.4175,0.24],[0.4175,0.24],[0.4175,0.29],[0.345,0.367],[-0.345,0.367],[-0.4175,0.29]];
  const rail = (g,f,len,x0,y,z=0,tmarks=false) => { const geos = [prismX(RAIL_BASE,len,x0)];
    const n = Math.max(1, Math.floor((len-0.188)/0.394)+1), off = (len - ((n-1)*0.394+0.188))/2;
    for (let i=0;i<n;i++) geos.push(prismX(RAIL_LUG,0.188,x0+off+i*0.394,[],0.012));
    geos.forEach(q => q.translate(0,y,z)); merged(g,f,geos);
    if (tmarks) decal(g, len, 0.5, (c,w,h) => { for (let i=0;i<n;i++) txt(c, String(i+1), off+i*0.394+0.094, h/2, 0.13, {align:'center'}); }, x0+len/2, y+0.369, z, -PI/2, 0, 0, 120);
    return n; };
  /* ---------- M-LOK: 32 x 7 mm slots, 2.38 mm corner radius, 40 mm pitch ---------- */
  const MLOK_L = 1.26, MLOK_W = 0.276, MLOK_R = 0.094, MLOK_P = 1.575;
  const mlokSlots = (len, margin=0.55) => { const n = Math.max(0, Math.floor((len - 2*margin + 0.315)/MLOK_P)); const span = n*MLOK_P - 0.315, s0 = (len - span)/2;
    return Array.from({length:n}, (_,i) => s0 + i*MLOK_P + MLOK_L/2); };   // slot centers along the face
  // dark slot insets on a solid face whose outward normal is at angle a (0=up, PI/2=right)
  const mlok = (g,x0,len,yc,zc,a,count) => { let cs = mlokSlots(len, 0.15); if (count) cs = cs.slice(0, count); const geos = [];
    for (const u of cs) { const q = new THREE.ShapeGeometry(rrect(0,0,MLOK_L,MLOK_W,MLOK_R,true), 4); q.rotateX(a - PI/2); q.translate(x0+u, yc+Math.cos(a)*0.005, zc+Math.sin(a)*0.005); geos.push(q); }
    merged(g,'hole',geos); };
  /* handguard tube built from flat plates, one per edge of the cross-section polygon [[z,y]...];
     faces whose outward normal matches o.slots (radians) get real through-cut M-LOK slots */
  const plates = (g,f,poly,L,o) => { const n = poly.length, cz = poly.reduce((s,p)=>s+p[0],0)/n, cy = poly.reduce((s,p)=>s+p[1],0)/n, geos = [], t = o.t ?? 0.11;
    for (let i=0;i<n;i++) { const a = poly[i], b = poly[(i+1)%n], dz = b[0]-a[0], dy = b[1]-a[1], e = Math.hypot(dz,dy); if (e < 1e-4) continue;
      const uz = dz/e, uy = dy/e; let nz = uy, ny = -uz; if (nz*((a[0]+b[0])/2-cz) + ny*((a[1]+b[1])/2-cy) < 0) { nz = -nz; ny = -ny; }
      const ang = Math.atan2(nz, ny), holes = [];
      const want = (o.slots||[]).some(s => Math.abs(Math.atan2(Math.sin(ang-s), Math.cos(ang-s))) < 0.12);
      if (want && e >= MLOK_W + 0.06) for (const u of mlokSlots(L - (o.front||0), o.margin ?? 0.6)) holes.push(rrect(u, e/2, MLOK_L, MLOK_W, MLOK_R));
      if (o.cuts) for (const c of o.cuts(ang, e, L)) holes.push(c);
      const geo = new THREE.ExtrudeGeometry(shape([[0,0],[L,0],[L,e],[0,e]], holes), {depth:t, bevelEnabled:false, curveSegments:4});
      const m4 = new THREE.Matrix4().makeBasis(new THREE.Vector3(1,0,0), new THREE.Vector3(0,uy,uz), new THREE.Vector3(0,-ny,-nz)).setPosition(0,a[1],a[0]);
      geo.applyMatrix4(m4); geos.push(geo); }
    return merged(g,f,geos); };
  const ring = (n,rz,ry,r,cy=0) => Array.from({length:n},(_,i)=>{const t=i/n*PI*2; return [Math.sin(t)*rz, cy+Math.cos(t)*ry];});
  // sample a quadratic curve
  const quad = (a,c,b,n=10) => Array.from({length:n+1},(_,i)=>{const t=i/n,u=1-t; return [u*u*a[0]+2*u*t*c[0]+t*t*b[0], u*u*a[1]+2*u*t*c[1]+t*t*b[1]];});
  // round tube cross-section (z,y) of radius r centered at cy, cut flat at y=top for the rail
  const roundProf = (r,cy,top,n=28) => { const t0 = Math.acos(Math.min(1,(top-cy)/r)), out = [];
    for (let i=0;i<=n;i++){ const t = t0 + (2*PI-2*t0)*i/n; out.push([r*Math.sin(t), cy+r*Math.cos(t)]); } return out; };
  // round tube with machined flats (width fw) at the given angles (0 = up, PI/2 = right) — where M-LOK slots go
  const roundFlats = (r,cy,top,flats,fw=0.42,step=PI/14) => { const t0 = Math.acos(Math.min(1,(top-cy)/r)), ts = [], iv = flats.map(f => { const d = Math.asin(fw/2/r); return [f-d, f+d]; });
    const inIv = t => iv.some(([a,b]) => t > a+1e-6 && t < b-1e-6);
    for (let t = t0; t <= 2*PI - t0 + 1e-6; t += step) if (!inIv(t)) ts.push(t);
    for (const [a,b] of iv) ts.push(a, b); ts.push(2*PI - t0); ts.sort((p,q) => p-q);
    return ts.filter((t,i) => i === 0 || t - ts[i-1] > 1e-4).map(t => [r*Math.sin(t), cy + r*Math.cos(t)]); };
  // threads (zig-zag lathe profile)
  const threads = (x0, len, r0, r1, pitch) => { const p = []; for (let x = 0; x <= len + 1e-6; x += pitch) p.push([x0+x, r0], [x0+x+pitch/2, r1]); return p; };
  return {PI,roundProf,roundFlats,THREE,FIN,M,G,mesh,box,rbox,cyl,lathe,latheAx,extZ,extX,extY,prismX,rail,mlok,mlokSlots,plates,ring,quad,circ,rrect,merged,decal,txt,threads,shape};
}

/* Anchors (where each model's local origin sits on the rifle):
   lower/upper: receiver frame (bore y=0, upper x 0..7.1)      barrel/bcg: bolt face
   handguard: upper front face     muzzle: barrel shoulder     stock: rear of buffer tower
   grip: grip screw boss           trigger: trigger pin        charging: rear of upper, top channel
   optic: rail top, optic center   mag: top of magwell                                              */
function buildModels(K){
  const {PI,roundProf,roundFlats,THREE,G,box,rbox,cyl,lathe,latheAx,extZ,extX,extY,rail,mlok,plates,ring,quad,mesh,circ,rrect,decal,txt,threads} = K;

  /* ---------- Blender-made parts ----------
     blender/<part>.py builds the part in Blender (headless), gltfpack meshopt-compresses it to assets/<part>.glb and build.py
     embeds it as base64 (window.BMG_GLB), so the page stays self-contained. Decoded once (async); the procedural model stands
     in until it is ready, then the scene rebuilds. Geometry is baked to float, the material is swapped for the app's finish. */
  const GLB = {};
  const RAIL_Y = 0.803;   // v10 real frame: Picatinny rail base above the bore (rail top 1.17)
  // Lazy mode (index.html on the web): window.BMG_LAZY = {dir:'models/', files:{key: hashed file}}; a model is fetched the first time
  // glbPart() asks for it (i.e. when its part is shown), then kept. Offline build (index-offline.html): window.BMG_GLB holds every model as base64.
  const LAZY = window.BMG_LAZY || null, WANT = new Set(), BUSY = new Set(); let rebuildQ = 0;
  const lazyLater = () => { if (rebuildQ) return; rebuildQ = 1; setTimeout(() => { rebuildQ = 0; try { if (typeof scene3d !== 'undefined' && scene3d) scene3d.rebuild(); } catch (e) { console.warn(e); } }, 30); };
  const TRIED = new Map(), FAILED = new Set();   // failed fetch/parse: keep the procedural stand-in, retry once after 1.5 s, then give up for this page
  function lazyFail(k, e){ BUSY.delete(k); const n = (TRIED.get(k) || 0) + 1; TRIED.set(k, n);
    if (n < 2) setTimeout(() => lazyGet(k), 1500); else { FAILED.add(k); console.warn('GLB ' + k + ' failed twice, keeping the stand-in model', e && (e.message || e)); } }
  function lazyGet(k){ if (!LAZY || GLB[k] || BUSY.has(k) || FAILED.has(k) || !LAZY.files[k]) return; BUSY.add(k);
    fetch(LAZY.dir + LAZY.files[k]).then(r => r.ok ? r.arrayBuffer() : Promise.reject(new Error('HTTP ' + r.status))).then(buf => { const ld = new window.GLTFLoader(); if (window.MeshoptDecoder) ld.setMeshoptDecoder(window.MeshoptDecoder);
      ld.parse(buf, '', gl => { GLB[k] = gl.scene; BUSY.delete(k); lazyLater(); }, e => lazyFail(k, e)); },
      e => lazyFail(k, e)); }
  (function loadGLB(){ const src = window.BMG_GLB, GL = window.GLTFLoader; if (LAZY || !src || !GL) return;
    const ld = new GL(); if (window.MeshoptDecoder) ld.setMeshoptDecoder(window.MeshoptDecoder);
    for (const [k, b64] of Object.entries(src)) { const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
      ld.parse(bin.buffer, '', gl => { GLB[k] = gl.scene; try { if (typeof scene3d !== 'undefined' && scene3d) scene3d.rebuild(); } catch (e) { console.warn(e); } },
        e => console.warn('GLB ' + k, e)); } })();
  const toFloat = a => { const out = new Float32Array(a.count * a.itemSize);
    for (let i = 0; i < a.count; i++) { const v = [a.getX(i), a.getY(i), a.getZ(i), a.getW(i)]; for (let j = 0; j < a.itemSize; j++) out[i*a.itemSize + j] = v[j]; }
    return new THREE.BufferAttribute(out, a.itemSize); };
  function glbPart(key, fin, finOf = {}){ const sc = GLB[key]; if (!sc) { if (LAZY) { WANT.add(key); lazyGet(key); } return null; } const g = G(); sc.updateMatrixWorld(true);
    sc.traverse(o => { if (!o.isMesh) return; let geo = new THREE.BufferGeometry();
      for (const n of ['position', 'normal']) if (o.geometry.attributes[n]) geo.setAttribute(n, toFloat(o.geometry.attributes[n]));
      if (o.geometry.index) geo.setIndex(o.geometry.index.clone()); geo.applyMatrix4(o.matrixWorld);
      // box-projected UVs (inches) so the finish's grain map lands evenly on every face
      let geoU = geo; if (finOf.flatUV && geo.index) geoU = geo.toNonIndexed();   // big flat faces: pick the UV plane per triangle, not per smoothed vertex normal
      const P = geoU.attributes.position, N = geoU.attributes.normal, uv = new Float32Array(P.count * 2);
      if (finOf.flatUV) { const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), fn = new THREE.Vector3();
        for (let t = 0; t < P.count; t += 3) { a.fromBufferAttribute(P,t); b.fromBufferAttribute(P,t+1); c.fromBufferAttribute(P,t+2); fn.subVectors(b,a).cross(c.sub(a));
          const ax = Math.abs(fn.x), ay = Math.abs(fn.y), az = Math.abs(fn.z);
          for (let k = 0; k < 3; k++) { const i = t + k; const [u, v] = az >= ax && az >= ay ? [P.getX(i), P.getY(i)] : ax >= ay ? [P.getZ(i), P.getY(i)] : [P.getX(i), P.getZ(i)]; uv[i*2] = u; uv[i*2+1] = v; } } }
      else
      for (let i = 0; i < P.count; i++) { const ax = Math.abs(N.getX(i)), ay = Math.abs(N.getY(i)), az = Math.abs(N.getZ(i));
        const [u, v] = az >= ax && az >= ay ? [P.getX(i), P.getY(i)] : ax >= ay ? [P.getZ(i), P.getY(i)] : [P.getX(i), P.getZ(i)];
        uv[i*2] = u; uv[i*2+1] = v; }
      geoU.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); geo = geoU;
      { const m = mesh(g, geo, finOf[o.material?.name] || fin, 0, 0, 0); m.userData.src = o.material?.name || ''; m.userData.node = (o.parent?.parent && /^mag_(clamp|spacer|upper)$/.test(o.parent.parent.name)) ? o.parent.parent.name : (o.parent && /^mag_(clamp|spacer|upper)$/.test(o.parent.name)) ? o.parent.name : (o.name || o.parent?.name || ""); } });
    return g; }

  /* ---------------- LOWERS ----------------
     Mil-spec TDP layout: takedown pin 0.55" and pivot pin 6.75" (0.72" below bore), trigger pin 2.95",
     hammer pin 2.15", selector 1.55". Magwell 0.25" wider than the fire-control pocket. */
  function lower(o){ const g = G(), f = o.fin, L = -1, R = 1;
    if (o.m4e1) return m4e1Lower(o);
    // fire-control body + upper deck
    extZ(g,f,[[-0.1,-0.55],[6.92,-0.55],[7.02,-0.64],[7.02,-0.86],[6.9,-1.02],[4.4,-1.02],[4.4,-1.6],[2.3,-1.6],[2.3,-1.7],[2.0,-1.7],
      ...quad([1.98,-1.82],[1.9,-1.95],[1.6,-1.95],4),[1.0,-1.95],...quad([0.85,-1.85],[0.55,-1.45],[0.1,-1.28],5),[-0.3,-1.1]],0.86,0,[],0.045);
    // buffer tower: ring around the receiver extension + web down to the grip tang
    // lower group frame: pins at y -0.72, bore 0.15 above the group origin (it is placed 0.15 lower; see view3d frame())
    lathe(g,f,[[-0.62,0],[-0.62,0.62],[-0.58,0.68],[-0.06,0.68],[-0.02,0.64],[-0.02,0]],0,0.15,0,36);
    extZ(g,f,[[-0.6,0.25],[-0.05,0.25],[-0.05,-0.6],[0.2,-1.2],[-0.35,-1.12],[-0.6,-0.7]],0.98,0,[],0.06);
    cyl(g,'hole',0.52,0.02,-0.63,0.15,0,'x',28);                                         // threaded bore (receiver extension)
    cyl(g,'hole',0.07,0.03,-0.58,-0.47,0,'x',10);                                         // buffer retainer hole
    // magwell as a hollow tube (open at the top and the mouth) so a magazine
    // sits in a cavity instead of inside a solid brick. Outer width 1.06", walls 0.08".
    const mw = o.flare ? [[4.38,-0.98],[6.95,-0.98],[6.95,-2.42],[7.12,-2.86],[4.16,-2.86],[4.33,-2.42]] : [[4.4,-0.98],[6.92,-0.98],[6.92,-2.55],[6.98,-2.78],[4.26,-2.78],[4.36,-2.55]];
    const mwW = 1.06, wall = 0.08, mwTaper = o.flare ? (x,y) => 1 + Math.max(0,-2.4-y)*0.32 : null;
    const sideZ = (mwW - wall)/2, innerW = mwW - 2*wall;
    for (const z of [-sideZ, sideZ]) extZ(g,f,mw,wall,z,[],0.04, mwTaper);
    const frontW = o.flare ? [[6.93,-0.98],[7.00,-0.98],[7.17,-2.86],[7.10,-2.86]] : [[6.90,-0.98],[6.97,-0.98],[7.03,-2.78],[6.96,-2.78]];
    const rearW  = o.flare ? [[4.40,-0.98],[4.33,-0.98],[4.11,-2.86],[4.18,-2.86]] : [[4.42,-0.98],[4.35,-0.98],[4.21,-2.78],[4.28,-2.78]];
    extZ(g,f,frontW,innerW,0,[],0.03, mwTaper);
    extZ(g,f,rearW, innerW,0,[],0.03, mwTaper);
    box(g,'hole',2.42,0.02,innerW-0.04,5.62,o.flare?-2.87:-2.79,0);                       // mouth lip
    if (o.cuts) { // Aero M4E1: angular billet facets — machined bevel along the magwell front and pocketed sides
      for (const s of [L,R]) rbox(g,'anoMachined',2.2,1.15,0.03,0.04,5.6,-1.85,s*0.535);
      rbox(g,'anoMachined',0.22,1.4,0.9,0.05,6.93,-1.75,0);
    } else for (const s of [L,R]) rbox(g,f,2.1,1.05,0.03,0.08,5.62,-1.82,s*0.53);         // forged raised marking panel
    // trigger guard
    if (o.guard === 'integrated') extZ(g,f,[[4.42,-1.55],[4.42,-2.05],...quad([4.42,-2.15],[4.3,-2.7],[3.6,-2.7],5),[2.4,-2.68],...quad([2.2,-2.66],[1.92,-2.62],[1.92,-2.2],4),[1.92,-1.6]],0.5,0,
        [[[4.18,-1.62],[4.18,-2.1],...quad([4.12,-2.3],[4.0,-2.46],[3.6,-2.46],3),[2.45,-2.45],...quad([2.3,-2.44],[2.15,-2.38],[2.15,-2.15],3),[2.15,-1.62]]],0.05);
    else { extZ(g,f,[[1.92,-1.6],[2.32,-1.6],[2.32,-2.06],[2.15,-2.22],[1.95,-2.15]],0.5,0,[],0.04);           // rear ears
      extZ(g,'anoBlack2',[[1.98,-2.06],...quad([2.05,-2.3],[2.25,-2.42],[2.5,-2.42],3),[3.95,-2.42],...quad([4.2,-2.42],[4.35,-2.3],[4.38,-1.85],3),[4.22,-1.85],...quad([4.2,-2.18],[4.05,-2.28],[3.9,-2.28],3),[2.5,-2.28],...quad([2.3,-2.28],[2.18,-2.2],[2.13,-2.04],3)],0.42,0,[],0.03);
      for (const s of [L,R]) { cyl(g,'nitride',0.05,0.03,2.15,-2.08,s*0.26,'z',10); cyl(g,'steel',0.05,0.03,4.28,-1.95,s*0.22,'z',10); } }  // roll pin / detent
    box(g,'hole',1.45,0.02,0.38,3.2,-1.605,0);                                              // trigger slot
    // takedown + pivot pins: heads on the right, detent ends on the left
    for (const x of [0.55,6.75]) { latheAx(g,'nitride',[[0,0.17],[0.07,0.16],[0.09,0.12],[0.09,0]],'z',x,-0.72,0.43,20); cyl(g,'nitride',0.1,0.03,x,-0.72,-0.44,'z',14); }
    for (const [x,y] of [[2.95,-1.2],[2.15,-1.1]]) for (const s of [L,R]) cyl(g,'nitride',0.077,0.02,x,y,s*0.435,'z',12); // trigger/hammer pins
    // bolt catch (left): raised boss + serrated two-pad paddle
    rbox(g,f,0.42,0.95,0.12,0.05,4.25,-1.05,-0.47);
    extZ(g,'anoBlack2',[[4.12,-0.6],[4.52,-0.6],[4.52,-0.84],[4.4,-0.9],[4.4,-1.2],[4.62,-1.26],[4.64,-1.52],[4.12,-1.52],[4.15,-1.2],[4.24,-0.9],[4.12,-0.84]],0.08,-0.565,[],0.02);
    for (let i=0;i<4;i++) box(g,'hole',0.02,0.17,0.02,4.22+i*0.11,-1.39,-0.61);                // paddle serrations
    for (let i=0;i<3;i++) box(g,'hole',0.02,0.13,0.02,4.22+i*0.11,-0.72,-0.61);
    latheAx(g,'anoBlack2',[[0,0.15],[0.05,0.15],[0.06,0.12],[0.06,0]],'z',4.68,-1.35,-0.53,18).rotation.y = PI;   // mag catch (left end)
    if (o.threadedCatch) cyl(g,'nitride',0.075,0.04,4.25,-0.65,-0.55,'y',12); else cyl(g,'steel',0.045,0.04,4.25,-0.6,-0.5,'y',10);
    // magazine release (right): fence + serrated button
    if (o.cuts) extZ(g,f,[[4.38,-0.98],[5.05,-0.98],[5.05,-1.12],[4.85,-1.12],[4.85,-1.58],[5.05,-1.58],[5.05,-1.72],[4.38,-1.72]],0.08,0.56,[],0.02);
    else for (const y of [-1.08,-1.62]) rbox(g,f,0.62,0.11,0.1,0.04,4.68,y,0.55);
    latheAx(g,'anoBlack2',[[0,0.19],[0.08,0.19],[0.12,0.17],[0.12,0]],'z',4.68,-1.35,0.53,24);
    for (let i=-2;i<=2;i++) box(g,'hole',0.02,0.26,0.01,4.68+i*0.06,-1.35,0.655);
    // selector (left, SAFE = forward) + right-side detent end
    latheAx(g,'anoBlack2',[[0,0.22],[0.08,0.22],[0.1,0.18],[0.1,0]],'z',1.55,-0.95,-0.43,24).rotation.y = PI;
    rbox(g,'anoBlack2',0.66,0.17,0.07,0.03,1.86,-0.95,-0.52); rbox(g,'anoBlack2',0.12,0.26,0.1,0.03,2.15,-0.95,-0.53);
    cyl(g,'anoBlack2',0.13,0.04,1.55,-0.95,0.44,'z',16);
    decal(g,2.0,0.9,(c)=>{ txt(c,'SAFE',0.17,0.34,0.12,{align:'center'}); txt(c,'FIRE',1.05,0.8,0.12,{align:'center'}); },1.6,-0.95,-0.4335,0,PI,0);
    // roll marks on the left side of the magwell (o.marks: lines)
    if (o.marks) decal(g,2.1,1.35,(c,w,h)=>{ o.marks(c,w,h); },5.62,-1.82,o.cuts?-0.553:-0.548,0,PI,0);
    // grip tang hole + rear takedown detent
    cyl(g,'hole',0.11,0.02,1.5,-1.945,0,'y',12);
    if (o.scale) g.scale.setScalar(o.scale); return g; }
  /* Aero Precision M4E1 stripped lower (APAR600001C). Traced from Aero's own product photos (left + right side, 1000x630,
     aeroprecisionusa.com/media/catalog/product/a/p/apar600001c-m4e1-stripped-lower-receiver-black-{1,2}.jpg) and the
     feature callout image (M4E1-Black-2x.png). Photo scale set from the takedown -> pivot pin spacing, then fitted to this
     model's fixed frame (pins at x 0.55 / 6.75, 0.72" below bore; magwell sized for the magazine at x 5.62).
     Features: integrated trigger guard with a V-bottom (pentagon opening), angled flared magwell mouth (front higher than
     rear), raised magazine-catch pillar at the rear of the magwell (horizontal relief slot on the left, square button fence on
     the right), tall buffer tower with a concave sweep into the deck, round front pivot lug, chamfered magwell front edge,
     threaded bolt-catch roll pin (silver), threaded 4-40 rear takedown detent hole, ambi safety pictograms. No logos or text. */
  function m4e1LowerProc(o){ const g = G(), f = o.fin, L = -1, R = 1, mach = 'anoMachined';
    // fire-control body + deck. Front: round pivot lug (r 0.27 about the pivot pin), grip tang/rear relief as the generic lower.
    const lug = Array.from({length:9}, (_,i) => { const a = 0.71 - i*0.24; return [6.75 + 0.27*Math.cos(a), -0.72 + 0.27*Math.sin(a)]; });
    extZ(g,f,[[-0.1,-0.55],[6.6,-0.55],...lug,[6.86,-1.02],[4.4,-1.02],[4.4,-1.6],[2.3,-1.6],[2.3,-1.7],[2.0,-1.7],
      ...quad([1.98,-1.82],[1.9,-1.95],[1.6,-1.95],4),[1.0,-1.95],...quad([0.85,-1.85],[0.55,-1.45],[0.1,-1.28],5),[-0.3,-1.1]],0.86,0,[],0.045);
    // buffer tower: ring around the receiver extension (top 0.76 above bore, as in the photo) + concave sweep down into the deck
    // tower: flat-sided block with a rounded crown (1.0" wide), rear face vertical down to the concave relief above the grip
    extZ(g,f,[[-0.62,0.80],[-0.12,0.80],[-0.12,-0.3],[-0.62,-0.3]],1.0,0,[],0.14);
    extZ(g,f,[[-0.62,0.1],[-0.12,0.1],...quad([-0.12,-0.05],[-0.08,-0.5],[0.48,-0.55],6),[0.62,-0.62],[0.62,-1.45],
      ...quad([0.55,-1.62],[0.3,-1.74],[0.0,-1.66],4).slice(1),...quad([-0.35,-1.56],[-0.62,-1.38],[-0.62,-1.15],4).slice(1)],0.86,0,[],0.06);
    cyl(g,'hole',0.46,0.02,-0.63,0.15,0,'x',28); cyl(g,'hole',0.07,0.03,-0.58,-0.47,0,'x',10);
    // magwell: hollow tube, flared and cut at an angle (mouth 2.6 below at the front, 2.92 at the rear)
    const yF = -2.6, yR = -2.92, mouthA = Math.atan2(yF - yR, 7.08 - 4.2);
    const mw = [[4.38,-0.98],[7.0,-0.98],[7.0,-2.2],[7.08,yF],[4.2,yR],[4.33,-2.42]];
    const mwW = 1.06, wall = 0.08, flare = (x,y) => 1 + Math.max(0, -2.25 - y)*0.36;
    const sideZ = (mwW - wall)/2, innerW = mwW - 2*wall;
    for (const z of [-sideZ, sideZ]) extZ(g,f,mw,wall,z,[],0.035, flare);
    extZ(g,f,[[6.93,-0.98],[7.0,-0.98],[7.08,yF],[7.0,yF]],innerW,0,[],0.03, flare);
    extZ(g,f,[[4.42,-0.98],[4.35,-0.98],[4.13,yR+0.01],[4.21,yR+0.01]],innerW,0,[],0.03, flare);
    box(g,'hole',2.86,0.02,innerW-0.04,5.64,(yF+yR)/2-0.01,0,0,0,mouthA);                                    // mouth
    // chamfered front edge of the magwell (machined, catches the light in Aero's photos)
    for (const s of [L,R]) extZ(g,mach,[[6.96,-1.0],[7.0,-1.0],[7.08,yF+0.02],[7.03,yF+0.02]],0.04,s*0.515,[],0.01, flare);
    // magazine-catch pillar at the rear of the magwell, both sides (rounded top, runs down into the flare)
    for (const s of [L,R]) { const z = s*0.545;
      extZ(g,f,[[4.4,-1.05],...quad([4.4,-0.95],[4.68,-0.9],[4.98,-0.95],4),[4.98,-1.05],[4.98,-2.62],[4.4,-2.82]],0.05,z,[],0.018, (x,y) => 1); }
    // left: horizontal relief slot through the pillar back past the bolt catch; right: square fence around the mag button
    extZ(g,'hole',rrect(4.5,-1.27,1.2,0.15,0.075,true),0.012,-0.575,[],0);
    extZ(g,f,[[4.42,-1.0],[4.96,-1.0],[4.96,-1.7],[4.42,-1.7]],0.04,0.585,[rrect(4.68,-1.35,0.42,0.48,0.06)],0.012);
    // integrated trigger guard: V bottom, pentagon opening, full height into the magwell rear
    const tg = [[4.32,-1.58],[4.3,yR+0.03],...quad([4.2,-2.95],[3.6,-3.08],[3.2,-3.17],3).slice(1),...quad([3.2,-3.17],[2.2,-3.0],[2.02,-2.92],3).slice(1),[1.95,-2.78],[1.95,-1.6]];
    const tgHole = [[4.1,-1.64],[4.1,-2.6],...quad([4.08,-2.7],[3.6,-2.86],[3.2,-2.97],3).slice(1),...quad([3.2,-2.97],[2.6,-2.86],[2.32,-2.76],3).slice(1),[2.3,-2.66],[2.3,-1.64]];
    extZ(g,f,tg,0.56,0,[tgHole],0.05);
    // pins (heads right, detents left), trigger/hammer pin ends
    for (const x of [0.55,6.75]) { latheAx(g,'nitride',[[0,0.17],[0.07,0.16],[0.09,0.12],[0.09,0]],'z',x,-0.72,0.43,20); cyl(g,'nitride',0.1,0.03,x,-0.72,-0.44,'z',14); }
    for (const [x,y] of [[2.95,-1.2],[2.15,-1.1]]) for (const s of [L,R]) cyl(g,'nitride',0.077,0.02,x,y,s*0.435,'z',12);
    cyl(g,'hole',0.045,0.02,0.32,-0.62,-0.43,'z',10);                                                     // threaded rear takedown detent hole (4-40 set screw)
    // bolt catch (left) on its boss, with the threaded silver roll pin
    rbox(g,f,0.42,0.95,0.12,0.05,4.25,-1.05,-0.47);
    extZ(g,'anoBlack2',[[4.12,-0.6],[4.52,-0.6],[4.52,-0.84],[4.4,-0.9],[4.4,-1.2],[4.62,-1.26],[4.64,-1.52],[4.12,-1.52],[4.15,-1.2],[4.24,-0.9],[4.12,-0.84]],0.08,-0.565,[],0.02);
    for (let i=0;i<4;i++) box(g,'hole',0.02,0.17,0.02,4.22+i*0.11,-1.39,-0.61);
    for (let i=0;i<3;i++) box(g,'hole',0.02,0.13,0.02,4.22+i*0.11,-0.72,-0.61);
    cyl(g,'steel',0.07,0.42,4.25,-0.78,-0.53,'y',14);
    latheAx(g,'anoBlack2',[[0,0.15],[0.05,0.15],[0.06,0.12],[0.06,0]],'z',4.68,-1.35,-0.55,18).rotation.y = PI;   // mag catch (left end)
    latheAx(g,'anoBlack2',[[0,0.19],[0.08,0.19],[0.12,0.17],[0.12,0]],'z',4.68,-1.35,0.55,24);                // mag release button
    for (let i=-2;i<=2;i++) box(g,'hole',0.02,0.26,0.01,4.68+i*0.06,-1.35,0.675);
    // selector + ambi safety pictograms (outline bullet = safe, bullet with a cross = fire)
    latheAx(g,'anoBlack2',[[0,0.22],[0.08,0.22],[0.1,0.18],[0.1,0]],'z',1.55,-0.95,-0.43,24).rotation.y = PI;
    rbox(g,'anoBlack2',0.66,0.17,0.07,0.03,1.86,-0.95,-0.52); rbox(g,'anoBlack2',0.12,0.26,0.1,0.03,2.15,-0.95,-0.53);
    cyl(g,'anoBlack2',0.13,0.04,1.55,-0.95,0.44,'z',16);
    const bullet = (c,x,y,s,cross) => { c.lineWidth = 0.022; c.beginPath(); c.moveTo(x-s,y-s*0.45); c.lineTo(x+s*0.3,y-s*0.45); c.quadraticCurveTo(x+s,y-s*0.45,x+s,y); c.quadraticCurveTo(x+s,y+s*0.45,x+s*0.3,y+s*0.45); c.lineTo(x-s,y+s*0.45); c.closePath(); c.stroke();
      if (cross) { c.beginPath(); c.moveTo(x-s*0.6,y-s*0.7); c.lineTo(x+s*0.6,y+s*0.7); c.moveTo(x-s*0.6,y+s*0.7); c.lineTo(x+s*0.6,y-s*0.7); c.stroke(); } };
    decal(g,1.2,0.9,(c)=>{ c.strokeStyle = 'rgba(120,124,130,.9)'; bullet(c,0.78,0.2,0.13,false); bullet(c,0.32,0.55,0.13,true); },1.55,-0.95,-0.4335,0,PI,0);
    cyl(g,'hole',0.11,0.02,1.5,-1.945,0,'y',12);
    if (o.scale) g.scale.setScalar(o.scale); return g; }
  /* M4E1 lower v8: receiver from Blender (blender/m4e1_lower.py -> assets/m4e1_lower.glb, ~20k tris). Pins and controls stay
     procedural (they are LPK parts) and sit at the photo-traced holes: trigger/hammer (3.25,-1.08)/(2.41,-1.40), selector (1.35,-1.18),
     mag catch (3.785,-1.25), bolt-catch recess x 3.48-3.97. The magazine sits at x 5.19 (MODELS.frames), true to the photo. */
  function m4e1Lower(o){ const rx = glbPart('m4e1_lower', o.fin === 'anoBlack' ? 'anoForged' : o.fin); if (!rx) return m4e1LowerProc(o);
    const g = G(), L = -1; g.add(rx); const c = G(); c.name = 'lpkParts'; g.add(c);
    for (const x of [0.555, 6.75]) { latheAx(c,'nitride',[[0,0.17],[0.07,0.16],[0.09,0.12],[0.09,0]],'z',x,-0.72,0.43,20); cyl(c,'nitride',0.1,0.03,x,-0.72,-0.44,'z',14); }
    for (const [x,y] of [[3.25,-1.08],[2.41,-1.40]]) for (const s of [-1,1]) cyl(c,'nitride',0.075,0.02,x,y,s*0.427,'z',12);
    // bolt catch in its recess (left) with the threaded roll pin, paddle ribs
    extZ(c,'anoBlack2',[[3.52,-0.56],[3.93,-0.56],[3.93,-0.78],[3.84,-0.84],[3.84,-1.04],[3.56,-1.04],[3.56,-0.84],[3.52,-0.78]],0.07,-0.475,[],0.015);
    for (let i=0;i<3;i++) box(c,'hole',0.018,0.16,0.02,3.62+i*0.08,-0.94,-0.512);
    cyl(c,'steel',0.04,0.46,3.725,-0.64,-0.47,'x',12);
    // magazine catch: bar in the left relief slot, serrated button in the right fence counterbore
    rbox(c,'anoBlack2',0.62,0.11,0.04,0.02,3.86,-1.27,-0.5);
    latheAx(c,'anoBlack2',[[0,0.135],[0.06,0.135],[0.09,0.12],[0.09,0]],'z',3.785,-1.25,0.5,24);
    for (let i=-2;i<=2;i++) box(c,'hole',0.018,0.2,0.01,3.785+i*0.045,-1.25,0.592);
    // selector + ambi safety pictograms (outline bullet = safe, bullet with a cross = fire); no text
    const sx = 1.35, sy = -1.18;
    latheAx(c,'anoBlack2',[[0,0.2],[0.07,0.2],[0.09,0.17],[0.09,0]],'z',sx,sy,-0.43,24).rotation.y = PI;
    rbox(c,'anoBlack2',0.62,0.16,0.07,0.03,sx+0.3,sy,-0.51); rbox(c,'anoBlack2',0.12,0.25,0.1,0.03,sx+0.58,sy,-0.52);
    cyl(c,'anoBlack2',0.12,0.04,sx,sy,0.44,'z',16);
    const bullet = (k,x,y,s,cross) => { k.lineWidth = 0.022; k.beginPath(); k.moveTo(x-s,y-s*0.45); k.lineTo(x+s*0.3,y-s*0.45); k.quadraticCurveTo(x+s,y-s*0.45,x+s,y); k.quadraticCurveTo(x+s,y+s*0.45,x+s*0.3,y+s*0.45); k.lineTo(x-s,y+s*0.45); k.closePath(); k.stroke();
      if (cross) { k.beginPath(); k.moveTo(x-s*0.6,y-s*0.7); k.lineTo(x+s*0.6,y+s*0.7); k.moveTo(x-s*0.6,y+s*0.7); k.lineTo(x+s*0.6,y-s*0.7); k.stroke(); } };
    decal(c,1.2,0.9,(k)=>{ k.strokeStyle = 'rgba(120,124,130,.9)'; bullet(k,0.78,0.2,0.13,false); bullet(k,0.32,0.55,0.13,true); },sx,sy,-0.4335,0,PI,0);
    if (o.scale) g.scale.setScalar(o.scale); return g; }
  const rollAero = (model) => (c,w,h) => { c.lineWidth = 0.035; c.beginPath(); c.moveTo(0.25,0.5); c.lineTo(0.42,0.22); c.lineTo(0.59,0.5); c.stroke();   // simple wing mark
    txt(c,'AERO',0.72,0.3,0.2,{weight:900}); txt(c,'PRECISION',0.72,0.5,0.12,{weight:700,spacing:0.01});
    txt(c,model,0.25,0.8,0.15,{weight:800}); txt(c,'CAL MULTI',0.25,1.0,0.09); txt(c,'TACOMA, WA',0.25,1.13,0.08,{weight:500}); };
  const rollBCM = (c,w,h) => { txt(c,'BCM',0.22,0.36,0.38,{weight:900,font:'Arial Black, Arial, sans-serif'}); txt(c,'BRAVO COMPANY MFG.',0.22,0.67,0.1);
    txt(c,'HARTLAND, WI',0.22,0.82,0.08,{weight:500}); txt(c,'CAL 5.56 NATO',0.22,1.02,0.09); txt(c,'BCM4',0.22,1.17,0.08,{weight:500}); };
  const rollPSA = (c,w,h) => { txt(c,'PALMETTO',0.22,0.28,0.15,{weight:800}); txt(c,'STATE ARMORY',0.22,0.46,0.15,{weight:800});
    txt(c,'PA-15',0.22,0.74,0.2,{weight:900}); txt(c,'MULTI CAL',0.22,0.96,0.09); txt(c,'WEST COLUMBIA, SC',0.22,1.1,0.08,{weight:500}); };

  /* ---------------- UPPERS ----------------
     Flat-top M4 upper with a full-length MIL-STD-1913 rail (T-marked), ejection port + closed dust cover,
     brass deflector, forward assist, front pivot / rear takedown lugs, 1-3/16-16 barrel-nut threads. */
  function upper(o){ const g = G(), f = o.fin;
    const prof = o.angular ? [[-0.4,0.6],[0.4,0.6],[0.49,0.5],[0.49,-0.08],[0.33,-0.5],[-0.33,-0.5],[-0.49,-0.08],[-0.49,0.5]]
                           : [[-0.4,0.6],[0.4,0.6],[0.47,0.5],[0.48,0.0],...Array.from({length:11},(_,i)=>{const t=(i+1)/12*PI; return [0.48*Math.cos(t), -0.5*Math.sin(t)];}),[-0.48,0.0],[-0.47,0.5]];
    extX(g,f,prof,7.1,0,[],0.025);
    rail(g,f,7.0,0.05,0.6,0,true);
    box(g,'hole',0.03,0.24,0.4,0.04,0.83,0);                                              // charging-handle channel (rear face)
    // ejection port (dark gap visible around the closed dust cover)
    rbox(g,'hole',2.5,0.64,0.04,0.04,4.25,0.13,0.49);
    const dc = G(); g.add(dc); dc.position.set(4.25,-0.19,0.515);                          // dust cover hinged at the bottom edge
    rbox(dc,o.dcFin||'phosphate',2.4,0.58,0.035,0.015,0,0.3,0.02);
    rbox(dc,o.dcFin||'phosphate',2.2,0.05,0.03,0.012,0,0.3,0.045);                            // stiffening rib
    rbox(dc,o.dcFin||'phosphate',0.18,0.12,0.05,0.02,-1.02,0.5,0.05);                         // latch bump
    cyl(g,'steel',0.032,2.62,4.25,-0.19,0.52,'x',10);                                      // hinge rod
    for (const x of [2.95,5.55]) rbox(g,f,0.12,0.14,0.1,0.03,x,-0.19,0.5);                   // hinge lugs
    // brass deflector (triangular boss behind the port)
    if (o.deflector) extY(g,f,o.angular ? [[2.35,0.44],[3.0,0.44],[3.0,0.82],[2.82,0.82]] : [[2.3,0.44],[2.98,0.44],[2.98,0.8],...quad([2.85,0.82],[2.55,0.72],[2.3,0.46],4)],0.62,0.55);
    // forward assist
    if (o.fa) { const fa = G(); g.add(fa); fa.position.set(0.42,0.16,0.44); fa.rotation.y = 0.16;
      if (o.angular) { extX(fa,f,[[-0.17,0.26],[0.17,0.26],[0.27,0.1],[0.27,-0.14],[0.12,-0.27],[-0.17,-0.27]],1.9,0,[],0.02); }
      else lathe(fa,f,[[0,0],[0,0.27],[0.05,0.29],[0.95,0.29],[1.4,0.22],[1.65,0.08],[1.7,0]],0,0,0,28);
      lathe(fa,o.dcFin||'phosphate',[[-0.32,0],[-0.32,0.2],[-0.29,0.24],[-0.02,0.24],[0,0.2]],0,0,0,24);         // button
      for (let i=0;i<4;i++) cyl(fa,'hole',0.245,0.02,-0.27+i*0.07,0,0,'x',24); }
    // lugs (with pin holes)
    extZ(g,f,[[6.45,-0.46],[7.0,-0.46],[7.0,-0.74],[6.86,-0.92],[6.62,-0.92],[6.45,-0.76]],0.48,0,[circ(6.75,-0.72,0.09)],0.03);
    extZ(g,f,[[0.25,-0.46],[0.86,-0.46],[0.86,-0.7],[0.7,-0.92],[0.42,-0.92],[0.25,-0.76]],0.42,0,[circ(0.55,-0.72,0.09)],0.03);
    if (o.collar) { lathe(g,f,[[7.06,0],[7.06,0.72],[7.12,0.765],[7.75,0.765],[7.8,0.72],[7.8,0.6]],0,0,0,40);      // M4E1 Enhanced integral threaded front (fits inside the Enhanced handguard)
      lathe(g,f,threads(7.8,0.3,0.68,0.72,0.0625),0,0,0,36);
      for (let i=0;i<6;i++) { const a = i/6*PI*2; box(g,'hole',0.6,0.08,0.18,7.45,Math.cos(a)*0.77,Math.sin(a)*0.77,a); } }
    else lathe(g,f,[[7.08,0.6],...threads(7.1,0.12,0.58,0.62,0.0625)],0,0,0,36);
    if (o.marks) decal(g,1.6,0.32,o.marks,1.6,0.28,-0.49,0,PI,0);
    // v10 real frame: rail base 0.6 -> 0.803, body bottom -0.5 -> -0.65, lug pins -0.72 -> -0.87 (threads / collar ahead of the face stay round)
    remapY(g, y => y > 0.6 ? y + 0.203 : y >= 0 ? y * (RAIL_Y / 0.6) : y >= -0.5 ? y * 1.3 : y - 0.15, x => x > 7.05);
    if (o.scale) g.scale.setScalar(o.scale); return g; }

  // Aero M4E1 Threaded / Enhanced uppers: Blender-made (blender/m4e1_upper.py); the procedural upper stands in until decoded
  function m4e1Upper(o){ const dc = o.dcFin || 'anoBlack2';
    const rx = glbPart('m4e1_upper_' + o.v, o.fin === 'anoBlack' ? 'anoForged' : o.fin, {dustcover: dc, fa: dc, steel: 'nitride'});
    if (!rx) return upper(o);
    // port door, hinge rod and forward-assist plunger (not included with the stripped upper) in their own group
    const k = G(); k.name = 'upkParts'; for (const m of [...rx.children]) if (['dustcover', 'fa', 'steel'].includes(m.userData.src)) k.add(m);
    rx.add(k); if (o.scale) rx.scale.setScalar(o.scale); return rx; }

  /* ---------------- BARRELS (origin = bolt face; receiver face at x=1.5) ---------------- */
  const GASPOS = {carbine:6.0, mid:8.0, rifle:12.0}; // block center ahead of receiver face (approx)
  function barrel(o){ const g = G(), L = o.len, rf = 1.5, gb = rf + GASPOS[o.gas], j = o.journal/2, tr = o.thread==='5/8x24'?0.3:0.245;
    const p = [[0,0.5],[1.55,0.5],[1.6,0.56],[2.4,0.56],[3.1,o.chamberR ?? 0.5]]; if (o.step) p.push([3.45,o.step]);
    for (const [x,r] of o.body(L,gb,j)) p.push([x,r]);
    p.push([L-0.62,tr+0.06],[L-0.6,tr]); lathe(g,o.fin,[[0,0],...p,...threads(L-0.6,0.56,tr-0.03,tr,0.07),[L,tr-0.03],[L,0.11],[L-0.02,0.11],[L-0.02,0]]);
    // barrel extension (8 lug star visible behind the barrel nut) + low-profile gas block with set screws
    // (named groups: the assembler removes them when the build has its own gas block / gas tube parts)
    const gbG = G(); gbG.name = 'gasblockB';
    rbox(gbG,'anoBlack',0.85,0.42+j,0.62,0.06,gb,0.21,0); cyl(gbG,'anoBlack',j+0.16,0.85,gb,0,0,'x',32);
    for (const x of [gb-0.2,gb+0.2]) cyl(gbG,'hole',0.06,0.02,x,-j-0.16,0,'y',10);
    g.add(gbG);
    const gtG = G(); gtG.name = 'gastubeB';
    cyl(gtG,'stainless',0.09,gb-rf-0.3,(rf+gb)/2,0.6,0,'x',12);       // gas tube
    g.add(gtG);
    return g; }
  const govBody = (L,gb,j) => [[gb-1.2,0.3125],[gb-0.45,0.3125],[gb-0.43,j],[gb+0.45,j],[gb+0.5,0.375],[L-1.0,0.36]];
  const m4Body  = (L,gb,j) => [[gb-1.2,0.3125],[gb-0.45,0.3125],[gb-0.43,j],[gb+0.45,j],[gb+0.5,0.3125],[gb+1.4,0.3125],[gb+1.45,0.29],[gb+1.95,0.29],[gb+2.0,0.3125],[L-1.0,0.31]]; // M203 cut
  const elwBody = (L,gb,j) => [[4.0,0.43],[gb-0.45,0.34],[gb-0.43,j],[gb+0.45,j],[gb+0.5,0.33],[L-1.0,0.305]];
  const midBody = (L,gb,j) => [[4.0,0.45],[gb-0.45,0.36],[gb-0.43,j],[gb+0.45,j],[gb+0.5,0.36],[L-1.0,0.33]];

  /* ---------------- HANDGUARDS (origin = upper front face) ----------------
     Tube = flat plates per cross-section face, M-LOK slots through-cut at real 32x7 mm / 40 mm pitch;
     solid barrel-nut section at the rear, end cap at the front. */
  /* v10 real-world frame: the flat-top rail base is 0.803" above the bore (rail top 1.17"); the older handguard / upper profiles
     were drawn with the rail base at 0.6, so their upper half is stretched (0..0.6 -> 0..0.803) and anything above moves up 0.203. */
  const MCMR_CYCLES = {10:5, 13:7, 15:8}, MCMR_LEN = {10:10.5, 13:13.4, 15:15.0};
  const HGY = y => y > 0.6 ? y + 0.203 : y > 0 ? y * (RAIL_Y / 0.6) : y;
  // bake every mesh of a group into group space and remap its vertex heights (vertices where keep(x,y,z) is true stay put)
  function remapY(g, fy, keep){ g.updateMatrixWorld(true); const inv = new THREE.Matrix4().copy(g.matrixWorld).invert(), ms = [];
    g.traverse(o => { if (o.isMesh) ms.push(o); });
    for (const m of ms) { const geo = m.geometry.clone(); geo.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld));
      const P = geo.attributes.position; for (let i = 0; i < P.count; i++) { const x = P.getX(i), y = P.getY(i), z = P.getZ(i); if (!keep || !keep(x,y,z)) P.setY(i, fy(y)); }
      P.needsUpdate = true; geo.computeBoundingBox(); geo.computeBoundingSphere(); m.geometry = geo;
      m.removeFromParent(); m.position.set(0,0,0); m.rotation.set(0,0,0); m.scale.set(1,1,1); g.add(m); }
    [...g.children].forEach(c => { if (!c.isMesh && !c.children.length) g.remove(c); });
    return g; }
  const polyPath = pts => { const p = new THREE.Path(); p.moveTo(...pts[0]); for (const q of pts.slice(1)) p.lineTo(...q); p.closePath(); return p; };
  function handguard(o){ const g = G(), L = o.len, f = o.fin, rear = o.rear ?? 0.9;
    const prof = o.real ? o.prof : o.prof.map(([z,y]) => [z, HGY(y)]), maxZ = Math.max(...prof.map(p => p[0]));
    const hole = () => o.hole ? polyPath(o.hole) : circ(0,0,o.id/2);
    plates(g,f,prof,L,{slots:o.slots, t:0.1, margin:rear+0.12});
    extX(g,f,prof,rear,0,[hole()],0.02);
    extX(g,f,prof,0.22,L-0.22,[hole()],0.02);
    if (o.rail === 'full') rail(g,f,L-0.1,0.05,RAIL_Y);
    else { rail(g,f,o.railRear,0.05,RAIL_Y); rail(g,f,o.railFront,L-o.railFront-0.05,RAIL_Y);
      for (const z of [-0.12,0.12]) box(g,'hole',L-o.railRear-o.railFront-0.4,0.02,0.05,o.railRear+(L-o.railRear-o.railFront)/2,HGY(o.topY)+0.005,z); } // S-ONE indexing grooves
    if (o.mark) decal(g,rear-0.1,0.5,o.mark,rear/2,o.markY ?? -0.25,maxZ+0.025,0,0,0);
    if (o.extra) { const e = G(); o.extra(e,L); if (!o.real) remapY(e, HGY); for (const m of [...e.children]) g.add(m); }
    return g; }
  const octo = (w,top,bot,ch) => [[-w/2+ch,top],[w/2-ch,top],[w/2,top-ch],[w/2,bot+ch],[w/2-ch,bot],[-w/2+ch,bot],[-w/2,bot+ch],[-w/2,top-ch]];
  const RIGHT = PI/2, BOTTOM = PI, LEFT = 3*PI/2, LR45 = 3*PI/4, LL45 = 5*PI/4;
  const hgMark = (a, b) => (c,w,h) => { txt(c,a,0.05,h*0.4,0.16,{weight:900}); if (b) txt(c,b,0.05,h*0.72,0.09,{weight:600}); };

  /* ---------------- MUZZLE DEVICES (origin = barrel shoulder) ---------------- */
  function slotsAround(g,x,len,r,angles,w=0.1){ for (const a of angles){ const geo = new THREE.BoxGeometry(len,0.04,w); geo.rotateX(a); geo.translate(x,Math.cos(a)*r,Math.sin(a)*r); mesh(g,geo,'hole'); } }
  function warcomp(L,R,fin){ const g = G();
    lathe(g,fin,[[0,0],[0,R*0.82],[0.15,R*0.82],[0.2,R*0.9],[0.55,R*0.9],[0.62,R],[L*0.45,R],[L*0.47,R*0.94],[L,R*0.94],[L,0.24]]);
    for (const z of [-1,1]) box(g,fin,0.35,0.4,0.04,0.38,0,z*R*0.86);              // wrench flats
    slotsAround(g,L*0.76,L*0.46,R*0.95,[PI*2/3,PI,PI*4/3],0.12);                     // 3 open tines
    slotsAround(g,L*0.3,0.18,R,[0.0],0.35); slotsAround(g,L*0.42,0.18,R,[0.0],0.35); // top comp ports
    return g; }

  /* ---------------- STOCKS (origin = rear of buffer tower, extends -x) ---------------- */
  function bufferTube(g,rifle){ const L = rifle ? 9.8 : 7.1, r = rifle ? 0.585 : 0.574;
    lathe(g,'anoBlack',[[-L,0],[-L,r-0.04],[-L+0.04,r],[-0.35,r],...threads(-0.35,0.3,r-0.02,r+0.01,0.0625)],0,0,0,32);
    // castle nut (with notches) + receiver end plate (sling loop)
    lathe(g,'phosphate',[[-0.62,r],[-0.62,0.74],[-0.58,0.78],[-0.26,0.78],[-0.22,0.74],[-0.22,r]],0,0,0,32);
    for (let i=0;i<8;i++) { const a = i/8*PI*2 + PI/8; box(g,'hole',0.12,0.06,0.13,-0.56,Math.cos(a)*0.76,Math.sin(a)*0.76,a); }
    extZ(g,'phosphate',[[-0.22,0.72],[-0.06,0.72],[-0.06,-1.0],[-0.12,-1.12],[-0.22,-1.0]],1.15,0,[circ(-0.14,-0.88,0.05)],0.02);
    if (!rifle) { box(g,'anoBlack',L-1.1,0.12,0.3,-L/2-0.4,-r+0.02,0);                                   // bottom key rib
      for (let i=0;i<6;i++) cyl(g,'hole',0.07,0.03,-2.0-i*0.75,-r-0.04,0,'y',12); }
    return L; }
  function stockBody(g,o){ const x0 = o.at;   // o.pts in stock-local (x from stock front, negative back)
    const sh = p => p.map(([x,y]) => [x+x0,y]);
    extZ(g,o.fin,sh(o.pts),o.w,0,(o.holes||[]).map(sh),o.bev ?? 0.12, o.taper ? (x,y) => o.taper(x-x0,y) : null);
    if (o.pad) extZ(g,'rubber',sh(o.pad),o.padW ?? o.w+0.25,0,[],0.08, o.taper ? (x,y) => o.taper(x-x0,y) : null);
    o.extra?.(g,x0); }
  const qd = (g,x,y,zAbs,f='polymer') => { for (const s of [-1,1]) { latheAx(g,'nitride',[[0,0.24],[0.06,0.24],[0.08,0.2],[0.08,0]],'z',x,y,s*zAbs,20).rotation.y = s<0?PI:0;
    cyl(g,'hole',0.13,0.02,x,y,s*(zAbs+0.085),'z',16); } };

  /* ---------------- GRIPS (origin = grip screw boss) ----------------
     Built with a level top (it bears on the receiver tang) and the body sheared back by the grip angle. */
  /* Common grip mount frame: origin = grip screw boss (world x 1.5, tang bottom at y = -1.95). The top of every grip is a level
     pad that bears on the lower's tang pad. The front of the top stays behind the trigger guard's rear ears (local x <= 0.40 at the
     top, following the grip angle down the front strap), and the top slice is narrowed to 1.0" so it stays inside the lower's width. */
  const GRIP_FRONT = 0.40, GRIP_TOP_W = 1.0;
  function grip(o){ const g = G(), k = Math.tan(o.angle*PI/180), sh = p => p.map(([x,y]) => [x + Math.min(y,0)*k, y]);
    const w = o.w, topT = Math.min(1, GRIP_TOP_W/w);
    const taper = (x,y) => (1 - Math.min(0.18, Math.max(0, -y-3.2)*0.15)) * (y > -0.45 ? topT + (1-topT)*Math.min(1, Math.max(0,-y)/0.45) : 1);
    const seat = pts => pts.map(([x,y]) => [y > -0.5 ? Math.min(x, GRIP_FRONT - Math.min(y,0)*k) : x, y]);
    extZ(g,o.fin,sh(seat(o.pts)),w,0,[],0.13,taper);
    for (const p of o.panels||[]) extZ(g,p.fin,sh(p.pts),w+0.03,0,[],0.05,taper);
    if (o.core) { const [cx,cy] = sh([o.core])[0]; mesh(g,new THREE.CircleGeometry(0.3,20).scale(1.3,0.75,1).rotateX(PI/2),'hole',cx,cy-0.006,0); }
    o.extra?.(g,sh,k);
    return g; }

  /* ---------------- TRIGGERS (origin = trigger pin) ---------------- */
  function trigger(o){ const g = G();
    // v19 Blender FCGs (blender/fcg.py): traced side outlines, pins on the lower's pin holes. Geissele -> 'g2s', mil-spec style -> 'qms'
    const gx = glbPart('fcg_' + (o.base || 'qms'), o.body, {body:o.body, shoe:o.shoe, steel:'steel', spring:'steel'}); if (gx) return gx;
    const bend = o.curved ? 0.22 : 0.04;
    extZ(g,o.shoe,[...quad([0.32,-0.15],[0.3+bend,-0.6],[0.22+bend*1.6,-1.05]), ...quad([0.06+bend*1.6,-1.0],[0.12+bend,-0.6],[0.1,-0.15])],0.22,0,[],0.03);
    rbox(g,o.body,1.1,0.35,0.3,0.04,0.25,0.05,0);
    rbox(g,o.body,0.55,0.25,0.26,0.04,-0.25,0.28,0);
    const hx = -0.8, hy = 0.1;
    extZ(g,o.hammer,[[hx-0.25,hy-0.25],[hx+0.3,hy-0.2],[hx+0.35,hy+0.4],[hx+0.15,hy+0.95],[hx-0.2,hy+1.05],[hx-0.35,hy+0.5]],0.3);
    cyl(g,'steel',o.pin/2,0.95,0,0,0,'z',16); cyl(g,'steel',o.pin/2,0.95,hx,hy,0,'z',16);
    if (o.springs) for (const z of [-0.2,0.2]) cyl(g,'steel',0.09,0.25,hx,hy,z,'z',12);
    return g; }

  /* ---------------- BCG (origin = bolt face, extends -x) ---------------- */
  function bcg(o){ const g = G(), s = o.scale||1;
    // v19 Blender M16 BCG (blender/bcg.py): traced side outline, one mesh with carrier / bolt / key materials mapped per brand
    const gx = glbPart('bcg_m16', o.fin, {carrier:o.fin, bolt:o.boltFin, key:o.keyFin||o.fin}); if (gx) { if (s !== 1) gx.scale.setScalar(s); return gx; }
    lathe(g,o.fin,[[-7.2,0],[-7.2,0.44],[-7.15,0.49],[-3.6,0.49],[-3.55,0.47],[-3.3,0.47],[-3.25,0.49],[-0.5,0.49],[-0.45,0.45],[-0.45,0]],0,0,0,32);
    cyl(g,o.boltFin,0.37,0.75,-0.375,0,0,'x',24);
    for (let i=0;i<7;i++){ const a = i/7*PI*2; rbox(g,o.boltFin,0.18,0.12,0.12,0.02,-0.09,Math.cos(a)*0.36,Math.sin(a)*0.36,a); }
    rbox(g,o.keyFin||o.fin,2.1,0.32,0.36,0.04,-2.05,0.62,0); rbox(g,o.keyFin||o.fin,0.5,0.22,0.24,0.03,-0.8,0.6,0);
    for (const x of [-1.6,-2.4]) { cyl(g,'steel',0.075,0.08,x,0.81,0,'y',6); for (const z of [-0.06,0.06]) cyl(g,'steel',0.03,0.06,x+0.13,0.77,z,'y',6); } // staked screws
    cyl(g,'steel',0.13,0.25,-1.2,0.5,-0.12,'y',12); box(g,'hole',1.3,0.05,0.5,-2.6,0.2,0.48,0.6);
    if (s !== 1) g.scale.setScalar(s); return g; }

  /* ---------------- CHARGING HANDLES (origin = rear of upper, top channel) ---------------- */
  // v19 Blender charging handles (blender/chandles.py): traced top-view planforms, x = 0 at the T-handle front face
  const glbCH = v => glbPart('chandles_' + v, 'anoBlack', {anoBlack:'anoBlack', polymer:'polymer'});
  function chBase(g,f){ rbox(g,f,6.3,0.22,0.36,0.04,3.15,0,0); rbox(g,f,0.42,0.3,0.68,0.05,-0.2,0,0); }

  /* ---------------- OPTICS (origin = rail top, optic center) ---------------- */
  // Aimpoint PRO: 30 mm-class tube, front hood, tethered turret caps, 10-position rotary knob (left), battery cap (right)
  function aimpointBody(g,h){ lathe(g,'anoBlack',[[-2.35,0],[-2.35,0.86],[-2.28,0.92],[-1.85,0.92],[-1.75,0.86],[1.45,0.86],[1.6,0.94],[2.3,0.98],[2.35,0.95],[2.35,0.8]],0,h);
    cyl(g,'glass',0.8,0.04,-2.3,h,0,'x'); cyl(g,'lensCoat',0.78,0.02,2.0,h,0,'x');
    rbox(g,'anoBlack',1.4,0.3,0.9,0.05,0.1,h+0.82,0);                                        // turret saddle
    latheAx(g,'knurlBlack',[[0,0.34],[0.35,0.34],[0.4,0.3],[0.4,0]],'y',0.15,h+0.92,0,24); latheAx(g,'knurlBlack',[[0,0.34],[0.35,0.34],[0.4,0.3],[0.4,0]],'z',0.15,h,0.8,24);
    latheAx(g,'serrBlack',[[0,0.48],[0.3,0.48],[0.36,0.42],[0.36,0]],'z',-0.95,h,-0.82,30).rotation.y = PI;      // rotary switch (left)
    latheAx(g,'anoBlack2',[[0,0.42],[0.42,0.42],[0.48,0.36],[0.48,0]],'z',1.0,h,0.82,24);                         // battery cap (right)
    // flip-up covers: rubber band + hinged caps (front solid, rear transparent amber)
    for (const [x,f,ry] of [[2.2,'rubber',0.3],[-2.2,'amberLens',0.3]]) { cyl(g,'rubber',0.99,0.18,x,h,0,'x',36);
      const c = G(); g.add(c); c.position.set(x + Math.sign(x)*0.12, h+0.98, 0); c.rotation.z = Math.sign(x)*-ry;
      cyl(c,f,0.9,0.1,Math.sign(x)*0.08,0.9,0,'x',32); rbox(c,'rubber',0.12,0.25,0.4,0.03,Math.sign(x)*0.1,1.85,0); } }
  // v14 Blender optics (assets/optics_<v>.glb): materials are named after finishes; body at axis height y (0 for parts built in place)
  const OPT_FIN = {anoBlack:'anoBlack', anoBlack2:'anoBlack2', knurlBlack:'knurlBlack', serrBlack:'serrBlack', rubber:'rubber', glass:'glass',
    lensCoat:'lensCoat', amberLens:'amberLens', ember:'ember', solar:'solar', steel:'steel', hole:'hole', fde:'ddc', smoke:'smoke',
    burntBronze:'burntBronze', bronzeKnurl:'bronzeKnurl', dialMark:'dialMark', expsDial:'expsDial', expsDialCenter:'expsDialCenter'};
  function glbOptic(v, y = 0, g = G(), x = 0){ const s = glbPart('optics_' + v, 'anoBlack', OPT_FIN); if (!s) return null; s.position.y = y; s.position.x = x; g.add(s); return g; }
  function ghostMount(g,h,len){ box(g,'ghost',len,h-0.55,1.2,0,(h-0.55)/2,0).name = 'ghost'; }   // stand-in mount; removed when a real mount is picked
  // Picatinny clamp base (spans slots), with recoil lug
  function clampBase(g,f,len,hgt=0.3,w=1.15){ rbox(g,f,len,hgt,w,0.05,0,hgt/2-0.02,0); box(g,f,0.18,0.1,0.84,0,-0.04,0); }

  /* ---------------- MAGAZINES (origin = top of magwell, front = +x) ---------------- */
  function curvedMag(L,depth,curve){ const fr = quad([depth/2,0],[depth/2+curve*0.15,-L*0.55],[depth/2+curve,-L]),
    rr = quad([-depth/2,0],[-depth/2+curve*0.1,-L*0.5],[-depth/2+curve*1.05,-L]); return [...fr, ...rr.reverse()]; }
  function mag(o){ const g = G(), L = o.len, d = o.depth, c = o.curve, w = o.w;
    const pts = curvedMag(L-0.35,d,c); extZ(g,o.body,pts,w,0,[],0.05);
    extZ(g,o.lips||o.body,[[-d/2+0.1,0.05],[d/2-0.7,0.05],[d/2-0.9,0.35],[-d/2+0.35,0.35]],w-0.25);
    const fx = c*1.0, fy = -(L-0.35);
    extZ(g,o.floor,[[fx-d/2-0.15,fy+0.05],[fx+d/2+0.2,fy+0.12],[fx+d/2+0.25,fy-0.25],[fx-d/2-0.2,fy-0.33]],w+0.12);
    o.extra?.(g,L,d,c,w); return g; }

  /* PMAG GEN M3 (MAG557 family). Features from Magpul's product page (checked 2026-12-05): over-insertion stop on the spine,
     paint-pen dot matrix panels, aggressive side texturing, slimline flared floorplate, reinforced feed lips. Layout of
     those features (heights along the body) estimated from Magpul's product photos. Local frame = mag() frame. */
  // v19 Blender magazines (blender/mags.py): PMAG Gen M3 base traced from Magpul's side photo, same mag() frame
  const glbMag = v => glbPart('mags_' + v, 'polymer', {polymer:'polymer', polyMatte:'polyMatte', smoke:'smoke', brass:'brass', steel:'steel'});
  function pmagM3(o){ const L = o.len, d = 2.5, c = o.curve, w = 0.98, bl = L - 0.35, g = G();
    const fr = quad([d/2,0],[d/2+c*0.15,-bl*0.55],[d/2+c,-bl]), rr = quad([-d/2,0],[-d/2+c*0.1,-bl*0.5],[-d/2+c*1.05,-bl]);
    const xAt = (pts, y) => { for (let i = 1; i < pts.length; i++) if (pts[i][1] <= y) { const a = pts[i-1], b = pts[i], t = (y-a[1])/(b[1]-a[1]); return a[0] + t*(b[0]-a[0]); } return pts[pts.length-1][0]; };
    const F = y => xAt(fr, y), R = y => xAt(rr, y), slope = y => (F(y-0.3) - F(y+0.3))/0.6;
    const body = o.window ? 'polymer' : 'polymer';
    extZ(g, body, [...fr, ...rr.slice().reverse()], w, 0, [], 0.06);
    // feed lips (reinforced) and the follower peeking between them
    extZ(g, 'polymer', [[-d/2+0.1,0.02],[d/2-0.7,0.02],[d/2-0.9,0.36],[-d/2+0.35,0.36]], w-0.24, 0, [], 0.03);
    extZ(g, 'polyMatte', [[-d/2+0.42,0.02],[d/2-0.95,0.02],[d/2-1.0,0.26],[-d/2+0.5,0.3]], w-0.42, 0, [], 0.02);
    // over-insertion stop: a raised ledge on the rear spine just under the magwell mouth
    const yS = -2.42; extZ(g, 'polymer', [[R(yS)-0.16,yS+0.06],[R(yS)+0.25,yS+0.06],[R(yS-0.3)+0.25,yS-0.3],[R(yS-0.3)-0.08,yS-0.36]], w*0.72, 0, [], 0.03);
    // spine ribs (front and back edges are fluted for grip)
    for (let i = 0; i < 9; i++) { const y = -2.7 - i*0.42; if (y < -bl+0.6) break;
      box(g, 'polyMatte', 0.05, 0.16, w*0.55, F(y)-0.005, y, 0, 0, 0, -Math.atan(slope(y)));
      box(g, 'polyMatte', 0.05, 0.16, w*0.55, R(y)+0.005, y, 0, 0, 0, -Math.atan(slope(y))); }
    const side = (fn) => { for (const sz of [-1, 1]) fn(sz, sz*(w/2+0.004)); };
    // paint-pen dot matrix panel (both sides), upper body below the magwell line
    const dm = [-2.6, -3.3];
    side((sz, z) => decal(g, 0.95, dm[0]-dm[1], (cx,W,H) => { cx.fillStyle = 'rgba(60,62,66,.95)';
      for (let i = 0; i < 8; i++) for (let j = 0; j < 6; j++) { cx.beginPath(); cx.arc(0.06 + i*0.118, 0.06 + j*0.116, 0.026, 0, PI*2); cx.fill(); } },
      (F((dm[0]+dm[1])/2) + R((dm[0]+dm[1])/2))/2 + 0.05, (dm[0]+dm[1])/2, z, 0, sz < 0 ? PI : 0, -Math.atan(slope(-3))*0.6));
    // v38: molded MAGPUL / PMAG model markings removed (no brand text on models)
    // aggressive texture: raised horizontal ribs across the lower third of both sides, following the curve
    const t0 = Math.max(-bl + 1.0, -3.9), t1 = -bl + 0.55, n = Math.max(3, Math.round((t0 - t1)/0.27));
    for (let i = 0; i <= n; i++) { const y = t0 - (t0 - t1)*i/n, a = -Math.atan(slope(y)), len = (F(y) - R(y)) - 0.5;
      side((sz, z) => rbox(g, 'polyMatte', len, 0.09, 0.05, 0.02, (F(y)+R(y))/2, y, z, 0, 0, a)); }
    // window: a smoked strip along the rear of the body with round-count marks (Magpul window mags show the cartridges inside)
    if (o.window) side((sz, z) => { const yA = -2.5, yB = -bl + 1.3, ym = (yA + yB)/2;
      decal(g, 0.2, yA - yB, (cx,W,H) => { cx.fillStyle = 'rgba(115,98,62,.6)'; cx.fillRect(0.03, 0, W-0.06, H); cx.fillStyle = 'rgba(30,30,32,.9)';
        for (let i = 1; i < 6; i++) cx.fillRect(0, H*i/6, W, 0.02); }, R(ym)+0.3, ym, z*1.004, 0, sz < 0 ? PI : 0, -Math.atan(slope(ym))); });
    // slimline flared floorplate with a front lip
    const fy = -bl, fx = (F(fy) + R(fy))/2, a = -Math.atan(slope(fy));
    const fp = G(); g.add(fp); fp.position.set(fx, fy, 0); fp.rotation.z = a;
    extZ(fp, 'polymer', [[-d/2-0.1,0.06],[d/2+0.12,0.06],[d/2+0.3,-0.06],[d/2+0.26,-0.3],[-d/2-0.12,-0.34],[-d/2-0.18,-0.12]], w+0.14, 0, [], 0.05);
    for (let i = 0; i < 4; i++) side((sz, z) => box(fp, 'polyMatte', 0.06, 0.2, 0.03, -0.75 + i*0.5, -0.14, z*1.07));
    box(fp, 'polyMatte', 0.55, 0.04, 0.5, -0.65, -0.35, 0);   // floorplate release button (bottom, rear)
    return g; }

  /* PMAG D-60 (MAG576). Magpul GIS lists Length, max 7.4" (lips to bottom) and
     Width, max 4.1" (left-right). It does not list a fore-aft depth. Depth 3.50"
     (drum body + end caps + bumper lugs, along the drum axis) is measured from
     the Operation Parts MAG576-BLK side photo ("Can seat fully loaded on a closed
     bolt") using the mil-spec 6.375" takedown-to-pivot spacing as the scale
     (52.84 px/in). The loading lever adds ~0.3" at the front. The short feed
     tower uses the same forward bezier as the PMAG 30 model (curve 0.75 over
     7.25"). The drum is canted 8° — the PMAG 30 tangent at mid-drum height —
     so its front and back faces are tilted, the bottom is more forward, and the
     back edge sits under the rear of the magwell. */
  function d60(){
    const g = G(), tw = 1.0, td = 2.5, H = 7.4, D = 4.1, L = 3.50, r = D/2;
    const theta = 8 * PI/180, cs = Math.cos(theta), sn = Math.sin(theta);
    const yC = -H + (L/2)*sn + r*cs, xC = 0.55;
    const bodyL = 7.25, curve = 0.75, th = 3.55;
    const frontC = quad([td/2,0],[td/2+curve*0.15,-bodyL*0.55],[td/2+curve,-bodyL]);
    const rearC  = quad([-td/2,0],[-td/2+curve*0.1,-bodyL*0.5],[-td/2+curve*1.05,-bodyL]);
    const cutAt = (pts, yEnd) => {
      const out = [];
      for (let i = 0; i < pts.length; i++) {
        if (pts[i][1] >= yEnd) out.push(pts[i]);
        else { const a = pts[i-1], b = pts[i], t = (yEnd - a[1]) / (b[1] - a[1]); out.push([a[0] + t*(b[0]-a[0]), yEnd]); break; }
      }
      return out;
    };
    const xAt = (pts, y) => { for (let i = 1; i < pts.length; i++) if (pts[i][1] <= y) { const a = pts[i-1], b = pts[i], t = (y-a[1])/(b[1]-a[1]); return a[0] + t*(b[0]-a[0]); } return pts[0][0]; };
    const midX = y => (xAt(frontC,y) + xAt(rearC,y))/2;
    // STANAG lips + short tower following the PMAG 30 curve
    extZ(g,'polymer',[[-td/2+0.12,0.05],[td/2-0.7,0.05],[td/2-0.9,0.35],[-td/2+0.35,0.35]],tw-0.22);
    extZ(g,'polymer',[...cutAt(frontC,-th), ...cutAt(rearC,-th).reverse()],tw,0,[],0.05);
    for (const s of [-1,1]) {
      for (let i = 0; i < 6; i++) { const y = -0.45-i*0.42; if (y < -th+0.2) break; box(g,'polyMatte',0.5,0.09,0.04, midX(y), y, s*(tw/2+0.005)); }
      box(g,'polyMatte',td-0.06,0.1,0.04, midX(-0.22), -0.22, s*(tw/2+0.005));
    }
    // drum (local frame, axis +x) then pitched to the PMAG spine
    const d = G(), xF = L/2, xR = -L/2;
    rbox(d,'polymer', td+0.55, 0.72, tw+0.45, 0.12, -0.04, r+0.12, 0);     // saddle / collar
    cyl(d,'polymer', r, L-0.12, 0, 0, 0, 'x', 48);
    for (const x of [xR+0.06, xF-0.06]) cyl(d,'polymer', r+0.03, 0.14, x, 0, 0, 'x', 48);
    // front cap + compact loading lever on the top of the cap
    cyl(d,'polyMatte', r-0.08, 0.04, xF+0.02, 0, 0, 'x', 48);
    cyl(d,'polymer', 0.7, 0.1, xF+0.06, 0, 0, 'x', 32);
    cyl(d,'polyMatte', 0.42, 0.08, xF+0.12, 0, 0, 'x', 28);
    rbox(d,'polymer', 0.7, 0.32, 0.55, 0.08, xF-0.05, r-0.22, 0);
    rbox(d,'polyMatte', 0.38, 0.22, 0.42, 0.06, xF+0.28, r-0.18, 0);
    // rear cap: MagLevel window, hub, paint-pen dots, wordmark
    cyl(d,'polyMatte', r-0.08, 0.04, xR-0.02, 0, 0, 'x', 48);
    cyl(d,'polymer', 0.7, 0.1, xR-0.06, 0, 0, 'x', 32);
    rbox(d,'window', 0.08, 0.85, 0.32, 0.04, xR-0.12, r-1.05, 0);
    rbox(d,'polyMatte', 0.05, 0.9, 0.4, 0.03, xR-0.08, r-1.05, 0);
    decal(d, 1.6, 1.2, (c,w,h) => {
      c.fillStyle = 'rgba(70,72,76,.95)';
      for (let row = 0; row < 4; row++) for (let col = 0; col < 6; col++) {
        const x = 0.25+col*0.2, y = 0.7+row*0.14; c.fillRect(x,y,0.08,0.08);
      }
    }, xR-0.14, -0.7, 0, 0, -PI/2, 0);
    for (const x of [xF+0.02, xR-0.02]) {
      const side = x > 0 ? 1 : -1;
      for (let i = 0; i < 4; i++) {
        const a = PI/4 + i*PI/2;
        rbox(d,'polyMatte', 0.22, 0.42, 0.5, 0.08, x+side*0.08, Math.cos(a)*(r-0.15), Math.sin(a)*(r-0.15), 0, 0, a);
      }
    }
    d.rotation.z = theta; d.position.set(xC, yC, 0); g.add(d);
    return g;
  }

  /* ===================== MODELS keyed by product id ===================== */
  const darkMark = (lines) => (c,w,h) => { c.fillStyle = 'rgba(70,72,76,.9)'; lines.forEach(([s,x,y,sz,wt]) => txt(c,s,x,y,sz,{weight:wt||800})); };
  const OBJ = {
    // ---- Lowers (left side carries the roll marks; compare view shows the left side)
    'aero-m4e1-lower': () => lower({fin:'anoBlack', m4e1:true}),
    'bcm-lower':       () => lower({fin:'anoBlack', guard:'pin'}),
    'psa-lower':       () => lower({fin:'anoBlack2', guard:'pin'}),
    'aero-m5-lower':   () => lower({fin:'anoBlack', guard:'integrated', flare:true, cuts:true, threadedCatch:true, scale:1.12}),
    // ---- Uppers
    'aero-m4e1-thr':   () => m4e1Upper({fin:'anoBlack', angular:true, fa:true, deflector:true, dcFin:'anoBlack2', v:'thr'}),
    'aero-m4e1-enh':   () => m4e1Upper({fin:'anoBlack', angular:true, fa:true, deflector:true, dcFin:'anoBlack2', collar:true, v:'enh'}),
    'aero-ar15-upper': () => upper({fin:'anoBlack', fa:true, deflector:true}),
    'bcm-upper':       () => upper({fin:'anoBlack2', fa:true, deflector:true}),
    'aero-m5-upper':   () => upper({fin:'anoBlack', fa:true, deflector:true, scale:1.12}),
    // ---- Barrels
    'bcm-16-mid':         () => barrel({len:16, gas:'mid', journal:0.75, thread:'1/2x28', fin:'phosphate', body:govBody, step:0.34}),
    'bcm-16-mid-elw-bfh': () => barrel({len:16, gas:'mid', journal:0.625, thread:'1/2x28', fin:'phosphate', body:elwBody}),
    'bcm-16-m4':          () => barrel({len:16, gas:'carbine', journal:0.75, thread:'1/2x28', fin:'phosphate', body:m4Body, step:0.34}),
    'bcm-11-5':           () => barrel({len:11.5, gas:'carbine', journal:0.75, thread:'1/2x28', fin:'phosphate', body:govBody, step:0.34}),
    'ba-18-rifle':        () => barrel({len:18, gas:'rifle', journal:0.75, thread:'1/2x28', fin:'nitride', body:midBody}),
    'aero-m5-16':         () => barrel({len:16, gas:'mid', journal:0.875, thread:'5/8x24', fin:'nitride', chamberR:0.6, body:(L,gb,j)=>[[4,0.52],[gb-0.45,0.43],[gb-0.43,j],[gb+0.45,j],[gb+0.5,0.42],[L-1,0.38]]}),
    // ---- Handguards
    'geissele-mk16-13': () => mk16(13.5),
    'geissele-mk16-9':  () => mk16(9.3),
    'bcm-mcmr-13': () => mcmr(13),
    'bcm-raider-m13': () => handguard({len:13.2, id:1.3, fin:'anoBlack', rail:'full', prof:octo(1.62,0.6,-0.98,0.4), slots:[RIGHT,BOTTOM,LEFT],
        markY:-0.2,
        extra:(g,L) => { for (const s of [-1,1]) { rbox(g,'anoBlack2',L-1.6,0.1,0.07,0.03,L/2+0.4,0.36,s*0.79); rbox(g,'anoBlack2',L-1.6,0.1,0.07,0.03,L/2+0.4,-0.74,s*0.79); }  // double-wall ribs
          lathe(g,'anoBlack',[[L-0.3,0.7],[L,0.86],[L,0.62]],0,-0.18);
          for (const s of [-1,1]) for (const x of [0.5, L-0.6]) cyl(g,'hole',0.17,0.04,x,-0.18,s*0.82,'z',16); }}),       // end cap + QD sockets
    'aero-atlas-s1-15': () => handguard({len:15, id:1.3, fin:'anoBlack', rail:'ends', railRear:2.9, railFront:2.4, topY:0.6,
        prof:roundFlats(0.75,-0.05,0.6,[RIGHT,LR45,BOTTOM,LL45,LEFT]), slots:[RIGHT,LR45,BOTTOM,LL45,LEFT], markY:-0.05,
        extra:(g,L) => { for (const [z,y] of [[0.76,-0.05],[-0.76,-0.05],[0,-0.81]]) { cyl(g,'hole',0.18,0.04,L-0.45,y,z,z?'z':'y',16); }
          for (const z of [-0.22,0.22]) cyl(g,'steel',0.16,0.45,0.45,-0.82,z,'z',16); cyl(g,'steel',0.06,0.95,0.45,-0.82,0,'z',10); }}), // ATLAS taper-lock nuts + turnbuckle
    // real frame (v10): slides over the M4E1 Enhanced collar (sides +-0.78, top 0.73 / teeth 0.86, bottom -0.89); clamp screws at the collar holes
    'aero-enh-15': () => handguard({len:15, rear:1.0, fin:'anoBlack', rail:'full', real:true, prof:octo(1.84,1.0,-1.05,0.42), slots:[RIGHT,LR45,BOTTOM,LL45,LEFT],
        hole:[[-0.52,0.89],[0.52,0.89],[0.81,0.60],[0.81,-0.62],[0.51,-0.92],[-0.51,-0.92],[-0.81,-0.62],[-0.81,0.60]],
        markY:-0.2,
        extra:(g) => { for (const s of [-1,1]) for (const x of [0.2,0.5]) for (const y of [0.45,-0.45]) cyl(g,'steel',0.07,0.03,x,y,s*0.92,'z',12); }}),
    // ---- Muzzle devices
    'sf-warcomp-556': () => warcomp(2.7,0.46,'dlc'),
    'sf-warcomp-762': () => warcomp(2.9,0.52,'dlc'),
    'bcm-comp-mod0': () => { const g = G(); lathe(g,'nitride',[[0,0],[0,0.4],[0.3,0.44],[2.1,0.44],[2.1,0.18],[2.1,0]]);
        for (const z of [-1,1]) for (const x of [0.95,1.45]) box(g,'hole',0.32,0.36,0.05,x,0.05,z*0.43);
        for (const x of [0.7,1.15,1.6]) box(g,'hole',0.16,0.04,0.42,x,0.43,0);
        return g; },
    'aero-a2': () => { const g = G(); lathe(g,'phosphate',[[0,0],[0,0.36],[0.25,0.43],[1.75,0.43],[1.75,0.2],[1.75,0]]);
        slotsAround(g,1.1,1.0,0.43,[0,PI/3+PI/10,-PI/3-PI/10,PI*0.62,-PI*0.62],0.11);
        return g; },
    // ---- Stocks (silhouettes traced to the makers' published L x H; width tapers toward the toe)
    // MOE SL (Blender GLB 'magpul_sl_stock', stock-group frame, traced to the maker photo; see blender/magpul_sl_stock.py)
    'magpul-moe-sl': () => { const g = G(); bufferTube(g,false);
        const sx = glbPart('magpul_sl_stock', 'polymer', {rubber:'rubber', steel:'nitride'}); if (sx) { g.add(sx); return g; }
        stockBody(g,{at:-2.6, fin:'polymer', w:1.62, taper:(x,y) => 1 - Math.min(0.38, Math.max(0,-y-0.7)*0.11),
          pts:[[0.05,0.45],...quad([0.05,0.5],[0.03,0.62],[-0.15,0.64],3),[-1.0,0.68],[-5.3,0.92],...quad([-5.3,0.92],[-6.85,1.06],[-6.85,0.5],6),[-6.85,-3.82],...quad([-6.85,-3.82],[-6.82,-4.06],[-6.45,-4.06],4),
            ...quad([-6.45,-4.06],[-4.4,-1.55],[-2.1,-1.06],10),[-0.9,-0.95],...quad([-0.3,-0.92],[0.05,-0.9],[0.05,-0.6],3)],
          pad:[[-6.82,0.52],...quad([-7.1,0.6],[-7.38,-1.6],[-7.32,-3.92],6),[-7.2,-4.12],[-6.84,-4.05]], padW:1.62,
          extra:(g,x0)=>{ qd(g,x0-0.75,-0.45,0.8); rbox(g,'polymer',1.75,0.2,0.56,0.06,x0-0.5,-1.03,0); rbox(g,'polymer',0.3,0.28,0.6,0.06,x0+0.35,-1.0,0);   // lock lever
            }}); return g; },
    'magpul-ctr': () => { const g = G(); bufferTube(g,false);
        stockBody(g,{at:-2.6, fin:'polymer', w:1.55, taper:(x,y) => 1 - Math.min(0.3, Math.max(0,-y-1.0)*0.1),
          pts:[[0.05,0.5],[0,0.7],[-6.35,0.88],...quad([-6.35,0.88],[-6.95,0.92],[-6.95,0.45],5),[-6.95,-3.88],...quad([-6.95,-3.88],[-6.92,-4.08],[-6.62,-4.08],3),[-6.25,-4.0],[-2.25,-1.48],[-0.6,-1.42],[-0.6,-0.98],[0.05,-0.88]],
          holes:[[[-2.95,-1.02],[-6.42,-1.02],[-6.42,-3.42]]],
          pad:[[-6.92,0.48],[-7.42,0.5],[-7.44,-3.92],[-7.32,-4.12],[-6.92,-4.05]], padW:1.6,
          extra:(g,x0)=>{ rbox(g,'polyMatte',1.5,0.52,1.12,0.08,x0-0.85,-1.15,0); rbox(g,'polymer',1.05,0.1,0.7,0.04,x0-0.9,-1.46,0);   // friction-lock housing + lever
            }}); return g; },
    'magpul-sl-k': () => { const g = G(); bufferTube(g,false);
        stockBody(g,{at:-3.4, fin:'polymer', w:1.5, taper:(x,y) => 1 - Math.min(0.32, Math.max(0,-y-0.8)*0.11),
          pts:[[0.05,0.48],[0,0.66],[-4.4,0.9],...quad([-4.4,0.9],[-5.5,0.98],[-5.5,0.45],5),[-5.5,-3.58],...quad([-5.5,-3.58],[-5.45,-3.8],[-5.15,-3.8],3),[-4.85,-3.62],[-1.5,-0.98],[0.05,-0.84]],
          holes:[[[-2.1,-0.8],[-4.95,-0.8],[-4.95,-2.95]]],
          pad:[[-5.47,0.46],[-5.86,0.5],[-5.88,-3.6],[-5.76,-3.8],[-5.47,-3.72]], padW:1.55,
          extra:(g,x0)=>{ rbox(g,'polymer',1.5,0.2,0.52,0.06,x0-0.45,-0.98,0); qd(g,x0-0.6,-0.4,0.74); }}); return g; },
    'bcm-stock-mod0': () => { const g = G(); bufferTube(g,false);
        stockBody(g,{at:-2.6, fin:'polymer', w:1.58, taper:(x,y) => 1 - Math.min(0.3, Math.max(0,-y-0.9)*0.1),
          pts:[[0.05,0.5],[0,0.7],[-3.0,0.8],[-5.9,1.02],...quad([-5.9,1.02],[-6.75,1.06],[-6.75,0.58],5),[-6.75,-3.75],...quad([-6.75,-3.75],[-6.7,-3.96],[-6.4,-3.96],3),[-6.0,-3.8],
            ...quad([-5.3,-3.2],[-3.6,-1.55],[-2.4,-1.2],6),[-0.5,-0.98],[0.05,-0.86]],
          holes:[[[-6.45,-2.75],[-6.0,-2.75],[-6.0,-3.4],[-6.45,-3.4]]],                                          // rear sling slot
          pad:[[-6.72,0.58],[-7.08,0.62],[-7.1,-3.75],[-6.98,-3.96],[-6.72,-3.9]], padW:1.6,
          extra:(g,x0)=>{ qd(g,x0-0.95,-0.5,0.79); rbox(g,'polymer',1.6,0.2,0.54,0.06,x0-0.55,-1.02,0); }}); return g; },
    'magpul-prs-g3': () => { const g = G(); bufferTube(g,true); const x0 = -0.4, X = p => p.map(([x,y]) => [x+x0,y]);
        extZ(g,'polymer',X([[0.05,0.6],[0,0.78],[-8.7,0.85],[-9.0,0.6],[-9.0,-1.5],[-4.2,-1.55],...quad([-3.2,-1.5],[-1.8,-1.1],[-0.6,-0.95],4),[0.05,-0.9]]),1.62,0,[],0.12);
        extZ(g,'polymer',X([[-1.6,1.05],[-8.55,1.05],[-8.7,1.2],[-8.55,1.62],[-2.2,1.56],[-1.6,1.3]]),1.5,0,[],0.12);                    // cheek riser
        for (const x of [-2.6,-7.8]) cyl(g,'alum',0.12,0.3,x0+x,0.95,0,'y',14);
        for (const s of [-1,1]) { cyl(g,'knurlBlack',0.55,0.32,x0-1.1,0.05,s*0.97,'z',32); cyl(g,'knurlBlack',0.62,0.34,x0-8.25,-0.35,s*0.98,'z',32);   // cheek + LOP knobs
          cyl(g,'anoBlack2',0.2,0.04,x0-1.1,0.05,s*1.14,'z',16); cyl(g,'anoBlack2',0.22,0.04,x0-8.25,-0.35,s*1.16,'z',16); }
        extZ(g,'polymer',X([[-3.9,-1.45],[-8.85,-1.45],[-8.85,-2.08],[-4.4,-2.08]]),1.2,0,[],0.06); mlok(g,x0-8.7,4.3,-2.09,0,PI,2);   // bottom monopod rail
        extZ(g,'anoBlack',X([[-9.0,1.35],[-9.42,1.35],[-9.42,-3.2],[-9.0,-3.2]]),1.72,0,[],0.06);                                    // butt plate
        extZ(g,'rubber',X([[-9.42,1.3],[-9.92,1.25],[-9.96,-3.05],[-9.84,-3.25],[-9.42,-3.2]]),1.86,0,[],0.08);
        cyl(g,'knurlBlack',0.38,0.36,x0-9.1,-2.55,0.98,'z',24); return g; },
    // ---- Grips (upright pts; level top at y=0; sheared back by the published grip angle)
    'bcm-grip-mod3':   () => grip({fin:'polymer', w:1.2, angle:20,
        pts:[[0.9,0],[0.88,-0.28],[0.62,-0.42],...quad([0.62,-0.5],[0.82,-1.9],[0.62,-3.75],8),[0.55,-4.0],[0.4,-4.12],[-0.85,-4.12],[-0.96,-4.0],...quad([-0.98,-3.8],[-1.06,-2.0],[-0.88,-0.75],8),...quad([-0.9,-0.6],[-0.98,0.0],[-1.3,0.12],5),...quad([-1.38,0.22],[-1.2,0.42],[-0.9,0.3],3),[-0.72,0]],
        panels:[{fin:'gripTex', pts:[[0.42,-0.75],...quad([0.5,-1.5],[0.6,-2.6],[0.45,-3.55],4),[-0.72,-3.55],[-0.78,-2.0],[-0.66,-0.8]]}],
        extra:(g,sh)=>{ const [bx,by] = sh([[-0.22,-4.12]])[0]; rbox(g,'polyMatte',1.05,0.05,0.8,0.02,bx,by-0.02,0,0,0,0);                  // trap door
          }}),
    'bcm-grip-mod4':   () => grip({fin:'polymer', w:1.22, angle:18,
        pts:[[0.72,0],[0.7,-0.22],[0.58,-0.38],...quad([0.6,-0.5],[0.78,-2.0],[0.6,-3.8],8),[0.5,-4.02],[0.36,-4.12],[-0.86,-4.12],[-0.98,-4.0],...quad([-1.0,-3.8],[-1.02,-2.0],[-0.82,-0.7],8),[-0.78,-0.2],[-0.78,0]],
        panels:[{fin:'gripTex', pts:[[0.4,-0.7],...quad([0.52,-1.6],[0.62,-2.7],[0.46,-3.6],4),[-0.74,-3.6],[-0.8,-2.0],[-0.64,-0.75]]}],
        extra:(g,sh)=>{ const [bx,by] = sh([[-0.22,-4.12]])[0]; rbox(g,'polyMatte',1.08,0.05,0.82,0.02,bx,by-0.02,0,0,0,0); }}),
    // MOE / MOE SL grips (Blender GLBs 'magpul_grip_moe' / 'magpul_grip_sl' in the grip mount frame; see blender/magpul_grip.py)
    'magpul-moe-grip': () => { const g = glbPart('magpul_grip_moe', 'polymer', {polymer:'polymer', gripTex:'gripTex', polyMatte:'polyMatte'}); if (g) return g; return grip({fin:'polymer', w:1.18, angle:25, core:[-0.2,-4.05],
        pts:[[0.6,0],[0.6,-0.2],...quad([0.6,-0.2],[0.74,-2.0],[0.62,-3.85],8),[0.5,-4.05],[-0.9,-4.05],[-1.0,-3.9],...quad([-1.0,-3.9],[-0.96,-1.8],[-0.76,-0.4],8),[-0.72,0]],
        panels:[{fin:'gripTex', pts:[[0.38,-1.0],...quad([0.48,-1.8],[0.55,-2.8],[0.4,-3.6],4),[-0.75,-3.6],[-0.74,-1.6],[-0.6,-0.9]]}]}); },
    'magpul-moe-sl-grip': () => glbPart('magpul_grip_sl', 'polymer', {polymer:'polymer', gripTex:'gripTex', polyMatte:'polyMatte'}) || OBJ['magpul-moe-grip'](),
    'magpul-k2':       () => grip({fin:'polymer', w:1.2, angle:17, core:[-0.2,-4.1],
        pts:[[0.6,0],[0.6,-0.2],...quad([0.6,-0.2],[0.8,-2.0],[0.65,-3.9],8),[0.52,-4.1],[-0.92,-4.1],[-1.02,-3.95],...quad([-1.02,-3.95],[-1.02,-1.8],[-0.86,-0.7],8),...quad([-0.86,-0.62],[-0.96,0.0],[-1.26,0.1],5),...quad([-1.34,0.2],[-1.18,0.38],[-0.9,0.28],3),[-0.72,0]],
        panels:[{fin:'gripTex', pts:[[0.4,-0.9],...quad([0.52,-1.8],[0.58,-2.8],[0.42,-3.65],4),[-0.75,-3.65],[-0.78,-1.7],[-0.65,-0.95]]}],
        extra:(g,sh,k)=>{ for (let i=0;i<6;i++) { const y = -1.3-i*0.38, [x] = sh([[-1.0,y]])[0]; rbox(g,'polyMatte',0.08,0.06,0.9,0.025,x+0.01,y,0,0,0,0); } }}),   // ridged backstrap
    'dd-grip':         () => grip({fin:'polymer', w:1.22, angle:18,
        pts:[[0.6,0],[0.6,-0.2],...quad([0.6,-0.2],[0.72,-0.9],[0.56,-1.4],4),...quad([0.56,-1.4],[0.78,-2.6],[0.62,-3.85],6),[0.5,-4.05],[-0.9,-4.05],[-1.0,-3.9],...quad([-1.0,-3.9],[-1.0,-1.8],[-0.85,-0.6],8),...quad([-0.85,-0.6],[-0.92,-0.05],[-1.12,0.1],4),[-1.08,0.26],[-0.7,0.0]],
        panels:[{fin:'softTouch', pts:[[0.48,-0.45],...quad([0.52,-1.0],[0.62,-2.6],[0.5,-3.8],6),[-0.85,-3.8],[-0.88,-1.8],[-0.75,-0.45]]}]}),
    // ---- Triggers
    'geissele-ssae':    () => trigger({base:'g2s', curved:true, shoe:'nitride', body:'nitride', hammer:'nitride', pin:0.154, springs:true}),
    'geissele-ssa':     () => trigger({base:'g2s', curved:true, shoe:'phosphate', body:'phosphate', hammer:'phosphate', pin:0.154, springs:true}),
    'geissele-ssae-lp': () => trigger({base:'g2s', curved:true, shoe:'nitride', body:'nitride', hammer:'nitride', pin:0.170, springs:true}),
    'bcm-pnt':          () => trigger({curved:true, shoe:'stainless', body:'stainless', hammer:'steel', pin:0.154, springs:true}),
    'alg-act':          () => trigger({curved:true, shoe:'steel', body:'stainless', hammer:'stainless', pin:0.154}),
    // ---- Bolt carrier groups
    'bcm-bcg':       () => bcg({fin:'phosphate', boltFin:'phosphate', keyFin:'steel'}),
    'aero-bcg':      () => bcg({fin:'nitride', boltFin:'nitride'}),
    'toolcraft-bcg': () => bcg({fin:'nitride', boltFin:'nitride', keyFin:'nitride'}),
    'aero-m5-bcg':   () => bcg({fin:'nitride', boltFin:'nitride', scale:1.12}),
    // ---- Charging handles
    'radian-raptor': () => { const c = glbCH('raptor'); if (c) return c; const g = G(); chBase(g,'anoBlack');
        extY(g,'anoBlack',[[0.05,-0.3],[0.05,-1.25],[-0.25,-1.42],[-0.62,-1.32],[-0.55,0],[-0.62,1.32],[-0.25,1.42],[0.05,1.25],[0.05,0.3]],0.3,0.15);
        for (const s of [-1,1]) for (let i=0;i<4;i++) box(g,'hole',0.04,0.04,0.5,-0.18-i*0.1,0.16,s*1.0); return g; },
    'radian-raptor-lt': () => { const c = glbCH('raptorlt'); if (c) return c; const g = G(); chBase(g,'anoBlack');
        extY(g,'anoBlack',[[0.05,-0.3],[0.05,-1.2],[-0.22,-1.36],[-0.55,-1.26],[-0.5,0],[-0.55,1.26],[-0.22,1.36],[0.05,1.2],[0.05,0.3]],0.24,0.12,[K.circ(-0.25,-0.95,0.13),K.circ(-0.25,0.95,0.13),K.circ(-0.2,-0.6,0.1),K.circ(-0.2,0.6,0.1)]);
        return g; },
    'bcm-ch-mod4': () => { const c = glbCH('bcm'); if (c) return c; const g = G(); chBase(g,'anoBlack');
        extY(g,'anoBlack',[[0.0,-0.3],[0.0,-0.95],[-0.3,-1.02],[-0.55,-0.9],[-0.6,0],[-0.5,0.62],[-0.2,0.66],[0,0.3]],0.28,0.14);
        for (let i=0;i<4;i++) box(g,'hole',0.04,0.04,0.3,-0.12-i*0.11,0.155,-0.82); return g; },
    'geissele-ach': () => { const c = glbCH('ach'); if (c) return c; const g = G(); chBase(g,'anoBlack');
        extY(g,'anoBlack',[[0.02,-0.3],[0.02,-0.98],[-0.15,-1.08],[-0.48,-1.0],[-0.52,0],[-0.48,1.0],[-0.15,1.08],[0.02,0.98],[0.02,0.3]],0.26,0.13);
        for (const s of [-1,1]) box(g,'anoBlack',0.35,0.22,0.12,-0.3,-0.05,s*1.0,0,0,0); return g; },
    // ---- Optics
    'aimpoint-pro-lrp': () => { { const g = glbOptic('aimpro', 1.536, G(), 0.80); if (g && glbOptic('lrp', 0, g)) return g; } const g = G(), h = 1.5; aimpointBody(g,h);
        lathe(g,'anoBlack',[[-0.42,0.86],[-0.42,1.0],[-0.38,1.05],[0.38,1.05],[0.42,1.0],[0.42,0.86]],0,h,0,36);                         // ring
        extZ(g,'anoBlack',[[-0.62,0.08],[0.62,0.08],[0.5,h-0.82],[-0.5,h-0.82]],1.0,0,[],0.05); clampBase(g,'anoBlack',1.6,0.3,1.25);
        const lv = G(); g.add(lv); lv.position.set(-0.55,0.18,0.7); lv.rotation.z = 0.12;                                              // LRP throw lever (right)
        extZ(lv,'anoBlack2',[[0,-0.08],[1.25,-0.04],[1.3,0.08],[0,0.08]],0.14,0,[],0.03); cyl(lv,'anoBlack2',0.14,0.16,0,0,0,'z',16); return g; },
    'aimpoint-pro-fast': () => { { const g = glbOptic('aimpro', 2.26, G(), 0.08); if (g && glbOptic('fast', 0, g)) return g; } const g = G(), h = 2.26; aimpointBody(g,h);
        for (const x of [-0.5,0.5]) { lathe(g,'anoBlack',[[x-0.17,0.86],[x-0.17,1.02],[x+0.17,1.02],[x+0.17,0.86]],0,h,0,36);
          extZ(g,'anoBlack',[[x-0.2,0.2],[x+0.2,0.2],[x+0.17,h-0.86],[x-0.17,h-0.86]],0.55,0,[],0.04); }
        clampBase(g,'anoBlack',1.7,0.32,1.2); rbox(g,'anoBlack2',0.8,0.14,0.1,0.03,0.1,0.22,0.66);
        rbox(g,'anoBlack',0.16,0.75,0.6,0.04,-0.9,h-1.25,0); cyl(g,'hole',0.07,0.18,-0.9,h-1.0,0,'x',12); return g; },               // built-in rear aperture
    'holosun-510c': () => { { const g = glbOptic('hs510c'); if (g) return g; } const g = G();
        extZ(g,'anoBlack',[[-1.65,0],[1.65,0],[1.65,0.28],[1.5,0.42],[-1.55,0.42],[-1.65,0.3]],1.3,0,[],0.04); box(g,'anoBlack',0.18,0.1,0.84,0.2,-0.04,0);
        extZ(g,'anoBlack',[[-1.6,0.4],[-0.15,0.4],[-0.15,1.2],[-0.4,1.42],[-1.35,1.42],[-1.6,1.15]],1.6,0,[],0.06);                 // rear housing
        box(g,'solar',0.85,0.02,1.15,-0.88,1.43,0);                                                                                  // solar panel
        for (const s of [-1,1]) extZ(g,'anoBlack',[[-0.25,0.4],[1.55,0.4],[1.55,0.62],[0.95,1.68],[0.35,1.74],[-0.25,1.42]],0.13,s*0.775,[[[0.05,0.62],[1.2,0.62],[0.8,1.4],[0.35,1.5],[0.05,1.3]]],0.03);
        rbox(g,'titanium',0.78,0.1,1.72,0.04,0.64,1.74,0,0,0,-0.1);   // titanium hood
        rbox(g,'anoBlack',1.7,0.18,1.55,0.05,0.7,0.5,0);
        box(g,'glass',0.03,1.12,1.42,0.55,1.04,0,0,0,0.18);
        rbox(g,'anoBlack2',0.75,0.55,0.08,0.03,-0.95,0.85,0.83);                                                                      // side battery tray (right)
        for (const x of [-1.2,-0.7]) rbox(g,'rubber',0.28,0.22,0.06,0.03,x,0.9,-0.83);                                               // +/- buttons (left)
        cyl(g,'anoBlack2',0.12,0.1,-0.4,1.0,0.83,'z',14); cyl(g,'anoBlack2',0.12,0.1,-0.55,1.45,0,'y',14);                           // W/E adjusters
        rbox(g,'anoBlack2',1.15,0.16,0.12,0.04,0.35,0.22,0.71,0,0,-0.12); cyl(g,'anoBlack2',0.14,0.14,-0.2,0.2,0.71,'z',16); return g; },    // QD lever
    'vortex-se16': () => { { const g = glbOptic('se16', 1.54); if (g) { ghostMount(g,1.54,6.0); return g; } } const g = G(), h = 1.54;
        lathe(g,'anoBlack',[[5.25,0],[5.25,0.62],[5.15,0.64],[4.55,0.64],[4.4,0.59],[2.35,0.59],[2.2,0.72],[0.3,0.72],[0.15,0.59],[-1.35,0.59],[-1.9,0.82],[-3.55,0.82],[-3.6,0.78],[-4.15,0.78],[-4.2,0.85],[-4.7,0.85],[-4.75,0.82],[-5.25,0.82],[-5.25,0]],0,h);
        cyl(g,'lensCoat',0.56,0.02,5.24,h,0,'x'); cyl(g,'glass',0.74,0.03,-5.24,h,0,'x');
        cyl(g,'serrBlack',0.9,0.5,-3.88,h,0,'x',40); rbox(g,'anoBlack',0.22,0.55,0.18,0.04,-3.88,h+1.1,0);                          // magnification ring + throw lever
        cyl(g,'rubber',0.86,0.4,-5.0,h,0,'x',36);                                                                                   // eyepiece / diopter
        rbox(g,'anoBlack',1.55,0.9,1.25,0.15,1.25,h,0);                                                                            // turret saddle
        latheAx(g,'knurlBlack',[[0,0.42],[0.45,0.42],[0.5,0.38],[0.5,0]],'y',1.25,h+0.42,0,28); latheAx(g,'knurlBlack',[[0,0.42],[0.45,0.42],[0.5,0.38],[0.5,0]],'z',1.25,h,0.6,28);
        latheAx(g,'serrBlack',[[0,0.5],[0.42,0.5],[0.48,0.44],[0.48,0]],'z',1.25,h,-0.6,28).rotation.y = PI;
        ghostMount(g,h,6.0); return g; },
    'vortex-spitfire3': () => { { const g = glbOptic('spitfire'); if (g) return g; } const g = G(), h = 1.6;
        rbox(g,'anoBlack',2.5,1.5,1.42,0.22,0.2,h+0.05,0);
        lathe(g,'anoBlack',[[1.4,0.6],[1.5,0.62],[2.45,0.7],[2.68,0.74],[2.68,0.62]],0,h,0,36); lathe(g,'anoBlack',[[-1.0,0.62],[-1.9,0.72],[-2.1,0.76],[-2.15,0.7]],0,h,0,36);
        lathe(g,'rubber',[[-2.15,0.6],[-2.15,0.76],[-2.6,0.8],[-2.65,0.75],[-2.65,0.6]],0,h,0,36);
        cyl(g,'lensCoat',0.6,0.02,2.66,h,0,'x'); cyl(g,'glass',0.6,0.03,-2.63,h,0,'x');
        latheAx(g,'knurlBlack',[[0,0.34],[0.32,0.34],[0.36,0.3],[0.36,0]],'y',0.4,h+0.78,0,24); latheAx(g,'knurlBlack',[[0,0.34],[0.32,0.34],[0.36,0.3],[0.36,0]],'z',0.4,h,0.7,24);
        latheAx(g,'serrBlack',[[0,0.48],[0.34,0.48],[0.4,0.42],[0.4,0]],'z',-0.1,h,-0.7,28).rotation.y = PI;
        extZ(g,'anoBlack',[[-0.95,0.0],[1.35,0.0],[1.2,h-0.55],[-0.8,h-0.55]],0.98,0,[],0.06); box(g,'anoBlack',0.18,0.1,0.84,0.2,-0.04,0);
        for (const x of [-0.5,0.9]) { cyl(g,'steel',0.07,1.2,x,0.2,0,'z',10); cyl(g,'anoBlack2',0.2,0.16,x,0.2,0.62,'z',6); } return g; },
    // ---- Magazines
    'pmag30-window': () => glbMag('p30w') || pmagM3({len:7.5, curve:0.75, window:true, mark:'PMAG 30 AR/M4 GEN M3 WINDOW'}),
    'pmag30': () => glbMag('p30') || pmagM3({len:7.5, curve:0.75, mark:'PMAG 30 AR/M4 GEN M3  5.56x45'}),
    'lancer-l5awm': () => glbMag('lancer') || mag({len:7.32, depth:2.45, curve:0.72, w:1.02, body:'smoke', lips:'steel', floor:'polymer',
        extra:(g,L,d,c,w)=>{ for (let i=0;i<14;i++){ const t=i/14, y=-0.4-t*(L-1.2), x=0.55*t*c+0.15*t*t*c+(i%2?0.05:-0.05);
            const cart=G(); cyl(cart,'brass',0.18,1.45,-0.15,0,0,'x',12,0.16); cyl(cart,'copper',0.1,0.4,0.78,0,0,'x',12,0.03); cart.position.set(x-0.05,y,(i%2?0.12:-0.12)); cart.rotation.z=-t*0.25; g.add(cart); }
          }}),
    'pmag20-lr': () => mag({len:5.9, depth:2.95, curve:0.05, w:1.15, body:'polymer', floor:'polymer',
        extra:(g,L,d,c,w)=>{ box(g,'polyMatte',d+0.05,0.12,w+0.04,0,-1.2,0); for (let i=0;i<4;i++) box(g,'polyMatte',0.55,0.08,w+0.05,0.1,-4.3-i*0.25,0); }}),
  };

  /* ---- v4 additions: more parts + complete uppers (derived from the base models above where the real parts share a shape) ---- */
  const X = {};
  // Lowers / uppers
  X['ba-lower']     = () => lower({fin:'anoBlack2', guard:'pin',});
  X['ba-enh-lower'] = () => lower({fin:'anoBlack', guard:'integrated', flare:true,});
  X['ba-enh-upper'] = () => upper({fin:'anoBlack', angular:true, fa:true, deflector:true, dcFin:'anoBlack2'});
  // Complete uppers: the receiver model; the barrel, handguard, muzzle etc. are the separate included parts
  for (const id of ['bcm-urg-16-mid-mcmr15','bcm-urg-bfh-16-mid-mcmr15','bcm-urg-14-5-mid-mcmr13','bcm-urg-11-5-mcmr10'])
    X[id] = () => upper({fin:'anoBlack2', fa:true, deflector:true});
  X['aero-urg-m4e1-rone'] = () => upper({fin:'anoBlack', angular:true, fa:true, deflector:true, dcFin:'anoBlack2'});
  X['dd-urg-ddm4v7']      = () => upper({fin:'anoBlack', fa:true, deflector:true});
  // Barrels
  const bfhBody = (L,gb,j) => [[gb-1.2,0.34],[gb-0.45,0.34],[gb-0.43,j],[gb+0.45,j],[gb+0.5,0.43],[L-1.0,0.42]];
  X['bcm-14-5-mid']    = () => barrel({len:14.5, gas:'mid', journal:0.75, thread:'1/2x28', fin:'phosphate', body:govBody, step:0.34});
  X['bcm-bfh-16-mid']  = () => barrel({len:16, gas:'mid', journal:0.75, thread:'1/2x28', fin:'phosphate', body:bfhBody, step:0.34});
  X['aero-16-mid-556'] = () => barrel({len:16, gas:'mid', journal:0.75, thread:'1/2x28', fin:'nitride', body:govBody, step:0.34});
  X['aero-11-5-gov']   = () => barrel({len:11.5, gas:'carbine', journal:0.75, thread:'1/2x28', fin:'nitride', body:govBody, step:0.34});
  X['ba-10-5-gov']     = () => barrel({len:10.5, gas:'carbine', journal:0.75, thread:'1/2x28', fin:'nitride', body:govBody, step:0.34});
  X['dd-16-gov']       = () => barrel({len:16, gas:'mid', journal:0.75, thread:'1/2x28', fin:'phosphate', body:govBody, step:0.34});
  // Handguards
  X['bcm-mcmr-15']     = () => mcmr(15);
  X['bcm-mcmr-10']     = () => mcmr(10);
  X['aero-r-one-15']   = () => rone(15);
  X['aero-r-one-12-7'] = () => rone(12.7);
  X['aero-r-one-10-3'] = () => rone(10.3);
  X['dd-mfr-15'] = () => handguard({len:15.3, id:1.45, rear:1.0, fin:'anoBlack', rail:'full', prof:octo(1.62,0.6,-1.0,0.4), slots:[RIGHT,LR45,BOTTOM,LL45,LEFT],
      markY:-0.2,
      extra:(g,L) => { for (const s of [-1,1]) cyl(g,'hole',0.15,0.04,L-0.5,-0.3,s*0.82,'z',16); lathe(g,'anoBlack',[[L-0.3,0.72],[L,0.84],[L,0.6]],0,-0.2); }});
  // Muzzle devices
  X['bcm-a2-fh'] = () => { const g = G(); lathe(g,'phosphate',[[0,0],[0,0.36],[0.25,0.43],[1.8,0.43],[1.8,0.2],[1.8,0]]);
      slotsAround(g,1.15,1.0,0.43,[0,PI/3+PI/10,-PI/3-PI/10,PI*0.62,-PI*0.62],0.11); return g; };
  X['dd-fs'] = () => { const g = G(); lathe(g,'nitride',[[0,0],[0,0.36],[0.2,0.43],[1.875,0.43],[1.875,0.2],[1.875,0]]);
      slotsAround(g,1.1,0.95,0.43,[PI/5,-PI/5,PI*0.6,-PI*0.6,PI],0.1); return g; };
  X['bcm-comp-mod2'] = () => { const g = G(); lathe(g,'nitride',[[0,0],[0,0.4],[0.3,0.44],[1.9,0.44],[1.9,0.18],[1.9,0]]);
      for (const z of [-1,1]) for (const x of [0.8,1.2,1.6]) box(g,'hole',0.2,0.36,0.05,x,0.05,z*0.43);
      for (const x of [0.8,1.2,1.6]) box(g,'hole',0.14,0.04,0.34,x,0.43,0); return g; };
  X['bcm-comp-mod4'] = () => { const g = G(); lathe(g,'nitride',[[0,0],[0,0.4],[0.3,0.44],[1.2,0.44],[2.2,0.44],[2.2,0.2],[2.2,0]]);
      slotsAround(g,1.65,1.1,0.44,[PI*2/3,PI,PI*4/3],0.12); for (const x of [0.8,1.1]) box(g,'hole',0.16,0.04,0.36,x,0.44,0); return g; };
  // Stocks
  X['bcm-stock-mod3'] = () => { const g = OBJ['bcm-stock-mod0'](); rbox(g,'polyMatte',0.9,0.14,1.0,0.04,-6.4,0.5,0); return g; };
  X['magpul-str'] = () => { const g = OBJ['magpul-ctr'](); rbox(g,'polyMatte',1.0,0.1,1.2,0.04,-6.6,0.78,0); return g; };
  X['magpul-moe-sl-s'] = () => { const g = OBJ['magpul-sl-k'](); return g; };
  X['aero-a2-stock'] = () => { const g = G(); bufferTube(g,true);
      extZ(g,'polymer',[[0.0,0.62],[-9.2,0.58],[-9.8,0.45],[-9.8,-3.5],[-9.35,-3.78],[-8.5,-3.55],[-5.6,-1.35],[-2.2,-0.98],[0.0,-0.9]],1.35,0,[],0.1);
      extZ(g,'rubber',[[-9.8,0.4],[-10.3,0.35],[-10.32,-3.5],[-10.15,-3.75],[-9.8,-3.5]],1.5,0,[],0.08);
      rbox(g,'polyMatte',0.6,0.5,1.0,0.05,-9.0,-3.0,0); return g; };
  // Grips (same published shapes as their siblings, with their own markings)
  X['bcm-grip-mod2']   = () => { const g = OBJ['bcm-grip-mod3'](); rbox(g,'polyMatte',0.5,1.6,1.1,0.05,-0.95,-2.4,0,0,0,0.25); return g; };
  X['bcm-jc-mod4']     = () => { const g = OBJ['bcm-grip-mod4'](); return g; };
  X['magpul-k2-plus']  = () => { const g = OBJ['magpul-k2'](); rbox(g,'polymer',0.5,0.12,1.0,0.04,-1.35,0.32,0,0,0,0.2); return g; };
  // Triggers
  X['geissele-g2s'] = () => trigger({base:'g2s', curved:false, shoe:'nitride', body:'nitride', hammer:'nitride', pin:0.154, springs:true});
  X['geissele-s3g'] = () => trigger({base:'g2s', curved:true, shoe:'nitride', body:'nitride', hammer:'nitride', pin:0.154, springs:true});
  X['alg-qms']      = () => trigger({curved:true, shoe:'steel', body:'phosphate', hammer:'phosphate', pin:0.154});
  // BCGs
  X['bcm-ast-bcg'] = () => bcg({fin:'nitride', boltFin:'nitride', keyFin:'steel'});
  X['dd-bcg']      = () => bcg({fin:'phosphate', boltFin:'nitride', keyFin:'steel'});
  // Charging handles
  X['aero-ch'] = () => { const c = glbCH('aero'); if (c) return c; const g = G(); chBase(g,'anoBlack');
      extY(g,'anoBlack',[[0.0,-0.3],[0.0,-0.9],[-0.3,-0.98],[-0.58,-0.88],[-0.6,0],[-0.5,0.62],[-0.2,0.66],[0,0.3]],0.28,0.14); return g; };
  X['aero-ch-ambi'] = () => { const c = glbCH('aeroambi'); if (c) return c; const g = G(); chBase(g,'anoBlack');
      extY(g,'anoBlack',[[0.02,-0.3],[0.02,-1.0],[-0.18,-1.1],[-0.5,-1.02],[-0.54,0],[-0.5,1.02],[-0.18,1.1],[0.02,1.0],[0.02,0.3]],0.26,0.13);
      for (const s of [-1,1]) box(g,'anoBlack',0.35,0.22,0.12,-0.3,-0.05,s*1.0,0,0,0); return g; };
  X['aero-breach-ambi'] = () => { const c = glbCH('aerosmall'); if (c) return c; const g = G(); chBase(g,'anoBlack');
      extY(g,'anoBlack',[[0.05,-0.3],[0.05,-1.0],[-0.2,-1.1],[-0.55,-1.0],[-0.5,0],[-0.55,1.0],[-0.2,1.1],[0.05,1.0],[0.05,0.3]],0.28,0.14,[K.circ(-0.2,-0.7,0.1),K.circ(-0.2,0.7,0.1)]);
      for (let i=0;i<3;i++) for (const s of [-1,1]) box(g,'hole',0.04,0.04,0.3,-0.2-i*0.1,0.16,s*0.9); return g; };
  X['bcm-ch-ambi-mk2'] = () => { const c = glbCH('bcmambi'); if (c) return c; const g = G(); chBase(g,'anoBlack');
      extY(g,'anoBlack',[[0.0,-0.3],[0.0,-1.0],[-0.3,-1.08],[-0.55,-0.98],[-0.58,0],[-0.55,0.98],[-0.3,1.08],[0.0,1.0],[0.0,0.3]],0.28,0.14);
      for (let i=0;i<4;i++) for (const s of [-1,1]) box(g,'hole',0.04,0.04,0.3,-0.12-i*0.11,0.155,s*0.82); return g; };
  X['dd-grip-n-rip'] = () => { const c = glbCH('gnr'); if (c) return c; const g = G(); chBase(g,'anoBlack');
      extY(g,'anoBlack',[[0.05,-0.3],[0.05,-1.35],[-0.3,-1.5],[-0.7,-1.4],[-0.62,0],[-0.7,1.4],[-0.3,1.5],[0.05,1.35],[0.05,0.3]],0.3,0.15);
      for (const s of [-1,1]) for (let i=0;i<5;i++) box(g,'hole',0.04,0.04,0.55,-0.15-i*0.1,0.17,s*1.05); return g; };
  // Optics
  X['holosun-he510c-gr'] = () => OBJ['holosun-510c']();
  const glbLpvo = (v, h, o) => { const g = glbOptic(v, h); if (g) { ghostMount(g,h,6.0); return g; } return lpvo(o); };
  X['vortex-se18']   = () => glbLpvo('se18', 1.54, {len:10.6, h:1.54, rs:1.0});
  X['vortex-pst16']  = () => glbLpvo('pst', 1.54, {len:10.9, h:1.54, rs:1.0});
  X['vortex-venom16']= () => glbLpvo('venom', 1.54, {len:10.4, h:1.54, rs:1.0});
  X['vortex-razor-g3'] = () => glbLpvo('razor', 1.62, {len:10.8, h:1.62, rs:1.1, fin:'anoBlack'});
  // Magazines
  const ribs = (n, y0) => (g,L,d,c,w) => { box(g,'polyMatte',d+0.05,0.12,w+0.04,0.1,-1.3,0); for (let i=0;i<n;i++) box(g,'polyMatte',0.5,0.08,w+0.05,c*0.7+0.1,y0-i*0.25,0); };
  X['pmag40'] = () => glbMag('p40') || pmagM3({len:9.7, curve:0.95, mark:'PMAG 40 AR/M4 GEN M3'});
  X['pmag20'] = () => glbMag('p20') || pmagM3({len:5.6, curve:0.45, mark:'PMAG 20 AR/M4 GEN M3'});
  X['pmag10'] = () => glbMag('p10') || pmagM3({len:3.6, curve:0.3, mark:'PMAG 10 AR/M4 GEN M3'});
  X['pmag-d60'] = () => d60();
  /* ---- fit-critical parts (gas system, lower parts kit, buffer system, washers). Simple procedural shapes
     generated from each part's spec; part ids are not needed. Units/frames: gas block origin = block centre,
     gas tube + barrel nut/washer origins as placed by view3d; buffer parts origin = rear of the buffer tower. ---- */
  const GB_FIN = {'sa-agb-750':'stainless','sa-agb-625':'stainless','slr-jet-750':'nitride','slr-sentry7-750':'nitride','seekins-select-750':'nitride','kak-gb-750':'phosphate'};
  function gasBlockModel(o){ const g = G(), j = o.dia/2, f = o.fin || 'anoBlack', R = j + 0.16, L = {lowpro:0.85, 'adj-set':1.0, 'adj-clamp':1.0, select:1.2}[o.style] || 0.9;
    cyl(g,f,R,L,0,0,0,'x',32);
    rbox(g,f,o.style === 'lowpro' ? L : 0.55,0.34,0.4,0.05,0,0.5,0);                                    // stub the gas tube plugs into
    if (o.style === 'lowpro') { rbox(g,f,L,0.42+j,0.62,0.06,0,0.21,0); for (const x of [-0.2,0.2]) cyl(g,'hole',0.06,0.02,x,-j-0.16,0,'y',10); }
    else if (o.style === 'adj-set') { cyl(g,'steel',0.1,0.3,L/2+0.1,0.08,0,'x',14); cyl(g,'hole',0.05,0.02,L/2+0.26,0.08,0,'x',8); for (const x of [-0.25,0.15]) cyl(g,'hole',0.06,0.02,x,-j-0.16,0,'y',10); }
    else if (o.style === 'adj-clamp') { rbox(g,f,0.5,0.28,0.56,0.05,0,-j-0.12,0); for (const x of [-0.15,0.15]) cyl(g,'steel',0.07,0.62,x,-j-0.12,0,'z',10); box(g,'hole',0.03,R*2,0.02,0.5,0,0,0.0); }
    else if (o.style === 'select') { cyl(g,'knurlAlum',R+0.05,0.4,0.4,0,0,'x',36); cyl(g,'hole',0.05,0.02,L/2+0.01,0.1,0,'x',8); }
    return g; }
  function gasTubeModel(gas){ const g = G(), rf = 1.5, gb = rf + GASPOS[gas]; cyl(g,'stainless',0.09,gb-rf-0.3,(rf+gb)/2,0.6,0,'x',12); return g; }
  function lpkModel(){ const g = G();   // small parts on the lower, shown highlighted when the slot is selected
    for (const [x,y] of [[2.95,-1.2],[2.15,-1.1]]) for (const s of [-1,1]) cyl(g,'steel',0.09,0.03,x,y,s*0.45,'z',12);
    latheAx(g,'steel',[[0,0.17],[0.06,0.17],[0.07,0.13],[0.07,0]],'z',4.68,-1.35,-0.55,18).rotation.y = PI;
    rbox(g,'steel',0.5,0.16,0.14,0.04,3.7,-0.95,-0.5,0,0,0);                                           // bolt catch paddle
    rbox(g,'steel',0.9,0.2,0.06,0.03,3.2,-2.55,0,0,0,0);                                               // trigger guard bar
    return g; }
  const TUBE_LEN = {carbine:7.1, a5:8.7, rifle:9.8}, BUF_LEN = {carbine:3.4, a5:4.8, rifle:5.2};
  function tubeModel(kind){ const g = G(), L = TUBE_LEN[kind], r = 0.56;
    lathe(g,'anoBlack',[[-L,0],[-L,r-0.04],[-L+0.04,r],[-0.35,r],...threads(-0.35,0.3,r-0.02,r+0.01,0.0625)],0,0,0,32);
    if (kind !== 'rifle') { box(g,'anoBlack',L-1.1,0.12,0.3,-L/2-0.4,-r+0.02,0); }
    return g; }
  function bufferModel(sys, oz){ const g = G(), L = BUF_LEN[sys], r = 0.46, heavy = oz >= 4.5;
    cyl(g,'steel',r,L,-0.35-L/2,0,0,'x',28); cyl(g,heavy ? 'anoMachined' : 'steel',r+0.005,L*0.18,-0.35-L*0.9,0,0,'x',28);
    cyl(g,'hole',0.2,0.02,-0.35-L-0.005,0,0,'x',16); return g; }
  function springModel(sys){ const g = G(), tl = TUBE_LEN[sys], bl = BUF_LEN[sys], x0 = -0.35-bl, x1 = -tl+0.25, n = 14, pts = [];
    for (let i = 0; i <= n*10; i++) { const u = i/(n*10), a = u*n*PI*2; pts.push(new THREE.Vector3(x0 + (x1-x0)*u, Math.cos(a)*0.36, Math.sin(a)*0.36)); }
    mesh(g,new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n*10, 0.032, 5, false),'steel'); return g; }
  function nutModel(){ const g = G(), r = 0.574;
    lathe(g,'phosphate',[[-0.62,r],[-0.62,0.74],[-0.58,0.78],[-0.26,0.78],[-0.22,0.74],[-0.22,r]],0,0,0,32);
    for (let i=0;i<8;i++) { const a = i/8*PI*2 + PI/8; box(g,'hole',0.12,0.06,0.13,-0.56,Math.cos(a)*0.76,Math.sin(a)*0.76,a); }
    return g; }
  function plateModel(qd){ const g = G();
    extZ(g,'phosphate',[[-0.22,0.72],[-0.06,0.72],[-0.06,-1.0],[-0.12,-1.12],[-0.22,-1.0]],1.15,0,[circ(-0.14,-0.88,0.05)],0.02);
    if (qd) { cyl(g,'steel',0.2,0.3,-0.14,-0.9,0.7,'z',16); cyl(g,'hole',0.1,0.02,-0.14,-0.9,0.86,'z',12); }
    return g; }
  function barrelNutModel(kind){ const g = G(), f = {std:'phosphate', atlas:'anoBlack2', bar:'anoBlack', proprietary:'anoBlack2'}[kind] || 'anoBlack2';
    lathe(g,f,[[0.1,0.5],[0.1,0.78],[0.95,0.78],[0.95,0.5]],0,0,0,36);
    for (let i = 0; i < 8; i++) { const a = i/8*PI*2; box(g,'hole',0.2,0.07,0.16,0.28,Math.cos(a)*0.78,Math.sin(a)*0.78,a); }
    return g; }
  function washerModel(kind){ const g = G();
    if (kind === 'shim') for (let i = 0; i < 2; i++) lathe(g,i ? 'alum' : 'steel',[[-0.04*(i+1),0.25],[-0.04*(i+1),0.37],[-0.04*i,0.37],[-0.04*i,0.25]],0,0,0,28);
    else lathe(g,'steel',[[-0.06,0.25],[-0.06,0.37],[0,0.37],[0,0.25]],0,0,0,28);
    return g; }
  OBJ.gen = (slot, p) => { const s = p.spec || {};
    switch (slot) {
      case 'gasblock': return gasBlockModel({dia:s.dia, style:s.style, fin:GB_FIN[p.id]});
      case 'gastube': return gasTubeModel(s.gas);
      case 'lpk': return lpkModel();
      case 'bufftube': return tubeModel(s.kind);
      case 'buffer': return bufferModel(s.sys, s.oz);
      case 'bufferspring': return springModel(s.sys);
      case 'castlenut': return nutModel();
      case 'endplate': return plateModel(!!s.qd);
      case 'barrelnut': return barrelNutModel(s.kind);
      case 'washer': return washerModel(s.kind);
      case 'trigger': return OBJ['bcm-pnt']();
      case 'grip': return OBJ['bcm-grip-mod3']();
    }
    return null; };
  accessoryModels(X);
    // ---------- Wave 2 (v43): GLBs named exactly as agreed; until each file exists the part is not drawn ----------
    // (no stand-in shape from another product). glbPart returns null when the key is not loaded.
    // material names from the Wave 2 Blender files mapped to app finishes (an unmapped name would fall back to plain anoBlack)
    const W2_FIN = {...OPT_FIN, purpleCoat:'purpleCoat', lensClear:'lensClear', nutMetal:'nutMetal', aemsBody:'aemsCharcoal', aemsBody2:'aemsCharcoal2', solarDark:'solar',
      screwBlack:'anoBlack2', roseLens:'roseLens', roseLensR:'roseLens', r4tBody:'anoBlack', r4tBody2:'anoBlack2', r4tLens:'r4tLens', polymer:'polymer', bore:'hole',
      body:'anoBlack', knurl:'knurlBlack', reflector:'steel', dark:'anoBlack2', screw:'anoBlack2', mount:'anoBlack2', lens:'irisLens',
      alu_black:'anoBlack', alu_black_dk:'anoBlack2', slot_dark:'hole', hole_dark:'hole', follower_orange:'followerOrange', follower_olive:'followerOlive'};
    const seeThru2 = g => { if (!g) return g; g.traverse(o => { if (!o.isMesh) return; const src = o.userData.src || o.material.name || '';
      if (['lensCoat','purpleCoat','glass','lensClear'].includes(src) || o.material.name === 'glass') {
        const m = o.material.clone(); m.color.setHex(0xc8e3f5); m.metalness = 0; m.roughness = 0.08; m.envMapIntensity = 0.35;
        m.transparent = true; m.opacity = src === 'lensClear' ? 0.006 : 0.035; m.depthWrite = false;
        m.forceSinglePass = true; m.side = THREE.DoubleSide; o.material = m; o.castShadow = false;
      } }); return g; };
    const w2 = key => () => { const s = glbPart(key, 'anoBlack', W2_FIN); if (!s) return null; const g = G(); g.add(s); return g; };
    for (const [id, key] of [['pa-slx-1x-microprism','optics_slx1x'],['pa-slx-3x-microprism','optics_slx3x'],
      ['holosun-aems','optics_aems'],['sig-romeo4t-pro','optics_romeo4t']])
      X[id] = w2(key);
    for (const [id, key] of [['eotech-g33','optics_g33'],['eotech-g45','optics_g45']]) { const mk = w2(key); X[id] = () => seeThru2(mk()); }
    // bare LPVOs are modelled with the tube axis at y 0; lift to the 1.54" axis height and add the stand-in mount, like the other LPVOs (glbLpvo)
    for (const [id, v] of [['trijicon-credo-16','credo16'],['nightforce-nx8','nx8'],['nightforce-atacr-18','atacr18']])
      X[id] = () => { const s = glbPart('optics_' + v, 'anoBlack', W2_FIN); if (!s) return null; s.position.y = 1.54; const g = G(); g.add(s); ghostMount(g, 1.54, 6.0); return g; };
    for (const [id, key] of [['cloud-rein3','lights_rein3'],['modlite-plhv2','lights_plhv2'],['sf-m340dft-pro','lights_m340dft'],
      ['holosun-iris3','lasers_iris3'],['duramag-30','mags_duramag'],['okay-surefeed-30','mags_surefeed']])
      X[id] = w2(key);
  Object.assign(OBJ, X);
  // v32 stock GLBs (Blender, silhouette traced from maker photos; blender/stocks.py), baked at the app's single stock position. The procedural models above stay as the fallback until a GLB has loaded.
  const stockGlb = (key, rifle) => { const sx = glbPart(key, 'polymer', {rubber:'rubber', steel:'nitride', knob:'knurlBlack'}); if (!sx) return null; const g = G(); bufferTube(g, rifle); g.add(sx); return g; };
  for (const [id, key, rifle] of [['magpul-ctr','stocks_ctr',0],['magpul-str','stocks_str',0],['magpul-sl-k','stocks_slk',0],['bcm-stock-mod0','stocks_mod0',0],['bcm-stock-mod3','stocks_mod3',0],
      ['magpul-moe-sl-s','stocks_sls',0],['magpul-prs-g3','stocks_prs',1],['aero-a2-stock','stocks_a2',1]]) { const old = OBJ[id]; OBJ[id] = () => stockGlb(key, rifle) || old(); }
  // v41 muzzle device GLBs (Blender, blender/muzzles_detail_v41.py; Aero A2 + BCM A2 share muzzles_a2). The procedural models above stay as the fallback until a GLB has loaded.
  const muzzleGlb = (key, fin) => glbPart('muzzles_' + key, fin, {body: fin, pin: 'phosphate'});
  for (const [id, key, fin] of [
    ['sf-warcomp-556','warcomp556','dlc'], ['sf-warcomp-762','warcomp762','dlc'], ['sf-socom-3prong','sf3p','dlc'],
    ['bcm-comp-mod0','bcm0','nitride'], ['bcm-comp-mod2','bcm2','nitride'], ['bcm-comp-mod4','bcm4','nitride'],
    ['aero-a2','a2','phosphate'], ['bcm-a2-fh','a2','phosphate'], ['dd-fs','ddfs','nitride'],
    ['deadair-keymo-gov','keymo','nitride'], ['rugged-m2','m2','nitride'], ['rugged-r3','r3','nitride'],
    ['hux-fhqd-556','huxfh','nitride'], ['hux-mbqd-556','huxmb','nitride'],
    ['sico-asr-fh-556','asr','nitride'], ['kac-qdc-fe','kac','phosphate'],
  ]) { const old = OBJ[id]; OBJ[id] = () => muzzleGlb(key, fin) || old(); }
  // per-lower frame overrides (view3d frame()): where this receiver's magwell and selector really are
  OBJ.frames = {'aero-m4e1-lower': {mag:[5.19,-0.62], magFoot:[1.30, 1.90], sel:[1.35,-1.18]}};
  return OBJ;

  function rollBA(c,w,h){ txt(c,'BALLISTIC',0.22,0.3,0.15,{weight:900}); txt(c,'ADVANTAGE',0.22,0.48,0.15,{weight:900});
    txt(c,'AR-15',0.22,0.78,0.2,{weight:900}); txt(c,'MULTI CAL',0.22,1.0,0.09); txt(c,'MODERN SERIES',0.22,1.13,0.08,{weight:500}); }
  /* BCM MCMR (Blender GLB 'bcm_mcmr', real inch frame, see blender/bcm_mcmr.py): rear piece + n clones of one 1.575" M-LOK slot cycle (5 / 7 / 8)
     + a plain filler (only the 10, which is longer than 5 cycles) + the front end. Official lengths to the flare: 10.5 / 13.4 / 15.0. */
  function mcmr(n){ const rx = glbPart('bcm_mcmr', 'anoBlack'); if (!rx) return handguard({len:MCMR_LEN[n], id:1.3, fin:'anoBlack', rail:'full', prof:roundFlats(0.75,-0.05,0.6,[RIGHT,LR45,BOTTOM,LL45,LEFT]), slots:[RIGHT,LR45,BOTTOM,LL45,LEFT]});
    const XM = 2.295, P = 1.575, c = MCMR_CYCLES[n], by = {};
      // pieces told apart by their length along x (front 0.1, fill 1.0, mid 1.575, rear 2.295); gltfpack drops the node names
      [...rx.children].map(m => { m.geometry.computeBoundingBox(); return [m, m.geometry.boundingBox.max.x - m.geometry.boundingBox.min.x]; }).sort((a, b) => a[1] - b[1]).forEach(([m], i) => { by[['front','fill','mid','rear'][i]] = m; });
    const g = G(); g.add(by.rear);
    for (let i = 0; i < c; i++) { const m = i ? by.mid.clone() : by.mid; m.position.x = i * P; g.add(m); }
    const x1 = XM + c * P, fillL = MCMR_LEN[n] - x1 - 0.1;
    if (fillL > 0.02) { by.fill.position.x = x1; by.fill.scale.x = fillL; g.add(by.fill); }
    by.front.position.x = x1 + Math.max(fillL, 0); g.add(by.front); return g; }
  function rone(L){ return handguard({len:L, id:1.3, fin:'anoBlack', rail:'full', prof:roundFlats(0.75,-0.05,0.6,[RIGHT,LR45,BOTTOM,LL45,LEFT]), slots:[RIGHT,LR45,BOTTOM,LL45,LEFT],
      markY:-0.05,
      extra:(g,L) => { for (const [z,y] of [[0.76,-0.05],[-0.76,-0.05],[0,-0.81]]) cyl(g,'hole',0.18,0.04,L-0.45,y,z,z?'z':'y',16);
        for (const z of [-0.22,0.22]) cyl(g,'steel',0.16,0.45,0.45,-0.82,z,'z',16); }}); }
  /* generic 30/34 mm LPVO: same body as the Strike Eagle 1-6 profile, stretched to the scope's length */
  function lpvo(o){ const g = G(), h = o.h, s = o.len/10.5, r = o.rs, fin = o.fin || 'anoBlack';
    const P = [[5.25,0],[5.25,0.62],[5.15,0.64],[4.55,0.64],[4.4,0.59],[2.35,0.59],[2.2,0.72],[0.3,0.72],[0.15,0.59],[-1.35,0.59],[-1.9,0.82],[-3.55,0.82],[-3.6,0.78],[-4.15,0.78],[-4.2,0.85],[-4.7,0.85],[-4.75,0.82],[-5.25,0.82],[-5.25,0]].map(([x,y]) => [x*s, y*r]);
    lathe(g,fin,P,0,h);
    cyl(g,'lensCoat',0.56*r,0.02,5.24*s,h,0,'x'); cyl(g,'glass',0.74*r,0.03,-5.24*s,h,0,'x');
    cyl(g,'serrBlack',0.9*r,0.5,-3.88*s,h,0,'x',40); rbox(g,fin,0.22,0.55,0.18,0.04,-3.88*s,h+1.1*r,0);
    cyl(g,'rubber',0.86*r,0.4,-5.0*s,h,0,'x',36);
    rbox(g,fin,1.55,0.9,1.25,0.15,1.25*s,h,0);
    latheAx(g,'knurlBlack',[[0,0.42],[0.45,0.42],[0.5,0.38],[0.5,0]],'y',1.25*s,h+0.42*r+0.05,0,28); latheAx(g,'knurlBlack',[[0,0.42],[0.45,0.42],[0.5,0.38],[0.5,0]],'z',1.25*s,h,0.6,28);
    latheAx(g,'serrBlack',[[0,0.5],[0.42,0.5],[0.48,0.44],[0.48,0]],'z',1.25*s,h,-0.6,28).rotation.y = PI;
    ghostMount(g,h,6.0); return g; }

  /* Geissele SMR MK16: 1.59" wide, 2.39" tall incl. rail, 1.26" ID; M-LOK at 3/6/9 and the lower 45s; anti-rotation tabs on the upper rail */
  function mk16(L){ return handguard({len:L, id:1.26, rear:1.0, fin:'anoBlack', rail:'full', prof:octo(1.59,0.6,-1.42,0.36), slots:[RIGHT,LR45,BOTTOM,LL45,LEFT],
    extra:(g,L) => { for (const z of [-0.36,0.36]) rbox(g,'anoBlack',0.55,0.3,0.1,0.03,-0.2,0.72,z);
      for (const z of [-0.2,0.2]) cyl(g,'hole',0.07,0.05,0.5,-1.43,z,'y',10);
      rbox(g,'anoBlack2',0.3,0.5,1.45,0.05,L-0.15,-1.05,0); }}); }

  /* ================= v5 ACCESSORIES =================
     Shapes are procedural approximations of each product's real silhouette (proportions from maker specs where listed).
     Origins:  suppressor: rear (mount) face on the bore, +x forward      muzzle: barrel shoulder
               selector: selector axis on the lower                        mount: rail top, optic center (ring height = arg h)
               buis/buisf: rail top, sight base center                     light: tail end on the light's axis, +x forward
               lightmount/switch/qd/railcover: handguard side surface, +z outward     laser: rail top, +y up
               foregrip: handguard bottom surface, -y down                 sling: shown as a coil for compare; draped in view3d */
  function accessoryModels(X){
    const mk = (lines, col) => (c,w,h) => { c.fillStyle = col || 'rgba(205,208,214,.9)'; for (const [s,x,y,sz,wt] of lines) txt(c,s,x,y,sz,{weight:wt||800}); };
    // ---------- suppressors ----------
    function can(o){ const g = G(), L = o.len, R = o.dia/2, f = o.fin || 'anoBlack', rr = o.rear ?? R*0.78;
      lathe(g,f,[[0,0],[0,rr],[0.25,rr],[0.55,R],[L-0.3,R],[L-0.1,R*0.86],[L,R*0.6],[L,0.21]],0,0,0,48);
      lathe(g,'hole',[[L-0.02,0],[L-0.02,0.2],[L+0.004,0.2],[L+0.004,0]],0,0,0,20);
      if (o.collar) lathe(g,o.collarFin || 'knurlBlack',[[o.collar[0],R*0.99],[o.collar[0],R*1.03],[o.collar[1],R*1.03],[o.collar[1],R*0.99]],0,0,0,48);
      if (o.flutes) for (let i = 0; i < o.flutes; i++) { const a = i/o.flutes*PI*2 + 0.2; box(g,'hole',o.fluteLen || L*0.45,0.05,0.16,o.fluteX || L*0.6,Math.cos(a)*(R+0.003),Math.sin(a)*(R+0.003),a,0,0); }
      if (o.rings) for (const x of o.rings) lathe(g,o.ringFin || f,[[x-0.04,R],[x-0.02,R+0.025],[x+0.02,R+0.025],[x+0.04,R]],0,0,0,48);
      if (o.flats) for (const s of [-1,1]) box(g,f,0.5,R*0.9,0.06,L-0.45,0,s*(R*0.93));
      return g; }
    const sfLogo = m => [['SUREFIRE',0.06,0.15,0.16,900],[m,0.06,0.33,0.11,700]];
    // v20: suppressors built in Blender (blender/cans.py: traced lathe profiles + deep flutes/teeth/dimples); can() stays as the fallback
    const glbCan = (v, fin, fb) => glbPart('cans_' + v, fin, {tube:fin, mount:fin, cap:fin, bore:'hole'}) || fb();
    X['sf-socom556-rc2'] = () => glbCan('rc2', 'anoBlack2', () => can({len:6.4, dia:1.5, fin:'anoBlack2', rear:0.6, collar:[0.5,0.85], flats:true, logo:sfLogo('SOCOM556-RC2')}));
    X['sf-socom556-mini2'] = () => glbCan('mini2', 'anoBlack2', () => can({len:5.0, dia:1.5, fin:'anoBlack2', rear:0.6, collar:[0.5,0.85], flats:true, logo:sfLogo('SOCOM556-MINI2')}));
    X['sf-socom556-sb2'] = () => glbCan('rc2', 'anoBlack2', () => can({len:6.4, dia:1.5, fin:'anoBlack2', rear:0.6, collar:[0.5,0.85], flats:true, logo:sfLogo('SOCOM556-SB2')}));
    X['sf-socom556-rc4'] = () => glbCan('rc4', 'cerakoteGrey', () => can({len:6.3, dia:1.5, fin:'cerakoteGrey', rear:0.6, collar:[0.5,0.85], flats:true, logo:sfLogo('SOCOM556-RC4'), logoCol:'rgba(40,42,46,.9)'}));
    const daLogo = m => [['DEAD AIR',0.06,0.15,0.16,900],[m,0.06,0.33,0.12,800]];
    X['deadair-sandman-s'] = () => glbCan('sands', 'anoBlack', () => can({len:6.8, dia:1.5, fin:'anoBlack', rear:0.62, collar:[0.15,0.75], collarFin:'serrBlack', rings:[5.6], logo:daLogo('SANDMAN-S')}));
    X['deadair-sandman-l'] = () => glbCan('sandl', 'anoBlack', () => can({len:8.9, dia:1.5, fin:'anoBlack', rear:0.62, collar:[0.15,0.75], collarFin:'serrBlack', rings:[7.6], logo:daLogo('SANDMAN-L')}));
    X['rugged-razor556'] = () => glbCan('razor', 'anoBlack', () => can({len:6.4, dia:1.5, fin:'anoBlack', rear:0.62, collar:[0.15,0.6], rings:[3.6,4.3], logo:[['RUGGED',0.06,0.15,0.16,900],['RAZOR556',0.06,0.33,0.12,800]]}));
    X['hux-flow556ti'] = () => glbCan('hux', 'titanium', () => can({len:6.8, dia:1.8, fin:'titanium', rear:0.66, collar:[0.2,0.7], collarFin:'knurlBlack', flutes:10, fluteLen:2.8, fluteX:4.9, logo:[['HUXWRX',0.06,0.15,0.16,900],['FLOW 556 TI',0.06,0.33,0.11,700]], logoX:2.2, logoCol:'rgba(30,30,32,.9)'}));
    X['sico-omega300'] = () => glbCan('omega', 'anoBlack', () => can({len:6.98, dia:1.57, fin:'anoBlack', rear:0.66, rings:[0.9], logo:[['SILENCERCO',0.06,0.15,0.15,900],['OMEGA 300',0.06,0.33,0.12,800]]}));
    X['sico-saker556-asr'] = () => glbCan('saker', 'anoBlack', () => can({len:6.8, dia:1.5, fin:'anoBlack', rear:0.62, collar:[0.1,0.95], collarFin:'knurlBlack', logo:[['SILENCERCO',0.06,0.15,0.15,900],['SAKER 556',0.06,0.33,0.12,800]]}));
    X['cgs-hyperion'] = () => glbCan('hyp', 'titanium', () => can({len:9.5, dia:1.75, fin:'titanium', rear:0.66, rings:[1.2,1.8,2.4,3.0,3.6,4.2,4.8,5.4,6.0,6.6,7.2,7.8,8.4], ringFin:'titanium', logo:[['CGS',0.06,0.15,0.17,900],['HYPERION',0.06,0.33,0.12,800]], logoX:4.6, logoCol:'rgba(30,30,32,.9)'}));
    X['kac-mcq1'] = () => glbCan('mcq', 'anoBlack2', () => can({len:4.43, dia:1.5, fin:'anoBlack2', rear:0.66, collar:[0.1,0.55], logo:[['KAC',0.06,0.15,0.17,900],['MCQ-1',0.06,0.33,0.12,800]]}));
    // ---------- Wave 1 (v42) Stage 1 rough 3D mockups ----------
    const coreBody = (L,gb,j) => [[3.5,0.46],[5.5,0.41],[7.5,0.36],[gb-0.50,0.325],[gb-0.45,j],[gb+0.45,j],[gb+0.50,0.3125],[L-0.75,0.3125]];
    X['criterion-core-16'] = () => barrel({len:16, gas:'mid', journal:0.625, thread:'1/2x28', fin:'phosphate', body:coreBody});
    // v44: front coatings on the EXPS and G33/G45 see-through, so from behind the magnifier the sight window shows through.
    const seeThru = g => { if (!g) return g; g.traverse(o => { if (!o.isMesh) return; const src = o.userData.src || o.material.name || '';
      if (['lensCoat','purpleCoat','glass','lensClear'].includes(src) || o.material.name === 'glass') {
        const m = o.material.clone(); m.color.setHex(0xc8e3f5); m.metalness = 0; m.roughness = 0.08; m.envMapIntensity = 0.35;
        m.transparent = true; m.opacity = src === 'lensClear' ? 0.006 : 0.035; m.depthWrite = false;
        m.forceSinglePass = true; m.side = THREE.DoubleSide; o.material = m; o.castShadow = false;
      } }); return g; };
    X['eotech-exps3-0'] = () => seeThru(glbOptic('exps')) || OBJ['holosun-510c']();
    X['eotech-exps2-0'] = () => seeThru(glbOptic('exps')) || OBJ['holosun-510c']();
    X['aimpoint-t2'] = () => glbOptic('t2') || OBJ['aimpoint-pro-lrp']();
    X['trijicon-acog-ta31'] = () => glbOptic('acog_ta31') || OBJ['vortex-spitfire3']();
    X['sig-romeo5'] = () => glbOptic('romeo5') || OBJ['aimpoint-pro-lrp']();
    const glbStock = v => { const g = G(); bufferTube(g,false); const sx = glbPart('stocks_' + v, 'polymer', {polymer:'polymer', rubber:'rubber', polyMatte:'polyMatte', steel:'nitride'}); if (sx) { g.add(sx); return g; } return OBJ['magpul-moe-sl'](); };
    X['b5-sopmod'] = () => glbStock('b5_sopmod');
    X['b5-bravo']  = () => glbStock('b5_bravo');
    X['sb-sba3']   = () => glbStock('sba3');
    X['b5-p-grip-23'] = () => glbPart('grips_b5_p23', 'polymer', {polymer:'polymer', gripTex:'gripTex', polyMatte:'polyMatte'}) || OBJ['magpul-k2']();
    X['larue-mbt2s']  = () => trigger({base:'mbt2s', curved:true, shoe:'steel', body:'nitride', hammer:'nitride', pin:0.154, springs:true});
    X['ocl-polonium-k'] = () => glbCan('polonium_k', 'anoBlack', () => can({len:4.8, dia:1.625, fin:'anoBlack', rear:0.42}));
    // ---------- muzzle devices (suppressor mounts) ----------
    function fh(o){ const g = G(), L = o.len, R = o.r, f = o.fin || 'nitride', c = o.collar;
      lathe(g,f,[[0,0],[0,R*0.82],[0.12,R*0.82],[0.16,R],[c,R],[c+0.06,R*0.86],[L,R*0.86],[L,0.24]]);
      if (o.teeth) for (let i = 0; i < 12; i++) { const a = i/12*PI*2; box(g,f,0.12,0.05,0.07,c-0.1,Math.cos(a)*(R+0.02),Math.sin(a)*(R+0.02),a,0,0); }
      if (o.taper) lathe(g,f,[[c-0.35,R],[c-0.35,R*1.04],[c-0.05,R*1.04],[c-0.05,R]]);
      for (const s of [-1,1]) box(g,f,0.32,0.36,0.04,0.36,0,s*R*0.86);
      slotsAround(g,c+(L-c)/2+0.06,L-c-0.12,R*0.88,o.prongs || [PI*2/3,PI,PI*4/3],0.11);
      return g; }
    function brake(o){ const g = G(), L = o.len, R = o.r, f = o.fin || 'nitride', c = o.collar;
      lathe(g,f,[[0,0],[0,R*0.82],[0.12,R*0.82],[0.16,R],[c,R],[c+0.05,R*0.9],[L,R*0.9],[L,0.24]]);
      for (const s of [-1,1]) { box(g,f,0.32,0.36,0.04,0.36,0,s*R*0.86); for (let i = 0; i < o.ports; i++) cyl(g,'hole',0.1,0.06,c+0.25+i*(L-c-0.45)/Math.max(1,o.ports-1),0,s*R*0.9,'z',14); }
      return g; }
    X['sf-socom-3prong']   = () => fh({len:2.3, r:0.46, collar:0.95, teeth:true, fin:'dlc'});
    X['deadair-keymo-gov'] = () => fh({len:2.2, r:0.46, collar:0.8, taper:true, fin:'nitride', prongs:[0,PI/2,PI,PI*3/2]});
    X['rugged-m2']         = () => brake({len:1.9, r:0.46, collar:0.6, ports:3, fin:'nitride'});
    X['rugged-r3']         = () => fh({len:2.0, r:0.46, collar:0.6, fin:'nitride', prongs:[0,PI/2,PI,PI*3/2]});
    X['hux-fhqd-556']      = () => fh({len:2.3, r:0.47, collar:0.85, taper:true, fin:'nitride'});
    X['hux-mbqd-556']      = () => brake({len:2.2, r:0.47, collar:0.85, ports:3, fin:'nitride'});
    X['sico-asr-fh-556']   = () => fh({len:2.1, r:0.45, collar:0.75, teeth:true, fin:'nitride'});
    X['kac-qdc-fe']        = () => fh({len:2.4, r:0.45, collar:0.9, teeth:true, fin:'phosphate'});
    // ---------- safety selectors ----------
    function selector(o){ const g = G(), f = o.fin || 'anoBlack2';
      const lever = (s, len, w, ang) => { const l = G(); g.add(l); l.position.z = s*0.5; l.rotation.z = ang;
        latheAx(l,f,[[0,0.24],[0.08,0.24],[0.1,0.2],[0.1,0]],'z',0,0,0,24).rotation.y = s < 0 ? PI : 0;
        rbox(l,f,len,w,0.08,0.035,len/2-0.05,0,s*0.04); if (o.grip) for (let i = 0; i < 3; i++) box(l,'hole',0.03,w*0.7,0.01,len-0.2-i*0.08,0,s*0.085); };
      lever(-1, o.left, o.w || 0.2, 0); if (o.right) lever(1, o.right, (o.w || 0.2)*0.9, 0);
      return g; }
    // v21: selectors built in Blender (blender/safeties.py; not selectors.py, which shadows the stdlib module)
    const glbSel = (v, fin, fb) => glbPart('safeties_' + v, fin, {body:fin}) || fb();
    X['radian-talon']   = () => glbSel('talon', 'anoBlack2', () => selector({left:0.72, right:0.5, w:0.22, grip:true, fin:'anoBlack2'}));
    X['bad-elite-ambi'] = () => glbSel('bad', 'anoBlack', () => selector({left:0.78, right:0.55, w:0.2, grip:true, fin:'anoBlack'}));
    X['fcd-sf50q']      = () => glbSel('sf50', 'anoBlack', () => selector({left:0.65, w:0.24, grip:true, fin:'anoBlack'}));
    X['fcd-sf90']       = () => glbSel('sf90', 'anoBlack', () => selector({left:0.7, w:0.2, fin:'anoBlack'}));
    // ---------- optic mounts / risers ----------
    function ringMount(o, h){ h = h ?? o.h; const g = G(), f = o.fin || 'anoBlack', r = o.tube/25.4/2, xs = o.rings || [-0.6, 3.1];
      const b0 = xs[0] - 0.6, b1 = o.cant ? xs[0] + 1.9 : xs[1] + 0.6;
      rbox(g,f,b1-b0,0.32,1.1,0.05,(b0+b1)/2,0.14,0); box(g,f,0.18,0.1,0.84,(b0+b1)/2,-0.04,0);
      for (const x of [b0+0.5, b1-0.5]) { rbox(g,'anoBlack2',0.35,0.22,0.12,0.03,x,0.12,0.6); cyl(g,'steel',0.07,0.1,x,0.12,0.68,'z',12); }
      if (o.cant) rbox(g,f,xs[1]-xs[0]+0.4,0.3,0.7,0.06,(xs[0]+xs[1])/2,h-r-0.18,0);
      for (const x of xs) { lathe(g,f,[[x-0.28,r],[x-0.28,r+0.2],[x+0.28,r+0.2],[x+0.28,r]],0,h,0,40);
        const up = h - r - 0.25; if (up > 0.05) extZ(g,f,[[x-0.34,0.28],[x+0.34,0.28],[x+0.24,0.28+up],[x-0.24,0.28+up]],o.skel ? 0.5 : 0.75,0,[],0.03);
        for (const z of [-1,1]) cyl(g,'steel',0.06,0.16,x,h+0.08,z*(r+0.12),'y',10); }
      return g; }
    // v20: ring mounts built in Blender (blender/mounts.py, published axis heights, same ring stations as ringMount())
    const glbMount = (v, fb) => glbPart('mounts_' + v, 'anoBlack', {body:'anoBlack', screw:'anoBlack2'}) || fb();
    X['unity-fast-lpvo'] = (h) => glbMount('unity30', () => ringMount({tube:30, h:2.05, skel:true, cant:true, fin:'anoBlack', logo:[['UNITY FAST',0.05,0.11,0.11,900]]}, h));
    X['kac-30mm-mount'] = (h) => glbMount('kac30', () => ringMount({tube:30, h:1.5, fin:'anoBlack', logo:[['KAC',0.05,0.11,0.12,900]]}, h));
    X['kac-34mm-mount'] = (h) => glbMount('kac34', () => ringMount({tube:34, h:1.5, fin:'anoBlack', logo:[['KAC',0.05,0.11,0.12,900]]}, h));
    X['vortex-pec30'] = (h) => glbMount('pec30', () => ringMount({tube:30, h:1.574, cant:true, fin:'anoBlack', logo:[['VORTEX',0.05,0.11,0.12,900]]}, h));
    X['vortex-pec34'] = (h) => glbMount('pec34', () => ringMount({tube:34, h:1.574, cant:true, fin:'anoBlack', logo:[['VORTEX',0.05,0.11,0.12,900]]}, h));
    X['holosun-510c-spacer'] = () => { const g = G(); rbox(g,'anoBlack',3.2,0.25,1.25,0.04,0,0.125,0); for (const x of [-1.2,1.2]) cyl(g,'hole',0.08,0.26,x,0.13,0,'y',12); return g; };
    // ---------- back-up sights ----------
    function rearSight(g,f,up,style){ rbox(g,f,1.3,0.3,0.92,0.05,0,0.15,0); box(g,f,0.16,0.1,0.84,0,-0.04,0);
      const t = G(); g.add(t); t.position.set(-0.35,0.28,0); t.rotation.z = up ? 0 : -PI/2 + 0.08;
      extZ(t,f,[[-0.12,0],[0.12,0],[0.12,0.75],[0.05,1.0],[-0.05,1.0],[-0.12,0.75]],0.8,0,[],0.03);
      latheAx(t,f,[[0,0.2],[0.12,0.2],[0.12,0]],'x',0,0.9,0,20); cyl(t,'hole',0.045,0.3,0,0.9,0,'x',12);
      latheAx(g,'knurlBlack',[[0,0.16],[0.12,0.16],[0.14,0.12],[0.14,0]],'z',0.3,0.35,0.46,18);
      if (style === 'polymer') box(g,f,0.5,0.12,0.94,0.35,0.3,0); }
    function frontSight(g,f,up){ rbox(g,f,1.1,0.3,0.92,0.05,0,0.15,0); box(g,f,0.16,0.1,0.84,0,-0.04,0);
      const t = G(); g.add(t); t.position.set(0.3,0.28,0); t.rotation.z = up ? 0 : PI/2 - 0.08;
      extZ(t,f,[[-0.14,0],[0.14,0],[0.14,0.8],[0.3,1.25],[-0.3,1.25],[-0.14,0.8]],0.75,0,[[[-0.18,0.95],[0.18,0.95],[0.2,1.18],[-0.2,1.18]]],0.03);
      cyl(t,'steel',0.035,0.32,0,1.05,0,'y',10); }
    function sightSet(o){ const g = G(), f = o.fin || 'anoBlack', fr = G(); fr.name = 'front';
      if (o.offset) { const r = G(); r.rotation.x = PI/4; r.position.z = 0.25; g.add(r); rearSight(r,f,true); const fo = G(); fo.rotation.x = PI/4; fo.position.z = 0.25; fr.add(fo); frontSight(fo,f,true); }
      else { rearSight(g,f,o.up,o.style); frontSight(fr,f,o.up); }
      fr.position.x = 6; g.add(fr); return g; }
    // v21: BUIS built in Blender (blender/buis.py, aperture 1.42 in over the rail)
    const glbSight = (v, fin) => glbPart('buis_' + v, fin, {body:fin, knob:'knurlBlack', steel:'steel'});
    const glbSet = (v, fin, fb) => { const r = glbSight(v, fin), f = glbSight(v + 'f', fin); if (!r || !f) return fb(); const g = G(); g.add(r); f.name = 'front'; f.position.x = 6; g.add(f); return g; };
    X['magpul-mbus3-rear']   = () => glbSight('mbus3', 'polymer') || (() => { const g = G(); rearSight(g,'polymer',true,'polymer'); return g; })();
    X['magpul-mbuspro-rear'] = () => glbSight('mbuspro', 'anoBlack') || (() => { const g = G(); rearSight(g,'anoBlack',true,'steel'); return g; })();
    X['magpul-mbus3-front']  = () => { const g = G(); frontSight(g,'polymer',true); return g; };
    X['magpul-mbuspro-front']= () => { const g = G(); frontSight(g,'anoBlack',true); return g; };
    X['scalarworks-peak01']  = () => glbSet('peak01', 'anoBlack', () => sightSet({up:true, fin:'anoBlack'}));
    X['scalarworks-peak02']  = () => glbSet('peak02', 'anoBlack2', () => sightSet({up:true, fin:'anoBlack2'}));
    X['kac-45-offset']       = () => sightSet({offset:true, fin:'anoBlack'});
    // ---------- weapon lights ----------
    function wlight(o){ const g = G(), L = o.len, hr = o.head/2, br = o.body ?? 0.5, f = o.fin || 'anoBlack';
      lathe(g,f,[[0,0],[0,br*0.8],[0.08,br],[0.9,br],[0.95,br*0.92],[L-1.3,br*0.92],[L-0.95,hr],[L-0.02,hr],[L,hr*0.94],[L,0]],0,0,0,40);
      lathe(g,'knurlBlack',[[0.15,br+0.005],[0.75,br+0.005]],0,0,0,40); lathe(g,'knurlBlack',[[1.3,br*0.93],[2.2,br*0.93]],0,0,0,40);
      lathe(g,'rubber',[[-0.12,0],[-0.12,br*0.55],[0,br*0.6],[0,0]],0,0,0,24);
      cyl(g,'glass',hr*0.88,0.02,L+0.005,0,0,'x',36); lathe(g,'steel',[[L-0.35,0.08],[L-0.05,hr*0.82],[L-0.04,hr*0.82]],0,0,0,36);
      if (o.flats) for (const s of [-1,1]) box(g,f,L-1.4,0.06,br*1.2,(L-0.4)/2+0.3,s*br*0.95,0);
      if (o.clamp) { const lf = OBJ.__lift || 0;   // the handguard face is 0.62"+lift below the axis: the clamp bridges exactly that gap (no post into the handguard)
        rbox(g,f,1.4,0.42,0.75+lf,0.05,L*0.55,0,-0.245-lf/2); cyl(g,'knurlBlack',0.18,0.22,L*0.55+0.8,0,-0.3,'x',16); }
      return g; }
    // v20: SureFire Scout bodies built in Blender (blender/lights.py, traced + sized to SureFire specs); wlight() stays as the fallback
    const LFIN = {body:'anoBlack', knurl:'anoBlack', glass:'glass', reflector:'steel', rubber:'rubber'};
    const glbLight = (v, fb) => glbPart('lights_' + v, 'anoBlack', LFIN) || fb();
    const clampLight = (v, x, len, fb) => { const g = glbPart('lights_' + v, 'anoBlack', LFIN); if (!g) return fb(); const lf = OBJ.__lift || 0;   // integral rail clamp bridges the 0.62"+lift gap to the handguard face
      rbox(g,'anoBlack',len,0.42,0.75+lf,0.05,x,0,-0.245-lf/2); cyl(g,'knurlBlack',0.18,0.22,x+len/2+0.1,0,-0.3,'x',16); return g; };
    X['sf-m600df'] = () => glbLight('m600df', () => wlight({len:5.56, head:1.125, logo:[['SUREFIRE',0.05,0.12,0.13,900],['M600DF',0.05,0.26,0.09,700]]}));
    X['sf-m640dft-pro'] = () => glbLight('m640', () => wlight({len:5.9, head:1.258, logo:[['SUREFIRE',0.05,0.12,0.13,900],['M640DFT-PRO',0.05,0.26,0.09,700]]}));
    X['sf-m300c'] = () => glbLight('m300c', () => wlight({len:4.1, head:1.125, logo:[['SUREFIRE',0.05,0.12,0.13,900],['M300C',0.05,0.26,0.09,700]]}));
    X['streamlight-hlx'] = () => clampLight('hlx', 2.48, 1.26, () => wlight({len:5.7, head:1.25, flats:true, clamp:true, logo:[['STREAMLIGHT',0.05,0.12,0.12,900],['PROTAC HL-X',0.05,0.26,0.09,700]]}));
    X['cloud-rein2'] = () => clampLight('rein2', 2.2, 1.2, () => wlight({len:6.0, head:1.4, clamp:true, logo:[['CLOUD DEFENSIVE',0.05,0.12,0.11,900],['REIN 2.0',0.05,0.26,0.09,700]]}));
    X['modlite-okw'] = () => glbLight('okw', () => wlight({len:5.62, head:1.1875, logo:[['MODLITE',0.05,0.12,0.13,900],['OKW-18650',0.05,0.26,0.09,700]]}));
    // ---------- light mounts (origin = handguard side surface; light axis at LIGHT_AT[style]) ----------
    function scoutMount(o){ const g = G(), f = o.fin || 'anoBlack', [ly, lz0] = o.style === 'offset' ? [0.55, 0.42] : [0, 0.62], lz = lz0 + (OBJ.__lift || 0);   // lift: big-headed lights ride higher (view3d sets OBJ.__lift)
      rbox(g,f,1.35,0.62,0.16,0.04,0,0,0.08); if (o.iface === 'pic') rbox(g,f,1.35,0.85,0.3,0.05,0,0,0.2);
      extX(g,f,[[0.1,-0.25],[0.1,0.25],[lz-0.25,ly+0.32],[lz-0.25,ly-0.32]],1.0,-0.5);
      lathe(g,f,[[-0.45,0.52],[-0.45,0.66],[0.45,0.66],[0.45,0.52]],0,ly,lz,36);
      cyl(g,'steel',0.07,0.4,0,ly+0.62,lz,'y',10); return g; }
    X['arisaka-inline-mlok']  = () => scoutMount({style:'inline', iface:'mlok'});
    X['arisaka-offset-mlok']  = () => scoutMount({style:'offset', iface:'mlok'});
    X['arisaka-inline-pic']   = () => scoutMount({style:'inline', iface:'pic'});
    X['sf-m-mlok-s']          = () => scoutMount({style:'inline', iface:'mlok', fin:'anoBlack2'});
    X['sf-m-1913-s']          = () => scoutMount({style:'inline', iface:'pic', fin:'anoBlack2'});
    X['kac-mlok-scout']       = () => scoutMount({style:'offset', iface:'mlok', fin:'anoBlack2'});
    // ---------- pressure switches (origin = handguard side surface, +z out) ----------
    function pad(o){ const g = G(); rbox(g,'anoBlack',o.l+0.2,o.h+0.12,0.12,0.04,0,0,0.06); rbox(g,'rubber',o.l,o.h,o.t || 0.2,0.06,0,0,0.12+(o.t || 0.2)/2);
      if (o.buttons) for (const x of o.buttons) cyl(g,'rubber',0.16,0.12,x,0,0.38,'z',18);
      if (o.round) { cyl(g,'anoBlack',0.42,0.16,0,0,0.12,'z',28); cyl(g,'rubber',0.34,0.14,0,0,0.26,'z',28); }
      return g; }
    X['unity-axon']          = () => pad({l:1.3, h:0.5, buttons:[-0.3,0.3]});
    X['unity-axon-sl']       = () => pad({l:1.0, h:0.45, buttons:[0]});
    X['unity-axon-xl']       = () => pad({l:1.6, h:0.55, buttons:[-0.45,0,0.45]});
    X['unity-modbutton-lite']= () => pad({l:0.8, h:0.4});
    X['unity-hot-button']    = () => pad({l:0.1, h:0.1, t:0.02, round:true});
    X['sf-st07']             = () => pad({l:2.3, h:0.45, t:0.14});
    X['sf-xm07']             = () => pad({l:1.4, h:0.5, buttons:[0]});
    X['sf-ds-sr07']          = () => pad({l:1.6, h:0.5, buttons:[-0.35,0.35]});
    // ---------- lasers / IR (origin = rail top, +y up) ----------
    function laserBox(o){ const g = G(), L = o.l, H = o.h, W = o.w, f = o.fin || 'anoBlack', y = 0.3 + H/2;
      box(g,f,L*0.7,0.32,0.95,0,0.14,0); box(g,f,0.18,0.1,0.84,0,-0.04,0);
      rbox(g,f,L,H,W,0.1,0,y,0);
      const ap = o.apertures || [[0,0.22,0.2],[0,-0.22,0.2]];
      for (const [z,dy,r] of ap) { cyl(g,'hole',r+0.04,0.06,L/2+0.01,y+dy,z,'x',24); cyl(g,o.lens || 'lensCoat',r,0.02,L/2+0.03,y+dy,z,'x',24); }
      for (const [x,yy,z,r,ax] of (o.knobs || [[-L*0.2,y+H/2,0,0.2,'y'],[-L*0.2,y,W/2,0.2,'z']])) latheAx(g,'knurlBlack',[[0,r],[0.12,r],[0.14,r*0.8],[0.14,0]],ax,x,yy,z,20);
      rbox(g,'rubber',0.5,0.3,0.12,0.04,-L*0.35,y,W/2+0.04);
      return g; }
    // v21: lasers built in Blender (blender/lasers.py, published L x W x H)
    const glbLaser = (v, fin, fb) => glbPart('lasers_' + v, fin, {body:fin, knurl:'knurlBlack', glass:'glass', lens:'lensCoat', reflector:'steel', screw:'anoBlack2', brass:'brass', amber:'amberLens'}) || fb();
    X['holosun-le321-gr'] = () => glbLaser('le321', 'anoBlack', () => laserBox({l:3.1, h:1.0, w:1.35, apertures:[[0,0.2,0.17],[-0.3,-0.2,0.17],[0.3,-0.2,0.17]], logo:[['HOLOSUN',0.04,0.12,0.11,900]]}));
    X['holosun-le221-gr'] = () => glbLaser('le221', 'anoBlack', () => laserBox({l:2.3, h:0.75, w:1.0, fin:'titanium', apertures:[[-0.2,0,0.15],[0.2,0,0.15]], logo:[['HOLOSUN',0.04,0.12,0.1,900]]}));
    X['holosun-le420-gr'] = () => glbLaser('le420', 'anoBlack', () => laserBox({l:3.4, h:1.15, w:1.45, apertures:[[0,0.22,0.3],[-0.35,-0.25,0.15],[0.35,-0.25,0.15]], logo:[['HOLOSUN',0.04,0.12,0.11,900]]}));
    X['steiner-dbal-i2']  = () => glbLaser('dbal', 'ddc', () => laserBox({l:3.6, h:1.2, w:1.5, fin:'anoBlack2', apertures:[[0,0.25,0.22],[-0.35,-0.25,0.14],[0.35,-0.25,0.14]], logo:[['STEINER',0.04,0.12,0.11,900],['DBAL-I2',0.6,0.12,0.09,700]]}));
    // ---------- foregrips / hand stops (origin = handguard bottom, -y down) ----------
    function grip2(o){ const g = G(), f = o.fin || 'polymer';
      extZ(g,'anoBlack2',[[-o.base/2,0],[o.base/2,0],[o.base/2,-0.12],[-o.base/2,-0.12]],0.5,0,[],0.02);
      extZ(g,f,o.prof,o.w || 0.85,0,[],0.08);
      if (o.ribs) for (let i = 0; i < o.ribs; i++) box(g,'polyMatte',0.06,0.04,(o.w || 0.85)+0.02,o.ribX + i*0.18,o.ribY - i*0.04,0);
      return g; }
    // v21: foregrips / hand stops built in Blender (blender/fgrips.py)
    const glbFG = (v, fin, fb) => glbPart('fgrips_' + v, fin, {body:fin, base:'anoBlack2'}) || fb();
    X['magpul-afg-mlok']      = () => glbFG('afg', 'polymer', () => grip2({base:2.6, prof:[[-1.6,-0.08],[1.4,-0.08],[0.9,-0.5],[-0.4,-1.05],[-1.6,-0.4]], w:1.05, ribs:5, ribX:-0.9, ribY:-0.75}));
    X['magpul-mvg-mlok']      = () => glbFG('mvg', 'polymer', () => grip2({base:1.6, prof:[[-0.6,-0.08],[0.6,-0.08],[0.55,-1.0],[0.62,-3.0],[0.45,-3.3],[-0.5,-3.3],[-0.62,-3.0],[-0.5,-1.0]], w:1.1}));
    X['magpul-handstop-mlok'] = () => glbFG('hs', 'polymer', () => grip2({base:1.7, prof:[[-0.8,-0.08],[0.8,-0.08],[0.7,-0.7],[0.45,-0.8],[-0.75,-0.25]], w:0.9}));
    X['bcm-vg-mod3-mlok']     = () => glbFG('vg3', 'polymer', () => grip2({base:1.5, prof:[[-0.6,-0.08],[0.6,-0.08],[0.5,-2.0],[0.3,-2.2],[-0.45,-2.2],[-0.55,-2.0]], w:1.0}));
    X['bcm-kag-mlok']         = () => glbFG('kag', 'polymer', () => grip2({base:2.2, prof:[[-1.2,-0.08],[1.1,-0.08],[0.9,-0.55],[0.6,-0.75],[-1.15,-0.3]], w:0.95}));
    X['arisaka-handstop-mlok']= () => glbFG('ahs', 'anoBlack', () => grip2({base:1.4, fin:'anoBlack', prof:[[-0.7,-0.08],[0.7,-0.08],[0.62,-0.62],[0.4,-0.72],[-0.68,-0.22]], w:0.75}));
    X['arisaka-vg-mlok']      = () => glbFG('avg', 'anoBlack', () => grip2({base:1.4, fin:'anoBlack', prof:[[-0.55,-0.08],[0.55,-0.08],[0.48,-1.8],[0.3,-1.95],[-0.4,-1.95],[-0.5,-1.8]], w:0.85}));
    X['kac-fwd-grip']         = () => grip2({base:1.8, prof:[[-0.8,-0.08],[0.8,-0.08],[0.5,-1.0],[0.3,-3.2],[-0.2,-3.35],[-0.75,-3.1],[-0.55,-1.0]], w:1.05, ribs:4, ribX:0.25, ribY:-1.5});
    // ---------- QD sling mounts (origin = handguard side surface, +z out) ----------
    function qdMount(o){ const g = G(), f = o.fin || 'anoBlack';
      rbox(g,f,o.l || 1.35,0.62,0.14,0.04,0,0,0.07); lathe(g,f,[[0,0.34],[0.32,0.34],[0.32,0.2],[0,0.2]],0,0,0,28).rotation.y = -PI/2;
      latheAx(g,f,[[0,0.36],[0.32,0.36],[0.34,0.3],[0.34,0]],'z',0,0,0.1,28); cyl(g,'hole',0.18,0.05,0,0,0.45,'z',20); return g; }
    X['magpul-mlok-qd'] = () => qdMount({});
    X['bcm-mcmr-sm']    = () => qdMount({l:1.2});
    X['kac-mlok-qd']    = () => qdMount({l:1.5, fin:'anoBlack2'});
    X['magpul-asap-qd'] = () => { const g = G(); rbox(g,'anoBlack',0.2,1.5,1.7,0.05,0,0,0); latheAx(g,'anoBlack',[[0,0.36],[0.3,0.36],[0.32,0.3],[0.32,0]],'z',0,-0.4,0.75,24); cyl(g,'hole',0.18,0.05,0,-0.4,1.08,'z',20); return g; };
    // ---------- rail covers (origin = handguard side surface, +z out; one panel) ----------
    X['magpul-mlok-cover-t1'] = () => { const g = G(); rbox(g,'polymer',2.9,0.5,0.1,0.04,0,0,0.05); for (let i = 0; i < 8; i++) box(g,'polyMatte',0.08,0.42,0.03,-1.15+i*0.33,0,0.11); return g; };
    X['magpul-mlok-cover-t2'] = () => { const g = G(); rbox(g,'polymer',1.45,0.42,0.07,0.03,0,0,0.035); return g; };
    X['kac-rail-panel-11']    = () => { const g = G(); rbox(g,'polymer',4.3,0.78,0.12,0.03,0,0,0.06); for (let i = 0; i < 11; i++) box(g,'polyMatte',0.18,0.72,0.08,-1.97+i*0.394,0,0.15); return g; };
    // ---------- slings (compare view: coiled; on the rifle view3d drapes a strap) ----------
    function slingCoil(o){ const g = G(), f = o.fin || 'polyMatte';
      const pts = []; for (let i = 0; i <= 64; i++) { const a = i/64*PI*2; pts.push(new THREE.Vector3(Math.cos(a)*3.2, Math.sin(a)*1.6, (i/64)*0.6)); }
      const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 96, 0.5, 4, false); geo.scale(1,1,0.12); mesh(g,geo,f);
      for (const x of [-1.5, 1.5]) rbox(g,'polymer',0.6,1.3,0.25,0.06,x,-1.6,0.04);
      if (o.qd) for (const x of [-2.6, 2.6]) { latheAx(g,'nitride',[[0,0.26],[0.12,0.26],[0.14,0.2],[0.14,0]],'z',x,-1.0,0.1,20); }
      if (o.padded) rbox(g,'polyMatte',2.4,0.7,0.3,0.15,0,1.6,0);
      return g; }
    X['magpul-ms1']        = () => slingCoil({});
    X['magpul-ms1-qdm']    = () => slingCoil({qd:true});
    X['magpul-ms3-gen2']   = () => slingCoil({});
    X['magpul-ms4-qd']     = () => slingCoil({qd:true});
    X['bfg-vickers']       = () => slingCoil({fin:'polymer'});
    X['bfg-vickers-padded']= () => slingCoil({fin:'polymer', padded:true});
  }
}
