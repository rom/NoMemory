"""Small modelling kit on top of Blender's Python module (bpy).

Everything drawn in NoMemory - card pictures, characters, scenes and films -
is modelled in code with these helpers and path traced with Cycles.
Conventions: Z is up, models face -Y, sizes are in "toy units" (about 2 high).
"""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree

PI = math.pi


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.view_settings.view_transform = 'Khronos PBR Neutral'
    return s


# --- materials ---------------------------------------------------------------
_mats = {}


def rgb(h):
    """'#rrggbb' (sRGB) to linear RGBA."""
    if not isinstance(h, str):
        return tuple(h) if len(h) == 4 else (*h, 1)
    h = h.lstrip('#')
    if len(h) == 3:
        h = ''.join(x * 2 for x in h)
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (1,)


def _set(b, name, v):
    if name in b.inputs:
        b.inputs[name].default_value = v


def mat(color, rough=.42, metal=0, coat=.25, sss=0, emit=0, alpha=1, glass=False, bump=0, bscale=30,
        sheen=0, color2=None, pattern=None, pscale=5, ior=1.45, name=None):
    """A principled material. pattern: noise|stripes|checker|wood|spots|tiles mixes color with color2."""
    key = (str(color), rough, metal, coat, sss, emit, alpha, glass, bump, bscale, sheen, str(color2), pattern, pscale, ior, name)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name or ('glass' if glass else 'm%d' % len(_mats)))
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    c = rgb(color)
    _set(b, 'Base Color', c)
    _set(b, 'Roughness', rough)
    _set(b, 'Metallic', metal)
    _set(b, 'Coat Weight', coat)
    _set(b, 'Coat Roughness', .12)
    _set(b, 'IOR', ior)
    if sss:
        _set(b, 'Subsurface Weight', sss)
        _set(b, 'Subsurface Radius', (.25, .1, .06))
        _set(b, 'Subsurface Scale', .25)
    if sheen:
        _set(b, 'Sheen Weight', sheen)
        _set(b, 'Sheen Roughness', .4)
    if emit:
        _set(b, 'Emission Color', c)
        _set(b, 'Emission Strength', emit)
    if glass:
        _set(b, 'Transmission Weight', 1)
        _set(b, 'Roughness', .02)
        _set(b, 'Coat Weight', 0)
    if alpha < 1:
        _set(b, 'Alpha', alpha)
    m.diffuse_color = c
    if pattern or bump:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        if pattern:
            fac = _pattern(nt, pattern, pscale, tc)
            mix = nt.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.inputs[6].default_value = c
            mix.inputs[7].default_value = rgb(color2 or '#ffffff')
            nt.links.new(fac, mix.inputs[0])
            nt.links.new(mix.outputs[2], b.inputs['Base Color'])
        if bump:
            n = nt.nodes.new('ShaderNodeTexNoise')
            n.inputs['Scale'].default_value = bscale
            n.inputs['Detail'].default_value = 4
            nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = bump
            bp.inputs['Distance'].default_value = .02
            nt.links.new(n.outputs[0], bp.inputs['Height'])
            nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if pattern:
        m['pat'] = (pattern, str(pscale), str(color2 or '#ffffff'))  # for export.py
    _mats[key] = m
    return m


def _ramp(nt, src, a, z):
    r = nt.nodes.new('ShaderNodeMapRange')
    r.inputs['From Min'].default_value = a
    r.inputs['From Max'].default_value = z
    nt.links.new(src, r.inputs['Value'])
    return r.outputs[0]


