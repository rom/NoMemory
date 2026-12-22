"""The grown-up series: nine decks of realistic objects, no faces, no jokes."""
from cards import *  # noqa: F403
import kit

DECKS.update({
    'cars': ('Cars', 'Bilar', '#d9dde3', '#7d8794'),
    'bikes': ('Two wheels', 'Två hjul', '#e4dfd6', '#9a8c78'),
    'clothes': ('Wardrobe', 'Garderoben', '#eadfd8', '#a88d80'),
    'vehicles': ('Vehicles', 'Fordon', '#d5e0ea', '#6f8aa5'),
    'sports': ('Sports', 'Sport', '#d8e4da', '#6f9079'),
    'dining': ('Food & drink', 'Mat & dryck', '#e6dccb', '#8d7455'),
    'pets': ('Pets', 'Husdjur', '#e8e2d6', '#a59a84'),
    'work': ('At work', 'På jobbet', '#dcdcd6', '#84847a'),
    'tech': ('Computers & phones', 'Datorer & telefoner', '#d2d7e0', '#59647a'),
})
GROWN = ('cars', 'bikes', 'clothes', 'vehicles', 'sports', 'dining', 'pets', 'work', 'tech')

RUBBER = '#1b1b1e'


def rubber(): return mat(RUBBER, .75, coat=0, bump=.15, bscale=40)
def steel(): return mat('#b9c0c9', .28, 1)
def dark(): return mat('#24262b', .4, coat=.3)
def glassm(): return mat('#1c2530', .04, coat=1, metal=.2)
def leather(c='#7a4a2a'): return mat(c, .45, coat=.35, bump=.35, bscale=28)


def loft(st, m, n=40, sub=5, name='loft'):
    """Skins rounded sections (y, half width, z low, z high, squareness) along Y."""
    rows = [_catmullv([Vector((s[0], s[1], s[2])) for s in st], sub), _catmullv([Vector((s[3], s[4], 0)) for s in st], sub)]
    bm = bmesh.new()
    rings = []
    for a, b in zip(*rows):
        y, hw, z0, z1, e = a.x, max(a.y, .005), a.z, b.x, max(b.y, 2)
        ring = []
        for k in range(n):
            t = 2 * PI * k / n
            c, s = math.cos(t), math.sin(t)
            ring.append(bm.verts.new((hw * math.copysign(abs(c) ** (2 / e), c), y, (z0 + z1) / 2 + (z1 - z0) / 2 * math.copysign(abs(s) ** (2 / e), s))))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return kit._obj(me, m, (0, 0, 0), (0, 0, 0), 1, name)


def _catmullv(p, sub):
    return kit._catmull([tuple(q) for q in p], False, sub)


def cut(o, cutters):
    for c in cutters:
        kit._mod(o, 'BOOLEAN', object=c, operation='DIFFERENCE')
    p = o.parent
    o.parent = None
    ps = [c.parent for c in cutters]
    for c in cutters:
        c.parent = None
    bpy.context.view_layer.update()
    bake(o)
    o.parent = p
    for c in cutters:
        bpy.data.objects.remove(c)
    o.data.set_sharp_from_angle(angle=.6)
    return o


def wheel(x, y, z, r, w=.2, rim=None, spokes=5, tyre=.3):
    """A car wheel turning around X."""
    rim = rim or steel()
    s = 1 if x > 0 else -1
    with group('wheel', (x, y, z), (0, D(90) * s, 0)):
        lathe([(r * (1 - tyre), -w / 2), (r * .94, -w / 2), (r, -w * .36), (r, w * .36), (r * .94, w / 2), (r * (1 - tyre), w / 2)], m=rubber(), smooth_profile=False)
        cyl(r * (1 - tyre) + .005, w * .8, m=mat('#3a3d43', .5, metal=.6), bevel=.01)
        torus(r * (1 - tyre), w * .09, (0, 0, w * .42), rim, seg=40)
        for i in range(spokes):
            a = 2 * PI * i / spokes
            tube([(0, 0, w * .4), (r * (1 - tyre) * math.cos(a), r * (1 - tyre) * math.sin(a), w * .42)], [r * .13, r * .08], rim, smooth=False, flat=.5, seg=10)
        cyl(r * .15, w * .3, (0, 0, w * .38), rim, bevel=.01)


def car(paint, belt, roof, hw=.52, z0=.17, wr=.24, axles=(-.82, .82), rim=None, spokes=5, lights='round', roofpaint=None, grille=True, open_top=False, cabin_w=.8, pillars=True, sq=4.5):
    """belt: [(y, z)] the top line of the body, front (-) to back (+); roof: the cabin line."""
    p = mat(paint, .18, coat=1, metal=.25) if isinstance(paint, str) else paint
    n = len(belt)
    st = []
    for i, (y, z) in enumerate(belt):
        end = min(i, n - 1 - i)
        k = [.80, .95, 1][min(end, 2)]
        st.append((y, hw * k, z0 + (.05 if end == 0 else 0), z, sq))
    body = loft(st, p)
    cut(body, [cyl(wr * 1.16, 2, (0, y, wr), None, rot=(0, D(90), 0)) for y in axles])
    L0, L1 = belt[0][0], belt[-1][0]
    for y in axles:
        cyl(wr * 1.15, hw * 1.7, (0, y, wr), mat('#0d0d0f', 1, coat=0), rot=(0, D(90), 0), bevel=0)
        for s in (-1, 1):
            wheel(s * (hw - .07), y, wr, wr, .17, rim, spokes)
    # sills, bumpers
    for y in (L0 + .03, L1 - .03):
        tube([(-hw * .82, y + (.06 if y < 0 else -.06), z0 + .1), (0, y + (-.03 if y < 0 else .03), z0 + .1), (hw * .82, y + (.06 if y < 0 else -.06), z0 + .1)], .045, dark(), flat=1)
    zf, zr = belt[0][1], belt[-1][1]
    for s in (-1, 1):
        if lights == 'round':
            q = surf(body, s * hw * .6, zf - .07)[0]
            ball((.075, .045, .075), q, mat('#f4f9ff', .03, coat=1, emit=.5))
            torus(.075, .012, q, chrome(), rot=(D(90), 0, 0), seg=28)
        else:
            q = surf(body, s * hw * .6, zf - .06)[0]
            ball((.13, .05, .04), q, mat('#f4f9ff', .03, coat=1, emit=.7), rot=(0, s * D(-8), s * D(14)))
        q = surf(body, s * hw * .62, zr - .08, front=10, d=(0, -1, 0))[0]
        box((.16, .05, .07), q, mat('#c01818', .1, coat=1, emit=.3), bevel=.02)
    if grille:
        q = surf(body, 0, z0 + .2)[0]
        slab(rrect(hw * .85, .11, .04), .04, q, mat('#0e0f11', .4), bevel=.01)
        for i in range(3):
            box((hw * .8, .012, .008), q + Vector((0, -.024, -.03 + i * .03)), chrome(), bevel=0)
    for (y, d) in ((L0, -1), (L1, 1)):
        q = surf(body, 0, z0 + .11, front=10 * d, d=(0, -d, 0))[0]
        box((.26, .015, .06), q + Vector((0, d * .05, 0)), mat('#fafafa', .4), bevel=.004)
    if roof:
        cw = hw * cabin_w
        zb = min(z for _, z in belt[1:-1]) - .1
        m = len(roof)
        gl = loft([(y, cw * (.94 if i in (0, m - 1) else 1), zb, z, 3.6) for i, (y, z) in enumerate(roof)], glassm())
        for v in gl.data.vertices:  # tumblehome
            v.co.x *= 1 - .22 * max(0, min(1, (v.co.z - zb) / (max(z for _, z in roof) - zb)))
        if not open_top:
            zt = max(z for _, z in roof)
            top = [q for q in roof if q[1] > zt - .09]
            rp = mat(roofpaint, .2, coat=1) if roofpaint else p
            r = loft([(y, cw * .8, z - .05, z + .012, 4) for y, z in top], rp)
            if pillars:
                for s in (-1, 1):
                    xs = lambda z: s * cw * (1.005 - .22 * max(0, min(1, (z - zb) / (zt - zb))))
                    ya, za = roof[0]
                    yb, zb2 = top[0]
                    tube([(xs(za) * .93, ya, za - .02), (xs(zb2) * .97, yb, zb2 - .015)], .02, rp, smooth=False)
                    ya, za = roof[-1]
                    yb, zb2 = top[-1]
                    tube([(xs(za) * .93, ya, za - .02), (xs(zb2) * .97, yb, zb2 - .015)], .028, rp, smooth=False)
                    ym = (top[0][0] + top[-1][0]) / 2
                    tube([(xs(zb + .1), ym + .03, zb + .1), (xs(zt - .1) * 1.0, ym, zt - .06)], .02, rp, smooth=False)
        for s in (-1, 1):
            ball((.06, .035, .04), (s * (hw + .04), roof[0][0] + .16, zb + .16), p)
            tube([(s * hw * .9, roof[0][0] + .18, zb + .1), (s * (hw + .02), roof[0][0] + .17, zb + .14)], .012, dark(), smooth=False)
    # door lines and handles
    for s in (-1, 1):
        for y in ((-.36, .30) if len(belt) else ()):
            pts = []
            for z in (z0 + .06, z0 + .16, z0 + .26):
                q, nn = surf_x(body, y, z, s)
                pts.append(q)
            tube(pts, .005, mat('#101012', .8), sub=2, seg=6)
        q, nn = surf_x(body, .18, z0 + .28, s)
        box((.02, .1, .018), q, chrome(), bevel=.006)
    return body


def surf_x(o, y, z, side):
    bpy.context.view_layer.update()
    bvh = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
    h, n, _, _ = bvh.ray_cast(Vector((side * 5, y, z)), Vector((-side, 0, 0)))
    return (h, n) if h else (Vector((side * .5, y, z)), Vector((side, 0, 0)))


# ================================ cars ====================================================

@card('cars', 'Sports car', 'Sportbil', rot=-52)
def sportscar():
    car('#c4161c', [(-1.22, .36), (-1.1, .43), (-.7, .52), (-.3, .56), (.4, .6), (.9, .62), (1.12, .58), (1.2, .5)],
        [(-.36, .55), (.0, .78), (.3, .82), (.95, .6)], hw=.56, z0=.13, wr=.25, axles=(-.78, .8), lights='slim', spokes=7, rim=mat('#2a2c31', .25, 1))
    box((1.0, .2, .03), (0, 1.12, .76), dark(), bevel=.012)
    for s in (-1, 1):
        box((.03, .12, .16), (s * .36, 1.08, .67), dark(), bevel=.005)
        slab([(-.2, 0), (.12, 0), (.16, .1)], .03, (s * .555, .42, .38), dark(), rot=(0, 0, D(90)), bevel=.006)


@card('cars', 'Estate car', 'Herrgårdsvagn', rot=-52)
def estatecar():
    car('#1f3f66', [(-1.22, .5), (-1.16, .6), (-.8, .66), (-.42, .68), (.4, .7), (.9, .71), (1.14, .7), (1.2, .6)],
        [(-.52, .67), (-.2, .98), (.3, 1.03), (.95, 1.0), (1.14, .7)], hw=.5, wr=.235, sq=6, lights='slim')
    for s in (-1, 1):
        tube([(s * .31, -.1, 1.04), (s * .31, .0, 1.08), (s * .31, .8, 1.07), (s * .31, .92, 1.02)], .014, chrome())


@card('cars', 'Small hatchback', 'Småbil', rot=-52)
def hatchback():
    car('#e9b41c', [(-.92, .48), (-.86, .58), (-.6, .66), (-.35, .69), (.3, .71), (.7, .72), (.88, .7), (.94, .56)],
        [(-.48, .67), (-.18, 1.0), (.2, 1.05), (.68, 1.0), (.88, .7)], hw=.47, wr=.21, axles=(-.58, .6), roofpaint='#f4f4f0')


@card('cars', 'Off-roader', 'Terrängbil', rot=-52)
def offroader():
    car('#4c5a3a', [(-1.05, .72), (-1.03, .8), (-.7, .84), (-.35, .85), (.4, .86), (.85, .86), (1.02, .86), (1.05, .78)],
        [(-.42, .84), (-.34, 1.28), (.2, 1.32), (.9, 1.3), (1.0, .86)], hw=.53, z0=.33, wr=.32, axles=(-.68, .68), sq=9, rim=mat('#d8dade', .4), cabin_w=.92)
    wheel(0.001, 1.18, .72, .3, .16)
    for o in bpy.context.scene.objects[-1:]:
        pass
    for y in (-.1, .2, .5, .8):
        box((.9, .035, .03), (0, y, 1.36), dark(), bevel=.01)
    for s in (-1, 1):
        box((.03, 1.05, .03), (s * .42, .35, 1.36), dark(), bevel=.01)
        box((.07, .8, .04), (s * .55, 0, .33), dark(), bevel=.015)


@card('cars', 'Classic rounded car', 'Klassisk bubbla', rot=-52)
def classicround():
    car('#8fb8b4', [(-1.0, .42), (-.95, .52), (-.7, .62), (-.4, .7), (.2, .72), (.6, .7), (.9, .58), (1.0, .44)],
        [(-.42, .7), (-.12, 1.02), (.12, 1.07), (.45, .98), (.78, .66)], hw=.44, wr=.24, axles=(-.62, .62), sq=3, grille=False, rim=mat('#f0ece0', .3, coat=.8), spokes=0)
    for s in (-1, 1):
        for y in (-.62, .62):
            o = torus(.29, .075, (s * .44, y, .25), mat('#8fb8b4', .18, coat=1, metal=.25), rot=(0, D(90), 0), arc=PI, scale=(1, 1, 1.6))
            o.rotation_euler = (D(90), 0, D(90))
        tube([(s * .47, -.3, .22), (s * .47, .3, .22)], .035, dark(), smooth=False)
    tube([(-.44, -1.02, .3), (0, -1.09, .3), (.44, -1.02, .3)], .035, chrome())


@card('cars', 'Convertible', 'Cabriolet', rot=-52, tilt=8)
def convertible():
    car('#f2efe6', [(-1.2, .46), (-1.12, .55), (-.7, .61), (-.42, .63), (.4, .64), (.85, .63), (1.12, .58), (1.2, .48)], None, hw=.51, wr=.24, rim=chrome())
    ball((.4, .5, .06), (0, .12, .63), mat('#3a1c14', .7))
    for y in (-.02, .42):
        for s in (-1, 1):
            box((.32, .1, .3), (s * .2, y + .16, .74), leather('#a03a24'), rot=(D(-12), 0, 0), bevel=.045)
            box((.32, .28, .08), (s * .2, y, .64), leather('#a03a24'), bevel=.035)
    slab([(-.42, 0), (.42, 0), (.34, .24), (-.34, .24)], .012, (0, -.36, .62), mat('#9ab4c4', .03, alpha=.35, coat=1), rot=(D(-32), 0, 0), bevel=.003)
    tube([(-.43, -.36, .61), (-.35, -.23, .85), (.35, -.23, .85), (.43, -.36, .61)], .016, chrome(), smooth=False)
    torus(.1, .014, (-.2, -.17, .74), dark(), rot=(D(62), 0, 0), seg=28)


@card('cars', 'Pickup', 'Pickup', rot=-52)
def pickup():
    car('#8c2f22', [(-1.25, .6), (-1.2, .7), (-.8, .75), (-.5, .77), (.2, .78), (.8, .78), (1.2, .78), (1.26, .7)],
        [(-.58, .76), (-.3, 1.1), (.0, 1.13), (.22, 1.08), (.28, .77)], hw=.53, z0=.26, wr=.28, axles=(-.84, .84), sq=8)
    box((.86, .84, .05), (0, .78, .775), mat('#17171a', .8), bevel=.01)
    for i in range(4):
        box((.72, .15, .035), (0, .48 + i * .19, .83), wood('#b98a52', '#96683a'), bevel=.01)


@card('cars', 'Camper van', 'Husbil', rot=-52)
def campervan():
    p = '#e8dfc8'
    car(p, [(-1.12, .62), (-1.1, .72), (-.8, .76), (-.3, .76), (.3, .76), (.8, .76), (1.08, .76), (1.12, .66)],
        [(-1.04, .74), (-.9, 1.14), (-.5, 1.22), (.4, 1.23), (.95, 1.2), (1.08, .74)], hw=.5, z0=.2, wr=.22, axles=(-.72, .72), sq=5, cabin_w=.97, grille=False)
    for s in (-1, 1):
        box((.01, 2.1, .3), (s * .5, 0, .38), mat('#2f8a8a', .2, coat=1), bevel=0)
    box((.7, .9, .06), (0, .2, 1.27), mat('#d8cfb8', .5), bevel=.02)
    box((.3, 1.0, .06), (.2, .1, 1.34), mat('#e07a3a', .3, coat=.6), bevel=.025)
    torus(.1, .012, (0, -1.13, .62), chrome(), rot=(D(90), 0, 0))
    for s in (-1, 1):
        tube([(s * .05, -1.14, .69), (0, -1.14, .55)], .01, chrome(), smooth=False)


@card('cars', 'Racing car', 'Formelbil', rot=-52, tilt=6)
def racecar():
    p, k = mat('#123a8a', .12, coat=1, metal=.3), mat('#17181c', .35, coat=.5)
    loft([(-1.35, .06, .18, .24, 3), (-.9, .11, .16, .34, 3), (-.4, .2, .14, .5, 3.5), (0, .3, .14, .54, 4), (.5, .26, .14, .62, 3.5), (1.0, .12, .18, .44, 3), (1.2, .06, .2, .34, 3)], p)
    for s in (-1, 1):
        loft([(-.12, .1, .14, .4, 4), (.1, .18, .12, .44, 5), (.55, .16, .12, .4, 4), (.95, .06, .14, .26, 3)], p).location.x = s * .4
        box((.02, .14, .2), (s * .42, -.14, .29), k, bevel=.005)
        for y, r, w in ((-.85, .24, .24), (.95, .26, .3)):
            wheel(s * .62, y, r, r, w, mat('#d8a020', .3, 1), 9)
            for z in (.2, .32):
                tube([(s * .1, y + .05, z), (s * .52, y, z - .02)], .014, k, smooth=False)
        box((.02, .3, .16), (s * .62, -1.32, .16), p, bevel=.005)
        box((.02, .26, .32), (s * .44, 1.24, .66), p, bevel=.005)
    box((1.24, .2, .025), (0, -1.34, .12), k, bevel=.008)
    box((1.24, .1, .02), (0, -1.24, .2), k, rot=(D(12), 0, 0), bevel=.006)
    for z in (.62, .76):
        box((.88, .16, .02), (0, 1.24, z), k, rot=(D(14), 0, 0), bevel=.006)
    ball((.17, .26, .08), (0, .02, .53), k)
    ball(.12, (0, .06, .6), mat('#e8c020', .1, coat=1))
    ball((.1, .05, .045), (0, -.03, .61), glassm())
    tube([(0, -.32, .5), (0, -.2, .66), (.2, .1, .64)], .018, k)
    tube([(0, -.2, .66), (-.2, .1, .64)], .018, k)


@card('cars', 'Electric saloon', 'Elbil', rot=-52)
def electriccar():
    car('#b8bcc4', [(-1.22, .42), (-1.14, .52), (-.75, .6), (-.4, .63), (.4, .67), (.9, .69), (1.14, .66), (1.22, .54)],
        [(-.62, .62), (-.12, .92), (.25, .97), (.65, .9), (1.02, .69)], hw=.52, z0=.15, wr=.25, lights='slim', grille=False, spokes=9, roofpaint='#101216')
    with group('post', (.95, .35, 0)):
        box((.24, .2, 1.0), (0, 0, .5), mat('#f4f6f8', .3, coat=.6), bevel=.05)
        slab(rrect(.16, .22, .02), .02, (0, -.1, .8), mat('#18c07a', .2, emit=1), bevel=.004)
        tube([(-.1, -.05, .55), (-.3, -.1, .2), (-.42, .1, .4), (-.44, .2, .52)], .022, dark())


@card('cars', 'Taxi', 'Taxi', rot=-52)
def taxi():
    car('#f0b400', [(-1.22, .52), (-1.16, .62), (-.8, .68), (-.45, .7), (.45, .71), (.85, .71), (1.14, .68), (1.2, .56)],
        [(-.55, .69), (-.22, 1.01), (.1, 1.05), (.45, 1.02), (.82, .7)], hw=.51, wr=.235, sq=6)
    box((.36, .14, .13), (0, .1, 1.13), mat('#fff6d8', .4, emit=.6), bevel=.03)
    text('TAXI', .11, (0, .025, 1.13), mat('#17171a'), .003)
    for s in (-1, 1):
        for i in range(12):
            for j in range(2):
                if (i + j) % 2:
                    box((.008, .07, .04), (s * .512, -.4 + i * .07, .5 + j * .04), mat('#17171a', .4), bevel=0)


