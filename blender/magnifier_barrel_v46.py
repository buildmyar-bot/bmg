"""v46: enlarge the G33 and G45 front objective barrels on the existing optical axis.

Starts from the current magnifier models and retains everything else.
Compressed inputs are decoded with gltf-transform (or GLTF_TRANSFORM).

Usage:
  blender -b --python blender/magnifier_barrel_v46.py -- <input_dir> <output_dir>
Compress outputs with: gltfpack -cc -kn -km -vp 14 -vn 10

Diameters are approximate measurements from EOTech photos; EOTech does not publish them.
"""
import bpy, bmesh, sys, os, math, json, struct, shutil, subprocess, tempfile
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = a[0], a[1]
os.makedirs(OUT, exist_ok=True)
AXIS = 1.725

SPEC = {
    'g33': dict(diameter=1.27, bore=.515, x0=0.00, x1=1.18, rubber_x=.06),
    'g45': dict(diameter=1.55, bore=.665, x0=0.20, x1=1.15, rubber_x=.28),
}

def decode(path, tmp):
    with open(path, 'rb') as f:
        b = f.read()
    n = struct.unpack_from('<I', b, 12)[0]
    j = json.loads(b[20:20+n])
    if 'EXT_meshopt_compression' not in j.get('extensionsUsed', []):
        return path
    tool = os.environ.get('GLTF_TRANSFORM') or shutil.which('gltf-transform') or '/workspace/bmg-scratch/gp/node_modules/.bin/gltf-transform'
    dst = os.path.join(tmp, os.path.basename(path))
    subprocess.run([tool, 'copy', path, dst], check=True)
    return dst

def smooth(t):
    t = max(0., min(1., t))
    return t*t*(3-2*t)

def components(me):
    parent = list(range(len(me.vertices)))
    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def union(i, j):
        i, j = root(i), root(j)
        if i != j:
            parent[j] = i
    seen = {}
    for v in me.vertices:
        key = tuple(round(c, 4) for c in v.co)
        if key in seen:
            union(v.index, seen[key])
        else:
            seen[key] = v.index
    for e in me.edges:
        union(*e.vertices)
    groups = {}
    for v in me.vertices:
        groups.setdefault(root(v.index), []).append(v.index)
    return list(groups.values())

def radial(v, f):
    v.co.y *= f
    v.co.z = AXIS + (v.co.z-AXIS)*f