def _pattern(nt, kind, scale, tc):
    co = tc.outputs['Object']
    if kind == 'noise':
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 6
        nt.links.new(co, n.inputs['Vector'])
        return _ramp(nt, n.outputs[0], .35, .65)
    if kind == 'spots':
        v = nt.nodes.new('ShaderNodeTexVoronoi')
        v.inputs['Scale'].default_value = scale
        nt.links.new(co, v.inputs['Vector'])
        return _ramp(nt, v.outputs['Distance'], .34, .30)
    if kind == 'checker':
        v = nt.nodes.new('ShaderNodeTexChecker')
        v.inputs['Scale'].default_value = scale
        nt.links.new(co, v.inputs['Vector'])
        return v.outputs['Factor' if 'Factor' in v.outputs else 'Fac']
    if kind in ('stripes', 'stripesz', 'stripesy', 'wood'):
        w = nt.nodes.new('ShaderNodeTexWave')
        w.inputs['Scale'].default_value = scale
        w.bands_direction = {'stripes': 'X', 'stripesz': 'Z', 'stripesy': 'Y', 'wood': 'X'}[kind]
        if kind == 'wood':
            mp = nt.nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = (1, .08, 1)
            nt.links.new(co, mp.inputs['Vector'])
            w.inputs['Distortion'].default_value = 6
            w.inputs['Detail'].default_value = 4
            nt.links.new(mp.outputs[0], w.inputs['Vector'])
            return w.outputs['Factor' if 'Factor' in w.outputs else 'Fac']
        nt.links.new(co, w.inputs['Vector'])
        return _ramp(nt, w.outputs['Factor' if 'Factor' in w.outputs else 'Fac'], .47, .53)
    if kind in ('tiles', 'bricks', 'planks'):
        t = nt.nodes.new('ShaderNodeTexBrick')
        t.inputs['Scale'].default_value = scale
        t.inputs['Color1'].default_value = (0, 0, 0, 1)
        t.inputs['Color2'].default_value = (.35, .35, .35, 1)
        t.inputs['Mortar'].default_value = (1, 1, 1, 1)
        t.inputs['Mortar Size'].default_value = .012
        if kind == 'tiles':
            t.offset = 0
            t.inputs['Brick Width'].default_value = .5
            t.inputs['Row Height'].default_value = .5
        elif kind == 'planks':
            t.inputs['Brick Width'].default_value = 2.5
            t.inputs['Mortar Size'].default_value = .006
        nt.links.new(co, t.inputs['Vector'])
        return t.outputs['Color']
    raise ValueError(kind)


# --- objects -------------------------------------------------------------------
_stack = [None]  # current parent


