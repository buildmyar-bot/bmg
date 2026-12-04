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
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
  host.prepend(renderer.domElement);
  const scene = new THREE.Scene();
  try { const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(renderer), 0.04).texture; } catch {}
  const camera = new THREE.PerspectiveCamera(35, 1, 0.1, 500);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.minDistance = 4; controls.maxDistance = 200;
  scene.add(new THREE.HemisphereLight(0xffffff, 0x404850, 0.9));
  const key = new THREE.DirectionalLight(0xffffff, 1.4); key.position.set(10, 20, 18); scene.add(key);
  const rim = new THREE.DirectionalLight(0xbfd4ff, 0.9); rim.position.set(-15, 8, -14); scene.add(rim);
  const grid = new THREE.GridHelper(120, 60, 0x55606c, 0x3a424c); grid.position.y = -9; scene.add(grid);
  const gun = new THREE.Group(), show = new THREE.Group(); scene.add(gun, show);

  const KIT = buildModelKit(THREE, mergeGeometries), MODELS = buildModels(KIT);
  const slotColor = Object.fromEntries(CAT.slots.map(s => [s.id, s.color]));
  let meshes = [], compareSlot = null;

  function tag(obj, slot, id){ obj.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.userData = {slot, id, baseOpacity: o.material.opacity, baseTransparent: o.material.transparent}; meshes.push(o); } }); }
  function dispose(group){ group.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } }); group.clear(); }
  function frame(k){ return {front:7.1*k, boltFace:5.6*k, railTop:0.97*k, rear:-0.6*k, grip:[1.5*k,-1.9*k], trig:[2.95*k,-1.2*k], mag:[5.5*k,-0.62*k], chY:0.42*k, optX:3.0*k}; }
  function place(slot, p, F){
    const m = MODELS[p.id]?.(); if (!m) return null;
    const pos = {lower:[0,0], upper:[0,0], barrel:[F.boltFace,0], bcg:[F.boltFace,0], handguard:[F.front,0], stock:[F.rear,0],
      grip:F.grip, trigger:F.trig, charging:[0,F.chY], optic:[F.optX,F.railTop], mag:F.mag,
      muzzle:[F.boltFace + (part('barrel')?.spec.length ?? 16), 0]}[slot];
    m.position.set(pos[0], pos[1], 0);
    if (slot === 'mag') m.rotation.z = -0.04;
    return m; }

  function rebuild(){
    meshes = []; dispose(gun); dispose(show);
    if (compareSlot) return buildCompare();
    gun.visible = true; grid.visible = true;
    const F = frame(part('lower')?.spec.platform === 'ar10' ? 1.12 : 1);
    for (const s of CAT.slots) { const p = part(s.id); if (!p) continue; const m = place(s.id, p, F); if (m) { tag(m, s.id, p.id); gun.add(m); } }
    highlight();
  }

  function label(text, sub){ const c = document.createElement('canvas'); c.width = 512; c.height = 128; const x = c.getContext('2d');
    x.fillStyle = 'rgba(0,0,0,.6)'; x.beginPath(); x.roundRect ? x.roundRect(0,0,512,128,18) : x.rect(0,0,512,128); x.fill();
    x.fillStyle = '#fff'; x.font = 'bold 40px system-ui,sans-serif'; x.textAlign = 'center'; x.fillText(text.slice(0,26), 256, 54);
    x.fillStyle = '#f0a830'; x.font = '32px system-ui,sans-serif'; x.fillText(sub, 256, 100);
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({map: new THREE.CanvasTexture(c), depthTest:false, transparent:true})); sp.renderOrder = 10; return sp; }

  function buildCompare(){
    gun.visible = false; grid.visible = false;
    const list = CAT.parts[compareSlot], items = [];
    const pose = {charging:[1.2,0,0], muzzle:[0.45,-0.5,0], optic:[0.15,-0.55,0], mag:[0,0.45,0], trigger:[0,0.3,0], grip:[0,0.35,0], bcg:[0.3,-0.3,0], lower:[0.1,Math.PI-0.3,0], upper:[0.2,0.3,0]}[compareSlot] || [0.12,0,0];
    for (const p of list) { const m = MODELS[p.id]?.(); if (!m) continue; tag(m, compareSlot, p.id); m.rotation.set(...pose); m.updateMatrixWorld(true);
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

  function highlight(){
    const internal = CAT.slots.find(s => s.id === activeSlot)?.internal;
    for (const m of meshes) {
      const {slot, id, baseOpacity, baseTransparent} = m.userData, mat = m.material;
      const on = compareSlot ? id === sel[compareSlot] : slot === activeSlot;
      mat.emissive?.setHex(on ? slotColor[slot] : 0x000000); mat.emissiveIntensity = on && !compareSlot ? 0.14 : 0;
      const fade = !compareSlot && internal && (slot === 'upper' || slot === 'lower');
      mat.transparent = fade || baseTransparent; mat.opacity = fade ? 0.18 : baseOpacity; mat.depthWrite = !mat.transparent;
    }
  }

  function compare(slot){ compareSlot = slot; $('#exitCompare').style.display = 'block'; rebuild(); }
  function exitCompare(){ compareSlot = null; $('#exitCompare').style.display = 'none'; rebuild(); fitRifle(); }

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
  function resize(){ const w = host.clientWidth, h = host.clientHeight; if (!w || !h) return; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); if (!framed) { fitRifle(); framed = true; } }
  if (window.ResizeObserver) new ResizeObserver(resize).observe(host); else addEventListener('resize', resize); resize();
  renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
  scene3d = {rebuild, highlight, compare, exitCompare, get comparing(){ return compareSlot; }};
  window.__ar15 = scene3d;   // test hook
  window.__ar15dbg = {THREE, camera, controls, show, gun, renderer};   // screenshot hook (headless renders)
  rebuild();
}
