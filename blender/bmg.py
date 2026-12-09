"""Shared helpers for BMG Blender part scripts (run inside Blender: blender -b --python <part>.py -- <out.glb>).
Model frame = the app's frame: inches, +x toward the muzzle, +y up, +z = right side of the rifle.
Blender is Z-up; V() maps model (x, y, z) -> Blender (x, -z, y), which the glTF exporter (+Y up) maps back to (x, y, z)."""
import bpy, bmesh, math
from mathutils import Vector
import os
DEBUG = os.environ.get('BMG_DEBUG')

def V(x, y, z): return Vector((x, -z, y))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for c in list(bpy.data.collections): bpy.data.collections.remove(c)

def _obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def prism(name, poly, z0, z1, draft=0.0, yref=0.0):
    """Extrude a polygon drawn in the model's side (x-y) plane across z0..z1.
    draft: forging draft - each side moves out by draft*(yref - y) (linear in y, so the side faces stay planar)."""
    bm = bmesh.new(); d = lambda y: draft * (yref - y)
    lo = [bm.verts.new(V(x, y, z0 - d(y))) for x, y in poly]; hi = [bm.verts.new(V(x, y, z1 + d(y))) for x, y in poly]
    n = len(poly); bm.faces.new(lo); bm.faces.new(list(reversed(hi)))
    for i in range(n):
        j = (i + 1) % n; bm.faces.new([lo[i], lo[j], hi[j], hi[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def hull(name, pts):
    """Convex hull of model-space points."""
    bm = bmesh.new(); vs = [bm.verts.new(V(*p)) for p in pts]
    r = bmesh.ops.convex_hull(bm, input=vs)
    seen = set(); geom = [g for g in r['geom_interior'] + r['geom_unused'] if not (g in seen or seen.add(g))]
    bmesh.ops.delete(bm, geom=geom, context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def cyl(name, c, axis, r, length, segs=32):
    """Cylinder centred at model point c along model axis 'x' | 'y' | 'z' or a model-space direction tuple."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=length)
    d = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}.get(axis, axis) if isinstance(axis, str) else axis
    dv = V(*d).normalized(); q = Vector((0, 0, 1)).rotation_difference(dv)
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=q.to_matrix())
    bmesh.ops.translate(bm, verts=bm.verts, vec=V(*c))
    return _obj(name, bm)

def box(name, x0, x1, y0, y1, z0, z1):
    return prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1)

def rrect(x0, x1, y0, y1, r, n=5):
    """Rounded-rectangle polygon (side plane)."""
    pts = []
    for cx, cy, a0 in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def apply_all(ob):
    """Bake the modifier stack into the mesh (works headless, no operator context needed)."""
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev); old = ob.data
    ob.modifiers.clear(); ob.data = me; bpy.data.meshes.remove(old)
    return ob

def boolean(ob, other, op='DIFFERENCE', keep=False):
    """Exact boolean. A list of operands is applied one at a time (a collection operand counts overlapping cutters twice
    and leaves slivers where they overlap)."""
    for o in (other if isinstance(other, (list, tuple)) else [other]):
        m = ob.modifiers.new('b', 'BOOLEAN'); m.solver = 'EXACT'; m.operation = op; m.object = o; m.use_hole_tolerant = True
        n0 = len(ob.data.polygons); apply_all(ob)
        if DEBUG:
            import bmesh as _b; bm = _b.new(); bm.from_mesh(ob.data); nm = sum(1 for e in bm.edges if not e.is_manifold); bm.free()
            print('BOOL', op, o.name, n0, '->', len(ob.data.polygons), 'nonmanifold', nm)
            if nm and DEBUG == '2':
                bm = _b.new(); bm.from_mesh(ob.data); bad = [e for e in bm.edges if not e.is_manifold][:6]
                for e in bad: print('   edge', [tuple(round(c, 3) for c in v.co) for v in e.verts], 'faces', len(e.link_faces), 'wire', e.is_wire, 'boundary', e.is_boundary)
                bm.free()
        if not keep: bpy.data.objects.remove(o)
    return ob

def bevel(ob, width, segs=2, angle=35, harden=False):
    m = ob.modifiers.new('bv', 'BEVEL'); m.width = width; m.segments = segs; m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle); m.use_clamp_overlap = True; m.harden_normals = harden; m.miter_outer = 'MITER_ARC'
    apply_all(ob); return ob

def clean(ob, dist=1e-4):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=dist)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free(); return ob

def finish_normals(ob, weight=50):
    for p in ob.data.polygons: p.use_smooth = True
    m = ob.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = weight; m.mode = 'FACE_AREA_WITH_ANGLE'
    # sharp edges above 40 degrees so flat faces stay flat and bevels stay round
    bm = bmesh.new(); bm.from_mesh(ob.data)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(40): e.smooth = False
    bm.to_mesh(ob.data); bm.free()
    apply_all(ob); return ob

def material(name, rgb, metallic, rough, clearcoat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Metallic'].default_value = metallic
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = clearcoat
    return m

def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)

def export_glb(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=True,
                              export_normals=True, export_texcoords=False, export_materials='EXPORT', export_extras=False)

def bar(name, p0, p1, hw, h, r, n=4):
    """Long prism along the side-plane direction p0->p1 whose cross-section (width 2*hw across z, height h on the side of the
    left normal) has its two far corners rounded with radius r. Intersect with it to round a sloped face's edges."""
    import math as _m
    tx, ty = p1[0] - p0[0], p1[1] - p0[1]; L = _m.hypot(tx, ty); tx, ty = tx / L, ty / L; nx, ny = -ty, tx
    sec = [(-hw, h), (-hw, r)] + [(-hw + r - r * _m.cos(_m.radians(90 * i / n)), r - r * _m.sin(_m.radians(90 * i / n))) for i in range(1, n + 1)]
    sec += [(hw - r + r * _m.sin(_m.radians(90 * i / n)), r - r * _m.cos(_m.radians(90 * i / n))) for i in range(0, n)] + [(hw, r), (hw, h)]
    bm = bmesh.new(); rings = []
    for (bx, by) in (p0, p1):
        rings.append([bm.verts.new(V(bx + nx * v, by + ny * v, u)) for u, v in sec])
    a, b = rings; bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(len(sec)):
        j = (i + 1) % len(sec); bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def lathe_x(name, prof, segs=48):
    """Surface of revolution about the model x axis (the bore); prof = [(x, r), ...] open profile, closed into a loop."""
    import math as _m
    bm = bmesh.new(); rings = []
    for i in range(segs):
        a = 2 * _m.pi * i / segs; rings.append([bm.verts.new(V(x, r * _m.cos(a), r * _m.sin(a))) for x, r in prof])
    n = len(prof)
    for i in range(segs):
        a, b = rings[i], rings[(i + 1) % segs]
        for j in range(n):
            k = (j + 1) % n; bm.faces.new([a[j], a[k], b[k], b[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def join(objs):
    """Merge meshes into the first object (no boolean: overlapping internal surfaces are fine for rendering)."""
    import bpy as _bpy
    base = objs[0]
    bm = bmesh.new(); bm.from_mesh(base.data)
    for o in objs[1:]:
        bm.from_mesh(o.data); _bpy.data.objects.remove(o)
    bm.to_mesh(base.data); bm.free(); return base

def rounded_poly(pts, radii, n=5):
    """Polygon with each corner filleted by its radius (side plane)."""
    import math as _m
    out = []; N = len(pts)
    for i in range(N):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % N]; r = radii[i] if isinstance(radii, (list, tuple)) else radii
        if r <= 0: out.append(p1); continue
        a = (p0[0] - p1[0], p0[1] - p1[1]); b = (p2[0] - p1[0], p2[1] - p1[1])
        la, lb = _m.hypot(*a), _m.hypot(*b); a = (a[0] / la, a[1] / la); b = (b[0] / lb, b[1] / lb)
        ang = _m.acos(max(-1, min(1, a[0] * b[0] + a[1] * b[1]))); t = r / _m.tan(ang / 2)
        s0 = (p1[0] + a[0] * t, p1[1] + a[1] * t); s1 = (p1[0] + b[0] * t, p1[1] + b[1] * t)
        bis = (a[0] + b[0], a[1] + b[1]); lb2 = _m.hypot(*bis); d = r / _m.sin(ang / 2)
        c = (p1[0] + bis[0] / lb2 * d, p1[1] + bis[1] / lb2 * d)
        a0 = _m.atan2(s0[1] - c[1], s0[0] - c[0]); a1 = _m.atan2(s1[1] - c[1], s1[0] - c[0])
        da = (a1 - a0 + _m.pi) % (2 * _m.pi) - _m.pi
        for k in range(n + 1):
            aa = a0 + da * k / n; out.append((c[0] + r * _m.cos(aa), c[1] + r * _m.sin(aa)))
    return out

def xprism(name, sec, x0, x1):
    """Extrude a cross-section drawn in the (z, y) plane (z = right) along the model x axis from x0 to x1."""
    bm = bmesh.new()
    a = [bm.verts.new(V(x0, y, z)) for z, y in sec]; b = [bm.verts.new(V(x1, y, z)) for z, y in sec]
    n = len(sec); bm.faces.new(a); bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n; bm.faces.new([a[i], a[j], b[j], b[i]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _obj(name, bm)

def mirror_sec(right):
    """Right half (z >= 0, listed top to bottom) -> closed symmetric section."""
    return [(z, y) for z, y in right] + [(-z, y) for z, y in reversed(right)]

def organic(ob, vox=0.03, iters=12, factor=0.9, dec=0.35):
    """Sculpted / moulded look: voxel-remesh the (joined, overlapping) primitives into one skin, which fuses every junction, then
    Laplacian-smooth so all edges become fillets of roughly vox * sqrt(iters), then decimate. Booleans can follow on the result."""
    m = ob.modifiers.new('rm', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.adaptivity = 0.0
    s = ob.modifiers.new('ls', 'LAPLACIANSMOOTH'); s.iterations = iters; s.lambda_factor = factor; s.use_volume_preserve = True
    s.use_normalized = True
    if dec < 1: d = ob.modifiers.new('dc', 'DECIMATE'); d.ratio = dec
    apply_all(ob); return ob
