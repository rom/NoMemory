"""Writes the current model as a small GLB for the browser's 3D view.

Meshes are merged per moving part (the rig nodes of characters.py) and per
material class. Colours and procedural patterns are baked into vertex colours, so
that a whole card is a handful of draw calls. Fur becomes a material named
fur|length|root|tip that web/js/actors.js draws with shells.
gltfpack (npm i -g gltfpack, or GLTFPACK=path to its cli.js) simplifies and
quantizes the result; no mesh decoder is needed in the browser.
"""
import json, math, os, struct, subprocess, sys
import numpy as np
import bpy
from mathutils import Matrix, Vector, noise
from kit import rgb

RIG = {'Body', 'Head', 'ArmL', 'ArmR', 'EyeL', 'EyeR', 'LidL', 'LidR', 'BrowL', 'BrowR', 'Extra', 'EarL', 'EarR', 'FinL', 'FinR',
       'Hat', 'Mouth_smile', 'Mouth_open', 'Mouth_sad', 'Mouth_oh', 'hand'}
C = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # Z up -> Y up


def props(m):
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    v = lambda n: b.inputs[n].default_value
    e = v('Emission Strength')
    return dict(rough=v('Roughness'), metal=v('Metallic'), coat=v('Coat Weight'), sheen=v('Sheen Weight'), emit=e, alpha=v('Alpha'))


def srgb(c):
    return '#' + ''.join('%02x' % round(255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)) for x in c[:3])


def pattern(m, co, edge):
    """0..1 per vertex: how much of the second colour."""
    p = m.get('pat')
    if not p:
        return None
    kind, s = p[0], float(p[1])
    if kind == 'noise':
        return np.array([min(1, max(0, (noise.fractal(c * s, 1, 2, 4) * .5 + .5 - .35) / .3)) for c in map(Vector, co)])
    if kind == 'spots':
        return np.array([1. if noise.voronoi(Vector(q) * s)[0][0] < .32 else 0. for q in co])
    if kind == 'checker':
        if edge * s > .6:
            return np.full(len(co), .5)
        return (np.floor(co * s + 1e-4).sum(1) % 2).astype(float)
    ax = {'stripes': 0, 'stripesz': 2, 'stripesy': 1, 'wood': 0}.get(kind)
    if ax is None or edge * s * 20 > 2:
        return np.full(len(co), .5)
    x = co[:, ax] * s * 20
    if kind == 'wood':
        x = x + 3 * np.sin(co[:, 1] * 3) + np.sin(co[:, 2] * 9)
    return .5 + .5 * np.sin(x)


def collect(root):
    dg = bpy.context.evaluated_depsgraph_get()
    parts = {}
    for o in root.children_recursive:
        if o.type not in ('MESH', 'FONT'):
            continue
        hair = None
        for md in o.modifiers:
            if md.type == 'PARTICLE_SYSTEM':
                hair = o.get('fur')
                md.show_viewport = False
        a = o.parent
        while a and a != root and a.name not in RIG:
            a = a.parent
        a = a or root
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        if not nt:
            continue
        co = np.empty(len(me.vertices) * 3, 'f')
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        loops, lv, mi = np.empty(nt * 3, 'i'), np.empty(nt * 3, 'i'), np.empty(nt, 'i')
        me.loop_triangles.foreach_get('loops', loops)
        me.loop_triangles.foreach_get('vertices', lv)
        me.loop_triangles.foreach_get('material_index', mi)
        nn = np.empty(len(me.loops) * 3, 'f')
        me.corner_normals.foreach_get('vector', nn)
        nn = nn.reshape(-1, 3)[loops]
        M = np.array(C @ a.matrix_world.inverted() @ o.matrix_world)
        N = np.linalg.inv(M[:3, :3]).T
        P = (co @ M[:3, :3].T + M[:3, 3])[lv]
        W = nn @ N.T
        W /= np.maximum(np.linalg.norm(W, axis=1, keepdims=True), 1e-9)
        flip = np.linalg.det(M[:3, :3]) < 0
        t = P.reshape(-1, 3, 3)
        edge = float(np.median(np.linalg.norm(co[lv.reshape(-1, 3)][:, 0] - co[lv.reshape(-1, 3)][:, 1], axis=1)))
        for k in np.unique(mi):
            m = me.materials[k] if k < len(me.materials) else None
            if m is None:
                continue
            c1 = np.array(m.diffuse_color[:3])
            f = pattern(m, co, edge)
            col = np.tile(c1, (len(co), 1)) if f is None else c1 + (np.array(rgb(m['pat'][2])[:3]) - c1) * f[:, None]
            q = props(m)
            if hair:
                key = ('fur|%.3f|%s|%s' % (float(hair[0]), hair[1], hair[2]), .9, 0, 0, 0, 1, None)
            else:
                r = lambda x, s: round(round(x / s) * s, 2)
                key = ('fabric' if q['sheen'] else 'mat', r(max(.05, q['rough']), .15), 1 if q['metal'] > .5 else 0, r(q['coat'], .5), r(min(q['emit'], 3), .25), r(q['alpha'], .05), srgb(c1) if q['emit'] else None)
            s = np.repeat(mi == k, 3)
            idx = np.nonzero(s)[0]
            if flip:
                idx = idx.reshape(-1, 3)[:, ::-1].reshape(-1)
            parts.setdefault((a.name if a != root else '', key), []).append((P[idx], W[idx], col[lv[idx]]))
        bpy.data.meshes.remove(me)
    return parts