@card('cars', 'Limousine', 'Limousin', rot=-52)
def limousine():
    car('#17181c', [(-1.55, .48), (-1.48, .58), (-1.1, .63), (-.8, .65), (.6, .66), (1.1, .66), (1.45, .62), (1.55, .5)],
        [(-.9, .64), (-.6, .93), (-.1, .96), (.75, .94), (1.05, .65)], hw=.48, wr=.225, axles=(-1.1, 1.1), sq=6, rim=chrome(), spokes=9)
    for s in (-1, 1):
        box((.012, 2.0, .018), (s * .483, 0, .5), chrome(), bevel=0)
        for i in range(4):
            box((.02, .03, .24), (s * .36, -.4 + i * .32, .8), mat('#17181c', .2, coat=1), rot=(0, s * D(-12), 0), bevel=0)


# ================================ bikes ===========================================================

def spoked(x, z, r, tyre=.03, rim='#c4c9d0', n=26, tc=RUBBER, hub=.03):
    with group('w', (x, 0, z), (D(90), 0, 0)):
        torus(r, tyre, m=mat(tc, .7), seg=72)
        torus(r - tyre * 1.2, tyre * .55, m=mat(rim, .25, 1), seg=72)
        for i in range(n):
            a = 2 * PI * i / n
            s = .03 if i % 2 else -.03
            tube([(hub * math.cos(a + .5), hub * math.sin(a + .5), s), ((r - tyre) * math.cos(a), (r - tyre) * math.sin(a), 0)], .0035, chrome(), smooth=False, seg=5)
        cyl(hub, .1, m=chrome())


def bicycle(paint, r=.46, wb=1.35, seat=1.08, bar='flat', tyre=.028, step=False, saddle='#1d1d20', fender=None, straight_top=True, crankx=-.08, tr=.027, tc=RUBBER, fork=None):
    """Side view, front wheel to the right (+X)."""
    p = mat(paint, .2, coat=1, metal=.2)
    xr, xf = -wb / 2, wb / 2
    for x in (xr, xf):
        spoked(x, r, r, tyre, tc=tc)
    bb = (crankx, 0, r * .72)
    st = (crankx - .2, 0, seat - .16)
    hd, hb = (xf - .24, 0, seat - .08), (xf - .19, 0, seat - .26)
    T = lambda a, b, q=tr: tube([a, b], q, p, smooth=False, seg=12)
    T(bb, st)
    T(bb, hb, tr * 1.15)
    T(hd, hb, tr * 1.25)
    if step:
        tube([hb, (.1, 0, r + .12), (crankx - .08, 0, r + .16)], tr, p)
    else:
        T((st[0] + .015, 0, st[2] - .04), hd)
    for s in (-1, 1):
        o = Vector((0, s * .055, 0))
        T(Vector((xr, 0, r)) + o, Vector(st) + o * .4 - Vector((0, 0, .05)), tr * .55)
        T(Vector((xr, 0, r)) + o, Vector(bb) + o * .4, tr * .6)
        tube([Vector(hb) + o * .7, Vector((xf - .1, s * .06, r + .2)), Vector((xf, s * .06, r))], tr * .75, fork or p)
    tube([st, (st[0] - .03, 0, seat)], tr * .75, chrome(), smooth=False)
    blob([((st[0] - .1, 0, seat + .04), (.13, .09, .035)), ((st[0] + .06, 0, seat + .04), (.13, .035, .03))], leather(saddle), voxel=.015, smooth=3)
    top = (hd[0] - .02, 0, seat + .02)
    tube([hd, top], tr * .8, chrome(), smooth=False)
    k = dark()
    if bar == 'drop':
        for s in (-1, 1):
            tube([top, (top[0] + .02, s * .2, seat + .03), (top[0] + .16, s * .21, seat + .02), (top[0] + .2, s * .21, seat - .08), (top[0] + .1, s * .21, seat - .15), (top[0] - .02, s * .21, seat - .15)], .017, k)
    elif bar == 'flat':
        tube([(top[0], -.3, seat + .03), (top[0] + .02, 0, seat + .02), (top[0], .3, seat + .03)], .018, k)
        for s in (-1, 1):
            tube([(top[0], s * .22, seat + .03), (top[0] - .01, s * .33, seat + .03)], .027, rubber(), smooth=False)
    elif bar == 'high':
        for s in (-1, 1):
            tube([top, (top[0] + .02, s * .12, seat + .2), (top[0], s * .28, seat + .22), (top[0] - .06, s * .32, seat + .22)], .017, chrome())
    else:
        for s in (-1, 1):
            tube([top, (top[0] + .02, s * .16, seat + .1), (top[0] - .12, s * .25, seat + .08), (top[0] - .3, s * .27, seat + .02)], .017, chrome())
            tube([(top[0] - .2, s * .26, seat + .05), (top[0] - .33, s * .27, seat + .01)], .026, leather(saddle), smooth=False)
    # drive train
    with group('crank', bb, (D(90), 0, 0)):
        torus(.105, .009, (0, 0, .06), chrome(), seg=40)
        for i in range(5):
            tube([(0, 0, .06), (.1 * math.cos(i * 1.257), .1 * math.sin(i * 1.257), .06)], .009, chrome(), smooth=False, seg=6)
        cyl(.03, .17, m=chrome())
    for s, a in ((-1, D(-35)), (1, D(145))):
        e = Vector((bb[0] + .18 * math.cos(a), s * .1, bb[2] + .18 * math.sin(a)))
        tube([(bb[0], s * .09, bb[2]), e], .014, chrome(), smooth=False)
        box((.1, .09, .025), e + Vector((0, s * .05, 0)), k, bevel=.008)
    with group('cog', (xr, -.055, r), (D(90), 0, 0)):
        torus(.045, .012, m=chrome(), seg=24)
    for dz, rr in ((1, .105), (-1, .105)):
        tube([(xr, -.06, r + dz * .045), (bb[0], -.06, bb[2] + dz * .105)], .008, dark(), smooth=False, seg=6)
    if fender:
        f = mat(fender, .2, coat=1, metal=.2)
        for x, a0, a1 in ((xr, 20, 190), (xf, 5, 150)):
            tube([(x + (r + .05) * math.cos(D(a)), 0, r + (r + .05) * math.sin(D(a))) for a in range(a0, a1 + 1, 17)], .035, f, flat=1.2)
    return xr, xf, r, top, seat


@card('bikes', 'Road bike', 'Racercykel')
def roadbike():
    bicycle('#c8181e', bar='drop', tyre=.016, seat=1.12)
    cyl(.035, .2, (.02, 0, .66), mat('#f4f4f4', .3), rot=(0, D(36), 0))


@card('bikes', 'Mountain bike', 'Mountainbike')
def mountainbike():
    xr, xf, r, top, seat = bicycle('#1f6a4a', tyre=.05, seat=1.06, tr=.034, fork=dark())
    for x in (xr, xf):
        for i in range(44):
            a = i * 2 * PI / 44
            box((.03, .09, .024), (x + (r + .048) * math.cos(a), 0, r + (r + .048) * math.sin(a)), rubber(), rot=(0, PI / 2 - a, 0), bevel=0)
    for s in (-1, 1):
        cyl(.035, .24, (xf - .1, s * .065, r + .24), chrome(), rot=(0, D(-20), 0))


@card('bikes', 'City bike with basket', 'Stadscykel med korg')
def citybike():
    xr, xf, r, top, seat = bicycle('#6f9aa8', bar='swept', step=True, saddle='#8a5226', fender='#6f9aa8', tyre=.026, tc='#e8dcc0', seat=1.05)
    b = mat('#c89a5a', .8, pattern='checker', color2='#a87a3e', pscale=16)
    with group('basket', (xf - .02, 0, seat - .12)):
        lathe([(.12, -.12), (.17, .14)], m=b, solid=.02, scale=(1, 1.15, 1), smooth_profile=False, seg=28)
        cyl(.12, .02, (0, 0, -.12), b)
        torus(.175, .015, (0, 0, .14), b, scale=(1, 1.15, 1))
        for i in range(5):
            tube([(-.05 + i * .02, 0, 0), (-.08 + i * .045, .02 * i, .3 + .03 * (i % 2))], [.01, .006], mat('#5cae3e'), smooth=False)
            ball((.04, .035, .045), (-.08 + i * .045, .02 * i, .33 + .03 * (i % 2)), mat(['#d8486a', '#f0c040', '#f4f0e8'][i % 3], .6))
    for s in (-1, 1):
        tube([(xr, s * .06, r), (xr - .05, s * .07, r + .5)], .01, chrome(), smooth=False)
    box((.42, .16, .02), (xr - .02, 0, r + .53), chrome(), bevel=.006)


@card('bikes', 'BMX', 'BMX')
def bmx():
    xr, xf, r, top, seat = bicycle('#e0a010', r=.36, wb=1.08, seat=.78, bar='high', tyre=.042, tr=.03)
    for x in (xr, xf):
        cyl(.022, .36, (x, 0, r), chrome(), rot=(D(90), 0, 0))


@card('bikes', 'Penny-farthing', 'Höghjuling')
def pennyfarthing():
    k = mat('#17181c', .25, coat=.8)
    spoked(.18, .78, .78, .02, rim='#2a2c31', n=44, hub=.05)
    spoked(-.88, .2, .2, .018, rim='#2a2c31', n=14)
    tube([(.12, 0, 1.68), (-.2, 0, 1.56), (-.62, 0, 1.1), (-.84, 0, .55), (-.88, .05, .2)], [.03, .032, .028, .022, .016], k)
    for s in (-1, 1):
        tube([(.12, 0, 1.68), (.18, s * .06, 1.5), (.18, s * .07, .78)], .018, k)
        tube([(.12, 0, 1.72), (.16, s * .2, 1.72), (.08, s * .33, 1.66)], .014, chrome())
        ball((.05, .03, .03), (.07, s * .35, 1.65), wood('#6a3a1c', '#4a2812'))
        tube([(.18, s * .09, .78), (.18 + s * .13, s * .1, .78 - s * .06)], .012, chrome(), smooth=False)
        box((.09, .08, .025), (.18 + s * .13, s * .15, .78 - s * .06), k, bevel=.006)
    blob([((-.22, 0, 1.66), (.13, .09, .035)), ((-.08, 0, 1.68), (.1, .035, .03))], leather('#6a3a1c'), voxel=.015, smooth=3)


@card('bikes', 'Cargo bike', 'Lådcykel')
def cargobike():
    xr, xf, r, top, seat = bicycle('#23262c', bar='swept', step=True, wb=1.3, r=.4, seat=1.0, saddle='#8a5226', fender='#23262c')
    w = wood('#d0a066', '#b98a4e')
    with group('box', (.95, 0, .52)):
        for s in (-1, 1):
            slab([(-.42, -.2), (.34, -.2), (.5, .3), (-.42, .3)], .03, (0, s * .32, 0), w, bevel=.008)
        box((.03, .64, .5), (-.42, 0, .05), w, bevel=.008)
        box((.03, .64, .53), (.42, 0, .05), w, rot=(0, D(17), 0), bevel=.008)
        box((.78, .64, .03), (-.04, 0, -.2), w, bevel=.008)
        for i, (c, x, y) in enumerate((('#c8a070', -.18, .05), ('#b08a5a', .16, -.1))):
            box((.3, .3, .34), (x, y, .16 + i * .05), mat(c, .8), bevel=.01)
            box((.31, .05, .345), (x, y, .16 + i * .05), mat('#e8dcc0', .4), bevel=0)
    for s in (-1, 1):
        with group('w', (1.0, s * .42, 0)):
            spoked(0, .3, .3, .028, n=20)


@card('bikes', 'Motorcycle', 'Motorcykel')
def motorcycle():
    p, k = mat('#7a1218', .12, coat=1, metal=.4), dark()
    for x in (-.78, .82):
        with group('w', (x, 0, .36), (D(90), 0, 0)):
            torus(.29, .085, m=rubber(), seg=56)
            torus(.22, .02, (0, 0, 0), chrome(), seg=48)
            cyl(.07, .16, m=chrome())
            for i in range(14):
                a = i * .4488
                tube([(.05 * math.cos(a), .05 * math.sin(a), .03 * (-1) ** i), (.22 * math.cos(a), .22 * math.sin(a), 0)], .007, chrome(), smooth=False, seg=6)
            cyl(.14, .012, (0, 0, .09), steel())
    loft([(-.12, .1, .74, .86, 3), (.1, .17, .68, .98, 2.6), (.35, .19, .66, 1.02, 2.6), (.5, .12, .7, .94, 2.6)], p).rotation_euler = (0, 0, D(-90))
    blob([((-.38, 0, .8), (.3, .15, .07)), ((-.7, 0, .86), (.16, .12, .06))], leather('#2a1c16'), voxel=.025)
    tube([(-1.08, 0, .5), (-1.0, 0, .68), (-.78, 0, .78), (-.56, 0, .72)], .1, p, flat=.4)
    tube([(.55, 0, .7), (.8, 0, .79), (1.02, 0, .68)], .09, p, flat=.35)
    for s in (-1, 1):
        tube([(.5, s * .1, 1.08), (.82, s * .11, .36)], .03, chrome(), smooth=False)
        tube([(.48, 0, 1.08), (.42, s * .2, 1.16), (.28, s * .36, 1.12)], .018, chrome())
        tube([(.32, s * .33, 1.13), (.2, s * .4, 1.1)], .028, rubber(), smooth=False)
        tube([(-.35, s * .14, .72), (-.78, s * .14, .36)], .03, chrome(), smooth=False)
        tube([(.12, s * .1, .42), (.2, s * .16, .26), (-.1, s * .17, .22), (-.95, s * .17, .3)], [.035, .04, .045, .06], chrome())
    box((.42, .24, .3), (.05, 0, .38), steel(), bevel=.06)
    for a in (-24, 24):
        with group('cyl', (.06, 0, .52), (0, D(a), 0)):
            for i in range(6):
                cyl(.105, .018, (0, 0, i * .034), steel(), bevel=.004)
            cyl(.08, .24, (0, 0, .1), k)
    ball((.09, .1, .1), (.64, 0, 1.0), chrome())
    ball((.03, .085, .085), (.71, 0, 1.0), mat('#f4f9ff', .03, coat=1, emit=.5))
    tube([(.42, 0, .75), (.38, 0, .3), (-.3, 0, .28), (-.38, 0, .7)], .028, k)
    ball((.03, .06, .05), (-1.06, 0, .72), mat('#c01818', .1, coat=1, emit=.3))


@card('bikes', 'Scooter', 'Vespa')
def vespa():
    p = mat('#9cc4b0', .15, coat=1)
    for x in (-.55, .62):
        with group('w', (x, 0, .2), (D(90), 0, 0)):
            torus(.145, .06, m=rubber(), seg=40)
            cyl(.1, .1, m=mat('#f0ece0', .3, coat=.6))
            cyl(.04, .13, m=chrome())
    blob([((-.52, 0, .46), (.36, .25, .24)), ((-.75, 0, .42), (.2, .2, .2)), ((-.3, 0, .5), (.2, .17, .22))], p, voxel=.03)
    for s in (-1, 1):
        ball((.26, .08, .16), (-.55, s * .22, .4), p)
        for k in range(4):
            box((.012, .01, .1), (-.62 + k * .04, s * .298, .42), dark(), bevel=0)
    blob([((-.45, 0, .72), (.36, .16, .055))], leather('#8a4a26'), voxel=.02)
    slab([(-.4, .2), (.3, .2), (.42, .3), (.36, .24), (.3, .15), (-.4, .15)], .34, m=p, bevel=.02)
    slab([(.3, .18), (.36, .18), (.52, .9), (.46, .92)], .5, m=p, bevel=.06)
    tube([(.62, 0, .2), (.56, 0, .5), (.45, 0, 1.02)], [.03, .05, .04], p)
    blob([((.62, 0, .36), (.2, .1, .12))], p, voxel=.02)
    ball((.12, .13, .1), (.46, 0, 1.05), p)
    ball((.03, .08, .08), (.57, 0, 1.05), mat('#f4f9ff', .03, coat=1, emit=.5))
    for s in (-1, 1):
        tube([(.44, 0, 1.06), (.42, s * .24, 1.07), (.38, s * .34, 1.06)], .022, chrome())
        tube([(.41, s * .25, 1.07), (.37, s * .37, 1.06)], .032, rubber(), smooth=False)
        tube([(.44, s * .15, 1.08), (.46, s * .24, 1.3)], .008, chrome(), smooth=False)
        cyl(.06, .015, (.46, s * .25, 1.34), chrome(), rot=(0, D(80), 0))


@card('bikes', 'Kick scooter', 'Elsparkcykel')
def escooter():
    k = dark()
    for x in (-.5, .55):
        with group('w', (x, 0, .13), (D(90), 0, 0)):
            torus(.095, .035, m=rubber(), seg=40)
            cyl(.075, .07, m=steel())
    box((.95, .22, .07), (-.02, 0, .16), k, bevel=.03)
    box((.8, .18, .01), (-.02, 0, .2), rubber(), bevel=.002)
    tube([(.42, 0, .17), (.52, 0, .28)], .035, k, smooth=False)
    tube([(.55, 0, .14), (.5, 0, .4), (.36, 0, 1.2)], .032, k)
    tube([(.35, -.28, 1.22), (.35, .28, 1.22)], .018, k, smooth=False)
    for s in (-1, 1):
        tube([(.35, s * .17, 1.22), (.35, s * .3, 1.22)], .026, mat('#20a86a', .7), smooth=False)
        tube([(.36, s * .16, 1.2), (.42, s * .25, 1.19)], .008, chrome(), smooth=False)
    box((.08, .1, .02), (.33, 0, 1.24), mat('#30d080', .1, coat=1, emit=.6), rot=(0, D(-30), 0), bevel=.005)
    ball((.03, .04, .03), (.42, 0, 1.12), mat('#f4f9ff', .03, emit=.8))
    tube([(-.62, 0, .2), (-.56, 0, .27), (-.42, 0, .25)], .05, k, flat=.35)
    box((.02, .015, .3), (.44, -.03, .7), mat('#20a86a', .4), rot=(0, D(-10), 0), bevel=0)


@card('bikes', 'Tandem', 'Tandemcykel')
def tandem():
    xr, xf, r, top, seat = bicycle('#2f5a8a', bar='swept', saddle='#8a5226', wb=2.1, r=.42, seat=1.04, crankx=.35)
    p = mat('#2f5a8a', .2, coat=1, metal=.2)
    tube([(.35, 0, .3), (-.4, 0, .3)], .027, p, smooth=False)
    tube([(-.4, 0, .3), (-.58, 0, .92)], .027, p, smooth=False)
    tube([(-.56, 0, .85), (.17, 0, .85)], .027, p, smooth=False)
    tube([(-.58, 0, .9), (-.61, 0, 1.04)], .02, chrome(), smooth=False)
    blob([((-.7, 0, 1.08), (.13, .09, .035)), ((-.54, 0, 1.08), (.13, .035, .03))], leather('#8a5226'), voxel=.015, smooth=3)
    tube([(.13, 0, 1.0), (.02, 0, 1.12)], .02, chrome(), smooth=False)
    for s in (-1, 1):
        tube([(.02, 0, 1.12), (.02, s * .18, 1.14), (-.16, s * .25, 1.08)], .016, chrome())
        tube([(-.08, s * .235, 1.1), (-.2, s * .26, 1.07)], .025, leather('#8a5226'), smooth=False)
        e = (-.4 + s * .13, s * .1, .3 - s * .12)
        tube([(-.4, s * .08, .3), e], .014, chrome(), smooth=False)
        box((.1, .09, .025), (e[0], s * .15, e[2]), dark(), bevel=.008)
    with group('c2', (-.4, -.06, .3), (D(90), 0, 0)):
        torus(.1, .009, m=chrome(), seg=36)


@card('bikes', 'Folding bike', 'Hopfällbar cykel')
def foldingbike():
    xr, xf, r, top, seat = bicycle('#d8d4c8', r=.25, wb=1.15, seat=1.0, tyre=.03, step=True, fender='#d8d4c8', tr=.034)
    cyl(.05, .1, (.1, 0, .37), chrome(), rot=(D(90), 0, 0))
    box((.32, .15, .02), (xr - .02, 0, .56), chrome(), bevel=.005)
    for s in (-1, 1):
        tube([(xr, s * .05, .25), (xr - .05, s * .06, .55)], .01, chrome(), smooth=False)


# ============================ clothes ==========================================================

def cloth(c, c2=None, pat=None, ps=6, b=.12):
    return mat(c, .85, coat=0, sheen=.45, bump=b, bscale=55, color2=c2, pattern=pat, pscale=ps)


def garment(poly, m, depth=.26, loc=(0, 0, 0), bevel=.11):
    """A softly filled piece of clothing cut from an outline."""
    o = slab(poly, depth, loc, m, smooth=True, bevel=bevel, seg=5, sub=5)
    displace(o, .035, .35)
    return o


def hanger(z=1.62, w=.52):
    tube([(-w, 0, z - .22), (0, 0, z), (w, 0, z - .22)], .035, wood('#b9824a', '#94622e'), smooth=False)
    tube([(0, 0, z), (0, 0, z + .14), (.07, 0, z + .22), (0, 0, z + .3), (-.07, 0, z + .24)], .013, chrome())


SHIRT = [(-.2, 1.62), (-.58, 1.46), (-.92, .72), (-.7, .6), (-.52, 1.0), (-.5, .05), (0, .0), (.5, .05), (.52, 1.0), (.7, .6), (.92, .72), (.58, 1.46), (.2, 1.62), (0, 1.52)]