def housing(o, mi, k, s):
    R, B = s['diameter']/2, s['bore']
    x0, x1 = s['x0'], s['x1']
    if k == 'g45':
        outline = [(R*math.cos(2*math.pi*i/48), R*math.sin(2*math.pi*i/48)) for i in range(48)]
    else:
        # G33 has the short integral mounting foot seen below its objective.
        outline = [(R*math.cos(math.pi*i/24), R*math.sin(math.pi*i/24)) for i in range(25)]
        outline += [(-R, -.16), (-R*.88, -.40), (-R*.76, 1.055-AXIS),
                    (R*.76, 1.055-AXIS), (R*.88, -.40), (R, -.16)]
        # Add intermediate points along the sides for clean front-face topology.
        dense = []
        for i, p in enumerate(outline):
            dense.append(p)
            if i >= 24:
                q = outline[(i+1) % len(outline)]
                for t in (1/3, 2/3):
                    dense.append((p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t))
        outline = dense

    bm = bmesh.new()
    def ring(x, inset=0., inner=None):
        vs = []
        for z, y in outline:
            r = math.hypot(z, y)
            rr = inner if inner is not None else r-inset
            vs.append(bm.verts.new((x, -z*rr/r, AXIS+y*rr/r)))
        return vs

    rings = [
        ring(x0, .012), ring(x0+.012), ring(x1-.015), ring(x1, .015),
        ring(x1, inner=B+.012), ring(.735, inner=B), ring(.720, inner=B-.015),
    ]
    for A, C in zip(rings, rings[1:]):
        for i in range(len(A)):
            j = (i+1) % len(A)
            bm.faces.new((A[i], A[j], C[j], C[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new('front_housing')
    bm.to_mesh(me)
    bm.free()
    for m in o.data.materials:
        me.materials.append(m)
    normals = []
    me.update()
    for p in me.polygons:
        p.material_index = mi
        p.use_smooth = abs(p.normal.x) < .5
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            d = Vector((0, v.y, v.z-AXIS))
            if p.use_smooth and d.length:
                d.normalize()
                dot = d.dot(p.normal)
                if abs(dot) > .96:
                    normals.append(tuple(d if dot > 0 else -d))
                    continue
            normals.append(tuple(p.normal))
    me.normals_split_custom_set(normals)
    ob = bpy.data.objects.new('front_housing', me)
    bpy.context.collection.objects.link(ob)
    return ob

for k, s in SPEC.items():
  with tempfile.TemporaryDirectory() as tmp:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path = os.path.abspath(os.path.join(IN, f'optics_{k}.glb'))
    bpy.ops.import_scene.gltf(filepath=decode(path, tmp))
    bpy.context.view_layer.update()

    groups = {'mag_clamp': [], 'mag_spacer': [], 'mag_upper': []}
    meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
    for o in meshes:
        p = o
        while p:
            name = p.name.split('.')[0]
            if name in groups:
                groups[name].append(o)
                break
            p = p.parent
        else:
            raise RuntimeError('Unknown mesh ' + o.name)

    worlds = {o: o.matrix_world.copy() for o in meshes}
    for o in meshes:
        o.data = o.data.copy()
        o.data.transform(worlds[o])
        o.parent = None
        o.matrix_world.identity()
    for o in list(bpy.context.scene.objects):
        if o.type != 'MESH':
            bpy.data.objects.remove(o, do_unlink=True)

    R = s['diameter']/2
    scale = R/.59

    for key, group in groups.items():
      if key == 'mag_clamp':
        continue
      for o in list(group):
        me = o.data
        original = [Vector(n.vector) for n in me.corner_normals]
        changed = set()
        removed = set()
        housing_index = None
        comps = components(me)
        cmap = {i: ci for ci, g in enumerate(comps) for i in g}
        cmats = [set() for _ in comps]
        for p in me.polygons:
            cmats[cmap[p.vertices[0]]].add(me.materials[p.material_index].name.split('.')[0])

        for ci, g in enumerate(comps):
            pts = [me.vertices[i].co for i in g]
            x0, x1 = min(p.x for p in pts), max(p.x for p in pts)
            y0, y1 = min(p.z for p in pts), max(p.z for p in pts)
            mats = cmats[ci]

            if key == 'mag_spacer':
                cradle_top = 1.075 if k == 'g33' else AXIS-R+.012
                if mats == {'anoBlack2'} and abs(y0-.865)<.01 and abs(y1-1.115)<.01:
                    for i in g:
                        v = me.vertices[i]
                        v.co.z = .865+(v.co.z-.865)*(cradle_top-.865)/(1.115-.865)
                        if k == 'g45':
                            # Widen the upper edge into a shallow saddle under the barrel.
                            t = (v.co.z-.865)/(cradle_top-.865)
                            v.co.y *= 1+.25*t
                        changed.add(i)
                elif k == 'g45' and x0 > 1.10 and x1 < 1.21:
                    for i in g:
                        v = me.vertices[i]
                        if v.co.z > .82:
                            v.co.z = .82+(v.co.z-.82)*((cradle_top-.02)-.82)/(1.028-.82)
                        changed.add(i)
                continue

            if 'anoBlack' in mats and mats <= {'anoBlack','lensClear'} and abs(x0-s['x0'])<.01 and abs(x1-s['x1'])<.01 and y1>2.2:
                removed.update(g)
                gs = set(g)
                housing_index = next(p.material_index for p in me.polygons
                    if p.vertices[0] in gs and me.materials[p.material_index].name.split('.')[0] == 'anoBlack')
                continue

            if x0 >= .70 and x1 <= s['x1']+.001 and mats <= {'anoBlack2','hole','purpleCoat','lensCoat','lensClear'}:
                for i in g:
                    radial(me.vertices[i], s['bore']/.47)
                    changed.add(i)
                continue

            if mats == {'lensClear'} and abs(x0-x1)<.001:
                if abs(x0-s['x0'])<.002 or abs(x0-s['rubber_x'])<.002:
                    for i in g:
                        radial(me.vertices[i], (R+.013)/.620 if abs(x0-s['rubber_x'])<.002 else scale)
                        changed.add(i)
                continue

            if 'rubber' in mats and mats <= {'rubber','lensClear'} and x1 > -.1:
                main = x0 < -2
                for i in g:
                    v = me.vertices[i]
                    dy, dz = v.co.z-AXIS, -v.co.y
                    r = math.hypot(dy, dz)
                    if r < 1e-6:
                        continue
                    if k == 'g45':
                        # Keep the full collar over the barrel and taper back before
                        # the rear housing. Ribs retain their individual relief.
                        w = 1. if v.co.x >= -.74 else smooth((v.co.x+.98)/.24)
                        add = .050*w
                    else:
                        w = smooth((v.co.x+.08)/.14)
                        add = .045*w if main else 0
                    if add:
                        radial(v, (r+add)/r)
                        changed.add(i)

        me.update()
        me.calc_loop_triangles()

        # Build a replacement mesh, preserving the normals of untouched faces.
        bm = bmesh.new()
        bm.verts.ensure_lookup_table()
        old_to_new = {}
        for v in me.vertices:
            if v.index not in removed:
                old_to_new[v.index] = bm.verts.new(v.co)
        final_normals = []
        final_faces = []
        for p in me.polygons:
            if p.vertices[0] in removed:
                continue
            face = bm.faces.new([old_to_new[i] for i in p.vertices])
            face.material_index = p.material_index
            face.smooth = p.use_smooth
            final_faces.append(face)

        bm.normal_update()
        kept = [p for p in me.polygons if p.vertices[0] not in removed]
        for p, face in zip(kept, final_faces):
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index
                if vi not in changed:
                    final_normals.append(tuple(original[li]))
                    continue
                v = me.vertices[vi].co
                n = original[li].copy()
                d = Vector((0, v.y, v.z-AXIS))
                if key == 'mag_upper' and p.use_smooth and d.length > .01:
                    d.normalize()
                    dot = n.dot(d)
                    if abs(dot) > .5:
                        # Preserve the original longitudinal component.
                        longitudinal = Vector((n.x, 0, 0))
                        nn = longitudinal + d*dot
                        if nn.length:
                            nn.normalize()
                            final_normals.append(tuple(nn))
                            continue
                if abs(face.normal.dot(n)) > .98:
                    final_normals.append(tuple(n))
                else:
                    final_normals.append(tuple(face.normal))

        newme = bpy.data.meshes.new(me.name)
        bm.to_mesh(newme)
        bm.free()
        for m in me.materials:
            newme.materials.append(m)
        newme.normals_split_custom_set(final_normals)
        o.data = newme

        if removed:
            group.append(housing(o, housing_index, k, s))

    for key, group in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in group:
            o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]
        if len(group) > 1:
            bpy.ops.object.join()
        group[0].name = key
        group[0].data.name = key

    dst = os.path.abspath(os.path.join(OUT, f'optics_{k}.glb'))
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type == 'MESH':
            o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=dst, export_format='GLB', use_selection=True,
        export_yup=True, export_apply=True, export_normals=True, export_texcoords=False,
        export_materials='EXPORT')
    print('WROTE', dst)