def export_glb(path, root=None, tris=4500, scale=1.0):
    root = root or next(o for o in bpy.context.scene.objects if o.type == 'EMPTY' and not o.parent)
    bpy.context.view_layer.update()
    parts = collect(root)
    nodes, meshes, mats, views, accs, blob = [], [], [], [], [], bytearray()
    root_m = root.matrix_world.copy()

    def acc(a, typ, target=34962):
        a = np.ascontiguousarray(a, 'f4')
        views.append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target))
        blob.extend(a.tobytes())
        d = dict(bufferView=len(views) - 1, componentType=5126, count=len(a), type=typ)
        if typ == 'VEC3':
            d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(d)
        return len(accs) - 1

    def material(key):
        for i, (k, _) in enumerate(mats):
            if k == key:
                return i
        name, rough, metal, coat, emit, alpha, ec = key
        m = dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, alpha], metallicFactor=metal, roughnessFactor=rough), extras={})
        ex = {}
        if alpha < 1:
            m['alphaMode'] = 'BLEND'
        if coat:
            ex['KHR_materials_clearcoat'] = dict(clearcoatFactor=coat, clearcoatRoughnessFactor=.12)
        if emit:
            m['emissiveFactor'] = [round(x, 4) for x in rgb(ec)[:3]]
            ex['KHR_materials_emissive_strength'] = dict(emissiveStrength=emit)
        if ex:
            m['extensions'] = ex
        mats.append((key, m))
        return len(mats) - 1

    def mesh_for(name):
        prims = []
        for (n, key), chunks in parts.items():
            if n == name:
                P, W, K = (np.concatenate([c[i] for c in chunks]) for i in range(3))
                prims.append(dict(attributes=dict(POSITION=acc(P, 'VEC3'), NORMAL=acc(W, 'VEC3'), COLOR_0=acc(np.clip(K, 0, 1), 'VEC3')), material=material(key)))
        if not prims:
            return None
        meshes.append(dict(name=name or 'model', primitives=prims))
        return len(meshes) - 1

    def add(o, name, M):
        l, q, s = (C @ M @ C.inverted()).decompose()
        n = dict(name=name, translation=list(l), rotation=[q.x, q.y, q.z, q.w], scale=list(s))
        i = len(nodes)
        nodes.append(n)
        k = mesh_for(name if o != root else '')
        if k is not None:
            n['mesh'] = k
        kids = []

        def walk(p):
            for c in p.children:
                if c.type == 'EMPTY' and c.name in RIG:
                    kids.append(add(c, c.name, o.matrix_world.inverted() @ c.matrix_world))
                else:
                    walk(c)
        walk(o)
        if kids:
            n['children'] = kids
        return i

    top = add(root, 'model', Matrix.Scale(scale, 4) @ root_m)
    total = sum(len(c[0]) // 3 for v in parts.values() for c in v)
    g = dict(asset=dict(version='2.0', generator='NoMemory art/export.py'), scene=0, scenes=[dict(nodes=[top])], nodes=nodes, meshes=meshes,
             materials=[m for _, m in mats], accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(blob))],
             extensionsUsed=['KHR_materials_clearcoat', 'KHR_materials_emissive_strength'])
    js = json.dumps(g).encode()
    js += b' ' * (-len(js) % 4)
    tmp = path + '.tmp.glb'
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(tmp, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 20 + len(js) + 8 + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob)
    tool = os.environ.get('GLTFPACK', 'gltfpack')
    cmd = (['node', tool] if tool.endswith('.js') else [tool])
    subprocess.run(cmd + ['-i', tmp, '-o', path, '-kn', '-km', '-ke', '-vp', '13', '-vn', '8', '-vc', '8', '-si', '%.4f' % min(1, tris / max(1, total)), '-slb'], check=True, stdout=subprocess.DEVNULL)
    os.remove(tmp)
    return total