@card('clothes', 'White shirt', 'Vit skjorta')
def shirt():
    m = cloth('#f4f5f8', b=.08)
    o = garment(SHIRT, m)
    hanger(1.66, .4)
    for s in (-1, 1):
        slab([(0, 0), (s * .2, .12), (s * .25, -.02), (s * .13, -.19)], .035, (0, -.16, 1.52), m, rot=(D(-14), 0, 0), bevel=.01)
    box((.1, .02, 1.42), (0, -.145, .76), m, bevel=.006)
    for i in range(7):
        ball((.022, .01, .022), (0, -.165, .14 + i * .2), mat('#d8dce4', .2, coat=1), seg=14)
    slab([(-.13, .15), (.13, .15), (.13, -.1), (0, -.15), (-.13, -.1)], .02, (.27, -.145, 1.08), m, bevel=.006)


@card('clothes', 'Suit jacket', 'Kavaj')
def suitjacket():
    m = cloth('#2b3448', '#333d54', 'stripes', 14)
    garment(SHIRT, m, .3)
    hanger(1.66, .4)
    slab([(-.17, 1.55), (.17, 1.55), (0, .72)], .02, (0, -.155, 0), cloth('#f4f5f8'), bevel=.004)
    slab([(-.045, 0), (.045, 0), (.03, -.08), (.07, -.6), (0, -.72), (-.07, -.6), (-.03, -.08)], .025, (0, -.175, 1.5), mat('#7a1f2c', .4, sheen=.5), bevel=.008)
    for s in (-1, 1):
        slab([(s * .14, 1.62), (s * .33, 1.32), (s * .25, 1.24), (s * .3, 1.2), (s * .02, .68), (s * .0, .74)], .03, (0, -.18, 0), cloth('#2b3448'), bevel=.01)
        box((.26, .025, .07), (s * .3, -.16, .5), cloth('#262e40'), bevel=.01)
    slab([(-.07, 0), (.07, 0), (.04, .08), (0, .03), (-.05, .07)], .02, (.33, -.17, 1.13), mat('#f4f5f8', .7), bevel=.004)
    for z in (.62, .4):
        ball((.03, .012, .03), (.02, -.17, z), mat('#15181f', .2, coat=1), seg=16)


@card('clothes', 'Jeans', 'Jeans')
def jeans():
    m = mat('#34558a', .9, coat=0, sheen=.3, bump=.4, bscale=70, pattern='noise', color2='#5a7cae', pscale=2.2)
    garment([(-.44, 1.9), (0, 1.88), (.44, 1.9), (.5, 1.4), (.52, .7), (.46, 0), (.12, 0), (.08, .8), (0, 1.22), (-.08, .8), (-.12, 0), (-.46, 0), (-.52, .7), (-.5, 1.4)], m, .3)
    st = mat('#d09a4a', .7)
    box((.9, .3, .13), (0, 0, 1.84), m, bevel=.04)
    ball((.035, .015, .035), (0, -.16, 1.84), mat('#c88a3a', .25, 1))
    tube([(0, -.16, 1.76), (.03, -.165, 1.5), (0, -.165, 1.38)], .006, st)
    for s in (-1, 1):
        tube([(s * .16, -.16, 1.77), (s * .24, -.165, 1.6), (s * .42, -.14, 1.55)], .008, st)
        box((.045, .03, .16), (s * .27, -.16, 1.84), m, bevel=.008)
        tube([(s * .4, -.12, 1.4), (s * .42, -.13, .7), (s * .38, -.13, .06)], .004, st)
        box((.34, .31, .1), (s * .29, 0, .05), mat('#7a98c4', .9), bevel=.03)


@card('clothes', 'Red dress', 'Röd klänning')
def dress():
    m = mat('#a8142a', .4, coat=.1, sheen=.9)
    st = [(.33, .0), (.3, .1), (.26, .32), (.22, .5), (.21, .56), (.3, .75), (.62, 1.45)]
    o = lathe([(.24, 1.8), (.3, 1.62), (.25, 1.35), (.215, 1.22), (.32, .95), (.52, .5), (.72, .02)], m=m, seg=96)
    for v in o.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        k = max(0, (1.2 - v.co.z) / 1.2)
        q = 1 + .13 * k * math.sin(a * 11) + .03 * k * math.sin(a * 23)
        v.co.x *= q
        v.co.y *= q * (.72 if v.co.z > 1.2 else .72 + .2 * k)
    kit._mod(o, 'SOLIDIFY', thickness=.015)
    for s in (-1, 1):
        tube([(s * .17, -.12, 1.76), (s * .15, -.05, 2.05), (s * .14, .1, 2.0), (s * .17, .12, 1.78)], .016, m)
    torus(.22, .025, (0, 0, 1.22), mat('#5a0a18', .4, coat=.4), scale=(1, .72, 1.4))
    ball((.05, .03, .05), (.12, -.15, 1.22), gold())


@card('clothes', 'Trainers', 'Gympaskor', rot=-62)
def trainers():
    for s, dy in ((-1, 0), (1, .22)):
        with group('s', (s * .3, dy, 0)):
            m = mat('#eceef0', .5, coat=.2, bump=.1, bscale=60)
            loft([(-.62, .1, .1, .2, 2.5), (-.5, .19, .09, .3, 2.6), (-.2, .21, .09, .42, 2.6), (.1, .18, .09, .6, 2.8), (.4, .18, .09, .68, 2.8), (.52, .12, .1, .62, 2.6)], m)
            loft([(-.66, .1, .0, .12, 4), (-.5, .21, .0, .13, 5), (-.15, .2, .0, .13, 5), (.2, .19, .0, .16, 5), (.5, .19, .0, .18, 5), (.58, .1, .02, .16, 4)], mat('#ffffff', .4))
            loft([(-.66, .11, -.02, .02, 4), (-.4, .21, -.02, .02, 5), (.4, .19, -.02, .02, 5), (.58, .11, -.02, .02, 4)], mat('#c87a3a', .7))
            ball((.13, .17, .06), (0, .3, .655), mat('#2a4a7a', .9))
            for i in range(5):
                y = -.3 + i * .085
                z = .4 + i * .055
                tube([(-.12, y, z - .03), (0, y - .01, z + .025), (.12, y + .02, z - .03)], .016, mat('#2a4a7a', .8))
            for q in (-1, 1):
                for k in range(3):
                    tube([(q * .19, -.05 + k * .08, .16), (q * .165, .03 + k * .08, .42)], .018, mat('#2a4a7a', .5), smooth=False, flat=.4)


@card('clothes', 'High heels', 'Högklackat', rot=-66)
def heels():
    for s, dy in ((-1, 0), (1, .2)):
        with group('s', (s * .24, dy, 0)):
            m = mat('#15151a', .06, coat=1)
            pts = [(-.62, .02), (-.35, .03), (0, .16), (.3, .44), (.5, .56)]
            tube([(0, y, z) for y, z in pts], [.05, .12, .085, .1, .1], mat('#b01020', .15, coat=1), flat=.18)
            o = loft([(-.68, .03, .02, .07, 2.4), (-.55, .1, .03, .17, 2.4), (-.38, .13, .04, .2, 2.4), (-.3, .12, .05, .12, 2.4)], m)
            loft([(.22, .1, .38, .5, 2.4), (.36, .11, .48, .72, 2.4), (.5, .1, .56, .82, 2.4), (.56, .05, .58, .76, 2.4)], m)
            for q in (-1, 1):
                tube([(q * .11, -.36, .14), (q * .1, -.05, .24), (q * .11, .28, .5)], .022, m)
            tube([(0, .5, .6), (0, .47, .3), (0, .5, 0)], [.07, .028, .022], m)


@card('clothes', 'Felt hat', 'Filthatt')
def fedora():
    m = cloth('#6a5846', b=.25)
    o = lathe([(0, .62), (.25, .64), (.4, .56), (.46, .3), (.5, .06), (.62, .0), (.95, .05), (.97, .07), (.62, .03)], m=m, scale=(1, 1.12, 1), seg=72)
    for v in o.data.vertices:
        r = math.hypot(v.co.x, v.co.y)
        if r > .6:
            v.co.z += .16 * (v.co.x / .97) ** 2 - .05
        elif v.co.z > .3:
            v.co.z -= .16 * math.exp(-(v.co.x / .12) ** 2) * (1 if v.co.z > .5 else .3)
            if v.co.y < 0:
                v.co.x *= 1 - .22 * (v.co.z - .3) / .34 * min(1, -v.co.y / .3)
    torus(.485, .055, (0, 0, .13), mat('#23201e', .5, sheen=.6), scale=(1, 1.12, 1.2))
    box((.09, .04, .13), (.49, .0, .14), mat('#23201e', .5, sheen=.6), rot=(0, 0, D(90)), bevel=.012)
    leaf(.34, .05, (.5, .02, .12), (D(0), D(14), D(90)), '#4a6a7a', .05)


@card('clothes', 'Handbag', 'Handväska', rot=18)
def handbag():
    l = leather('#8a3f22')
    o = box((1.35, .55, .95), (0, 0, .5), l, bevel=0)
    for v in o.data.vertices:
        if v.co.z > 0:
            v.co.x *= .82
            v.co.y *= .45
    q = o.modifiers.new('b', 'BEVEL')
    q.width, q.segments = .09, 4
    slab([(-.57, 0), (.57, 0), (.54, -.38), (.0, -.55), (-.54, -.38)], .04, (0, -.215, 1.0), leather('#7a3519'), rot=(D(-9), 0, 0), bevel=.015)
    box((.18, .04, .12), (0, -.33, .5), gold(), bevel=.02)
    ball((.03, .02, .03), (0, -.355, .5), gold())
    for y in (-.1, .1):
        tube([(-.32, y, .95), (-.3, y, 1.4), (0, y, 1.6), (.3, y, 1.4), (.32, y, .95)], .035, l)
        for s in (-1, 1):
            torus(.05, .013, (s * .32, y - .03, .97), gold(), rot=(D(90), 0, 0), seg=24)
    for s in (-1, 1):
        for y in (-.18, .18):
            ball((.04, .04, .02), (s * .55, y, .01), gold())


@card('clothes', 'Wool jumper', 'Stickad tröja')
def jumper():
    m = mat('#c8b48e', .95, coat=0, sheen=.6, bump=.5, bscale=45)
    garment(SHIRT, m, .34, bevel=.15)
    for x in (-.28, 0, .28):
        for s in (-1, 1):
            tube([(x + s * .045 * math.sin(i * 1.05 + (0 if s > 0 else PI)), -.2 - .015 * math.cos(i * 1.05) * s, .2 + i * .075) for i in range(17)], .028, m, sub=3, seg=10)
    torus(.2, .06, (0, -.02, 1.6), m, scale=(1, .8, 1), rot=(D(12), 0, 0))
    for i in range(26):
        x = -.47 + i * .0376
        tube([(x, -.17, .02), (x, -.19, .15)], .017, m, smooth=False, seg=8)
    for s in (-1, 1):
        with group('cuff', (s * .81, 0, .67), (0, s * D(-31), 0)):
            torus(.13, .045, m=m, scale=(1, 1, 1.4))


@card('clothes', 'Leather gloves', 'Skinnhandskar', tilt=0)
def gloves():
    for s, a in ((-1, -10), (1, 12)):
        with group('g', (s * .42, s * -.05, .02), (0, D(a), 0)):
            l = leather('#4a2c1c')
            pts = [((0, 0, .55), (.27, .11, .32)), ((0, 0, .2), (.2, .11, .22))]
            for i, (x, h) in enumerate(((-.2, 1.2), (-.07, 1.34), (.07, 1.3), (.19, 1.16))):
                pts += [((x * (1 + .12 * t), 0, .7 + (h - .7) * t), (.092, .09, .13)) for t in (0, .25, .5, .75, 1)]
            pts += [((-s * (.22 + .13 * t), -.02, .45 + .3 * t), (.095, .09, .12)) for t in (0, .33, .66, 1)]
            blob(pts, l, voxel=.024, smooth=4)
            torus(.21, .035, (0, 0, .06), mat('#d8c8a8', .95, sheen=.8), scale=(1, .6, 1.3))
            for x in (-.1, 0, .1):
                tube([(x, -.115, .5), (x * 1.1, -.11, .78)], .008, mat('#2a1810', .6), smooth=False)
            ball((.025, .012, .025), (0, -.12, .22), gold())


@card('clothes', 'Wristwatch', 'Armbandsur', tilt=0)
def wristwatch():
    with group('w', (0, 0, 1.0), (D(-6), D(8), 0)):
        l = leather('#3a2418')
        for s in (-1, 1):
            slab([(-.24, 0), (.24, 0), (.2, s * .72), (0, s * .8), (-.2, s * .72)], .08, (0, .03, s * .42), l, bevel=.02)
            tube([(-.19, -.02, s * .5), (-.165, -.02, s * 1.08)], .006, mat('#d8b888'), smooth=False, seg=6)
            tube([(.19, -.02, s * .5), (.165, -.02, s * 1.08)], .006, mat('#d8b888'), smooth=False, seg=6)
        cyl(.5, .16, (0, 0, 0), steel(), rot=(D(90), 0, 0), bevel=.04, seg=72)
        cyl(.43, .02, (0, -.08, 0), mat('#13233f', .25, coat=1), rot=(D(90), 0, 0), bevel=0, seg=72)
        torus(.455, .03, (0, -.08, 0), chrome(), rot=(D(90), 0, 0), seg=72)
        for i in range(60):
            a = i * PI / 30
            big = i % 5 == 0
            box((.022 if big else .006, .008, .07 if big else .03), (.37 * math.sin(a), -.094, .37 * math.cos(a)), mat('#f0f2f6', .2, metal=.5), rot=(0, a, 0), bevel=0)
        for a, L, w in ((305, .22, .03), (52, .33, .022), (180, .34, .008)):
            box((w, .008, L), (.5 * L * math.sin(D(a)), -.104, .5 * L * math.cos(D(a))), mat('#f0f2f6' if w > .01 else '#d03020', .2, metal=.3), rot=(0, D(a), 0), bevel=.002)
        ball((.028, .015, .028), (0, -.108, 0), chrome())
        torus(.075, .005, (0, -.095, -.18), chrome(), rot=(D(90), 0, 0))
        for z, q in ((0, .055), (.2, .035), (-.2, .035)):
            cyl(q, .08, (.53 if z == 0 else .49, 0, z), steel(), rot=(0, D(90), 0))


@card('clothes', 'Umbrella', 'Paraply')
def umbrella():
    with group('u', (0, 0, .05), (0, D(14), 0)):
        n = 64
        o = lathe([(0, .5), (.38, .44), (.72, .26), (.95, 0)], (0, 0, 1.3), mat('#1d2a44', .55, sheen=.4), seg=n, solid=.012)
        for v in o.data.vertices:
            r = math.hypot(v.co.x, v.co.y)
            if r > .2:
                v.co.z += .06 * (r / .95) ** 2 * abs(math.sin(math.atan2(v.co.y, v.co.x) * 4)) - .02
        cyl(.018, 1.75, (0, 0, .98), chrome())
        cone(.02, .12, (0, 0, 1.86), chrome())
        tube([(0, 0, .3), (0, 0, .08), (.07, 0, -.04), (.17, 0, -.02), (.2, 0, .08)], .035, wood('#8a5226', '#6a3a18'))


@card('clothes', 'Leather belt', 'Skärp', tilt=30)
def belt():
    l = leather('#5a3018')
    pts = [((.32 + .032 * i / 6) * math.cos(i / 24 * 2 * PI), (.32 + .032 * i / 6) * math.sin(i / 24 * 2 * PI)) for i in range(62)]
    bm = bmesh.new()
    P = kit._catmull([(x, y, 0) for x, y in pts] + [(.72, -.55, 0), (.95, -.72, 0)], False, 4)
    vs = [(bm.verts.new((p.x, p.y, .02)), bm.verts.new((p.x, p.y, .34))) for p in P]
    for a, b in zip(vs, vs[1:]):
        bm.faces.new((a[0], b[0], b[1], a[1]))
    me = bpy.data.meshes.new('belt')
    bm.to_mesh(me)
    bm.free()
    o = kit._obj(me, l, (0, 0, 0), (0, 0, 0), 1, 'belt')
    kit._mod(o, 'SOLIDIFY', thickness=.022)
    kit._mod(o, 'BEVEL', width=.006, segments=2, limit_method='ANGLE')
    with group('buckle', (.98, -.74, .18), (0, 0, D(-36))):
        tube([(-.13, 0, -.2), (.13, 0, -.2), (.13, 0, .2), (-.13, 0, .2)], .028, gold(), closed=True, smooth=False)
        tube([(-.13, -.02, 0), (.14, -.04, 0)], .018, gold(), smooth=False)


# ============================ vehicles =======================================================

def windows_row(xs, y0, y1, z, n, h=.2, gap=.03):
    w = (y1 - y0) / n
    for s in (-1, 1):
        for i in range(n):
            box((.015, w - gap, h), (s * xs, y0 + w * (i + .5), z), glassm(), bevel=.006, seg=2)


@card('vehicles', 'City bus', 'Stadsbuss', rot=-50)
def bus():
    b = mat('#c8202a', .2, coat=.9)
    o = box((.72, 2.4, .78), (0, 0, .6), b, bevel=.08)
    box((.725, 2.41, .06), (0, 0, .4), mat('#f4f4f0', .3), bevel=0)
    windows_row(.362, -.95, 1.12, .76, 7, .28)
    slab(rrect(.62, .42, .04), .02, (0, -1.2, .72), glassm(), bevel=.005)
    slab(rrect(.5, .1, .02), .02, (0, -1.205, .935), mat('#101010'), bevel=0)
    text('4  CENTRUM', .075, (0, -1.22, .935), mat('#ffb020', emit=3), .001)
    for s in (-1, 1):
        for y in (-.75, .72):
            cyl(.2, .1, (s * .33, y, .2), mat('#0d0d0f'), rot=(0, D(90), 0))
            wheel(s * .33, y, .17, .17, .12)
        ball((.05, .02, .05), (s * .26, -1.2, .34), mat('#f4f9ff', .03, emit=.6))
        tube([(s * .33, -1.18, .9), (s * .44, -1.26, .86), (s * .44, -1.26, .7)], .012, dark())
        box((.04, .02, .13), (s * .44, -1.27, .68), dark(), bevel=.01)
    for y in (-.98, .08):
        box((.02, .3, .6), (.362, y, .56), glassm(), bevel=.006)
    box((.5, .7, .08), (0, .5, 1.02), mat('#e8e8e4', .4), bevel=.03)


@card('vehicles', 'Lorry', 'Lastbil', rot=-50)
def lorry():
    p = mat('#1f5a9a', .2, coat=.9)
    box((.74, .62, .92), (0, -.92, .72), p, bevel=.09)
    slab(rrect(.62, .34, .05), .03, (0, -1.225, .9), glassm(), bevel=.006)
    for s in (-1, 1):
        box((.02, .3, .28), (s * .37, -1.0, .9), glassm(), bevel=.01)
        ball((.07, .02, .045), (s * .27, -1.23, .4), mat('#f4f9ff', .03, emit=.6))
        box((.04, .06, .22), (s * .44, -1.18, .92), dark(), bevel=.015)
        cyl(.05, .8, (s * .33, -.56, .95), chrome())
    for i in range(4):
        box((.44, .02, .025), (0, -1.235, .5 + i * .05), chrome(), bevel=.004)
    box((.78, .1, .14), (0, -1.2, .27), chrome(), bevel=.03)
    box((.78, 1.75, 1.05), (0, .42, .98), mat('#f2f2ee', .35, coat=.4), bevel=.025)
    for i in range(16):
        for s in (-1, 1):
            box((.012, .015, .95), (s * .39, -.36 + i * .105, .98), mat('#dcdcd6', .4), bevel=0)
    box((.4, 2.4, .1), (0, .1, .36), dark(), bevel=.02)
    for y in (-.9, .72, 1.05):
        for s in (-1, 1):
            wheel(s * .3, y, .2, .2, .16, chrome())


@card('vehicles', 'Tractor', 'Traktor', rot=-46)
def tractor():
    p = mat('#2f7a34', .2, coat=.9)
    loft([(-1.0, .2, .5, .84, 6), (-.9, .24, .46, .9, 6), (-.3, .25, .46, .94, 6), (0, .25, .46, .94, 6)], p)
    slab(rrect(.34, .3, .04), .02, (0, -1.0, .67), dark(), bevel=.005)
    for s in (-1, 1):
        ball((.05, .02, .05), (s * .12, -1.01, .74), mat('#f4f9ff', .03, emit=.6))
        wheel(s * .4, -.72, .28, .28, .18, mat('#f0c010', .3, coat=.6), 0, .4)
        wheel(s * .5, .5, .54, .54, .3, mat('#f0c010', .3, coat=.6), 0, .42)
        for i in range(22):
            a = i * 2 * PI / 22
            box((.3, .06, .05), (s * .5, .5 + .55 * math.cos(a), .54 + .55 * math.sin(a)), rubber(), rot=(a - PI / 2, 0, 0), bevel=.01, seg=1)
        for y in (-.02, .72):
            tube([(s * .33, y, .9), (s * .3, y + (.04 if y < 0.3 else -.06), 1.55)], .025, dark(), smooth=False)
        tube([(s * .5, -.08, 1.0), (s * .52, .2, 1.18), (s * .5, .6, 1.18), (s * .5, .9, 1.0)], .15, p, flat=.2)
    box((.72, .92, .06), (0, .35, 1.58), p, bevel=.025)
    box((.56, .75, .4), (0, .38, .72), dark(), bevel=.04)
    box((.34, .1, .34), (0, .62, 1.12), leather('#23201e'), bevel=.03)
    box((.34, .32, .1), (0, .45, .97), leather('#23201e'), bevel=.03)
    torus(.13, .016, (0, .12, 1.12), dark(), rot=(D(-35), 0, 0), seg=30)
    slab([(-.31, 0), (.31, 0), (.29, .6), (-.29, .6)], .01, (0, -.0, .94), mat('#b4ccd8', .03, alpha=.25, coat=1), bevel=0)
    cyl(.03, .5, (.14, -.5, 1.15), chrome())