class group:
    """with group('Head', loc) as g: every object made inside is parented to g."""

    def __init__(self, name='grp', loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
        e = bpy.data.objects.new(name, None)
        bpy.context.scene.collection.objects.link(e)
        e.location = loc
        e.rotation_euler = rot
        e.scale = (scale,) * 3 if not isinstance(scale, (tuple, list)) else scale
        e.parent = _stack[-1]
        self.e = e

    def __enter__(self):
        _stack.append(self.e)
        return self.e

    def __exit__(self, *a):
        _stack.pop()


def _obj(me, m, loc, rot, scale, name, smooth=True):
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = rot
    o.scale = (scale,) * 3 if not isinstance(scale, (tuple, list)) else scale
    o.parent = _stack[-1]
    if m is not None:
        me.materials.append(m if not isinstance(m, str) else mat(m))
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


def _bm(fn, name='o'):
    bm = bmesh.new()
    fn(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


def _mod(o, kind, **kw):
    m = o.modifiers.new(kind, kind)
    for k, v in kw.items():
        setattr(m, k, v)
    return m


def bake(o):
    """Applies modifiers, so that raycasts and exports see the final shape."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me
    return o


def ball(r=1, loc=(0, 0, 0), m=None, scale=1, rot=(0, 0, 0), name='ball', seg=40):
    """Sphere or ellipsoid; r may be a tuple of radii."""
    if isinstance(r, (tuple, list)):
        scale, r = r, 1
    return _obj(_bm(lambda b: bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg * 5 // 8, radius=r)), m, loc, rot, scale, name)


def box(size=(1, 1, 1), loc=(0, 0, 0), m=None, rot=(0, 0, 0), bevel=.06, name='box', seg=4):
    me = _bm(lambda b: bmesh.ops.create_cube(b, size=1, matrix=Matrix.Diagonal((*size, 1))))
    o = _obj(me, m, loc, rot, 1, name)
    if bevel:
        _mod(o, 'BEVEL', width=min(bevel, min(size) * .49), segments=seg, limit_method='ANGLE')
        o.modifiers[-1].harden_normals = False
        _mod(o, 'WEIGHTED_NORMAL')
    else:
        me.polygons.foreach_set('use_smooth', [False] * len(me.polygons))
    return o


def cyl(r=.5, h=1, loc=(0, 0, 0), m=None, rot=(0, 0, 0), bevel=.04, r2=None, seg=48, name='cyl'):
    """Cylinder or (r2) truncated cone, centred on loc, axis Z."""
    r2 = r if r2 is None else r2
    b = min(bevel, h * .45, max(r, r2) * .45)
    pts = [(0, -h / 2)]
    for (rr, z, s) in ((r, -h / 2, 1), (r2, h / 2, -1)):
        if rr < 1e-4:
            pts.append((0, z))
            continue
        arc = [(rr - b + b * math.sin(a), z + s * (b - b * math.cos(a))) for a in [PI / 2 * i / 4 for i in range(5)]] if b > 0 and rr > b else [(rr, z)]
        pts += arc if s == 1 else arc[::-1]
    pts.append((0, h / 2))
    return lathe(pts, loc, m, rot, seg, name, smooth_profile=False)


def cone(r=.5, h=1, loc=(0, 0, 0), m=None, rot=(0, 0, 0), name='cone', tip=.02):
    return cyl(r, h, loc, m, rot, r2=tip, name=name, bevel=min(.04, tip * .9))


def torus(R=1, r=.2, loc=(0, 0, 0), m=None, rot=(0, 0, 0), scale=1, name='torus', seg=56, arc=2 * PI):
    n = seg if arc > 6.28 else max(8, int(seg * arc / 2 / PI))
    pts = [(R * math.cos(arc * i / n), R * math.sin(arc * i / n), 0) for i in range(n + (0 if arc > 6.28 else 1))]
    return tube(pts, r, m, closed=arc > 6.28, loc=loc, rot=rot, scale=scale, name=name, smooth=False)


def _catmull(p, closed, sub):
    n = len(p)
    out = []
    P = [Vector(q) for q in p]
    rng = range(n if closed else n - 1)
    for i in rng:
        a, b, c, d = (P[(i - 1) % n] if closed or i > 0 else P[0] * 2 - P[1]), P[i], P[(i + 1) % n], (P[(i + 2) % n] if closed or i + 2 < n else P[-1] * 2 - P[-2])
        for k in range(sub):
            t = k / sub
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    if not closed:
        out.append(P[-1])
    return out


def tube(pts, r=.1, m=None, closed=False, loc=(0, 0, 0), rot=(0, 0, 0), scale=1, name='tube', smooth=True, seg=16, sub=8, flat=1):
    """A round tube through points; r is a number or one radius per point (tapered)."""
    n0 = len(pts)
    rad = list(r) if isinstance(r, (tuple, list)) else [r] * n0
    if smooth:
        R = [v.x for v in _catmull([(x, 0, 0) for x in rad], closed, sub)]
        P = _catmull(pts, closed, sub)
    else:
        P, R = [Vector(p) for p in pts], rad
    n = len(P)
    bm = bmesh.new()
    rings = []
    up = None
    for i in range(n):
        t = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(i + 1, n - 1)] - P[max(i - 1, 0)])
        t = t.normalized() if t.length else Vector((0, 0, 1))
        if up is None:
            up = t.orthogonal().normalized()
            if abs(t.y) < .8:
                up = (Vector((0, 1, 0)) - t * t.y).normalized()
        up = (up - t * up.dot(t)).normalized()
        sd = t.cross(up)
        rings.append([bm.verts.new(P[i] + (up * math.cos(2 * PI * k / seg) * flat + sd * math.sin(2 * PI * k / seg)) * max(R[i], 1e-3)) for k in range(seg)])
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        shift = 0
        if closed and i == n - 1:
            shift = min(range(seg), key=lambda s: (a[0].co - b[s].co).length)
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1 + shift) % seg], b[(k + shift) % seg]))
    if not closed:
        # rounded ends
        for ring, i, s in ((rings[0], 0, -1), (rings[-1], n - 1, 1)):
            t = (P[1] - P[0]).normalized() * -1 if s < 0 else (P[-1] - P[-2]).normalized()
            prev = ring
            for a in (PI / 6, PI / 3):
                new = [bm.verts.new(P[i] + (v.co - P[i]) * math.cos(a) + t * R[i] * math.sin(a) * .9) for v in ring]
                for k in range(seg):
                    f = (prev[k], prev[(k + 1) % seg], new[(k + 1) % seg], new[k])
                    bm.faces.new(f if s > 0 else f[::-1])
                prev = new
            c = bm.verts.new(P[i] + t * R[i] * .9)
            for k in range(seg):
                f = (prev[k], prev[(k + 1) % seg], c)
                bm.faces.new(f if s > 0 else f[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return _obj(me, m, loc, rot, scale, name)


def lathe(profile, loc=(0, 0, 0), m=None, rot=(0, 0, 0), seg=48, name='lathe', smooth_profile=True, scale=1, solid=0, sharp=.7):
    """Revolves (radius, z) points around Z."""
    pts = [(v.x, v.y) for v in _catmull([(a, b, 0) for a, b in profile], False, 6)] if smooth_profile else profile
    bm = bmesh.new()
    rings = []
    for (r, z) in pts:
        r = max(r, 0)
        rings.append([bm.verts.new((0, 0, z))] if r < 1e-4 else [bm.verts.new((r * math.cos(2 * PI * k / seg), r * math.sin(2 * PI * k / seg), z)) for k in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for k in range(seg):
            q = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]
            q = list(dict.fromkeys(q))
            if len(q) > 2:
                try:
                    bm.faces.new(q)
                except ValueError:
                    pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > sharp:
            e.smooth = False
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = _obj(me, m, loc, rot, scale, name)
    if solid:
        _mod(o, 'SOLIDIFY', thickness=solid, offset=-1)
    return o


def slab(poly, depth=.2, loc=(0, 0, 0), m=None, rot=(0, 0, 0), bevel=.03, name='slab', smooth=False, sub=6, scale=1, seg=3):
    """Extrudes a 2D outline drawn in the XZ plane (as seen by the camera) along Y."""
    pts = [(v.x, v.y) for v in _catmull([(a, b, 0) for a, b in poly], True, sub)] if smooth else poly
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, -depth / 2, z)) for x, z in pts])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = _obj(me, m, loc, rot, scale, name)
    if bevel:
        _mod(o, 'BEVEL', width=bevel, segments=seg, limit_method='ANGLE', angle_limit=.6)
    _mod(o, 'WEIGHTED_NORMAL')
    return o


def blob(parts, m=None, voxel=.05, smooth=8, name='blob', sub=0):
    """Melts ellipsoids [(loc, radii[, rot])] into one organic body."""
    bm = bmesh.new()
    for p in parts:
        loc, r = p[0], p[1]
        r = (r,) * 3 if not isinstance(r, (tuple, list)) else r
        rot = Euler(p[2]).to_matrix().to_4x4() if len(p) > 2 else Matrix()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1, matrix=Matrix.Translation(loc) @ rot @ Matrix.Diagonal((*r, 1)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = _obj(me, m, (0, 0, 0), (0, 0, 0), 1, name)
    _mod(o, 'REMESH', mode='VOXEL', voxel_size=voxel, use_smooth_shade=True)
    _mod(o, 'SMOOTH', factor=.5, iterations=smooth)
    if sub:
        _mod(o, 'SUBSURF', levels=sub, render_levels=sub)
    p = o.parent
    o.parent = None
    bpy.context.view_layer.update()
    bake(o)
    o.parent = p
    o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o


def displace(o, strength=.05, scale=.4, sub=0):
    if sub:
        _mod(o, 'SUBSURF', levels=sub, render_levels=sub)
    t = bpy.data.textures.new('d', 'CLOUDS')
    t.noise_scale = scale
    _mod(o, 'DISPLACE', strength=strength, texture=t, mid_level=.5)
    return o


def text(s, size=.5, loc=(0, 0, 0), m=None, depth=.04, rot=(PI / 2, 0, 0), name='text'):
    c = bpy.data.curves.new(name, 'FONT')
    c.body = s
    c.size = size
    c.extrude = depth
    c.bevel_depth = depth * .3
    c.align_x = 'CENTER'
    c.align_y = 'CENTER'
    o = bpy.data.objects.new(name, c)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, rot, _stack[-1]
    c.materials.append(m if not isinstance(m, str) else mat(m))
    return o


def surf(o, x, z, front=-10, d=(0, 1, 0)):
    """Point and normal where a ray from the front hits object o (in o's parent space)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    bvh = BVHTree.FromObject(o, dg)
    M = o.matrix_local
    Mi = M.inverted()
    a = Mi @ Vector((x, front, z))
    dr = (Mi.to_3x3() @ Vector(d)).normalized()
    hit, n, _, _ = bvh.ray_cast(a, dr)
    if hit is None:
        return Vector((x, 0, z)), Vector((0, -1, 0))
    return M @ hit, (M.to_3x3().inverted().transposed() @ n).normalized()


def look(n):
    """Euler that turns -Y towards direction n."""
    return Vector(n).to_track_quat('-Y', 'Z').to_euler()


def fur(o, length=.12, count=9000, color='#d98a3d', tip=None, rough=.35, clump=.35, seed=1, radius=.55, children=5, droop=.25):
    """Real hair strands (render only; exports use the smooth body)."""
    o['fur'] = (str(length), str(color), str(tip or color))  # for export.py
    bpy.context.view_layer.objects.active = o
    md = o.modifiers.new('fur', 'PARTICLE_SYSTEM')
    ps = md.particle_system
    st = ps.settings
    ps.seed = seed
    st.type = 'HAIR'
    st.count = count
    st.hair_step = 4
    st.brownian_factor = length * .03
    st.tangent_factor = 0
    st.effector_weights.gravity = 0
    st.use_advanced_hair = True
    st.object_align_factor = (0, 0, -length * droop / 4)
    st.normal_factor = length / 4  # strand length is 4 x the velocity
    st.child_type = 'INTERPOLATED'
    st.rendered_child_count = children
    st.child_percent = 1
    st.clump_factor = clump
    st.child_length = 1
    st.roughness_2 = length * rough
    st.root_radius = radius
    st.tip_radius = .05
    st.radius_scale = .012
    m = bpy.data.materials.new('hair')
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    nt = m.node_tree
    hi = nt.nodes.new('ShaderNodeHairInfo')
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.inputs[6].default_value = rgb(color)
    mx.inputs[7].default_value = rgb(tip or color)
    nt.links.new(hi.outputs['Intercept'], mx.inputs[0])
    nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    _set(b, 'Roughness', .55)
    _set(b, 'Specular IOR Level', .25)
    o.data.materials.append(m)
    st.material = len(o.data.materials)
    return o


# --- light, camera, render --------------------------------------------------------

def area(loc, target=(0, 0, 0), energy=300, size=2, color='#ffffff', name='area'):
    l = bpy.data.lights.new(name, 'AREA')
    l.energy, l.size, l.color = energy, size, rgb(color)[:3]
    o = bpy.data.objects.new(name, l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def point(loc, energy=60, size=.1, color='#ffffff'):
    l = bpy.data.lights.new('pt', 'POINT')
    l.energy, l.shadow_soft_size, l.color = energy, size, rgb(color)[:3]
    o = bpy.data.objects.new('pt', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    return o


def spot(loc, target, energy=500, angle=.6, color='#ffffff', size=.1):
    l = bpy.data.lights.new('spot', 'SPOT')
    l.energy, l.spot_size, l.color, l.shadow_soft_size, l.spot_blend = energy, angle, rgb(color)[:3], size, .5
    o = bpy.data.objects.new('spot', l)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def sun(rot=(.6, .2, .4), energy=3, color='#fff2dd', angle=.05):
    l = bpy.data.lights.new('sun', 'SUN')
    l.energy, l.angle, l.color = energy, angle, rgb(color)[:3]
    o = bpy.data.objects.new('sun', l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = rot
    return o


def world(top='#bfd9ff', bottom=None, strength=.6):
    """Gradient sky / ambient light."""
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    bg.inputs[1].default_value = strength
    bg.inputs[0].default_value = rgb(top)
    if bottom:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sx = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Generated'], sx.inputs[0])
        f = _ramp(nt, sx.outputs[2], -.05, .55)
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        mx.inputs[6].default_value = rgb(bottom)
        mx.inputs[7].default_value = rgb(top)
        nt.links.new(f, mx.inputs[0])
        nt.links.new(mx.outputs[2], bg.inputs[0])
    return w


def camera(loc=(0, -8, 3), target=(0, 0, 1), lens=60, dof=None, fstop=2.8, pano=False):
    c = bpy.data.cameras.new('cam')
    c.lens = lens
    o = bpy.data.objects.new('cam', c)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if pano:
        c.type = 'PANO'
        try:
            c.panorama_type = 'EQUIRECTANGULAR'
        except AttributeError:
            c.cycles.panorama_type = 'EQUIRECTANGULAR'
    if dof:
        c.dof.use_dof = True
        c.dof.focus_distance = dof
        c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o
    return o


def render(path, w=512, h=512, samples=48, transparent=False, quality=88, bounces=6):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    c = s.cycles
    c.samples = samples
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .03
    c.max_bounces = bounces
    c.transparent_max_bounces = 12
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = 'WEBP' if path.endswith('.webp') else 'PNG'
    s.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    s.render.image_settings.quality = quality
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    s.render.filepath = os.path.abspath(path)
    bpy.ops.render.render(write_still=True)


def bounds(objs=None):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in objs or bpy.context.scene.objects:
        if o.type not in ('MESH', 'FONT', 'CURVE') or o.hide_render:
            continue
        e = o.evaluated_get(dg)
        try:
            me = e.to_mesh()
        except RuntimeError:
            continue
        for v in me.vertices:
            p = o.matrix_world @ v.co
            for i in range(3):
                lo[i] = min(lo[i], p[i])
                hi[i] = max(hi[i], p[i])
        e.to_mesh_clear()
    return lo, hi


def fit(root, size=2.0):
    """Centres everything under root on the floor and scales it to a common size."""
    lo, hi = bounds(list(root.children_recursive))
    d = hi - lo
    k = size / max(d.x, d.z, d.y * .9)
    root.scale = (k,) * 3
    c = (lo + hi) / 2
    root.location = (-c.x * k, -c.y * k, -lo.z * k)
    bpy.context.view_layer.update()
    return d * k
