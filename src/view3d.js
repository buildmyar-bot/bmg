/* ============================ 3D VIEW ============================ */
let scene3d = null;
function init3D(){
  const {THREE, OrbitControls, RoomEnvironment, mergeGeometries} = window;
  if (!THREE || !OrbitControls) { $('#glFail').style.display = 'flex'; $('#glFail').textContent = '3D library failed to load. The builder still works.'; return; }
  const host = $('#view');
  let renderer;
  try { renderer = new THREE.WebGLRenderer({antialias:true, alpha:true, preserveDrawingBuffer:true}); }
  catch { $('#glFail').style.display = 'flex'; return; }
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.92;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  // soft contact shadows from the key light onto a shadow-catcher floor
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  host.prepend(renderer.domElement);
  const scene = new THREE.Scene();
  // studio environment: image-based lighting gives anodized / nitride / steel finishes real reflections
  try { const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(renderer), 0.03).texture; scene.environmentIntensity = 0.55; } catch {}
  const camera = new THREE.PerspectiveCamera(32, 1, 0.1, 500);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.minDistance = 4; controls.maxDistance = 200;
  // three-point studio rig: warm key (casts the shadow), cool fill, bright rim to pick out edges on black parts
  scene.add(new THREE.HemisphereLight(0xdfe8f5, 0x1a1d22, 0.3));
  const key = new THREE.DirectionalLight(0xfff4e6, 1.9); key.position.set(8, 26, 16); key.castShadow = true;
  key.shadow.mapSize.set(2048, 1024); key.shadow.radius = 6; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
  Object.assign(key.shadow.camera, {left:-26, right:26, top:16, bottom:-16, near:1, far:90}); key.target.position.set(7, -3, 0); scene.add(key, key.target);
  const fill = new THREE.DirectionalLight(0xc8d8ff, 0.7); fill.position.set(-6, 6, 20); scene.add(fill);
  const rim = new THREE.DirectionalLight(0xbfd4ff, 1.6); rim.position.set(-14, 10, -16); scene.add(rim);
  const fillL = new THREE.DirectionalLight(0xe6ecf5, 0.55); fillL.position.set(6, 6, -20); scene.add(fillL);   // soft fill for the left side
  const top = new THREE.DirectionalLight(0xffffff, 0.6); top.position.set(10, 30, -4); scene.add(top);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(160, 90), new THREE.ShadowMaterial({opacity:0.32}));
  floor.rotation.x = -Math.PI/2; floor.position.y = -9; floor.receiveShadow = true; scene.add(floor);
  const grid = new THREE.GridHelper(120, 60, 0x3d4237, 0x2a2e26); grid.position.y = -9.01; grid.material.transparent = true; grid.material.opacity = 0.35; scene.add(grid);
  const gun = new THREE.Group(), show = new THREE.Group(); scene.add(gun, show);
  let dirty = 4; const redraw = () => { dirty = Math.max(dirty, 2); };
  controls.addEventListener('change', redraw);

  const KIT = buildModelKit(THREE, mergeGeometries), MODELS = buildModels(KIT);
  const slotColor = Object.fromEntries(CAT.slots.map(s => [s.id, s.color]));
  let meshes = [], compareSlot = null;

  const CLIP_SLOTS = {mag:1, trigger:1, stock:1, grip:1};
  // polymer furniture that changes with the chosen factory color (metal hardware, rubber pads, windows and logos keep theirs)
  const RECOLOR = {polymer:1, polyMatte:1, gripTex:1, softTouch:1};
  function clipToLower(mat, k, mx, foot){
    mat.userData.lowerK = k; mat.userData.magX = mx; mat.userData.magFoot = foot;
    mat.customProgramCacheKey = () => 'lower-interior-clip';
    mat.onBeforeCompile = shader => {
      shader.uniforms.uLowerK = { value: mat.userData.lowerK }; shader.uniforms.uMagX = { value: mat.userData.magX }; shader.uniforms.uMagFoot = { value: new THREE.Vector2(...mat.userData.magFoot) };
      shader.vertexShader = shader.vertexShader
        .replace('#include <project_vertex>', '#include <project_vertex>\nvLowerP = (modelMatrix * vec4(transformed, 1.0)).xyz;')
        .replace('void main() {', 'varying vec3 vLowerP;\nvoid main() {');
      shader.fragmentShader = shader.fragmentShader
        .replace('void main() {', 'varying vec3 vLowerP;\nuniform float uLowerK;\nuniform float uMagX;\nuniform vec2 uMagFoot;\nvoid main() {')
        .replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
        {
          float k = uLowerK; vec3 p = vLowerP + vec3(0.0, 0.15*k, 0.0);   // lower-group frame (pins at -0.72)
          float yTop = -0.48*k, yMouth = -2.92*k, xMid = uMagX*k;
          float xIn = 1.22*k, zFoot = 0.95*k;
          float zIn = p.y > -1.02*k ? 0.40*k : 0.51*k;
          bool magBand = p.y < yTop && p.y > yMouth && p.x > xMid - uMagFoot.x*k && p.x < xMid + uMagFoot.y*k && abs(p.z) < zFoot;
          bool magCav  = abs(p.x-xMid) < xIn && abs(p.z) < zIn;
          if (magBand && !magCav) discard;
          bool bufBand = p.x > -0.85*k && p.x < 0.35*k && abs(vLowerP.y) < 0.80*k && abs(p.z) < 0.80*k;   // buffer tower: about the bore
          bool bufCav  = length(vLowerP.yz) < 0.52*k;
          if (bufBand && !bufCav) discard;
          bool trgBand = p.y < -0.55*k && p.y > -1.58*k && p.x > 1.70*k && p.x < 4.55*k && abs(p.z) < 0.58*k;
          bool trgCav  = abs(p.z) < 0.22*k;
          if (trgBand && !trgCav) discard;
          bool grpBand = p.y < -0.55*k && p.y > -1.55*k && p.x > 0.80*k && p.x < 2.20*k && abs(p.z) < 0.55*k;
          bool grpCav  = abs(p.z) < 0.22*k;
          if (grpBand && !grpCav) discard;
        }`);
    };
  }
  function tag(obj, slot, id){ const k = part('lower')?.spec.platform === 'ar10' ? 1.12 : 1;
    const fc = finishHex(id);
    obj.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); if (CLIP_SLOTS[slot]) clipToLower(o.material, k, magX(), magFoot());
      if (fc != null && RECOLOR[o.material.name]) o.material.color.setHex(fc);
      if (!o.material.transparent) { o.castShadow = true; o.receiveShadow = true; }
      const nd = o.userData.node; o.userData = {slot, id, baseOpacity: o.material.opacity, baseTransparent: o.material.transparent}; if (nd !== undefined) o.userData.node = nd; meshes.push(o); } }); }
  function dispose(group){ group.traverse(o => { if (o.isLineSegments) { o.geometry.dispose(); o.material.dispose(); } if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } }); group.clear(); }
  const lowerFrame = () => MODELS.frames?.[part('lower')?.id] || {};   // a receiver can move the magwell / selector to where they really are
  const magX = () => lowerFrame().mag?.[0] ?? 5.62;
  const magFoot = () => lowerFrame().magFoot || [1.90, 1.90];   // magwell outer extent behind / ahead of the magazine centre
  // Real-world frame (v10): bore centreline y 0; the lower group (lower, grip, trigger, mag, selector, LPK) is modelled with its
  // pins at y -0.72 and is placed LOWER_DY lower, so the takedown/pivot pins sit 0.87" below the bore as on a real AR-15.
  // Flat-top rail top 1.17" above the bore (rail base 0.803"); charging handle centred 1.04".
  const LOWER_DY = -0.15;
  function frame(k){ const lf = lowerFrame(), mag = lf.mag || [5.62,-0.62], sel = lf.sel || [1.55,-0.95], ly = LOWER_DY*k;
    return {front:7.1*k, boltFace:5.6*k, railTop:1.17*k, rear:-0.62*k, ly, grip:[1.5*k,-1.95*k+ly], trig:[2.95*k,-1.2*k+ly], mag:[mag[0]*k,mag[1]*k+ly], chY:1.04*k, optX:3.0*k, sel:[sel[0]*k,sel[1]*k+ly]}; }
  // Handguard envelope (filled in rebuild after the handguard is placed) so rail accessories sit on its real faces
  let HG = null;
  const PI = Math.PI;
  const LIGHT_AT = {inline:[0, 0.62], offset:[0.55, 0.42]};   // light axis relative to the mount's side face (y, z)
  // Parts with no model of their own (the included-only parts, new fit-critical slots) come from MODELS.gen(slot, part)
  const modelOf = (slot, p) => MODELS[p.id]?.() || MODELS.gen?.(slot, p) || null;
  // A light head wider than the mount's 0.62" axis height would dip into the handguard: lift light + mount (+ switch cable) out by the difference
  const HEADR = {};
  const SWHALF = {}, SWX = 3.2;   // pressure switch sits 3.2" behind the handguard front: clear of a front QD/sling mount
  function lightPosX(F, H, len){   // light sits just behind the handguard end; short handguards let it overhang so it clears the pressure switch
    const base = H.end - len - 0.35, sw = part('switch'); if (!sw) return base;
    if (SWHALF[sw.id] === undefined) { const t = modelOf('switch', sw); if (!t) return base; const b = new THREE.Box3().setFromObject(t); SWHALF[sw.id] = (b.max.x - b.min.x)/2; t.traverse(o => o.geometry?.dispose()); }
    return Math.max(base, F.front + SWX + SWHALF[sw.id] + 0.35); }
  function lightLift(){ const lp = part('light'); if (!lp) return 0;
    if (HEADR[lp.id] === undefined) { MODELS.__lift = 0; const t = modelOf('light', lp); if (!t) return 0; const b = new THREE.Box3().setFromObject(t); HEADR[lp.id] = (b.max.y - b.min.y)/2; t.traverse(o => o.geometry?.dispose()); }
    return Math.max(0, HEADR[lp.id] + 0.05 - (LIGHT_AT[part('lightmount')?.spec.style] || [0, 0.62])[1]); }
  // Small internal parts are only drawn when their slot is selected (the stock, lower and handguard fade so you can see them)
  const IDLE_HIDDEN = {lpk:1, bufftube:1, buffer:1, bufferspring:1, castlenut:1, endplate:1, barrelnut:1};
  const FADE_FOR = {bufftube:['stock','lower'], buffer:['stock','lower'], bufferspring:['stock','lower'], castlenut:['stock'], endplate:['stock'],
    gasblock:['handguard','upper'], gastube:['handguard','upper'], barrelnut:['handguard','upper']};
  const GASPOS = {carbine:6.0, mid:8.0, rifle:12.0};
  function place(slot, p, F){
    const LIFT = lightLift(); MODELS.__lift = (slot === 'light' || slot === 'lightmount') ? LIFT : 0;
    const m = modelOf(slot, p); MODELS.__lift = 0; if (!m) return null;
    const mount = part('mount'), optic = part('optic');
    const bl = part('barrel')?.spec.length ?? 16, muzzleX0 = F.boltFace + bl - 0.6,   // thread shoulder: devices and direct-thread cans cover the 0.6" of threads
      H = HG || {end:F.front + 13, z:0.8, bot:-0.8, top:F.railTop},
      muzzleX = HG ? Math.max(muzzleX0, HG.end + 0.03) : muzzleX0;   // a handguard that runs past the thread shoulder pushes the device out beyond its end
    const pos = {lower:[0,F.ly], upper:[0,0], barrel:[F.boltFace,0], bcg:[F.boltFace,0], handguard:[F.front,0], stock:[F.rear,0],
      grip:F.grip, trigger:F.trig, charging:[0,F.chY], optic:[F.optX,F.railTop], mag:F.mag, muzzle:[muzzleX, 0], selector:F.sel, mount:[F.optX,F.railTop],
      gasblock:[F.boltFace + 1.5 + GASPOS[part('barrel')?.spec.gas || 'mid'], 0], gastube:[F.boltFace, 0], barrelnut:[F.front, 0],
      lpk:[0,F.ly], bufftube:[F.rear,0], buffer:[F.rear,0], bufferspring:[F.rear,0], castlenut:[F.rear,0], endplate:[F.rear,0], washer:[muzzleX, 0]}[slot];
    if (slot === 'barrel') for (const n of ['gasblockB','gastubeB']) m.getObjectByName(n)?.removeFromParent();   // the chosen gas block / tube parts are drawn instead
    if (pos) m.position.set(pos[0], pos[1], 0);
    // With a magnifier, move the whole optic group forward so the magnifier clears the charging handle; the gap stays the same.
    // The Aimpoint PRO and (on AR-15) Holosun 510C sights put the magnifier closer to the charging handle and need a larger shift.
    const ar10 = part('lower')?.spec.platform === 'ar10';
    const magShift = !part('magnifier') ? 0 : optic?.id === 'aimpoint-pro-fast' ? (ar10 ? 2.0 : 2.3) : optic?.id === 'aimpoint-pro-lrp' ? (ar10 ? 1.2 : 1.6) : !ar10 && ['holosun-510c','holosun-he510c-gr'].includes(optic?.id) ? 1.1 : 1;
    const rearFit = part('magnifier') ? rearSightFit({magnifier:part('magnifier'),buis:part('buis'),optic,mount,lower:part('lower')}) : null;
    if (slot === 'optic' || (slot === 'mount' && optic)) m.position.x += magShift + (rearFit?.fits ? rearFit.optic : 0);
    if (slot === 'mag') m.rotation.z = -0.04;
    if (slot === 'optic') {
      if (mount?.spec.kind === 'rings' && optic.spec.tube) { { const dead = []; m.traverse(o => { if (o.name === 'ghost') dead.push(o); }); dead.forEach(o => o.removeFromParent()); }   /* drop the stand-in mount: highlight() resets mesh visibility, so hiding it did not stick */ m.position.y += mount.spec.height - optic.spec.height; }
      if (mount?.spec.kind === 'riser' && mount.spec.fits.includes(optic.id)) m.position.y += mount.spec.adds;
    }
    if (slot === 'suppressor') { const dt = p.spec.mounts.includes('direct'), mz = part('muzzle'); m.position.set(muzzleX + (dt || !mz ? 0 : 0.3), 0, 0); }
    if (slot === 'magnifier') {   // Wave 2: on the top rail directly behind the optic (optic origin = its center); rear BUIS sits at x 0.8
      m.updateMatrixWorld(true); const mb = new THREE.Box3().setFromObject(m);
      let rear = F.optX - 1.6; const om = optic ? modelOf('optic', optic) : null;
      if (om) { om.updateMatrixWorld(true); rear = new THREE.Box3().setFromObject(om).min.x + F.optX; om.traverse(o => o.geometry?.dispose()); }
      m.position.set(rear - 0.15 - mb.max.x + magShift + (rearFit?.fits ? rearFit.magnifier : 0), F.railTop, 0);
      // Height: clamp stays on the rail; the upper body moves to the closer of the two real mount positions, and the spacer follows.
      { const dy = magnifierSetup({optic, mount}).axis - MAG_POS.model;
        const SB = 0.67, ST = 1.115;
        m.traverse(o => { if (!o.isMesh) return; const n = o.userData.node;
          if (n === 'mag_upper') o.position.y += dy;
          else if (n === 'mag_spacer') { const k = (ST + dy - SB) / (ST - SB); const pos = o.geometry.attributes.position;
            for (let i = 0; i < pos.count; i++) pos.setY(i, SB + (pos.getY(i) - SB) * k);
            pos.needsUpdate = true; o.geometry.computeBoundingBox(); o.geometry.computeBoundingSphere(); } });
      } }
    if (slot === 'buis') { m.position.set(0.8, F.railTop, 0); const fr = m.getObjectByName('front'); if (fr) fr.position.x = H.end - 0.7 - 0.8;   // rear sight starts just ahead of the charging-handle latch
      if (rearFit?.fits && rearFit.folded) {
        // Fold the rear sight forward under the magnifier when it cannot fit upright; the base stays at the back of the rail.
        const peak = p.id === 'scalarworks-peak02', hx = peak ? -0.15 : -0.30, hy = peak ? 0.45 : 0.30;
        const rear = peak ? m.children.find(c => c !== fr) : m;
        if (rear) for (const c of rear.children) {
          if (c === fr) continue;
          if (c.isMesh && c.userData.node !== undefined) {
            c.geometry.computeBoundingBox();
            if (c.geometry.boundingBox.max.y > 0.7) {
              const dx = c.position.x - hx, dy = c.position.y - hy;
              c.rotation.z = -Math.PI / 2;
              c.position.x = hx + dy; c.position.y = hy - dx;
            }
          } else if (!c.isMesh && c.children.length && c.position.x !== 0) c.rotation.z = -Math.PI / 2;   // procedural stand-in while the model loads
        }
      }
      // 45° offset rear sight + magnifier: the magnifier takes the rear of the top rail, so show the offset rear sight just ahead of the optic
      // (a real mounting spot: offset sights are used from the side, so the optic does not block them). The front sight stays at the front.
      if (part('magnifier') && p.spec.style === 'offset') {
        let front;
        const om = optic ? modelOf('optic', optic) : null;
        if (om) { om.updateMatrixWorld(true); front = new THREE.Box3().setFromObject(om).max.x + F.optX + magShift; om.traverse(o => o.geometry?.dispose()); }
        else front = F.optX - 0.75;   // no optic: magnifier front (see magnifier placement above, rear = F.optX - 1.6, 0.15 gap, +1 shift)
        m.updateMatrixWorld(true);
        const rb = new THREE.Box3();
        for (const c of m.children) if (c !== fr) rb.union(new THREE.Box3().setFromObject(c));
        if (!m.children.some(c => c !== fr)) rb.setFromObject(m);
        const dx = front + 0.15 - rb.min.x;
        if (dx > 0) { m.position.x += dx; if (fr) fr.position.x -= dx; }
      } }
    if (slot === 'buisf') m.position.set(H.end - 0.7, H.top, 0);
    const lm = part('lightmount'), light = part('light'), lightX = lightPosX(F, H, light?.spec.len ?? 6);
    if (slot === 'light') { const at = LIGHT_AT[lm?.spec.style] || [0, 0.62]; m.position.set(lightX, -0.05 + at[0], H.z + at[1] + LIFT + (p.id === 'modlite-plhv2' ? 0.10 : 0)); }
    if (slot === 'lightmount') m.position.set(lightX + (light?.spec.len ?? 6)*0.42, -0.05, H.z);
    if (slot === 'switch') m.position.set(F.front + SWX, 0.18, H.z);
    if (slot === 'laser') { m.position.set(0, 0, 0); m.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(m), L = bb.max.x - bb.min.x || 3.85;   // v26: real model length; y = 0 is the rail top, jaws sit in the rail slot
      m.position.set(H.end - L/2 - (bb.max.x + bb.min.x)/2 - (part('buis') || part('buisf') ? 1.5 : 0.25), H.top, 0); }   // leave the front-sight base its spot
    if (slot === 'foregrip') m.position.set(F.front + Math.min(4.2, (H.end - F.front)*0.45), H.bot, 0);
    if (slot === 'qd') { if (p.spec.iface === 'endplate') m.position.set(F.rear - 0.12, -0.15, 0.55); else m.position.set(F.front + 1.1, -0.3, H.z); }
    if (slot === 'railcover') m.position.set(F.front + (part('switch') ? 6.1 : 4.9), -0.3, H.z);   // clear of the pressure switch
    return m; }
  // Pieces that depend on several parts: switch cable, sling strap, extra rail-cover panels
  function extras(F){
    const out = [], sw = part('switch'), light = part('light'), sl = part('sling'), rc = part('railcover'), H = HG;
    if (sw && light && H) { const lx = lightPosX(F, H, light.spec.len), at = LIGHT_AT[part('lightmount')?.spec.style] || [0, 0.62];
      // Short handguards push the light forward past the switch, so the spline's control points are out of x order and it loops forward into the light
      // body. Then route the cable as straight runs with rounded corners instead: forward beside the rail, back to 0.7" behind the tail, in to the tail plug.
      const cp = [new THREE.Vector3(F.front + SWX + 0.7, 0.18, H.z + 0.2), new THREE.Vector3(F.front + SWX + 1.6, 0.0, H.z + 0.12),
        new THREE.Vector3(lx - 0.6, -0.05 + at[0], H.z + at[1] + lightLift() - 0.3), new THREE.Vector3(lx - 0.15, -0.05 + at[0], H.z + at[1] + lightLift())];
      let c;
      if (lx - 0.15 < F.front + SWX + 1.6 + 0.3) {
        const ym = -0.05 + at[0], xf = Math.min(F.front + SWX + 1.6, lx - 0.45), poly = [cp[0], new THREE.Vector3(xf, ym, H.z + 0.12), new THREE.Vector3(Math.min(lx - 0.7, xf), ym, H.z + 0.12), cp[3]];
        c = new THREE.CurvePath();
        for (let i = 0; i + 1 < poly.length; i++) c.add(new THREE.LineCurve3(poly[i], poly[i + 1]));
      } else c = new THREE.CatmullRomCurve3(cp);
      out.push(['switch', sw.id, new THREE.Mesh(new THREE.TubeGeometry(c, 40, 0.06, 8, false), new THREE.MeshStandardMaterial({color:0x111111, roughness:0.8}))]); }
    if (rc && rc.spec.kind !== 'kac' && H) { if (!light) { const m = MODELS[rc.id](); m.position.set(F.front + 7.4, -0.3, H.z); out.push(['railcover', rc.id, m]); }   // the light and its mount own this stretch of the side rail
     
      const b = MODELS[rc.id](); b.rotation.x = PI/2; b.position.set(F.front + 7.0, H.bot, 0); out.push(['railcover', rc.id, b]); }
    if (sl && H) { const q = part('qd'), zc = 1.5, front = q && q.spec.iface === 'endplate' ? new THREE.Vector2(H.end - 1.5, H.bot) : new THREE.Vector2(F.front + 1.1, -0.3);
      const rearPt = q?.spec.iface === 'endplate' ? new THREE.Vector2(F.rear - 0.12, -0.15) : new THREE.Vector2(F.rear - 7.4, -1.0);
      const curve = new THREE.SplineCurve([front, new THREE.Vector2(front.x - 3, -3.6), new THREE.Vector2((front.x + rearPt.x)/2, -5.2), new THREE.Vector2(rearPt.x + 3, -3.4), rearPt]);
      const n = 120, w = 1.25, pos = [], idx = [];   // flat 1.25" strap, broad face toward the viewer
      for (let i = 0; i <= n; i++) { const u = i/n, p0 = curve.getPoint(u), tg = curve.getTangent(u), nx = -tg.y*w/2, ny = tg.x*w/2;
        pos.push(p0.x + nx, p0.y + ny, zc, p0.x - nx, p0.y - ny, zc); if (i < n) { const k = i*2; idx.push(k, k+1, k+2, k+1, k+3, k+2); } }
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals();
      out.push(['sling', sl.id, new THREE.Mesh(geo, new THREE.MeshStandardMaterial({color:sl.brand === 'Blue Force Gear' ? 0x2e302c : 0x1f2022, roughness:0.95, side:THREE.DoubleSide}))]);
      for (const [pt, x] of [[front, 0], [rearPt, 1]]) { const m = new THREE.Mesh(new THREE.TorusGeometry(0.3, 0.07, 8, 20), new THREE.MeshStandardMaterial({color:0x151618, metalness:0.6, roughness:0.4})); m.position.set(pt.x, pt.y, zc - 0.4); out.push(['sling', sl.id, m]); } }
    return out; }

  // Placeholder outline for a missing core part (lower or upper) when parts that sit on it are already picked, so nothing looks like it is floating.
  // Drawn as faint edges only (not clickable, not highlighted); the outline is a typical stripped receiver.
  function ghostOf(slot, F){
    const rep = CAT.parts[slot].find(x => x.spec && !x.spec.complete && x.spec.platform !== 'ar10'); if (!rep) return;
    const m = place(slot, rep, F); if (!m) return;
    m.updateMatrixWorld(true);
    const mat = new THREE.LineBasicMaterial({color:0x8da0b4, transparent:true, opacity:0.32, depthWrite:false});
    m.traverse(o => { if (!o.isMesh || !o.geometry || o.material?.transparent) return;
      const ln = new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 28), mat); ln.matrixAutoUpdate = false; ln.matrix.copy(o.matrixWorld); ln.raycast = () => {}; gun.add(ln); });
    m.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose?.(); } });
  }
  function ghosts(F){
    const picked = CAT.slots.filter(s => part(s.id));
    if (!part('lower') && picked.some(s => s.section === 'lower' && s.id !== 'lower')) ghostOf('lower', F);
    if (!part('upper') && picked.some(s => (s.section === 'upper' || s.section === 'rail') && s.id !== 'upper')) ghostOf('upper', F);
  }
  function rebuild(){
    meshes = []; dispose(gun); dispose(show);
    if (compareSlot) return buildCompare();
    gun.visible = true; grid.visible = true; floor.visible = true; grid.material.opacity = hasParts() ? 0.35 : 0.6; redraw();
    const F = frame(part('lower')?.spec.platform === 'ar10' ? 1.12 : 1);
    HG = null;
    for (const s of CAT.slots) { const p = part(s.id); if (!p || s.id === 'sling') continue; const m = place(s.id, p, F); if (!m) continue;
      tag(m, s.id, p.id); gun.add(m);
      if (s.id === 'handguard') { m.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(m); HG = {end:b.max.x, z:b.max.z, bot:b.min.y, top:b.max.y}; } }
    for (const [slot, id, m] of extras(F)) { tag(m, slot, id); gun.add(m); }
    ghosts(F);
    highlight();
    const sig = buildSig(); if (sig !== lastSig) { frameBuild(lastSig === null); lastSig = sig; }
  }

  function label(text, sub){ const c = document.createElement('canvas'); c.width = 512; c.height = 128; const x = c.getContext('2d');
    x.fillStyle = 'rgba(0,0,0,.6)'; x.beginPath(); x.roundRect ? x.roundRect(0,0,512,128,18) : x.rect(0,0,512,128); x.fill();
    x.fillStyle = '#fff'; x.font = 'bold 40px system-ui,sans-serif'; x.textAlign = 'center'; x.fillText(text.slice(0,26), 256, 54);
    x.fillStyle = '#f0a830'; x.font = '32px system-ui,sans-serif'; x.fillText(sub, 256, 100);
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: new THREE.CanvasTexture(c), depthTest:false, transparent:true})); sp.renderOrder = 10; return sp; }

  function buildCompare(){
    gun.visible = false; grid.visible = false; floor.visible = false;
    const list = CAT.parts[compareSlot], items = [];
    const pose = {charging:[1.2,0,0], muzzle:[0.45,-0.5,0], optic:[0.15,-0.55,0], mag:[0,0.45,0], trigger:[0,0.3,0], grip:[0,0.35,0], bcg:[0.3,-0.3,0], lower:[0.1,Math.PI-0.3,0], upper:[0.2,0.3,0], suppressor:[0.35,-0.45,0], selector:[0.2,-0.4,0], light:[0.3,-0.5,0], laser:[0.2,-0.5,0], switch:[0.3,-0.3,0], qd:[0.3,-0.5,0], railcover:[0.3,-0.2,0], lightmount:[0.25,-0.6,0], buis:[0.15,-0.5,0], buisf:[0.15,-0.5,0], mount:[0.15,-0.5,0], foregrip:[0.1,-0.4,0], sling:[0.2,0,0]}[compareSlot] || [0.12,0,0];
    for (const p of list) { if (p.spec?.incOnly && sel[compareSlot] !== p.id) continue; const m = modelOf(compareSlot, p); if (!m) continue; tag(m, compareSlot, p.id); m.rotation.set(...pose); m.updateMatrixWorld(true);
      const b = new THREE.Box3().setFromObject(m); items.push({p, m, b}); }
    const maxL = Math.max(...items.map(i => i.b.max.x - i.b.min.x)), maxH = Math.max(...items.map(i => i.b.max.y - i.b.min.y));
    const gapX = maxL + 1.6, gapY = maxH + 2.6; let cols = 1, best = 0;
    for (let c = 1; c <= items.length; c++) { const r = Math.ceil(items.length / c), sc = Math.min(camera.aspect / (c*gapX), 1 / (r*gapY)); if (sc > best) { best = sc; cols = c; } }
    items.forEach((it, i) => { const c = i % cols, r = Math.floor(i / cols), cx = (it.b.min.x + it.b.max.x)/2, cy = (it.b.min.y + it.b.max.y)/2;
      it.m.position.set((c - (cols-1)/2)*gapX - cx, -r*gapY - cy, -(it.b.min.z + it.b.max.z)/2); show.add(it.m);
      const inc = bundled(compareSlot, it.p.id) ? ' · included' : '';
      const lb = label((it.p.id === sel[compareSlot] ? '✓ ' : '') + it.p.brand, (it.p.name.replace(/^(BCMGUNFIGHTER|Aero Precision) /,'').slice(0,24)) + inc); const s = Math.max(2.4, Math.min(5, maxL*0.55));
      lb.scale.set(s, s/4, 1); lb.position.set((c - (cols-1)/2)*gapX, -r*gapY + maxH/2 + 0.7 + s/8, 0); show.add(lb); });
    const box = new THREE.Box3().setFromObject(show), ctr = box.getCenter(new THREE.Vector3()), size = box.getSize(new THREE.Vector3());
    fit(ctr, Math.max(size.x / camera.aspect, size.y) * 0.56, 0.05);
    highlight();
  }

  function fit(center, half, tilt=0.25){
    const d = half / Math.tan(THREE.MathUtils.degToRad(camera.fov / 2)) + 2;
    controls.target.copy(center); camera.position.set(center.x + d*0.05, center.y + d*tilt, center.z + d); controls.update(); }
  function fitRifle(){ const hFov = 2*Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov/2))*camera.aspect);
    const d = Math.max(30, 18/Math.tan(hFov/2)); controls.target.set(7,-0.5,0); camera.position.set(7 + d*0.25, d*0.28, d*0.93); controls.update(); }

  // Camera framing: a complete build keeps the full-rifle view; a partial build is framed on the parts that are picked
  // (same viewing direction the user has, so rotating is never undone). Moves ease in and stop the moment the user grabs the controls.
  const DIR0 = new THREE.Vector3(0.25, 0.28, 0.93).normalize();
  let tw = null, lastSig = null;
  controls.addEventListener('start', () => { tw = null; });
  function fullView(){ const hFov = 2*Math.atan(Math.tan(THREE.MathUtils.degToRad(camera.fov/2))*camera.aspect);
    return {target: new THREE.Vector3(7, -0.5, 0), dist: Math.max(30, 18/Math.tan(hFov/2))*1.0}; }
  function pickedBox(){
    const box = new THREE.Box3(); gun.updateMatrixWorld(true);
    gun.traverse(o => { if (o.isLineSegments || (o.isMesh && !IDLE_HIDDEN[o.userData.slot])) box.expandByObject(o); });
    return box;
  }
  function targetView(){
    const full = fullView(), picked = CAT.slots.filter(sl => part(sl.id));
    if (!picked.length || coreComplete()) return full;
    const box = pickedBox(); if (box.isEmpty()) return full;
    const sph = box.getBoundingSphere(new THREE.Sphere()), vF = THREE.MathUtils.degToRad(camera.fov/2), hF = Math.atan(Math.tan(vF)*camera.aspect);
    const d = Math.max(sph.radius / Math.sin(vF), sph.radius / Math.sin(hF)) * 1.3;
    return {target: sph.center, dist: Math.min(full.dist, Math.max(d, 9))};
  }
  function frameBuild(instant){
    const v = targetView(), dir = instant ? DIR0.clone() : camera.position.clone().sub(controls.target).normalize();
    const p1 = v.target.clone().addScaledVector(dir, v.dist);
    if (instant) { tw = null; controls.target.copy(v.target); camera.position.copy(p1); controls.update(); redraw(); return; }
    tw = {t0: performance.now(), dur: 520, p0: camera.position.clone(), p1, g0: controls.target.clone(), g1: v.target.clone()}; redraw();
  }
  function stepTween(now){
    if (!tw) return;
    const k = Math.min(1, (now - tw.t0) / tw.dur), e = k < 0.5 ? 4*k*k*k : 1 - Math.pow(-2*k + 2, 3)/2;
    camera.position.lerpVectors(tw.p0, tw.p1, e); controls.target.lerpVectors(tw.g0, tw.g1, e); redraw();
    if (k >= 1) tw = null;
  }
  const buildSig = () => CAT.slots.filter(sl => part(sl.id)).map(sl => sl.id).join(',') + '|' + (part('lower')?.spec.platform || '');

  function highlight(){
    redraw();
    const internal = CAT.slots.find(s => s.id === activeSlot)?.internal;
    const fadeSlots = compareSlot ? [] : internal ? ['upper','lower'] : (FADE_FOR[activeSlot] || []);
    for (const m of meshes) {
      const {slot, id, baseOpacity, baseTransparent} = m.userData, mat = m.material;
      const on = compareSlot ? id === sel[compareSlot] : slot === activeSlot;
      mat.emissive?.setHex(on ? slotColor[slot] : 0x000000); mat.emissiveIntensity = on && !compareSlot ? 0.14 : 0;
      const fade = fadeSlots.includes(slot);
      m.visible = compareSlot || !IDLE_HIDDEN[slot] || slot === activeSlot;
      mat.transparent = fade || baseTransparent; mat.opacity = fade ? 0.18 : baseOpacity; mat.depthWrite = !mat.transparent;
    }
  }

  const vt = document.querySelector('.vtools');
  function compare(slot){ compareSlot = slot; $('#exitCompare').style.display = 'block'; if (vt) vt.style.display = 'none'; rebuild(); }
  function exitCompare(){ compareSlot = null; $('#exitCompare').style.display = 'none'; if (vt) vt.style.display = ''; lastSig = null; rebuild(); }
  function reset(){ if (compareSlot) return exitCompare(); frameBuild(false); redraw(); }

  // click-to-select (ignore drags)
  const ray = new THREE.Raycaster(), ptr = new THREE.Vector2(); let down = null;
  renderer.domElement.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
  renderer.domElement.addEventListener('pointerup', e => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return;
    const r = renderer.domElement.getBoundingClientRect();
    ptr.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ptr, camera);
    const hit = ray.intersectObjects(meshes, false).find(h => h.object.visible);
    if (!hit) return;
    if (compareSlot) { pickPart(compareSlot, hit.object.userData.id); }
    else selectSlot(hit.object.userData.slot, true);
  });
  let framed = false;
  function resize(){ const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; renderer.setSize(w, h); redraw(); camera.aspect = w / h; camera.updateProjectionMatrix(); if (!framed) { fitRifle(); framed = true; } }
  if (window.ResizeObserver) new ResizeObserver(resize).observe(host); else addEventListener('resize', resize); resize();
  // render on demand: only while the camera moves or the scene changed (keeps phones cool and fans quiet)
  renderer.setAnimationLoop(now => { stepTween(now); controls.update(); if (dirty > 0) { renderer.render(scene, camera); dirty--; } });
  scene3d = {rebuild, highlight, compare, exitCompare, redraw, reset, get comparing(){ return compareSlot; },
    get framing(){ return {dist: camera.position.distanceTo(controls.target), moving: !!tw, goal: tw ? tw.p1.distanceTo(tw.g1) : null, target: controls.target.toArray()}; }};
  window.__ar15 = scene3d;   // test hook
  window.__ar15dbg = {THREE, camera, controls, show, gun, renderer, magX, magFoot};   // screenshot hook (headless renders)
  rebuild();
}