@card('vehicles', 'Fire engine', 'Brandbil', rot=-50)
def fireengine():
    r = mat('#c4141a', .15, coat=1)
    box((.76, .75, .85), (0, -.85, .66), r, bevel=.08)
    box((.78, 1.55, .9), (0, .35, .7), r, bevel=.04)
    slab(rrect(.64, .36, .05), .03, (0, -1.22, .84), glassm(), bevel=.006)
    box((.8, .1, .12), (0, -1.22, .26), chrome(), bevel=.03)
    for s in (-1, 1):
        box((.02, .32, .3), (s * .38, -.95, .84), glassm(), bevel=.01)
        ball((.05, .02, .05), (s * .28, -1.23, .4), mat('#f4f9ff', .03, emit=.6))
        ball((.1, .08, .05), (s * .22, -.9, 1.13), mat('#2060ff', .05, coat=1, emit=1.4))
        for i in range(3):
            box((.02, .42, .46), (s * .39, -.14 + i * .47, .82), mat('#c9ced6', .3, metal=.9, pattern='stripesz', color2='#9aa0aa', pscale=6), bevel=.01)
        box((.02, 2.3, .06), (s * .392, -.02, .5), mat('#f8d020', .3, emit=.15), bevel=0)
        for y in (-.85, .72):
            cyl(.23, .1, (s * .35, y, .22), mat('#0d0d0f'), rot=(0, D(90), 0))
            wheel(s * .36, y, .2, .2, .14, chrome())
        tube([(s * .16, -.7, 1.3), (s * .16, 1.2, 1.26)], .022, chrome(), smooth=False)
    for i in range(12):
        tube([(-.16, -.6 + i * .155, 1.29), (.16, -.6 + i * .155, 1.29)], .014, chrome(), smooth=False, seg=8)
    cyl(.16, .14, (0, .8, 1.18), dark())


@card('vehicles', 'Aeroplane', 'Flygplan', rot=-46)
def aeroplane():
    w = mat('#f4f6f8', .15, coat=1)
    loft([(-1.35, .02, -.04, .02, 2), (-1.25, .1, -.11, .1, 2), (-1.0, .17, -.17, .18, 2), (-.4, .18, -.18, .19, 2), (.6, .18, -.17, .19, 2), (1.1, .1, -.02, .19, 2), (1.4, .03, .1, .17, 2)], w)
    b = mat('#1f4a8a', .2, coat=1)
    for s in (-1, 1):
        with group('wing', (0, 0, -.08), (0, s * D(-6), 0)):
            slab([(0, .32), (s * 1.35, -.38), (s * 1.4, -.55), (s * .5, -.3), (0, -.26)], .04, m=w, rot=(D(-90), 0, 0), bevel=.015)
        slab([(0, -.98), (s * .48, -1.28), (s * .48, -1.4), (0, -1.24)], .03, (0, 0, .1), w, rot=(D(-90), 0, 0), bevel=.01)
        loft([(-.3, .07, -.29, -.15, 2), (-.2, .095, -.32, -.12, 2), (.15, .08, -.3, -.13, 2), (.3, .04, -.25, -.16, 2)], b).location.x = s * .5
        cyl(.075, .02, (s * .5, -.3, -.22), dark(), rot=(D(90), 0, 0))
        for i in range(17):
            y = -.85 + i * .1
            ball((.01, .022, .03), (s * .178, y, .05), glassm(), seg=10)
        slab([(-.09, 0), (.05, 0), (.03, .05), (-.05, .05)], .02, (s * .07, -1.17, .07), glassm(), rot=(0, 0, s * D(62)), bevel=.004)
    slab([(.95, .12), (1.3, .62), (1.45, .62), (1.38, .12)], .035, m=b, rot=(0, 0, D(90)), bevel=.012)


@card('vehicles', 'Helicopter', 'Helikopter', rot=-48)
def helicopter():
    r = mat('#d86a14', .18, coat=1)
    loft([(-.85, .06, .5, .62, 2.2), (-.7, .24, .38, .86, 2.4), (-.35, .33, .34, 1.06, 2.6), (.1, .32, .36, 1.08, 2.6), (.4, .18, .58, 1.0, 2.4), (.75, .08, .72, .9, 2), (1.45, .045, .8, .9, 2)], r)
    loft([(-.86, .05, .56, .66, 2.2), (-.72, .235, .5, .9, 2.4), (-.42, .325, .56, 1.05, 2.6), (-.3, .29, .62, 1.02, 2.6)], glassm()).scale = (1.02, 1.01, 1.01)
    for s in (-1, 1):
        box((.02, .3, .34), (s * .325, .0, .82), glassm(), bevel=.02)
        tube([(s * .36, -.75, .16), (s * .36, -.6, .08), (s * .36, .35, .08), (s * .36, .45, .1)], .025, dark())
        for y in (-.4, .15):
            tube([(s * .36, y, .08), (s * .22, y, .4)], .018, dark(), smooth=False)
        slab([(0, 0), (s * .3, .0), (s * .28, -.12), (0, -.14)], .02, (0, 1.2, .85), r, rot=(D(-90), 0, 0), bevel=.006)
    slab([(1.3, .8), (1.5, 1.24), (1.6, 1.24), (1.52, .8)], .03, m=r, rot=(0, 0, D(90)), bevel=.01)
    cyl(.05, .22, (0, -.05, 1.18), steel())
    for i in range(4):
        with group('blade', (0, -.05, 1.3), (0, 0, D(25 + 90 * i))):
            box((1.15, .09, .015), (.6, 0, 0), dark(), rot=(D(6), 0, 0), bevel=.004)
    for i in range(3):
        box((.012, .04, .4), (.07, 1.5, .98), dark(), rot=(D(60 * i), 0, 0), bevel=.003)


@card('vehicles', 'Hot-air balloon', 'Luftballong')
def balloon():
    cols = ['#b8322a', '#e8c060', '#23486a', '#e8c060']
    n = 64
    o = lathe([(.14, 0), (.3, .22), (.62, .68), (.76, 1.12), (.62, 1.56), (.3, 1.76), (0, 1.8)], (0, 0, .62), None, seg=n)
    for c in cols:
        o.data.materials.append(mat(c, .6, sheen=.4))
    for f in o.data.polygons:
        a = (math.atan2(f.center.y, f.center.x) / (2 * PI)) % 1
        f.material_index = int(a * 16) % 4
    for v in o.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        k = 1 - .035 * abs(math.cos(a * 8))
        v.co.x *= k
        v.co.y *= k
    b = mat('#a8743c', .85, pattern='checker', color2='#8a5a2a', pscale=20)
    box((.3, .3, .22), (0, 0, .13), b, bevel=.03)
    torus(.16, .025, (0, 0, .245), leather('#5a3018'), scale=(1.05, 1.05, 1))
    for i in range(4):
        a = i * PI / 2 + PI / 4
        tube([(.18 * math.cos(a), .18 * math.sin(a), .22), (.17 * math.cos(a), .17 * math.sin(a), .68)], .006, dark(), smooth=False, seg=6)
    cone(.04, .16, (0, 0, .52), mat('#ffb040', emit=5))


@card('vehicles', 'Tram', 'Spårvagn', rot=-50)
def tram():
    b, w = mat('#1f5a8a', .2, coat=.9), mat('#f0ece0', .3, coat=.6)
    box((.62, 2.4, .42), (0, 0, .42), b, bevel=.06)
    box((.6, 2.38, .42), (0, 0, .82), w, bevel=.06)
    box((.52, 2.2, .1), (0, 0, 1.06), mat('#8a9098', .5), bevel=.04)
    windows_row(.302, -1.0, 1.0, .84, 7, .28)
    slab(rrect(.5, .34, .05), .02, (0, -1.19, .84), glassm(), bevel=.005)
    ball((.07, .03, .07), (0, -1.2, .44), mat('#f4f9ff', .03, emit=.8))
    torus(.07, .012, (0, -1.21, .44), chrome(), rot=(D(90), 0, 0))
    slab(rrect(.2, .12, .02), .02, (0, -1.2, 1.05), mat('#101010'), bevel=.004)
    text('7', .11, (0, -1.215, 1.05), mat('#ffd040', emit=2), .001)
    for y in (-.75, .75):
        box((.4, .55, .1), (0, y, .16), dark(), bevel=.02)
        for q in (-.15, .15):
            for s in (-1, 1):
                cyl(.1, .05, (s * .24, y + q, .1), steel(), rot=(0, D(90), 0))
    tube([(-.2, .2, 1.1), (-.2, -.1, 1.32), (-.2, .2, 1.5)], .013, dark(), smooth=False)
    tube([(.2, .2, 1.1), (.2, -.1, 1.32), (.2, .2, 1.5)], .013, dark(), smooth=False)
    tube([(-.32, .2, 1.51), (.32, .2, 1.51)], .02, dark(), smooth=False)
    for s in (-1, 1):
        box((.04, 3.0, .03), (s * .24, 0, .0), steel(), bevel=.005)


@card('vehicles', 'Excavator', 'Grävmaskin', rot=-28)
def excavator():
    y = mat('#e8a010', .25, coat=.7)
    for s in (-1, 1):
        slab([(-.75, .06), (-.62, 0), (.62, 0), (.75, .06), (.78, .18), (.62, .32), (-.62, .32), (-.78, .18)], .24, (0, s * .36, 0), rubber(), bevel=.03)
        for i in range(5):
            cyl(.09, .27, (-.5 + i * .25, s * .36, .15), steel(), rot=(D(90), 0, 0))
        for i in range(16):
            box((.05, .26, .02), (-.62 + i * .083, s * .36, .33), dark(), bevel=0)
    cyl(.32, .12, (0, 0, .38), dark())
    box((1.1, .86, .42), (.12, 0, .66), y, bevel=.07)
    box((.45, .42, .6), (-.22, -.2, 1.0), y, bevel=.05)
    box((.36, .43, .36), (-.22, -.21, 1.08), glassm(), bevel=.02)
    box((.02, .34, .4), (-.45, -.2, 1.04), glassm(), bevel=.005)
    cyl(.035, .25, (.4, .2, .95), dark())
    tube([(-.35, .15, .8), (-.75, .15, 1.45), (-1.2, .15, 1.55)], [.11, .13, .09], y, flat=1)
    tube([(-1.15, .15, 1.6), (-1.45, .15, .85)], [.1, .07], y, smooth=False)
    for a, b in (((-.35, .15, 1.0), (-.72, .15, 1.28)), ((-.8, .15, 1.62), (-1.12, .15, 1.68)), ((-1.12, .15, 1.36), (-1.36, .15, 1.0))):
        tube([a, b], .028, chrome(), smooth=False)
    slab([(0, 0), (.3, .1), (.34, -.2), (.1, -.34), (-.08, -.2)], .4, (-1.5, .15, .82), dark(), bevel=.02)
    for i in range(4):
        cone(.03, .12, (-1.55 + 0.02, .0 + i * .1, .52), steel(), rot=(D(180), D(10), 0))


@card('vehicles', 'Container ship', 'Containerfartyg', rot=-42)
def containership():
    o = loft([(-1.5, .03, .3, .55, 4), (-1.3, .16, .1, .53, 4), (-.9, .3, 0, .5, 6), (.9, .32, 0, .5, 7), (1.3, .3, .04, .5, 7), (1.4, .26, .12, .5, 7)], mat('#23405a', .3, coat=.5))
    loft([(-1.35, .06, .06, .16, 4), (-.9, .305, -.01, .16, 6), (.9, .325, -.01, .16, 7), (1.36, .28, .06, .16, 7)], mat('#8a2a20', .5))
    random.seed(5)
    for i in range(8):
        for j in range(4):
            for k in range(2 + (i + j) % 3):
                box((.14, .24, .12), (-.225 + j * .15, -1.0 + i * .255, .57 + k * .125), mat(random.choice(['#b8402a', '#2f6a9a', '#3f8a5a', '#d8a030', '#d8d8d4', '#7a4a7a']), .5), bevel=.006, seg=1)
    box((.52, .2, .7), (0, 1.17, .82), mat('#f4f4f0', .3), bevel=.02)
    box((.62, .16, .1), (0, 1.12, 1.12), mat('#f4f4f0', .3), bevel=.02)
    box((.56, .02, .05), (0, 1.04, 1.13), glassm(), bevel=0)
    cyl(.07, .26, (0, 1.3, 1.2), mat('#b8402a', .4))
    cyl(.012, .3, (0, 1.12, 1.3), dark())


@card('vehicles', 'Express train', 'Snabbtåg', rot=-46)
def expresstrain():
    w, b = mat('#dfe4ea', .15, coat=1, metal=.3), mat('#17324f', .2, coat=.9)
    loft([(-1.75, .06, .18, .32, 2.4), (-1.55, .24, .14, .5, 2.8), (-1.2, .33, .12, .76, 3.4), (-.8, .35, .12, .88, 4), (1.6, .35, .12, .88, 4)], w, sub=8)
    for s in (-1, 1):
        box((.012, 2.3, .17), (s * .347, .45, .62), glassm(), bevel=0)
        box((.012, 2.4, .035), (s * .349, .4, .42), mat('#d8a020', .3), bevel=0)
        ball((.05, .06, .02), (s * .16, -1.6, .42), mat('#f4f9ff', .03, emit=1.4), rot=(D(38), 0, 0))
    o = loft([(-1.42, .12, .5, .61, 2.6), (-1.25, .22, .56, .75, 2.6), (-1.08, .26, .6, .84, 2.8)], glassm())
    for y in (-.7, .3, 1.3):
        box((.5, .5, .12), (0, y, .1), dark(), bevel=.02)
    for s in (-1, 1):
        box((.04, 4.0, .04), (s * .25, 0, -.02), steel(), bevel=.005)
    for i in range(14):
        box((.8, .1, .04), (0, -1.9 + i * .29, -.06), mat('#8a8378', .9), bevel=.01, seg=1)


@card('vehicles', 'Motor yacht', 'Motorbåt', rot=-46)
def yacht():
    w = mat('#f6f8fa', .12, coat=1)
    loft([(-1.5, .02, .42, .56, 3), (-1.1, .22, .16, .56, 3), (-.5, .38, .04, .54, 3.4), (.4, .42, .02, .5, 4), (1.1, .4, .04, .48, 5), (1.18, .38, .08, .46, 5)], w)
    loft([(-.7, .12, .5, .62, 3), (-.45, .26, .5, .82, 3), (.1, .3, .48, .9, 3.6), (.55, .28, .48, .88, 3.6), (.62, .26, .48, .8, 3.6)], w)
    loft([(-.64, .13, .58, .68, 3), (-.42, .265, .64, .8, 3), (.1, .306, .66, .8, 3.6), (.45, .29, .66, .8, 3.6)], glassm())
    box((.7, .72, .03), (0, .82, .5), wood('#c8965a', '#a87840'), bevel=.005)
    box((.56, .16, .16), (0, 1.02, .58), leather('#23405a'), bevel=.05)
    tube([(-.27, .1, .88), (-.24, .3, 1.12), (.24, .3, 1.12), (.27, .1, .88)], .025, w, smooth=False)
    ball((.09, .09, .05), (0, .3, 1.17), w)
    for s in (-1, 1):
        tube([(s * .02, -1.42, .68), (s * .24, -1.0, .7), (s * .36, -.5, .68)], .01, chrome())
        box((.01, 1.5, .04), (s * .418, .4, .34), mat('#17324f', .3), bevel=0)


# ============================ sports ===========================================================

@card('sports', 'Football', 'Fotboll')
def football():
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    bmesh.ops.bevel(bm, geom=bm.verts[:], offset=100 / 3, offset_type='PERCENT', affect='VERTICES', segments=1)
    me = bpy.data.meshes.new('ball')
    faces = [(len(f.verts), [v.co.copy() for v in f.verts]) for f in bm.faces]
    bm.free()
    bm = bmesh.new()
    R = Euler((.35, .3, .2)).to_matrix()
    for n, vs in faces:
        c = sum(vs, Vector()) / len(vs)
        vs = [c + (v - c) * .975 for v in vs]
        N = 9
        for k in range(len(vs)):
            a, b = vs[k], vs[(k + 1) % len(vs)]
            P = [[None] * (N + 1) for _ in range(N + 1)]
            for i in range(N + 1):
                for j in range(i + 1):
                    v = c + (a - c) * ((i - j) / N) + (b - c) * (j / N)
                    q = 1 if i < N else .985
                    P[i][j] = bm.verts.new(R @ v.normalized() * q)
            for i in range(N):
                for j in range(i + 1):
                    f = bm.faces.new((P[i][j], P[i + 1][j], P[i + 1][j + 1]))
                    f.material_index = int(n == 5)
                    if j < i:
                        f = bm.faces.new((P[i][j], P[i + 1][j + 1], P[i][j + 1]))
                        f.material_index = int(n == 5)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat('#f6f6f4', .35, coat=.5))
    me.materials.append(mat('#17181c', .35, coat=.5))
    kit._obj(me, None, (0, 0, 1), (0, 0, 0), 1, 'ball')
    ball(.987, (0, 0, 1), mat('#8a8a88', .7), seg=64)


@card('sports', 'Basketball', 'Basketboll')
def basketball():
    ball(1, (0, 0, 1), mat('#c8641e', .7, coat=.1, bump=.7, bscale=26), seg=64)
    k = mat('#17120e', .7)
    with group('l', (0, 0, 1), (D(20), D(24), 0)):
        torus(1.0, .018, m=k)
        torus(1.0, .018, m=k, rot=(D(90), 0, 0))
        for s in (-1, 1):
            pts = []
            for i in range(41):
                t = 2 * PI * i / 40
                v = Vector((s * (.62 + .22 * math.cos(2 * t)), math.cos(t), math.sin(t))).normalized()
                pts.append(v)
            tube(pts, .018, k, sub=2)


@card('sports', 'Tennis', 'Tennis')
def tennis():
    with group('r', (0, 0, .15), (D(-6), D(28), 0)):
        fr = mat('#17324f', .15, coat=1)
        pts = [(.42 * math.sin(t), 0, 1.45 - .54 * math.cos(t)) for t in [2 * PI * i / 24 for i in range(24)]]
        tube(pts, .035, fr, closed=True, sub=4)
        for i in range(13):
            x = -.36 + i * .06
            h = .54 * math.sqrt(1 - (x / .42) ** 2)
            tube([(x, 0, 1.45 - h), (x, 0, 1.45 + h)], .004, mat('#f0f0e8'), smooth=False, seg=5)
        for i in range(17):
            z = -.48 + i * .06
            h = .42 * math.sqrt(1 - (z / .54) ** 2)
            tube([(-h, .004, 1.45 + z), (h, .004, 1.45 + z)], .004, mat('#f0f0e8'), smooth=False, seg=5)
        for s in (-1, 1):
            tube([(s * .22, 0, .99), (s * .08, 0, .75), (s * .02, 0, .58)], .03, fr)
        cyl(.045, .6, (0, 0, .3), leather('#23201e'))
        cyl(.055, .03, (0, 0, 0), dark())
    b = ball(.26, (.5, -.3, .26), mat('#cfe02a', .95, sheen=1, bump=.4, bscale=60))
    fur(b, .02, 3000, '#c8dc20', '#e8f460', children=3)
    tube([(.5 + .262 * math.cos(t) * .8, -.3 - .262 * math.sqrt(max(0, 1 - (math.cos(t) * .8) ** 2 - (.55 * math.sin(2 * t) * .8) ** 2)) - .012, .26 + .262 * .55 * math.sin(2 * t) * .8) for t in [PI * i / 16 for i in range(17)]], .01, mat('#ffffff', .8))


@card('sports', 'Golf', 'Golf')
def golf():
    cyl(1.0, .14, (0, 0, .0), mat('#4f8f3a', .95, bump=.6, bscale=30), bevel=.06)
    b = ball(.24, (-.22, -.2, .48), mat('#ffffff', .2, coat=.8), seg=64)
    for i in range(130):
        z = 1 - 2 * (i + .5) / 130
        a, r = i * 2.39996, math.sqrt(1 - z * z)
        n = Vector((r * math.cos(a), r * math.sin(a), z))
        if n.y < .3:
            ball((.018, .005, .018), Vector((-.22, -.2, .48)) + n * .2395, mat('#dcdfe4', .4), rot=look(n), seg=8)
    lathe([(0, .05), (.02, .06), (.025, .2), (.075, .26), (.07, .27), (0, .24)], (-.22, -.2, 0), mat('#c89a5a', .5))
    with group('club', (.24, -.2, .12), (0, D(-24), 0)):
        cyl(.02, 1.9, (0, 0, 1.0), chrome())
        cyl(.035, .5, (0, 0, 1.75), rubber(), r2=.04)
    loft([(-.1, .07, .1, .22, 2.6), (.0, .19, .08, .32, 2.6), (.12, .17, .08, .3, 2.6), (.2, .06, .12, .22, 2.6)], mat('#15171c', .08, coat=1)).location = (.12, -.2, 0)
    cyl(.014, 1.3, (-.62, .35, .7), mat('#f4f4f0', .4))
    slab([(0, 0), (-.42, -.12), (0, -.26)], .012, (-.62, .35, 1.33), mat('#c4202a', .6), bevel=0)


@card('sports', 'Ice hockey', 'Ishockey')
def icehockey():
    box((2.2, 1.6, .06), (0, 0, -.03), mat('#e4f0f8', .06, coat=1), bevel=.02)
    for a, x in ((26, -.1), (-26, .1)):
        with group('s', (x, .1 * (1 if a > 0 else -1), .08), (0, D(a), 0)):
            box((.09, .05, 1.75), (0, 0, .95), wood('#d8b070', '#c09450'), bevel=.012)
            box((.095, .055, .45), (0, 0, 1.62), mat('#17181c', .8), bevel=.012)
            with group('blade', (0, 0, .04), (0, D(-a), 0)):
                slab([(-.05, .1), (.05 * 0 + (.5 if a > 0 else -.5) * -1, .02), ((.52 if a > 0 else -.52) * -1, -.08), (.05, -.08)], .035, m=mat('#17181c', .8), bevel=.01)
    cyl(.2, .1, (.12, -.52, .055), mat('#17181c', .6, bump=.3), bevel=.02)


@card('sports', 'Boxing gloves', 'Boxhandskar')
def boxinggloves():
    for s in (-1, 1):
        with group('g', (s * .4, s * .05, .05), (0, s * D(8), s * D(10))):
            l = mat('#a8141c', .22, coat=.8, bump=.12, bscale=14)
            blob([((0, -.05, 1.0), (.34, .32, .36)), ((0, -.12, 1.24), (.33, .32, .22)), ((0, 0, .7), (.26, .22, .3)), ((-s * .3, -.12, .92), (.13, .15, .24), (0, s * D(16), 0))], l, voxel=.035, smooth=5)
            cyl(.25, .42, (0, 0, .32), l, r2=.23, bevel=.06)
            box((.52, .5, .16), (0, 0, .36), mat('#f4f2ec', .5), bevel=.09)
            torus(.24, .03, (0, 0, .12), mat('#5a0a10', .5))
            tube([(-.1, -.4, 1.05), (0, -.42, 1.08), (.1, -.4, 1.05)], .008, mat('#5a0a10'))


@card('sports', 'Dumbbells', 'Hantlar', rot=24)
def dumbbells():
    for (y, z, r) in ((-.3, .32, 0), (.35, .32, 24)):
        with group('d', (0, y, z), (0, 0, D(r))):
            cyl(.055, 1.3, m=mat('#c8cdd4', .25, 1, bump=.6, bscale=60), rot=(0, D(90), 0))
            for s in (-1, 1):
                for x, q in ((.38, .32), (.52, .32), (.65, .24)):
                    cyl(q, .12, (s * x, 0, 0), mat('#1d1e22', .45, coat=.3), rot=(0, D(90), 0), bevel=.025, seg=48 if q < .3 else 6 * 8)
                cyl(.09, .08, (s * .76, 0, 0), chrome(), rot=(0, D(90), 0))
                torus(.25, .012, (s * .585, 0, 0), mat('#c4202a', .4), rot=(0, D(90), 0))


@card('sports', 'Ice skate', 'Skridsko', rot=90)
def iceskate():
    m = mat('#f2f0ec', .3, coat=.6, bump=.08, bscale=30)
    blob([((0, -.42, .5), (.2, .34, .16)), ((0, -.1, .56), (.2, .36, .2)), ((0, .25, .7), (.21, .26, .34)), ((0, .28, 1.1), (.21, .25, .35)), ((0, .28, 1.4), (.22, .27, .2))], m, voxel=.03, smooth=8)
    loft([(-.78, .1, .33, .4, 4), (-.5, .2, .32, .4, 4), (.1, .17, .32, .4, 4), (.5, .17, .3, .42, 4), (.54, .1, .3, .42, 4)], mat('#5a3420', .5, coat=.4))
    slab([(-.86, .1), (-.8, .02), (.62, 0), (.68, .06), (.6, .14), (-.72, .14)], .03, m=chrome(), rot=(0, 0, D(90)), bevel=.004)
    for y in (-.45, .3):
        slab([(-.16, .32), (.16, .32), (.07, .12), (-.07, .12)], .05, (0, y, 0), chrome(), rot=(0, 0, D(90)), bevel=.012)
    torus(.21, .04, (0, .28, 1.56), mat('#e4ddd0', .95, sheen=.8), scale=(1, 1.2, 1))
    boot = bpy.data.objects[[o.name for o in bpy.context.scene.objects if o.type == 'MESH'][0]]
    bpy.context.view_layer.update()
    bvh = BVHTree.FromObject(boot, bpy.context.evaluated_depsgraph_get())
    for i in range(9):
        o = Vector((0, -.55 + i * .03, .7 + i * .095))
        d = Vector((0, 1, -.9 + i * .1)).normalized()
        pts = [bvh.ray_cast(o + Vector((x, 0, z)) - d * 3, d)[0] for x, z in ((-.12, -.02), (0, 0), (.12, .02))]
        if all(pts):
            tube([q - d * .01 for q in pts], .014, mat('#5a6a8a', .8))


@card('sports', 'Bowling', 'Bowling')
def bowling():
    for x, y in ((0, -.1), (-.36, .3), (.36, .3)):
        lathe([(0, 0), (.13, .0), (.2, .3), (.24, .5), (.18, .85), (.09, 1.12), (.12, 1.3), (.1, 1.42), (0, 1.48)], (x, y, 0), mat('#f8f6f0', .1, coat=1))
        for z in (1.0, 1.07):
            torus(.115 - (z - 1) * .3, .016, (x, y, z), mat('#c4202a', .3))
    ball(.36, (.5, -.42, .36), mat('#1c2f6a', .06, coat=1, pattern='noise', color2='#4a2a7a', pscale=2.4))
    for a, b in ((-.05, .1), (.06, .1), (.0, -.03)):
        n = Vector((a / .36 - .15, -.75, b / .36 + .55)).normalized()
        cyl(.035, .02, Vector((.5, -.42, .36)) + n * .357, mat('#08080c', .9), rot=n.to_track_quat('Z', 'Y').to_euler(), bevel=0)


@card('sports', 'Trophy', 'Pokal')
def trophy():
    g = mat('#e8b030', .14, 1)
    cyl(.42, .22, (0, 0, .11), mat('#1d1510', .15, coat=1), bevel=.03)
    slab(rrect(.4, .1, .01), .02, (0, -.425, .12), g, bevel=.004)
    lathe([(.3, .22), (.28, .28), (.08, .4), (.06, .62), (.1, .7), (.3, .85), (.5, 1.2), (.56, 1.62), (.6, 1.66), (.54, 1.66), (.46, 1.22), (0, .9)], m=g)
    for s in (-1, 1):
        tube([(s * .53, 0, 1.5), (s * .82, 0, 1.52), (s * .86, 0, 1.2), (s * .6, 0, 1.02), (s * .4, 0, 1.0)], .04, g)
    torus(.075, .03, (0, 0, .5), g)
    for s in (-1, 1):
        for i in range(6):
            a = D(-60 + i * 24)
            with group('l', (s * .23 * math.cos(a), -.5 - .02 * i, 1.25 + .26 * math.sin(a)), (D(8), s * D(18 - i * 6), 0)):
                ball((.03, .015, .07), m=g, seg=12)


@card('sports', 'Skis', 'Skidor')
def skis():
    for s, a in ((-1, 7), (1, -7)):
        with group('s', (s * .12, s * .06, 0), (0, D(a), 0)):
            pts = [(0, 0, 0), (0, 0, 1.0), (0, .01, 1.8), (0, -.03, 2.05), (0, -.16, 2.2)]
            tube(pts, [.085, .07, .09, .08, .03], mat('#1f5a9a', .12, coat=1), flat=.16)
            box((.05, .012, .9), (0, -.018, 1.3), mat('#f0b820', .2, coat=1), bevel=0)
            box((.1, .1, .3), (0, -.05, .9), dark(), bevel=.02)
            box((.06, .06, .08), (0, -.1, .76), mat('#c4202a', .3), bevel=.012)
    for s in (-1, 1):
        with group('p', (s * .5, -.1, 0), (0, s * D(-9), 0)):
            cyl(.014, 1.6, (0, 0, .85), steel())
            cyl(.028, .22, (0, 0, 1.66), rubber())
            torus(.09, .012, (0, 0, .14), dark(), seg=24)
            tube([(0, 0, 1.74), (.09, -.03, 1.66), (.05, -.03, 1.5), (0, 0, 1.6)], .01, mat('#c4202a', .7))
    displace(ball((.95, .6, .14), (0, 0, 0), mat('#ffffff', .8, sss=.3)), .07, .25)


@card('sports', 'Dartboard', 'Darttavla')
def dartboard():
    with group('d', (0, 0, 1), (D(-6), D(9), 0)):
        cyl(1.0, .14, m=mat('#17181c', .8), rot=(D(90), 0, 0), bevel=.03, seg=80)
        for i in range(20):
            a0 = D(9 + i * 18)
            for r0, r1, c in ((0.1, .78, ['#e8dcb8', '#1c1c1e'][i % 2]), (.44, .5, ['#1f7a3a', '#b8202a'][i % 2]), (.73, .79, ['#1f7a3a', '#b8202a'][i % 2])):
                pts = [(r * math.cos(a0 + D(18) * k / 4), r * math.sin(a0 + D(18) * k / 4)) for r, ks in ((r0, range(5)), (r1, range(4, -1, -1))) for k in ks]
                slab(pts, .012 if r0 < .2 else .02, (0, -.075, 0), mat(c, .8), bevel=0)
            n = [6, 13, 4, 18, 1, 20, 5, 12, 9, 14, 11, 8, 16, 7, 19, 3, 17, 2, 15, 10][i]
            a = a0 - D(9) + D(0)
            text(str(n), .11, (.89 * math.cos(a), -.08, .89 * math.sin(a)), mat('#f0ece0', .5), .002)
        cyl(.09, .03, (0, -.075, 0), mat('#1f7a3a', .7), rot=(D(90), 0, 0), bevel=0)
        cyl(.045, .04, (0, -.076, 0), mat('#b8202a', .7), rot=(D(90), 0, 0), bevel=0)
        for x, z, c in ((.02, .0, '#1f5a9a'), (-.05, .47, '#c4202a'), (.12, .2, '#f0b820')):
            with group('dart', (x, -.08, z), (D(8), 0, D(10))):
                cyl(.008, .12, (0, -.05, 0), chrome(), rot=(D(90), 0, 0))
                cyl(.025, .22, (0, -.2, 0), gold(), rot=(D(90), 0, 0))
                cyl(.012, .16, (0, -.38, 0), dark(), rot=(D(90), 0, 0))
                for k in range(4):
                    box((.09, .16, .004), (.045 * math.cos(k * PI / 2), -.5, .045 * math.sin(k * PI / 2)), mat(c, .4), rot=(0, k * PI / 2, 0), bevel=0)


# =============================== food & drink ================================================

def plate(r=1.0, c='#f6f5f1', rim=None):
    lathe([(0, 0), (r * .5, 0), (r * .62, .03), (r, .11), (r * .985, .135), (r * .62, .06), (0, .04)], m=mat(c, .12, coat=1), smooth_profile=False, seg=72)
    if rim:
        torus(r * .97, .008, (0, 0, .13), mat(rim, .3, metal=.6), seg=80)


@card('dining', 'Wine and cheese', 'Vin och ost')
def winecheese():
    box((1.9, 1.05, .08), (0, 0, .04), wood('#9a6236', '#7a4824'), bevel=.03)
    lathe([(0, 0), (.24, 0), (.26, .05), (.26, .78), (.22, .95), (.09, 1.15), (.085, 1.5), (.1, 1.52), (.1, 1.56), (0, 1.56)], (-.58, .15, .08), mat('#16301c', .04, coat=1))
    cyl(.262, .36, (-.58, .15, .5), mat('#f2ead8', .7), bevel=0)
    text('1998', .1, (-.58, -.125, .5), mat('#5a1420'), .002)
    cyl(.093, .22, (-.58, .15, 1.54), mat('#6a1424', .3, metal=.3), bevel=.02)
    lathe([(0, 0), (.2, .01), (.02, .04), (.018, .42), (.1, .5), (.21, .7), (.19, .98), (.18, .98), (.2, .7), (.08, .51), (0, .48)], (-.02, -.22, .08), mat('#e8f4fa', .02, alpha=.2, coat=1))
    lathe([(0, .5), (.09, .52), (.195, .7), (.19, .76), (0, .76)], (-.02, -.22, .08), mat('#5a0a1a', .04, coat=1))
    slab([(-.32, 0), (.34, 0), (.34, .3), (-.32, .22)], .34, (.55, .05, .08), mat('#f0c850', .5, sss=.2), bevel=.012)
    for x, z in ((.4, .2), (.6, .3), (.72, .18), (.5, .14)):
        ball((.045, .02, .04), (x, -.125, z), mat('#c89a2a', .6))
    for i in range(16):
        a, k = i * 2.4, i / 16
        ball(.065, (.35 + .18 * math.cos(a) * (1 - k * .5), -.36 + .1 * math.sin(a), .14 + .03 * (i % 3) + k * .08), mat('#4a1c4a', .2, coat=.6), seg=20)


@card('dining', 'Steak', 'Biff', tilt=26)
def steak():
    plate(1.05, '#2a2c30')
    slab([(-.55, -.28), (-.1, -.42), (.42, -.3), (.6, .05), (.38, .36), (-.15, .3), (-.5, .22)], .17, (-.05, -.05, .16), mat('#5a2c1a', .4, coat=.5, bump=.7, bscale=12, pattern='noise', color2='#3a1a10', pscale=4), rot=(D(-90), 0, 0), smooth=True, bevel=.06)
    for i in range(5):
        tube([(-.4 + i * .2, -.38, .255), (-.28 + i * .2, .25, .255)], .016, mat('#1c0d08', .7), smooth=False)
    box((.16, .14, .07), (.0, -.02, .29), mat('#f6dc7a', .3, coat=.5, sss=.4), rot=(0, 0, .4), bevel=.02)
    for i in range(6):
        tube([(.3 + i * .09, .55 + .02 * (i % 2), .12), (.05 + i * .09, .85 - .04 * i, .16 + .02 * (i % 3))], [.022, .03], mat('#4f8f3a', .5), smooth=False)
    for i in range(3):
        cyl(.13, .05, (-.72 + i * .1, .42 + i * .16, .15 + .02 * i), mat('#c4301e', .2, coat=.8), rot=(D(14), 0, 0))
    for i in range(3):
        leaf(.3, .02, (.05, -.0, .3), (D(60 + i * 10), 0, D(60 * i)), '#4a6a3a', .1)


@card('dining', 'Sushi', 'Sushi', tilt=24)
def sushi():
    slab(rrect(2.0, 1.15, .08), .08, (0, 0, .04), mat('#24262b', .35, coat=.6), rot=(D(-90), 0, 0), bevel=.02)
    rice = mat('#fbf9f2', .6, bump=1, bscale=34, sss=.3)
    for i, c in enumerate(('#f0805a', '#c8283a', '#f0805a')):
        with group('n', (-.62 + i * .42, .24, .08), (0, 0, D(14))):
            box((.24, .56, .18), (0, 0, .1), rice, bevel=.08)
            o = box((.3, .68, .075), (0, 0, .22), mat(c, .2, coat=.8, sss=.3, pattern='stripesy', color2='#f8b89a' if c == '#f0805a' else '#d84a5a', pscale=3.5), bevel=.035)
    for i in range(4):
        with group('m', (-.66 + i * .34, -.3, .22)):
            cyl(.155, .25, m=mat('#14211a', .5, bump=.4), bevel=.01)
            cyl(.135, .256, m=rice, bevel=.005)
            box((.09, .09, .262), m=mat(['#f0805a', '#a8d050'][i % 2], .3, coat=.5), rot=(0, 0, .5), bevel=.015)
    ball((.12, .1, .09), (.74, .3, .13), mat('#9ac44a', .7))
    for k in range(5):
        ball((.1, .085, .012), (.72 + .01 * k, -.12 + .035 * k, .11 + .02 * k), mat('#f4b8b0', .3, coat=.5, sss=.3), rot=(D(-14), 0, k))
    for y in (-.62, -.7):
        tube([(-.95, y, .12), (.95, y + .03, .12)], [.014, .022], mat('#7a1f1a', .2, coat=1), smooth=False)


@card('dining', 'Croissant', 'Croissant', tilt=34)
def croissant():
    n = 11
    m = mat('#c07a2e', .35, coat=.5, pattern='noise', color2='#dfa04e', pscale=3, bump=.3, bscale=16)
    for i in range(n):
        t = (i - (n - 1) / 2) / ((n - 1) / 2)
        a = t * 1.5
        r = .36 * (1 - abs(t) ** 1.7 * .72)
        q = (.78 * math.sin(a), .5 - .78 * math.cos(a) * .95, .1 + r * .8)
        ball((.145, r, r * .95), q, m, rot=(0, D(6 if i % 2 else -4), a))
    cyl(1.15, .05, (0, -.02, .0), mat('#e8e4dc', .3, coat=.6), bevel=.02)


@card('dining', 'Spaghetti', 'Spaghetti', tilt=22)
def spaghetti():
    plate(1.05, '#f4f1ea', '#23486a')
    random.seed(3)
    m = mat('#eccb7a', .35, coat=.4, sss=.2)
    for i in range(70):
        a0, r = random.random() * 6.28, .2 + random.random() * .42
        z = .1 + (1 - r / .62) * .34 * random.random() + .04
        pts = [(r * (1 + .2 * math.sin(k + i)) * math.cos(a0 + k * .55), r * (1 + .2 * math.cos(k * 1.3 + i)) * math.sin(a0 + k * .55), z + .05 * math.sin(k * 1.7 + i)) for k in range(8)]
        tube(pts, .021, m, sub=4, seg=8)
    displace(ball((.36, .34, .13), (0, 0, .38), mat('#a8281a', .25, coat=.8, bump=.8, bscale=12)), .1, .12)
    for i in range(3):
        leaf(.3, .11, (0, 0, .5), (D(65), 0, D(i * 120)), '#3f8a34', .3)
    for i in range(26):
        box((.05, .015, .012), (random.random() * .6 - .3, random.random() * .6 - .3, .5 - random.random() * .06), mat('#fbf4dc', .6), rot=(random.random(), random.random(), random.random() * 6), bevel=0)


@card('dining', 'Glass of beer', 'Öl')
def beer():
    lathe([(0, .08), (.36, .08), (.42, .7), (.45, 1.24), (0, 1.24)], m=mat('#d87a00', .3, emit=.12))
    lathe([(0, 0), (.42, 0), (.44, .06), (.5, 1.55), (.475, 1.55), (.4, .1), (0, .07)], m=mat('#f0f8fc', .02, alpha=.06, coat=1), smooth_profile=False)
    for i in range(16):
        a = i * 2.4
        ball((.17, .17, .12), (.3 * math.cos(a), .3 * math.sin(a), 1.4 + .09 * (i % 3)), mat('#fffaf0', .7, sss=.4))
    ball((.42, .42, .2), (0, 0, 1.45), mat('#fffaf0', .7, sss=.4))
    tube([(.47, 0, 1.25), (.85, 0, 1.2), (.86, 0, .55), (.45, 0, .4)], .065, mat('#e4f0f6', .02, alpha=.4, coat=1))
    random.seed(1)
    for i in range(50):
        a = random.random() * 6.28
        ball(.012, (.41 * math.cos(a), .41 * math.sin(a), .15 + random.random() * 1.0), mat('#fff2c0', .1, emit=.5), seg=8)
    cyl(.68, .035, (0, 0, -.02), mat('#a8743c', .9), bevel=.01)


@card('dining', 'Loaf of bread', 'Brödlimpa', rot=22)
def bread():
    box((1.9, 1.1, .08), (0, 0, .04), wood('#b98a52', '#96683a'), bevel=.03)
    c = mat('#a8622a', .55, coat=.15, pattern='noise', color2='#d09450', pscale=2.6, bump=.4, bscale=14)
    ball((.75, .38, .4), (-.1, .08, .38), c)
    for i in range(4):
        tube([(-.55 + i * .3, -.2, .62), (-.45 + i * .3, .08, .76), (-.3 + i * .3, .3, .66)], [.02, .06, .02], mat('#f0d8a8', .8), flat=.5)
    for i in range(2):
        with group('s', (.62 + i * .15, -.22 - i * .08, .13 + i * .05), (D(-78 + i * 8), 0, D(18))):
            slab([(-.32, -.2), (.32, -.2), (.35, .12), (.2, .3), (-.2, .3), (-.35, .12)], .09, m=c, smooth=True, bevel=.03)
            slab([(-.29, -.17), (.29, -.17), (.32, .11), (.18, .27), (-.18, .27), (-.32, .11)], .1, m=mat('#f4e2bc', .9, bump=.9, bscale=16), smooth=True, bevel=.01)
    for i in range(3):
        tube([(-.8 + i * .06, .42, .1), (-.5 + i * .06, .5, .7 + .06 * i)], .01, mat('#d8b050'), smooth=False)
        for k in range(8):
            for s in (-1, 1):
                ball((.022, .022, .05), (-.6 + i * .06 + k * .013 + s * .025, .475 + k * .004, .46 + .06 * i + k * .035), mat('#e0b858', .6), rot=(0, s * D(25), 0), seg=10)


@card('dining', 'Lobster', 'Hummer', tilt=28)
def lobster():
    plate(1.15, '#f6f5f1', '#c8a040')
    r = mat('#b8281a', .22, coat=.7, bump=.3, bscale=18)
    with group('l', (0, .05, .18), scale=.82):
        ball((.24, .45, .2), (0, .1, .1), r)
        for i in range(6):
            ball((.22 - i * .018, .14, .16 - i * .012), (0, -.36 - i * .15, .1), r)
        for a in (-44, -22, 0, 22, 44):
            ball((.075, .2, .03), (.24 * math.sin(D(a)), -1.22 - .12 * math.cos(D(a)), .06), r, rot=(0, 0, D(a)))
        for s in (-1, 1):
            tube([(s * .18, .4, .1), (s * .5, .55, .14), (s * .55, .75, .14)], [.07, .06, .07], r)
            ball((.17, .29, .09), (s * .52, .95, .14), r, rot=(0, 0, s * D(-10)))
            tube([(s * .43, 1.1, .14), (s * .34, 1.28, .14), (s * .42, 1.4, .14)], [.07, .05, .015], r)
            tube([(s * .6, 1.12, .14), (s * .64, 1.3, .14), (s * .54, 1.42, .14)], [.07, .05, .015], r)
            tube([(s * .07, .52, .16), (s * .3, .9, .4), (s * .9, .9, .3)], [.016, .01, .004], r)
            ball(.035, (s * .09, .52, .22), ink())
            for k in range(4):
                tube([(s * .2, .25 - k * .15, .08), (s * .5, .3 - k * .17, .16), (s * .66, .16 - k * .2, .0)], [.032, .026, .01], r)
    for x, y in ((.78, -.45), (-.78, -.4)):
        with group('lem', (x, y, .2), (D(30), 0, x)):
            ball((.2, .2, .13), m=mat('#f0d020', .4, coat=.4))
            cyl(.18, .02, (0, 0, .0), mat('#f8ec90', .3, coat=.6), bevel=0)


@card('dining', 'Avocado', 'Avokado')
def avocado():
    out = [(0, 1.35), (.24, 1.2), (.36, .85), (.5, .5), (.42, .14), (0, 0), (-.42, .14), (-.5, .5), (-.36, .85), (-.24, 1.2)]
    with group('a', (-.38, -.2, .02), (D(-14), D(-10), 0)):
        slab(out, .3, m=mat('#2f4a24', .5, bump=.9, bscale=20), smooth=True, bevel=.14)
        slab([(x * .93, z * .93 + .045) for x, z in out], .04, (0, -.14, 0), mat('#b8d060', .35, coat=.5, sss=.3), smooth=True, bevel=.018)
        slab([(x * .72, z * .72 + .16) for x, z in out], .03, (0, -.155, 0), mat('#f0eca0', .35, coat=.5, sss=.3), smooth=True, bevel=.012)
        ball((.215, .16, .215), (0, -.17, .46), mat('#7a4a22', .25, coat=.8, pattern='noise', color2='#96602e', pscale=3))
    with group('b', (.42, .1, 0), (0, D(12), 0)):
        lathe([(0, 0), (.36, .12), (.48, .48), (.36, .85), (.22, 1.18), (0, 1.34)], m=mat('#2a4420', .5, bump=1, bscale=20))
        cyl(.035, .08, (0, 0, 1.34), mat('#6a4a2a', .8))


@card('dining', 'Espresso', 'Espresso', tilt=10)
def espresso():
    w = mat('#17181c', .1, coat=1)
    lathe([(0, 0), (.4, 0), (.46, .05), (.9, .14), (.88, .17), (.42, .1), (0, .09)], m=w, smooth_profile=False)
    lathe([(0, .1), (.24, .1), (.36, .3), (.4, .62), (.37, .62), (.32, .3), (0, .2)], m=w)
    cyl(.365, .02, (0, 0, .54), mat('#b87a3a', .2, coat=.6, pattern='noise', color2='#7a4418', pscale=6), bevel=.002)
    tube([(.36, 0, .54), (.6, 0, .55), (.6, 0, .32), (.36, 0, .28)], .04, w)
    tube([(-.85, -.3, .2), (-.35, -.52, .17), (-.1, -.6, .18)], [.03, .018, .02], chrome())
    ball((.13, .09, .025), (-.02, -.63, .185), chrome(), rot=(0, 0, D(-18)))
    box((.2, .2, .1), (.55, -.4, .2), mat('#5a2c16', .3, coat=.5), rot=(0, 0, .5), bevel=.015)
    random.seed(6)
    for i in range(9):
        a = -2.7 + i * .33
        with group('bean', (1.08 * math.cos(a), 1.02 * math.sin(a), .05), (0, 0, random.random() * 6)):
            ball((.085, .06, .05), m=mat('#4a2412', .3, coat=.6))
            tube([(-.07, 0, .045), (0, .012, .053), (.07, 0, .045)], .006, mat('#1c0c06'))


@card('dining', 'Garden salad', 'Sallad', tilt=20)
def salad():
    lathe([(0, 0), (.4, 0), (.75, .25), (.98, .6), (.95, .62), (.7, .3), (0, .1)], m=wood('#a87440', '#86562a', 2))
    random.seed(8)
    for i in range(38):
        a, r = i * 2.4, .72 * math.sqrt(random.random())
        with group('l', (r * math.cos(a), r * math.sin(a), .45 + .12 * (1 - r)), (D(40 + random.random() * 45), 0, a - PI / 2 + random.random())):
            leaf(.42, .2, c=random.choice(['#5cae3e', '#3f8a34', '#8fc84a', '#6a2f4a']), bend=random.random() * .5 - .2)
    for i in range(7):
        a = i * .95
        ball(.12, (.5 * math.cos(a), .5 * math.sin(a), .7), mat('#c8241a', .1, coat=1))
    for i in range(6):
        a = i * 1.1 + .4
        with group('c', (.3 * math.cos(a), .32 * math.sin(a), .76), (random.random() * .9 - .4, random.random() * .8 - .4, 0)):
            cyl(.13, .03, m=mat('#3f7a34', .4), bevel=.004)
            cyl(.118, .034, m=mat('#d8eab0', .3, coat=.5, sss=.3), bevel=.004)
    for i in range(6):
        box((.13, .13, .11), (.5 * math.cos(i * 1.7), .45 * math.sin(i * 1.7), .74), mat('#fbf8ee', .6, sss=.3), rot=(.3, .2, i), bevel=.015)
    for i in range(5):
        torus(.1, .035, (.55 * math.cos(i * 1.4 + 1), .5 * math.sin(i * 1.4 + 1), .74), mat('#2a1c2a', .2, coat=.8), rot=(.5, .4, 0), seg=24)


@card('dining', 'Dry martini', 'Dry martini')
def martini():
    g = mat('#eef6fa', .02, alpha=.2, coat=1)
    lathe([(0, 0), (.42, .02), (.4, .045), (.04, .08), (.03, .75), (.06, .82), (.78, 1.42), (.76, 1.43), (.05, .86), (0, .84)], m=g, smooth_profile=False, seg=64)
    lathe([(0, .87), (.05, .88), (.6, 1.33), (0, 1.33)], m=mat('#dfe8c8', .02, alpha=.55, coat=1), smooth_profile=False)
    tube([(-.35, -.05, 1.0), (.52, -.05, 1.62)], .01, chrome(), smooth=False)
    for t in (.32, .5):
        q = Vector((-.35, -.05, 1.0)).lerp(Vector((.52, -.05, 1.62)), t)
        ball((.115, .095, .095), q, mat('#8a9a34', .2, coat=.8), rot=(0, D(-35), 0))
        ball(.03, q + Vector((-.09, 0, -.065)), mat('#c8301e', .3))
    ball(.035, (.53, -.05, 1.63), chrome())
    torus(.77, .008, (0, 0, 1.425), mat('#ffffff', .02, alpha=.5, coat=1), seg=80)


# =============================== pets =============================================================

def animal_eye(p, r, iris='#4a2a14', side=1):
    ball(r, p, mat(iris, .05, coat=1))
    ball((r * .6, r * .5, r * .6), Vector(p) + Vector((0, -r * .62, 0)), mat('#0c0a0a', .04, coat=1))
    ball(r * .2, Vector(p) + Vector((-r * .3, -r * .98, r * .38)), mat('#ffffff', emit=1.5), seg=10)


def dog(c, t, L=.1, ears='drop', muzzle=.3, clump=.5, chest=None, nose='#17120f', count=9000, ear_c=None):
    b = blob([((0, .3, .5), (.4, .42, .46)), ((0, 0, .82), (.34, .32, .42)), ((0, -.08, 1.2), (.25, .25, .3)), ((0, -.12, 1.55), (.32, .32, .3)), ((0, -.42, 1.46), (.16, muzzle, .14)),
              ((-.3, -.05, .3), (.13, .14, .34)), ((.3, -.05, .3), (.13, .14, .34)), ((-.2, -.2, .32), (.12, .13, .36)), ((.2, -.2, .32), (.12, .13, .36)),
              ((-.2, -.34, .06), (.12, .18, .08)), ((.2, -.34, .06), (.12, .18, .08)), ((-.42, .1, .1), (.15, .32, .1)), ((.42, .1, .1), (.15, .32, .1))], mat(c, .8), voxel=.035, smooth=8)
    if L:
        fur(b, L, count, c, t, clump=clump, droop=1.1)
    if chest:
        q = blob([((0, -.2, .95), (.2, .16, .3)), ((0, -.44, 1.42), (.13, muzzle * .9, .1))], mat(chest, .8), voxel=.03)
        fur(q, L * .9, 2500, chest, '#ffffff', droop=1.2)
    y = -.42 - muzzle
    ball((.07, .055, .055), (0, y - .02, 1.53), mat(nose, .15, coat=.9))
    tube([(-.1, y + .12, 1.37), (-.04, y + .02, 1.38), (0, y, 1.41), (.04, y + .02, 1.38), (.1, y + .12, 1.37)], .009, mat('#1c1210', .6))
    for s in (-1, 1):
        animal_eye((s * .135, -.44, 1.63), .055)
        if ears == 'drop':
            e = blob([((s * .32, -.1, 1.55), (.07, .15, .24), (0, s * D(-12), 0))], mat(ear_c or c, .8), voxel=.03)
            if L:
                fur(e, L * .9, 1600, ear_c or c, t, droop=1.4)
        else:
            e = blob([((s * .2, -.02, 1.88), (.11, .06, .2), (0, s * D(12), 0))], mat(ear_c or c, .8), voxel=.025)
            ball((.06, .02, .12), (s * .2, -.085, 1.87), mat('#e0a8a0', .8), rot=(0, s * D(12), 0))
            if L:
                fur(e, L * .5, 900, ear_c or c, t)
    ta = tube([(0, .65, .3), (.3, .85, .15), (.62, .7, .12)], [.1, .09, .05], mat(c, .8))
    if L:
        fur(ta, L * 1.4, 1500, c, t, droop=1)


@card('pets', 'Golden retriever', 'Golden retriever', rot=-20)
def retriever():
    dog('#c88a44', '#f0cf98', .085)
    torus(.27, .035, (0, -.1, 1.22), mat('#a8202a', .5), rot=(D(14), 0, 0))


@card('pets', 'Husky', 'Husky', rot=-20)
def husky():
    dog('#4a4f5a', '#a8aeb8', .06, 'up', .24, chest='#f0f0ee')
    for s in (-1, 1):
        ball(.052, (s * .135, -.452, 1.63), mat('#8ac4e8', .04, coat=1))
        ball(.026, (s * .135, -.495, 1.63), ink())


@card('pets', 'Dachshund', 'Tax', rot=-68)
def dachshund():
    m = mat('#5a2c16', .45, coat=.3, bump=.1, bscale=40)
    blob([((0, -.55, .45), (.24, .3, .26)), ((0, 0, .44), (.22, .6, .21)), ((0, .6, .43), (.23, .28, .24)), ((0, -.85, .72), (.15, .2, .26), (D(28), 0, 0)), ((0, -1.0, .98), (.18, .22, .18)), ((0, -1.3, .92), (.1, .28, .09)),
          *[((s * .16, y, .2), (.085, .1, .22)) for s in (-1, 1) for y in (-.62, .68)], *[((s * .16, y - .07, .04), (.09, .14, .05)) for s in (-1, 1) for y in (-.62, .68)]], m, voxel=.028, smooth=7)
    ball((.05, .04, .04), (0, -1.58, .96), mat('#120c0a', .15, coat=.9))
    for s in (-1, 1):
        animal_eye((s * .125, -1.14, 1.04), .035)
        ball((.045, .13, .2), (s * .2, -.95, .87), mat('#43200f', .5, coat=.2), rot=(D(10), s * D(-8), 0))
    tube([(0, .84, .5), (0, 1.1, .56), (0, 1.35, .72)], [.07, .045, .015], m)
    torus(.17, .03, (0, -.8, .66), mat('#1f5a9a', .5), rot=(D(38), 0, 0))


def sitting_cat(c, t, iris, L=.06, stripes=None, belly=None, point=None):
    b = blob([((0, .18, .45), (.4, .42, .45)), ((0, 0, .8), (.28, .27, .4)), ((0, -.08, 1.25), (.29, .27, .25)), ((0, -.27, 1.17), (.13, .1, .09)),
              ((-.14, -.2, .32), (.1, .11, .36)), ((.14, -.2, .32), (.1, .11, .36)), ((-.15, -.3, .05), (.11, .15, .06)), ((.15, -.3, .05), (.11, .15, .06)), ((-.34, .06, .12), (.13, .28, .12)), ((.34, .06, .12), (.13, .28, .12)),
              ((-.18, -.02, 1.5), (.095, .05, .16), (0, D(-16), 0)), ((.18, -.02, 1.5), (.095, .05, .16), (0, D(16), 0))], mat(c, .8), voxel=.03, smooth=6)
    fur(b, L, 9000, c, t, droop=.9)
    if point:
        q = blob([((0, -.24, 1.24), (.21, .125, .19))], mat(point, .8), voxel=.025)
        fur(q, L * .5, 1500, point, point)
        for s in (-1, 1):
            e = blob([((s * .185, -.03, 1.53), (.1, .055, .16), (0, s * D(16), 0))], mat(point, .8), voxel=.02)
            fur(e, L * .5, 800, point, point)
            f = blob([((s * .15, -.31, .07), (.12, .16, .09)), ((s * .145, -.22, .22), (.105, .115, .16))], mat(point, .8), voxel=.025)
            fur(f, L * .5, 1000, point, c)
    for s in (-1, 1):
        ball((.06, .045, .052), (s * .112, -.345, 1.3), mat(iris, .04, coat=1), rot=(0, s * D(-12), s * D(14)))
        ball((.015, .02, .04), (s * .114, -.382, 1.3), mat('#0a0808', .05, coat=1))
        ball(.011, (s * .114 - .018, -.396, 1.32), mat('#ffffff', emit=2), seg=8)
        for k in (-1, 0, 1):
            tube([(s * .07, -.38, 1.16), (s * .3, -.42, 1.16 + k * .06), (s * .5, -.34, 1.13 + k * .1)], [.004, .0035, .002], mat('#f4f4f4', .4), seg=6)
    ball((.032, .025, .024), (0, -.4, 1.215), mat('#c87a78', .3, coat=.5))
    tc = point or c
    ta = tube([(.2, .5, .1), (.6, .4, .08), (.66, 0, .08), (.45, -.25, .08)], [.09, .085, .08, .05], mat(tc, .8))
    fur(ta, L, 1800, tc, t if not point else point)


@card('pets', 'Black cat', 'Svart katt', rot=-16)
def blackcat():
    sitting_cat('#15151a', '#4a4a58', '#d8b020')


@card('pets', 'Siamese cat', 'Siameskatt', rot=16)
def siamese():
    sitting_cat('#e4d4bc', '#fbf4e8', '#3a8ad8', .04, point='#3a2a22')


@card('pets', 'Rabbit', 'Kanin', rot=-52)
def rabbit():
    c, t = '#a89078', '#e8dccc'
    b = blob([((0, .3, .45), (.42, .52, .44)), ((0, -.2, .42), (.3, .34, .34)), ((0, -.55, .75), (.24, .3, .24)), ((0, -.76, .7), (.15, .14, .13)), ((-.2, -.45, .08), (.1, .22, .08)), ((.2, -.45, .08), (.1, .22, .08)), ((-.34, .25, .12), (.14, .36, .12)), ((.34, .25, .12), (.14, .36, .12)),
              ((-.11, -.35, 1.2), (.075, .06, .34), (D(-14), D(-6), 0)), ((.11, -.35, 1.2), (.075, .06, .34), (D(-14), D(6), 0))], mat(c, .8), voxel=.032, smooth=7)
    fur(b, .07, 10000, c, t, droop=.6)
    tl = ball(.16, (0, .85, .45), mat('#fff', .8))
    fur(tl, .1, 1500, '#f4f0ea', '#ffffff')
    for s in (-1, 1):
        animal_eye((s * .2, -.65, .82), .055, '#2a1810')
        ball((.035, .015, .24), (s * .115, -.405, 1.2), mat('#e0aca0', .8), rot=(D(-14), s * D(6), 0))
        for k in (-1, 0, 1):
            tube([(s * .06, -.87, .68), (s * .24, -.9, .68 + k * .05), (s * .4, -.82, .66 + k * .08)], [.004, .003, .002], mat('#fff'), seg=6)
    ball((.035, .025, .022), (0, -.905, .74), mat('#d08a88', .4))


@card('pets', 'Parrot', 'Papegoja', rot=-28)
def parrot():
    tube([(-.8, 0, .42), (0, 0, .45), (.8, 0, .42)], .06, wood('#8a6238', '#6a4626'))
    blob([((0, 0, .95), (.27, .28, .5), (D(-10), 0, 0)), ((0, -.1, 1.5), (.24, .27, .25))], mat('#c4201e', .6, sheen=.4), voxel=.03)
    for row in range(5):
        for i in range(7):
            a = (i - 3) * .3 + (row % 2) * .15
            p = Vector((.27 * math.sin(a), -.27 * math.cos(a) - .02 + row * .012, 1.25 - row * .15))
            ball((.07, .02, .1), p, mat(['#c4201e', '#b01a1a'][(i + row) % 2], .6), rot=(D(-8), 0, a), seg=16)
    for s in (-1, 1):
        for k, (c, l) in enumerate((('#c4201e', .3), ('#e8b81e', .38), ('#1f6ab8', .5), ('#17508a', .6))):
            for j in range(3):
                ball((.035, .09, l * .5), (s * (.27 + .012 * k), .02 + j * .08, 1.2 - k * .14 - l * .22), mat(c, .5, coat=.2), rot=(D(-14 - j * 5), 0, 0), seg=16)
        ball((.09, .03, .09), (s * .185, -.24, 1.53), mat('#f4ece0', .7), rot=(0, 0, s * D(48)))
        ball(.04, (s * .205, -.255, 1.55), mat('#f0dc80', .05, coat=1))
        ball(.024, (s * .22, -.275, 1.55), ink())
        for k in (-1, 0, 1):
            tube([(s * .11 + k * .04, .06, .5), (s * .11 + k * .045, -.07, .52), (s * .11 + k * .045, -.08, .42)], .02, mat('#5a5450', .6))
    tube([(0, -.32, 1.56), (0, -.46, 1.52), (0, -.48, 1.36)], [.095, .075, .012], mat('#ece4d4', .25, coat=.7))
    tube([(0, -.32, 1.44), (0, -.39, 1.38)], [.055, .025], mat('#23201e', .3, coat=.6))
    for i, (x, c) in enumerate(((-.06, '#1f6ab8'), (0, '#c4201e'), (.06, '#1f6ab8'), (0.02, '#c4201e'))):
        ball((.04, .02, .48), (x, .24 + .02 * i, .22), mat(c, .5, coat=.2), rot=(D(12), 0, 0))


@card('pets', 'Hamster', 'Hamster')
def hamster():
    b = blob([((0, .05, .55), (.55, .52, .52)), ((0, -.15, .9), (.42, .38, .36)), ((-.24, -.3, .75), (.2, .18, .18)), ((.24, -.3, .75), (.2, .18, .18))], mat('#c88a4a', .8), smooth=9)
    fur(b, .08, 9000, '#b87838', '#ecc48a')
    f = blob([((0, -.36, .45), (.32, .2, .3)), ((0, -.46, .78), (.2, .1, .13)), ((-.22, -.42, .72), (.13, .1, .12)), ((.22, -.42, .72), (.13, .1, .12))], mat('#fbf4e8', .8), voxel=.035)
    fur(f, .06, 4500, '#f4ead8', '#ffffff')
    for s in (-1, 1):
        ball(.062, (s * .19, -.5, .98), mat('#0c0a0a', .03, coat=1))
        ball(.015, (s * .19 - .02, -.555, 1.01), mat('#fff', emit=2), seg=8)
        ball((.12, .05, .12), (s * .3, -.02, 1.24), mat('#c08a78', .8, sheen=.5), rot=(0, s * D(20), 0))
        tube([(s * .2, -.45, .55), (s * .13, -.66, .56), (s * .07, -.7, .6)], [.055, .045, .04], mat('#e8b0a0', .6, sss=.2))
        ball((.1, .17, .05), (s * .22, -.45, .05), mat('#e8b0a0', .6, sss=.2))
    ball((.035, .025, .025), (0, -.61, .87), mat('#d88a88', .4))
    for k in range(3):
        ball((.045, .028, .085), (.0 + .01 * k, -.74, .62 + .01 * k), mat('#3a3430' if k else '#e8dcc0', .5), rot=(0, D(70 + k * 10), 0), seg=16)


@card('pets', 'Tortoise', 'Sköldpadda', rot=-58)
def tortoise():
    sk = mat('#7a7a4a', .7, bump=.8, bscale=22)
    sh = ball((.72, .88, .55), (0, .1, .42), mat('#5a4020', .35, coat=.5))
    pts = [(0, 0)] + [(.42 * math.cos(i * PI / 3), .5 * math.sin(i * PI / 3)) for i in range(6)] + [(.66 * math.cos(i * PI / 6 + .26), .78 * math.sin(i * PI / 6 + .26)) for i in range(12)]
    for x, y in pts:
        q = max(.02, 1 - (x / .72) ** 2 - (y / .88) ** 2)
        z = .42 + .55 * math.sqrt(q)
        n = Vector((x / .52, y / .77, (z - .42) / .3)).normalized()
        for k, c in ((1, '#8a6a34'), (.68, '#b8924a'), (.36, '#6a4a22')):
            cyl(.2 * k, .05 + .02 * (1 - k), (x, .1 + y, z), mat(c, .35, coat=.5), rot=n.to_track_quat('Z', 'Y').to_euler(), seg=6, bevel=.015)
    torus(.74, .06, (0, .1, .36), mat('#6a4a22', .4, coat=.4), scale=(1, 1.2, 1))
    ball((.68, .84, .16), (0, .1, .3), mat('#c8aa6a', .5))
    for s in (-1, 1):
        for y in (-.52, .66):
            tube([(s * .45, y, .32), (s * .66, y - .06, .2), (s * .68, y - .1, .06)], [.15, .14, .13], sk)
            for k in (-1, 0, 1):
                ball((.03, .05, .025), (s * .68 + k * .06, y - .23, .03), mat('#e0d4b0', .4), seg=12)
    blob([((0, -.8, .42), (.13, .25, .13), (D(-18), 0, 0)), ((0, -1.05, .56), (.15, .19, .14))], sk, voxel=.03)
    for s in (-1, 1):
        animal_eye((s * .12, -1.12, .62), .032, '#17120c')
    tube([(-.09, -1.18, .53), (0, -1.24, .52), (.09, -1.18, .53)], .008, mat('#2a2414'))


@card('pets', 'Horse', 'Häst', rot=-64)
def horse():
    m = mat('#6a3a1e', .4, coat=.35, sss=.05)
    b = blob([((0, .55, 1.05), (.28, .36, .3)), ((0, .1, 1.02), (.27, .5, .27)), ((0, -.35, 1.08), (.25, .3, .3)), ((0, -.6, 1.38), (.14, .22, .34), (D(38), 0, 0)), ((0, -.78, 1.66), (.12, .2, .22), (D(32), 0, 0)), ((0, -.96, 1.7), (.11, .16, .13)), ((0, -1.15, 1.56), (.085, .2, .09), (D(36), 0, 0)), ((0, -1.28, 1.45), (.08, .09, .085)),
              *[((s * .14, -.42, .72), (.085, .1, .34)) for s in (-1, 1)], *[((s * .14, -.42, .36), (.055, .06, .32)) for s in (-1, 1)], *[((s * .15, .66, .76), (.12, .16, .3), (D(10), 0, 0)) for s in (-1, 1)], *[((s * .15, .74, .36), (.055, .06, .32)) for s in (-1, 1)],
              *[((s * .08, -.84, 1.88), (.035, .03, .1)) for s in (-1, 1)]], m, voxel=.026, smooth=6)
    for s in (-1, 1):
        for y in (-.42, .74):
            cyl(.085, .12, (s * .145, y - .01, .05), mat('#23201c', .4), r2=.065, bevel=.015)
            cyl(.068, .14, (s * .145, y, .2), mat('#f0ece4', .7), bevel=.03)
        animal_eye((s * .1, -1.02, 1.75), .032, '#23140a')
    ball((.03, .17, .035), (0, -1.12, 1.67), mat('#f4f0ea', .7), rot=(D(38), 0, 0))
    mane = tube([(0, -.86, 1.86), (0, -.66, 1.72), (0, -.45, 1.45), (0, -.28, 1.3)], [.04, .05, .05, .04], mat('#1c1410', .7))
    fur(mane, .1, 2600, '#17100c', '#3a2a20', clump=.6, droop=1.5)
    tail = tube([(0, .88, 1.15), (0, 1.02, 1.02), (0, 1.06, .8)], [.05, .06, .06], mat('#1c1410', .7))
    fur(tail, .17, 2200, '#17100c', '#3a2a20', clump=.9, droop=3)


@card('pets', 'Aquarium fish', 'Akvariefisk')
def aquarium():
    k = mat('#23252b', .4)
    for z in (.03, 1.32):
        for s in (-1, 1):
            box((1.9, .06, .06), (0, s * .42, z), k, bevel=.01)
            box((.06, .9, .06), (s * .92, 0, z), k, bevel=.01)
    box((1.86, .84, .16), (0, 0, .1), mat('#c8b48a', .9, bump=1, bscale=30), bevel=.03)
    box((1.86, .02, 1.2), (0, .41, .68), mat('#3a7ab0', .3, emit=.25), bevel=0)
    for s in (-1, 1):
        for y in (-.42, .42):
            box((.03, .03, 1.26), (s * .93, y, .68), k, bevel=.004)
    for j, (x, h) in enumerate(((-.72, .8), (-.55, .6), (.66, .9), (.8, .65), (.5, .5))):
        for q in range(3):
            tube([(x + q * .05, .2, .15), (x + q * .05 + .05 * math.sin(j + q), .2, .15 + h * .5), (x + q * .05 - .05, .18, .15 + h - q * .12)], [.03, .04, .005], mat(['#3f8a34', '#5cae3e'][q % 2], .5), flat=.3)
    for x, r in ((.25, .16), (-.2, .12), (.42, .1)):
        displace(ball((r * 1.3, r, r), (x, .1, .2), mat('#6a6a70', .8, bump=.6)), .04, .2)
    for x, z, sc, c, d in ((-.15, .72, 1, '#e8661a', 1), (.42, .98, .62, '#2f6ad8', -1), (-.6, 1.02, .5, '#e8c020', 1)):
        with group('f', (x, -.12, z), scale=sc):
            m = mat(c, .25, coat=.6)
            ball((.27, .09, .17), m=m)
            slab([(-d * .22, 0), (-d * .46, .19), (-d * .4, 0), (-d * .46, -.19)], .02, m=m, smooth=True, bevel=.006)
            slab([(-.1, .13), (.1, .13), (-d * .12, .3)], .015, m=m, smooth=True, bevel=.005)
            slab([(-.05, -.14), (.06, -.14), (-d * .1, -.26)], .015, m=m, smooth=True, bevel=.005)
            ball((.03, .1, .165), (d * .08, 0, 0), mat('#f8f4ec', .3, coat=.6))
            ball(.026, (d * .19, -.055, .04), ink())
    for i in range(7):
        ball(.018 + .005 * (i % 3), (.12 + .02 * (i % 2), -.1, .5 + i * .1), mat('#e8f8ff', .05, coat=1, alpha=.6), seg=12)


@card('pets', 'Guinea pig', 'Marsvin', rot=-55)
def guineapig():
    b = blob([((0, .25, .45), (.42, .6, .42)), ((0, -.35, .47), (.33, .35, .36)), ((0, -.6, .42), (.22, .2, .2))], mat('#7a4a28', .8), smooth=9)
    fur(b, .1, 9000, '#6a3c1e', '#a87044', clump=.4, droop=.8)
    q = blob([((0, -.05, .5), (.44, .2, .45))], mat('#f4ece0', .8))
    fur(q, .1, 3500, '#efe6d6', '#ffffff', clump=.4, droop=.8)
    n = blob([((0, -.72, .43), (.13, .12, .16)), ((0, -.6, .6), (.07, .16, .1))], mat('#f4ece0', .8), voxel=.03)
    fur(n, .04, 1400, '#efe6d6', '#ffffff')
    for s in (-1, 1):
        ball(.055, (s * .23, -.62, .56), mat('#120c0a', .03, coat=1))
        ball(.013, (s * .23, -.675, .585), mat('#fff', emit=2), seg=8)
        ball((.04, .12, .1), (s * .31, -.36, .72), mat('#c08a78', .7, sheen=.4), rot=(D(20), s * D(35), 0))
        for y in (-.5, .5):
            ball((.07, .14, .05), (s * .24, y - .06, .05), mat('#e0a898', .6))
    ball((.045, .03, .03), (0, -.86, .47), mat('#d89088', .4))


# ============================== work ===============================================================

@card('work', 'Briefcase', 'Portfölj', rot=18)
def briefcase():
    l = leather('#5a3420')
    box((1.8, .42, 1.15), (0, 0, .58), l, bevel=.08)
    box((1.82, .44, .02), (0, 0, .72), gold(), bevel=0)
    tube([(-.3, 0, 1.14), (-.27, 0, 1.36), (.27, 0, 1.36), (.3, 0, 1.14)], .045, l)
    for s in (-1, 1):
        box((.12, .05, .06), (s * .3, 0, 1.15), gold(), bevel=.01)
        box((.2, .05, .2), (s * .55, -.215, .76), gold(), bevel=.02)
        ball((.025, .015, .025), (s * .55, -.245, .72), dark())
        for z in (.08, 1.08):
            for y in (-.12, .12):
                ball((.1, .1, .1), (s * .84, y, z), gold())


@card('work', 'Desk lamp', 'Skrivbordslampa')
def desklamp():
    m = mat('#1f4a3a', .25, coat=.7)
    cyl(.4, .07, (.3, 0, .035), m, bevel=.03)
    for y in (-.04, .04):
        tube([(.3, y, .07), (.62, y, .85)], .018, steel(), smooth=False)
        tube([(.62, y, .85), (-.12, y, 1.5)], .018, steel(), smooth=False)
    for q in ((.62, 0, .85), (.3, 0, .1), (-.12, 0, 1.5)):
        cyl(.05, .14, q, gold(), rot=(D(90), 0, 0))
    with group('h', (-.2, 0, 1.52), (0, D(24), 0)):
        lathe([(.06, .12), (.1, .08), (.18, -.05), (.36, -.32), (.34, -.32), (.16, -.06), (.05, .05)], m=m)
        ball(.12, (0, 0, -.2), mat('#fff0c0', emit=6))
    tube([(.5, 0, .6), (.35, 0, 1.06)], .012, chrome(), smooth=False)


@card('work', 'Hammer', 'Hammare')
def hammer():
    with group('h', (0, 0, .15), (0, D(-32), 0)):
        tube([(0, 0, 0), (0, 0, .5), (0, 0, 1.55)], [.09, .075, .055], wood('#d0a05a', '#b0803e'), flat=.75)
        tube([(0, 0, 0), (0, 0, .55)], [.1, .088], mat('#b8281e', .6), smooth=False, flat=.75)
        box((.26, .2, .24), (0, 0, 1.62), steel(), bevel=.04)
        cyl(.13, .22, (.3, 0, 1.63), steel(), rot=(0, D(90), 0), bevel=.03)
        cyl(.09, .14, (.17, 0, 1.63), steel(), rot=(0, D(90), 0))
        for y in (-.06, .06):
            tube([(-.1, y, 1.66), (-.35, y * 1.2, 1.66), (-.58, y * 1.3, 1.5)], [.08, .06, .02], steel(), flat=.6)
    for i, (x, a) in enumerate(((.55, 80), (.75, 100))):
        with group('n', (x, -.3 - i * .15, .03), (0, D(a), D(20 * i))):
            cyl(.015, .4, m=steel())
            cyl(.04, .015, (0, 0, .2), steel(), bevel=.003)


@card('work', 'Power drill', 'Borrmaskin')
def drill():
    y, k = mat('#e0a818', .35, coat=.4), dark()
    tube([(-.35, 0, 1.2), (.0, 0, 1.22), (.42, 0, 1.22)], [.2, .24, .2], y)
    for i in range(5):
        box((.02, .36, .16), (-.36 + i * .06, 0, 1.22), k, bevel=.004)
    cyl(.17, .18, (.56, 0, 1.22), k, rot=(0, D(90), 0))
    cyl(.14, .24, (.74, 0, 1.22), k, rot=(0, D(90), 0), r2=.08)
    pts = [(.86 + i * .02, .03 * math.cos(i * .8), 1.22 + .03 * math.sin(i * .8)) for i in range(26)]
    tube(pts, .02, steel(), sub=2, seg=8)
    tube([(.84, 0, 1.22), (1.42, 0, 1.22)], [.03, .022], steel(), smooth=False)
    tube([(-.06, 0, 1.1), (-.16, 0, .75), (-.18, 0, .38)], [.14, .125, .14], k)
    box((.1, .1, .2), (.08, 0, .93), mat('#b8281e', .4), rot=(0, D(12), 0), bevel=.035)
    box((.62, .36, .3), (-.08, 0, .2), k, bevel=.05)
    box((.5, .37, .1), (-.08, 0, .24), y, bevel=.02)


@card('work', 'Hard hat', 'Skyddshjälm', rot=-30)
def hardhat():
    y = mat('#f0b414', .2, coat=.8)
    ball((.78, .92, .72), (0, .05, .3), y)
    box((2.2, 2.4, .8), (0, 0, -.32), None, bevel=0)
    cutter = bpy.context.scene.objects[-1]
    o = [q for q in bpy.context.scene.objects if q.name.startswith('ball')][-1]
    cut(o, [cutter])
    slab([(.8 * math.cos(a), .95 * math.sin(a)) for a in [2 * PI * i / 40 for i in range(40)]], .05, (0, .05, .1), y, rot=(D(-90), 0, 0), bevel=.02)
    slab([(-.62, .5), (-.5, .95), (0, 1.12), (.5, .95), (.62, .5)], .05, (0, -.08, .1), y, rot=(D(-90), 0, 0), smooth=False, bevel=.02)
    for x in (-.16, 0, .16):
        tube([(x, .05 + .93 * math.cos(t), .3 + (.73 - abs(x) * .12) * math.sin(t)) for t in [PI * (.08 + .84 * i / 12) for i in range(13)]], .04, y)
    slab(rrect(.3, .16, .03), .02, (0, -.86, .42), mat('#f8f8f4', .4), rot=(D(-20), 0, 0), bevel=.005)


@card('work', 'Calculator', 'Miniräknare', tilt=24)
def calculator():
    with group('c', (0, 0, .1), (D(26), 0, 0)):
        box((1.15, 1.75, .16), m=mat('#2c3036', .4, coat=.3), bevel=.06)
        box((.95, .36, .03), (0, .6, .08), mat('#a8b89a', .15, coat=.8), bevel=.01)
        text('1984.50', .2, (.08, .6, .097), mat('#1c241a'), .001, rot=(0, 0, 0))
        labs = ['C', '±', '%', '÷', '7', '8', '9', '×', '4', '5', '6', '−', '1', '2', '3', '+', '0', '.', '√', '=']
        for i, l in enumerate(labs):
            x, y = -.36 + (i % 4) * .24, .25 - (i // 4) * .25
            c = '#d8821e' if i % 4 == 3 else ('#5a6068' if i < 4 else '#e4e6e2')
            box((.19, .17, .07), (x, y, .095), mat(c, .35, coat=.4), bevel=.025)
            text(l, .13, (x, y, .134), mat('#1c1e22' if c == '#e4e6e2' else '#ffffff'), .001, rot=(0, 0, 0))


@card('work', 'Fountain pen', 'Reservoarpenna', tilt=34)
def fountainpen():
    box((1.7, 1.15, .08), (0, .1, .04), mat('#fbf8f0', .8), bevel=.005)
    for i in range(6):
        box((1.4, .006, .002), (0, .5 - i * .16, .081), mat('#a8b4c8'), bevel=0)
    pts = [(-.62 + i * .035, .37 + .045 * math.sin(i * 1.3) * (1 + .4 * math.sin(i)), .084) for i in range(22)]
    tube(pts, .006, mat('#17305a'), sub=5, seg=6)
    with group('p', (-.02, -.12, .16), (D(90), 0, D(-58))):
        k = mat('#17181c', .06, coat=1)
        lathe([(.0, -.78), (.075, -.76), (.09, -.4), (.09, .2), (.075, .42), (.06, .45), (.055, .62), (0, .63)], m=k)
        for z in (-.38, .2, .22):
            torus(.092, .012, (0, 0, z), gold(), seg=30)
        slab([(-.045, 0), (.045, 0), (.05, .08), (0, .27), (-.05, .08)], .018, (0, -.03, .62), gold(), bevel=.004)
        ball((.012, .012, .012), (0, -.045, .72), dark())
        tube([(0, -.1, -.7), (0, -.12, -.5), (0, -.115, -.2)], .018, gold())


@card('work', 'Stethoscope', 'Stetoskop', tilt=30)
def stethoscope():
    k = mat('#17405a', .35, coat=.4)
    tube([(-.35, .95, .1), (-.45, .5, .08), (-.2, .1, .06), (0, -.1, .06), (.3, -.35, .06), (.75, -.2, .06), (.8, .25, .06), (.5, .5, .06)], .045, k)
    tube([(.35, .95, .1), (.45, .5, .08), (.2, .1, .08), (0, -.1, .08)], .045, k)
    for s in (-1, 1):
        tube([(s * .35, .93, .1), (s * .32, 1.3, .16), (s * .12, 1.55, .24)], .022, chrome())
        ball((.05, .05, .05), (s * .1, 1.57, .25), dark())
    cyl(.24, .1, (.46, .55, .09), chrome(), bevel=.03)
    cyl(.19, .02, (.46, .55, .15), mat('#e8ecf0', .3, coat=.6), bevel=.004)
    torus(.2, .015, (.46, .55, .145), dark())


@card('work', 'Office chair', 'Kontorsstol', rot=-32)
def officechair():
    k = dark()
    m = cloth('#2f4a5a')
    for i in range(5):
        a = i * 1.2566
        tube([(0, 0, .2), (.55 * math.cos(a), .55 * math.sin(a), .13)], [.05, .032], chrome(), smooth=False)
        for s in (-1, 1):
            cyl(.06, .035, (.56 * math.cos(a) - s * .03 * math.sin(a), .56 * math.sin(a) + s * .03 * math.cos(a), .06), k, rot=(D(90), 0, a), bevel=.012)
    cyl(.045, .45, (0, 0, .42), chrome())
    cyl(.07, .2, (0, 0, .3), k)
    box((.92, .9, .16), (0, 0, .74), m, bevel=.075)
    box((.82, .14, .98), (0, .5, 1.42), m, rot=(D(-9), 0, 0), bevel=.065)
    tube([(0, .1, .68), (0, .58, .7), (0, .6, 1.1)], .04, k)
    for s in (-1, 1):
        tube([(s * .42, .05, .66), (s * .56, .05, .74), (s * .56, .05, 1.02)], .028, k)
        box((.1, .46, .05), (s * .56, -.02, 1.05), k, bevel=.022)


@card('work', 'Scissors', 'Sax')
def scissors():
    with group('s', (0, 0, .95), (D(-8), D(10), 0)):
        for s in (-1, 1):
            with group('b', (0, s * .025, 0), (0, s * D(15), 0)):
                slab([(-.075, -.1), (.075, -.1), (.055, .55), (s * .05, 1.05), (-.055, .55)], .035, m=steel(), bevel=.012)
                tube([(0, 0, -.08), (s * .06, 0, -.3)], [.065, .05], steel(), smooth=False, flat=.45)
                pts = [(s * .13 + .2 * math.cos(t), 0, -.6 + .3 * math.sin(t)) for t in [2 * PI * i / 16 for i in range(16)]]
                tube(pts, .055, mat('#c44a1e', .35, coat=.5), closed=True)
        cyl(.05, .12, m=chrome(), rot=(D(90), 0, 0))


@card('work', 'Toolbox', 'Verktygslåda', rot=20)
def toolbox():
    r = mat('#b8241e', .3, coat=.6)
    box((1.7, .72, .6), (0, 0, .3), r, bevel=.03)
    box((1.74, .76, .06), (0, 0, .6), r, bevel=.02)
    slab([(-.36, 0), (.36, 0), (.18, .24), (-.18, .24)], 1.68, (0, 0, .62), r, rot=(0, 0, D(90)), bevel=.02)
    tube([(-.42, 0, .84), (-.4, 0, 1.08), (.4, 0, 1.08), (.42, 0, .84)], .035, chrome())
    cyl(.05, .6, (0, 0, 1.08), rubber(), rot=(0, D(90), 0))
    for s in (-1, 1):
        box((.14, .04, .24), (s * .5, -.385, .58), chrome(), bevel=.015)
    slab(rrect(.5, .16, .02), .01, (0, -.365, .3), mat('#f0ece0', .4), bevel=0)
    with group('wrench', (.35, -.75, .06), (D(90), D(74), 0)):
        box((.11, .05, .8), m=chrome(), bevel=.02)
        for s in (-1, 1):
            torus(.11, .04, (0, 0, s * .46), chrome(), rot=(D(90), D(40 if s > 0 else 220), 0), arc=4.6)


@card('work', 'Tape measure', 'Måttband')
def tapemeasure():
    k, y = dark(), mat('#e8b414', .35, coat=.4)
    slab(rrect(1.05, 1.05, .28), .5, (-.25, 0, .55), y, bevel=.06)
    slab(rrect(.95, .95, .25), .52, (-.25, 0, .55), k, bevel=.03) if False else None
    cyl(.34, .54, (-.25, 0, .58), k, rot=(D(90), 0, 0))
    cyl(.27, .56, (-.25, 0, .58), mat('#f0f0ec', .4), rot=(D(90), 0, 0))
    text('5 m', .2, (-.25, -.285, .58), mat('#17181c'), .002)
    box((1.25, .3, .012), (.88, 0, .09), mat('#f8d84a', .4), bevel=0)
    for i in range(24):
        box((.008, .1 if i % 5 else .2, .003), (.3 + i * .05, -.09 if i % 5 else -.05, .098), mat('#17181c'), bevel=0)
    box((.03, .3, .12), (1.5, 0, .05), steel(), bevel=.006)
    box((.18, .2, .08), (.05, 0, 1.1), k, bevel=.03)


# ============================= tech =================================================================

def screen_ui(w, h, z=0, seed=1, m='#1d2a44'):
    """A desktop picture with a window, drawn on the XZ plane facing -Y."""
    slab(rrect(w, h, .015), .006, m=mat(m, .2, coat=.8, emit=.5), bevel=0)
    for i, c in enumerate(('#2f5a8a', '#3f7aa8', '#58a0b8')):
        slab([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -h / 2 + h * (.34 - i * .1)), (0, -h / 2 + h * (.2 - i * .02 + .1 * (i % 2))), (-w / 2, -h / 2 + h * (.42 - i * .12))], .002, (0, -.004 - i * .001, 0), mat(c, .3, emit=.5), bevel=0)
    slab(rrect(w * .56, h * .56, .012), .002, (-w * .1, -.009, h * .06), mat('#f4f6f8', .3, emit=.8), bevel=0)
    for i in range(6):
        box((w * [.42, .3, .38, .2, .4, .26][i], .001, h * .025), (-w * .1 - w * .25 + w * [.21, .15, .19, .1, .2, .13][i], -.011, h * (.24 - i * .075)), mat(['#3a4a6a', '#a8b4c4', '#a8b4c4', '#d8821e', '#a8b4c4', '#a8b4c4'][i], emit=.4), bevel=0)


@card('tech', 'Laptop', 'Bärbar dator', rot=-18, tilt=8)
def laptop():
    al = mat('#b8bdc6', .3, .9)
    box((1.9, 1.3, .07), (0, 0, .035), al, bevel=.025)
    for r in range(5):
        for c in range(14):
            box((.108, .1, .015), (-.79 + c * .1215, .42 - r * .125, .078), dark(), bevel=.01, seg=1)
    box((.62, .36, .004), (0, -.42, .073), mat('#a4a9b2', .25, .8), bevel=.001)
    with group('lid', (0, .66, .07), (D(-18), 0, 0)):
        box((1.9, .045, 1.25), (0, 0, .63), al, bevel=.02)
        box((1.84, .01, 1.18), (0, -.022, .63), mat('#0c0d10', .1, coat=1), bevel=0)
        with group('ui', (0, -.03, .65)):
            screen_ui(1.74, 1.05)


@card('tech', 'Smartphone', 'Smartphone')
def smartphone():
    with group('p', (0, 0, 1.0), (D(-8), D(10), D(-14))):
        slab(rrect(.98, 1.98, .15), .1, m=mat('#3a3f4a', .2, .9), bevel=.035)
        slab(rrect(.94, 1.94, .14), .02, (0, -.045, 0), mat('#08090c', .05, coat=1), bevel=.006)
        slab(rrect(.88, 1.88, .12), .004, (0, -.057, 0), mat('#2a3f7a', .15, emit=.6), bevel=0)
        ball((.4, .002, .4), (.05, -.06, .3), mat('#d8628a', .3, emit=.6), seg=48)
        ball((.26, .002, .26), (-.12, -.0615, .1), mat('#f0a860', .3, emit=.6), seg=48)
        text('10:42', .26, (0, -.064, .55), mat('#ffffff', emit=1.5), .001)
        for i in range(12):
            c = ['#3fa86a', '#e8b030', '#d8483a', '#3f8ad8', '#8a5ac8', '#f0f0f0'][(i * 5) % 6]
            slab(rrect(.15, .15, .04), .004, (-.3 + (i % 4) * .2, -.066, -.3 - (i // 4) * .22), mat(c, .3, emit=.6), bevel=0)
        ball((.03, .004, .03), (0, -.062, .86), ink())
        box((.02, .05, .2), (.5, 0, .4), steel(), bevel=.008)


@card('tech', 'Desktop computer', 'Stationär dator', rot=-14)
def desktop():
    k = mat('#1d1f24', .3, coat=.4)
    slab(rrect(1.6, .98, .03), .07, (-.2, .1, .98), k, bevel=.015)
    with group('ui', (-.2, .058, .99)):
        screen_ui(1.52, .88)
    box((.14, .06, .45), (-.2, .16, .35), k, bevel=.02)
    box((.6, .4, .03), (-.2, .1, .015), k, bevel=.012)
    box((.42, .95, 1.05), (.95, .15, .525), k, bevel=.03)
    for i in range(3):
        torus(.13, .014, (.95, -.33, .2 + i * .32), mat(['#2fd0ff', '#8a5aff', '#ff4a9a'][i], emit=3), rot=(D(90), 0, 0))
        for q in range(7):
            a = q * .9
            tube([(.95, -.325, .2 + i * .32), (.95 + .12 * math.cos(a), -.325, .2 + i * .32 + .12 * math.sin(a))], .012, dark(), smooth=False, seg=6)
    box((1.2, .4, .045), (-.25, -.6, .025), k, bevel=.015)
    for r in range(4):
        for c in range(13):
            box((.074, .074, .02), (-.77 + c * .087, -.47 - r * .088, .055), mat('#3a3d45', .5), bevel=.01, seg=1)
    ball((.09, .14, .06), (.6, -.6, .04), k)


@card('tech', 'Computer mouse', 'Datormus', rot=-28)
def mouse():
    slab(rrect(1.9, 1.6, .15), .04, (0, 0, .0), mat('#23405a', .9, sheen=.4), rot=(D(-90), 0, 0), bevel=.01)
    loft([(-.72, .14, .05, .2, 2.6), (-.55, .34, .04, .38, 2.8), (-.1, .42, .04, .58, 2.8), (.35, .42, .04, .55, 2.8), (.62, .3, .05, .34, 2.6), (.72, .12, .06, .2, 2.6)], mat('#eceef0', .22, coat=.6))
    b = bpy.context.scene.objects[-1]
    pts = [surf(b, 0, y, front=5, d=(0, 0, -1)) for y in ()]
    line = []
    bvh = BVHTree.FromObject(b, bpy.context.evaluated_depsgraph_get())
    for i in range(9):
        y = -.7 + i * .075
        h = bvh.ray_cast(Vector((0, y, 3)), Vector((0, 0, -1)))[0]
        line.append(h + Vector((0, 0, .001)))
    tube(line, .009, mat('#5a6068'), sub=2)
    cyl(.09, .06, (0, -.42, .42), rubber(), rot=(0, D(90), 0), bevel=.015)
    across = []
    for i in range(13):
        x = -.4 + i * .0667
        h = bvh.ray_cast(Vector((x, -.08, 3)), Vector((0, 0, -1)))[0]
        if h:
            across.append(h)
    tube(across, .008, mat('#5a6068'), sub=2)


@card('tech', 'Digital camera', 'Kamera', rot=-20)
def camera_():
    k = mat('#1c1d21', .55, bump=.5, bscale=60)
    box((1.6, .5, .95), (0, 0, .5), k, bevel=.08)
    box((1.62, .5, .2), (0, 0, .98), mat('#b8bdc6', .25, .9), bevel=.05)
    slab([(-.3, 0), (.3, 0), (.2, .26), (-.2, .26)], .44, (0, 0, 1.06), mat('#b8bdc6', .25, .9), bevel=.04)
    for r, l, m in ((.46, .2, steel()), (.43, .5, dark()), (.4, .72, dark())):
        cyl(r, l, (.05, -.25 - l / 2, .52), m, rot=(D(90), 0, 0), bevel=.02)
    for i in range(24):
        a = i * PI / 12
        box((.03, .16, .02), (.05 + .435 * math.cos(a), -.58, .52 + .435 * math.sin(a)), rubber(), rot=(0, -a, 0), bevel=0)
    ball((.31, .08, .31), (.05, -.94, .52), mat('#2a2f6a', .02, coat=1, metal=.6))
    ball((.2, .05, .2), (.0, -.985, .56), mat('#7a4a9a', .02, coat=1, metal=.6, alpha=.6))
    torus(.36, .03, (.05, -.97, .52), dark(), rot=(D(90), 0, 0))
    cyl(.1, .1, (.55, 0, 1.12), steel())
    cyl(.15, .1, (-.55, 0, 1.12), dark())
    slab(rrect(.2, .14, .02), .02, (0, -.23, 1.2), mat('#17181c', .1, coat=1), bevel=.005)
    tube([(-.8, 0, .95), (-1.05, .1, .6), (-.9, .2, .05), (-.4, -.65, .03)], .035, leather('#5a3420'), flat=.3)


@card('tech', 'Game controller', 'Spelkontroll', tilt=40)
def gamepad():
    m = mat('#e8eaee', .3, coat=.4)
    blob([((0, .1, .2), (.6, .32, .17)), ((-.55, .05, .2), (.32, .36, .19)), ((.55, .05, .2), (.32, .36, .19)), ((-.72, -.35, .16), (.2, .36, .16), (0, 0, D(-16))), ((.72, -.35, .16), (.2, .36, .16), (0, 0, D(16)))], m, voxel=.035, smooth=10)
    k = dark()
    for x, y in ((-.55, .14), (.26, -.12)):
        cyl(.15, .05, (x, y, .38), k)
        cyl(.05, .1, (x, y, .42), k)
        lathe([(0, 0), (.11, .01), (.125, .04), (.1, .05), (0, .035)], (x, y, .46), rubber())
    for a in (0, 90):
        box((.28, .09, .06), (-.26, -.12, .38), k, rot=(0, 0, D(a)), bevel=.02)
    for i, c in enumerate(('#3fa86a', '#c8382e', '#e8b030', '#2f6ab8')):
        a = D(-90 + i * 90)
        cyl(.065, .06, (.55 + .13 * math.cos(a), .14 + .13 * math.sin(a), .39), mat(c, .12, coat=1), bevel=.02)
    for x in (-.12, .12):
        cyl(.035, .04, (x, .16, .385), k)
    ball((.08, .08, .02), (0, .3, .355), mat('#2fb0ff', emit=1.2))
    for s in (-1, 1):
        box((.36, .1, .12), (s * .55, .42, .22), k, bevel=.04)


@card('tech', 'Smartwatch', 'Smartklocka')
def smartwatch():
    with group('w', (0, 0, 1.0), (D(-8), D(-10), D(12))):
        r = mat('#23405a', .7)
        for s in (-1, 1):
            slab([(-.3, 0), (.3, 0), (.24, s * .3), (.23, s * .78), (0, s * .86), (-.23, s * .78), (-.24, s * .3)], .08, (0, .03, s * .4), r, bevel=.025)
        slab(rrect(.92, 1.04, .24), .2, m=mat('#3a3d45', .2, .9), bevel=.06)
        slab(rrect(.84, .96, .21), .02, (0, -.1, 0), mat('#050608', .04, coat=1), bevel=.008)
        for i, (c, q) in enumerate((('#ff3a5a', .82), ('#9aff3a', .62), ('#2fd0ff', .74))):
            torus(.27 - i * .062, .022, (0, -.113, .1), mat(c, emit=1.8), rot=(D(90), D(-90), 0), arc=2 * PI * q, seg=60)
        text('8 214', .13, (0, -.114, -.33), mat('#fff', emit=1.5), .001)
        cyl(.07, .06, (.48, 0, .18), steel(), rot=(0, D(90), 0))


@card('tech', 'Rotary telephone', 'Snurrtelefon', rot=-10)
def rotaryphone():
    r = mat('#17181c', .1, coat=1)
    loft([(-.7, .72, 0, .16, 5), (-.5, .7, 0, .36, 5), (0, .56, 0, .72, 4), (.3, .5, 0, .78, 4), (.52, .52, 0, .5, 5), (.6, .5, .02, .3, 5)], r)
    with group('dial', (0, -.36, .53), (D(-52) + PI / 2 - D(8), 0, 0)):
        cyl(.36, .05, m=chrome(), rot=(D(0), 0, 0))
        cyl(.31, .07, m=mat('#f4f0e4', .3, coat=.6))
        cyl(.13, .1, m=mat('#c8a040', .3, 1))
        for i in range(10):
            a = D(60 + i * 30)
            cyl(.052, .08, (.22 * math.cos(a), .22 * math.sin(a), 0), dark(), bevel=.004)
            text(str((i + 1) % 10), .055, (.22 * math.cos(a), .22 * math.sin(a), .042), mat('#fff'), .001, rot=(0, 0, 0))
    for s in (-1, 1):
        box((.1, .24, .22), (s * .32, .26, .84), r, bevel=.04)
        ball((.21, .24, .14), (s * .68, .26, .92), r)
    tube([(-.68, .26, 1.0), (-.4, .26, 1.12), (.4, .26, 1.12), (.68, .26, 1.0)], .095, r)
    pts = [(-.72 - .25 * math.sin(i / 60 * PI) + .035 * math.cos(i * 1.1), .1 - i * .006 + .0, .85 - .8 * (i / 60) + .035 * math.sin(i * 1.1)) for i in range(61)]
    tube(pts, .014, dark(), sub=3, seg=6)


@card('tech', 'Printer', 'Skrivare', rot=-24)
def printer():
    w, k = mat('#e4e6ea', .35, coat=.3), dark()
    box((1.5, 1.05, .62), (0, 0, .4), w, bevel=.07)
    box((1.3, .8, .06), (0, .05, .73), k, bevel=.025)
    box((1.15, .5, .14), (0, -.35, .3), k, bevel=.02)
    box((1.05, .55, .02), (0, -.72, .2), k, bevel=.005)
    for i in range(3):
        box((.84, .7, .006), (.01 * i, -.68 - i * .02, .23 + i * .01), mat('#ffffff', .7), rot=(0, 0, .02 * i), bevel=0)
    slab([(-.36, -.26), (.36, -.26), (.36, .1), (.05, .02), (-.12, .18), (-.36, 0)], .002, (.02, -.75, .258), mat('#3f8ab8', .6), rot=(D(-90), 0, 0), bevel=0)
    box((.9, .03, .6), (0, .42, .95), w, rot=(D(-20), 0, 0), bevel=.01)
    box((.84, .01, .72), (0, .39, 1.02), mat('#ffffff', .7), rot=(D(-20), 0, 0), bevel=0)
    slab(rrect(.34, .18, .02), .02, (.42, -.525, .56), mat('#17305a', .1, coat=1, emit=.5), bevel=.004)
    for i in range(3):
        cyl(.035, .02, (-.5 + i * .12, -.53, .56), mat(['#3fd07a', '#fff', '#fff'][i], .3, emit=.4), rot=(D(90), 0, 0))


@card('tech', 'Wireless router', 'Router', rot=-16)
def router():
    k = mat('#23252b', .35, coat=.4)
    box((1.6, .9, .22), (0, 0, .15), k, bevel=.08)
    for i in range(12):
        box((.05, .5, .01), (-.55 + i * .1, .08, .262), mat('#101114'), bevel=0)
    for i in range(5):
        ball((.022, .01, .022), (-.3 + i * .15, -.452, .17), mat(['#3fd07a', '#3fd07a', '#3fd07a', '#2fb0ff', '#f0a020'][i], emit=3), seg=10)
    for i, (x, a) in enumerate(((-.68, -10), (-.23, -3), (.23, 3), (.68, 10))):
        with group('ant', (x, .46, .2), (0, D(a), 0)):
            cyl(.045, .1, (0, 0, .03), k)
            box((.085, .05, 1.05), (0, 0, .58), k, bevel=.022)
    for i in range(3):
        torus(.28 + i * .2, .02, (0, .3, 1.35), mat('#2fb0ff', .4, emit=.9, alpha=.75 - i * .15), rot=(D(90), D(-45), 0), arc=PI / 2)
    ball(.05, (0, .3, 1.4), mat('#2fb0ff', emit=1))


@card('tech', 'Tablet', 'Surfplatta', rot=-10)
def tablet():
    with group('t', (0, .05, .98), (D(-16), 0, 0)):
        slab(rrect(1.45, 1.95, .12), .07, m=mat('#b8bdc6', .25, .9), bevel=.025)
        slab(rrect(1.4, 1.9, .1), .02, (0, -.03, 0), mat('#08090c', .05, coat=1), bevel=.005)
        slab(rrect(1.24, 1.7, .03), .003, (0, -.042, 0), mat('#f6f4ee', .3, emit=.7), bevel=0)
        text('MORGONNYTT', .14, (0, -.046, .7), mat('#17181c'), .001)
        for i, (x, z, w, h, c) in enumerate(((-.18, .33, .75, .5, '#5a8aa8'), (.42, .43, .28, .3, '#d8a050'))):
            slab(rrect(w, h, .02), .002, (x, -.046, z), mat(c, .5, emit=.5), bevel=0)
        slab([(-.36, 0), (.36, 0), (.2, .22), (.02, .08), (-.16, .3)], .002, (-.18, -.049, .09), mat('#3a5a4a', .5, emit=.4), bevel=0)
        for i in range(12):
            box((.5 - .1 * (i % 3), .001, .02), (-.3 - .05 * (i % 3) + (.62 if i > 5 else 0), -.046, -.08 - (i % 6) * .1), mat('#8a8f98'), bevel=0)
    cyl(.035, 1.5, (.95, -.05, .75), mat('#f4f4f2', .3, coat=.5), rot=(D(-14), D(8), 0))
    cone(.035, .12, (.845, .135, .02), mat('#c8c8c4', .4), rot=(D(166), D(8), 0))


@card('tech', 'Microchip', 'Mikrochip', tilt=34, rot=28)
def microchip():
    box((1.75, 1.75, .06), (0, 0, .03), mat('#145a3a', .3, coat=.6), bevel=.01)
    g = gold()
    for s in range(4):
        with group('side', rot=(0, 0, D(90 * s))):
            for i in range(12):
                x = -.44 + i * .08
                tube([(x, -.5, .17), (x, -.57, .16), (x, -.6, .075), (x, -.66, .07)], .016, chrome(), smooth=False, seg=8)
                box((.014, .18 + .05 * (i % 3), .004), (x, -.76, .063), g, bevel=0)
            for x, c in ((-.7, '#c89a5a'), (.7, '#23252b')):
                box((.09, .16, .06), (x, -.62, .09), mat(c, .4), bevel=.01)
                box((.094, .04, .062), (x, -.56, .09), chrome(), bevel=.008)
    box((1.0, 1.0, .16), (0, 0, .17), mat('#1c1d21', .5), bevel=.02)
    box((.62, .62, .03), (0, 0, .26), mat('#b8bdc6', .2, 1), bevel=.01)
    text('NM-512K', .12, (0, .05, .277), mat('#3a3d45'), .001, rot=(0, 0, 0))
    text('FORGET', .08, (0, -.1, .277), mat('#3a3d45'), .001, rot=(0, 0, 0))
    ball((.035, .035, .01), (-.4, .4, .25), mat('#5a5d65'))
