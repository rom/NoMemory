"""The seven places the game is played in. Every scene is a full 360 degree set:
render() makes the wide 2D background and an equirectangular panorama that
surrounds the table in the 3D view."""
import sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from cards import *  # noqa: F403

SCENES = {}
W = 6.0  # half room width


def scene(cam=(0, -5.4, 2.5), target=(0, 3, 1.9), lens=21):
    def deco(fn):
        SCENES[fn.__name__] = dict(fn=fn, cam=cam, target=target, lens=lens)
        return fn
    return deco


def put(cid, loc, size=1.0, rot=0, tilt=0):
    """Places a card model as a prop, standing on loc."""
    c = CARDS[cid]
    with group('at', loc, (0, 0, D(rot))):
        with group('m', rot=(D(tilt), 0, D(c['rot']))) as m:
            c['fn']()
        # fit in the parent's space
        p = m.parent
        m.parent = None
        fit(m, size)
        m.parent = p


def room(floor, wall, ceil='#ffffff', h=4.6, skirting='#ffffff', windows=(), sky='#bfe4ff', glow=5, outside=None):
    box((2 * W, 2 * W, .1), (0, 0, -.05), floor, bevel=0)
    box((2 * W, 2 * W, .1), (0, 0, h + .05), mat(ceil, .9, coat=0) if isinstance(ceil, str) else ceil, bevel=0)
    for i, (x, y, r) in enumerate(((0, W, 0), (W, 0, 90), (0, -W, 180), (-W, 0, 270))):
        r = -r
        with group('wall', (x, y, 0), (0, 0, D(r))):
            holes = [w for w in windows if w[0] == i]
            xs = [-W]
            for _, cx, cz, ww, wh in sorted(holes, key=lambda q: q[1]):
                xs += [cx - ww / 2, cx + ww / 2]
                box((ww, .2, cz - wh / 2), (cx, .1, (cz - wh / 2) / 2), wall, bevel=0)
                box((ww, .2, h - cz - wh / 2), (cx, .1, (h + cz + wh / 2) / 2), wall, bevel=0)
                fr = mat(skirting, .35, coat=.4)
                for s in (-1, 1):
                    box((.12, .3, wh + .24), (cx + s * (ww / 2), .06, cz), fr, bevel=.03)
                    box((ww + .24, .3, .12), (cx, .06, cz + s * wh / 2), fr, bevel=.03)
                box((.06, .1, wh), (cx, .1, cz), fr, bevel=.01)
                box((ww, .1, .06), (cx, .1, cz + wh * .12), fr, bevel=.01)
                box((ww + .4, .45, .08), (cx, -.1, cz - wh / 2 - .06), fr, bevel=.03)
                if outside:
                    outside(cx, cz, ww, wh)
                else:
                    box((ww * 3, .02, wh * 3), (cx, 2.5, cz), mat(sky, emit=1.4), bevel=0)
                    box((ww * 3, .3, wh * .8), (cx, 2.2, cz - wh * .75), mat('#7cc05a', .9, emit=.35), bevel=.1)
                    for k in range(4):
                        ball((.5, .3, .45), (cx - ww * .6 + k * ww * .4, 2.0, cz - wh * .4), mat('#5cae3e', .9, emit=.2))
                a = area((x, y, cz), (0, 0, 1), 0, 1)
                a.data.energy = glow * ww * wh * 10
                a.data.size = min(ww, wh)
                a.parent = None
                d = Vector((-x, -y, 0)).normalized()
                q = Matrix.Rotation(D(r), 3, 'Z') @ Vector((cx, 0, 0))
                a.location = Vector((x, y, cz)) + q + d * .25
                a.rotation_euler = (d + Vector((0, 0, -.35))).to_track_quat('-Z', 'Y').to_euler()
                a.visible_camera = False
            xs.append(W)
            for a0, b0 in zip(xs[::2], xs[1::2]):
                if b0 - a0 > .01:
                    box((b0 - a0, .2, h), ((a0 + b0) / 2, .1, h / 2), wall, bevel=0)
            box((2 * W, .06, .22), (0, -.02, .11), mat(skirting, .4, coat=.3), bevel=.02)
            box((2 * W, .1, .1), (0, -.04, h - .05), mat(skirting, .4, coat=.3), bevel=.04)


def painting(x, z, w, h, art, wall=0, frame='#c98a3a'):
    r = [0, 90, 180, 270][wall]
    o = [(x, W - .04), (W - .04, -x), (-x, -W + .04), (-W + .04, x)][wall]
    with group('art', (o[0], o[1], z), (0, 0, D(-r))):
        slab(rrect(w + .16, h + .16, .03), .06, m=mat(frame, .25, metal=.7) if frame else None, bevel=.02)
        slab(rrect(w, h, .01), .02, (0, -.04, 0), mat('#fff8ea', .8), bevel=0)
        with group('in', (0, -.06, 0)):
            art()


def shelf(loc, w, h, rows, m, rot=0, depth=.4):
    with group('shelf', loc, (0, 0, D(rot))):
        for s in (-1, 1):
            box((.06, depth, h), (s * w / 2, 0, h / 2), m, bevel=.015)
        box((w, .03, h), (0, depth / 2 - .01, h / 2), m, bevel=0)
        for i in range(rows + 1):
            box((w + .06, depth, .06), (0, 0, .03 + (h - .06) * i / rows), m, bevel=.015)


def books(x0, x1, y, z, h=.42, seed=1):
    random.seed(seed)
    x = x0
    while x < x1:
        w = .045 + random.random() * .07
        hh = h * (.65 + random.random() * .35)
        box((w, .26, hh), (x + w / 2, y, z + hh / 2), mat(random.choice(['#c0392b', '#2f6fb0', '#3f8f5a', '#e0a030', '#7a4a9a', '#d8cbb0', '#23405a', '#e07a5a']), .6), rot=(0, D(random.choice([0, 0, 0, 0, 7])), 0), bevel=.008, seg=1)
        x += w + .008


def bunting(a, b, n=12, drop=.35, cols=('#e23b4e', '#ffcc33', '#3f8fe8', '#5cc04a', '#ff8ab0')):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, 0, drop * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    tube(pts, .012, mat('#ffffff', .7), sub=2, seg=6)
    ang = math.atan2((b - a).y, (b - a).x)
    for i in range(n):
        q = (pts[i] + pts[i + 1]) / 2
        slab([(-.15, 0), (.15, 0), (0, -.32)], .015, q, mat(cols[i % len(cols)], .7, sheen=.3), rot=(0, 0, ang), bevel=0)


def stool(loc, seat, leg, h=.75, r=.32, back=False, rot=0):
    with group('stool', loc, (0, 0, D(rot))):
        cyl(r, .12, (0, 0, h), seat, bevel=.05)
        for i in range(4):
            a = i * PI / 2 + .78
            tube([(r * .6 * math.cos(a), r * .6 * math.sin(a), h - .05), (r * .95 * math.cos(a), r * .95 * math.sin(a), 0)], .035, leg, smooth=False, seg=10)
        torus(r * .8, .018, (0, 0, h * .35), leg, seg=24)
        if back:
            tube([(-r * .8, r * .5, h), (-r * .85, r * .9, h + .55), (0, r * 1.05, h + .72), (r * .85, r * .9, h + .55), (r * .8, r * .5, h)], .04, leg)
            slab(rrect(r * 1.2, .26, .08), .04, (0, r * .98, h + .48), seat, bevel=.015)


def table(loc, top, leg, r=.75, h=.95):
    with group('table', loc):
        cyl(r, .07, (0, 0, h), top, bevel=.025)
        cyl(.06, h, (0, 0, h / 2), leg)
        cyl(r * .5, .05, (0, 0, .03), leg)


def sofa(loc, m, w=2.6, rot=0, cushions=('#ffcc33', '#38c4d8')):
    with group('sofa', loc, (0, 0, D(rot))):
        box((w, 1.1, .45), (0, 0, .45), m, bevel=.14)
        for i in range(2):
            box((w / 2 - .18, .95, .26), ((i - .5) * (w / 2 - .14), -.1, .76), m, bevel=.11)
        box((w, .34, 1.0), (0, .48, 1.0), m, rot=(D(-8), 0, 0), bevel=.15)
        for s in (-1, 1):
            box((.34, 1.15, .82), (s * w / 2, 0, .66), m, bevel=.16)
            for y in (-.4, .4):
                cone(.07, .24, (s * (w / 2 - .1), y, .12), wood(), rot=(D(180), 0, 0), tip=.04)
        for i, c in enumerate(cushions):
            box((.55, .18, .55), ((i * 2 - 1) * w * .32, .16, 1.12), mat(c, .85, sheen=.7), rot=(D(-16), D((i * 2 - 1) * 14), 0), bevel=.09)


def pendant(x, y, z, c, h=4.6, r=.38, power=60, warm='#ffd9a0'):
    tube([(x, y, h), (x, y, z + .3)], .014, ink(), smooth=False, seg=8)
    lathe([(.05, .32), (.12, .3), (r * .8, .12), (r, 0)], (x, y, z), mat(c, .2, coat=.9), solid=.02)
    ball(.1, (x, y, z + .04), mat(warm, emit=14))
    point((x, y, z - .12), power, .15, warm)


def tree(loc, h=3.2, c='#4fae3e', fruit=None, seed=1):
    random.seed(seed)
    with group('tree', loc):
        tube([(0, 0, 0), (.05, 0, h * .3), (-.04, 0, h * .6)], [.24, .16, .13], mat('#7a5232', .8, bump=.8, bscale=8))
        for i in range(9):
            a, r = i * 2.4, .75 * (i % 3) / 2
            q = (r * math.cos(a), r * math.sin(a), h * (.68 + .09 * (i % 4)))
            o = displace(ball(.62 + random.random() * .22, q, mat([c, '#6cc04e', '#3f9434'][i % 3], .8, sss=.1), seg=48), .35, .22)
        if fruit:
            for i in range(14):
                a = i * 2.4
                ball(.09, (1.15 * math.cos(a), 1.15 * math.sin(a), h * (.62 + .03 * i)), mat(fruit, .15, coat=1))


def grass(n, area_, seed=3, c=('#5cb83e', '#7ccf4a', '#4aa034'), avoid=1.2, k=1):
    random.seed(seed)
    bm = bmesh.new()
    for i in range(n):
        x, y = (random.random() * 2 - 1) * area_, (random.random() * 2 - 1) * area_
        h = (.09 + random.random() * .12) * k
        a, w = random.random() * 6.28, .012 * k
        dx, dy = math.cos(a), math.sin(a)
        b = random.random() * .08 * k
        v = [bm.verts.new((x - dx * w, y - dy * w, 0)), bm.verts.new((x + dx * w, y + dy * w, 0)), bm.verts.new((x + dy * b, y - dx * b, h))]
        f = bm.faces.new(v)
        f.material_index = random.randrange(len(c))
    me = bpy.data.meshes.new('grass')
    bm.to_mesh(me)
    bm.free()
    for q in c:
        me.materials.append(mat(q, .7, sss=.1))
    o = bpy.data.objects.new('grass', me)
    bpy.context.scene.collection.objects.link(o)
    return o


def flower(loc, c, h=.45, r=.1):
    x, y, z = loc
    tube([(x, y, z), (x + .02, y, z + h)], .012, mat('#5cae3e'), smooth=False, seg=6)
    for i in range(6):
        a = i * 1.047
        ball((r * .55, r * .3, r * .4), (x + r * .6 * math.cos(a), y + r * .6 * math.sin(a), z + h), mat(c, .5, sss=.2), rot=(0, 0, a), seg=10)
    ball(r * .32, (x, y, z + h + .015), mat('#ffb01e'), seg=10)


def cloud(loc, s=1, seed=1):
    random.seed(seed)
    with group('cloud', loc, scale=s):
        for i in range(8):
            ball((.7 + random.random() * .5, .5, .4 + random.random() * .3), (-1.7 + i * .5, random.random() * .4, .25 * math.sin(i * .45)), mat('#ffffff', 1, coat=0, emit=.25), seg=20)


def sky(top, bottom, strength=1.0):
    world(top, bottom, strength)


# ====================================================================================================

@scene()
def kindergarten():
    room(mat('#ffd9a0', .35, coat=.5, pattern='checker', color2='#ffb8a0', pscale=1), mat('#fdf4e0', .8), windows=((0, -2.9, 2.5, 2.2, 1.9), (0, 2.9, 2.5, 2.2, 1.9), (3, 0, 2.5, 3, 1.9)), skirting='#5fc8e8')
    world('#eef4ff', strength=.34)
    # rainbow mural and sun
    for i, c in enumerate(('#e84a4a', '#ff9a3a', '#ffd83a', '#5cc85a', '#4aa0f0', '#a06ae0')):
        torus(1.35 - i * .14, .075, (0, W - .02, 1.75), mat(c, .5, coat=.4), rot=(D(90), 0, 0), arc=PI, scale=(1, 1, .5))
    for s in (-1, 1):
        for k in range(3):
            ball((.28, .06, .22), (s * (1.0 + (k - 1) * .24), W - .03, 1.72 + .08 * (k == 1)), mat('#ffffff', .7))
    # low cupboard with toys
    m = wood('#f0cf98', '#deb478', 2)
    shelf((0, W - .45, 0), 3.4, 1.35, 2, m, depth=.6)
    for i, (cid, x) in enumerate((('robot', -1.3), ('duck', -.5), ('spintop', .35), ('train', 1.2))):
        put(cid, (x, W - .5, 1.36), .62, i * 9 - 14)
    for i, c in enumerate(('#e84a4a', '#5cc85a', '#4aa0f0', '#ffd83a')):
        box((.7, .45, .5), (-1.22 + i * .82, W - .5, .32), mat(c, .5, coat=.3), bevel=.06)
        torus(.07, .02, (-1.22 + i * .82, W - .74, .36), mat('#fff'), rot=(D(90), 0, 0))
    put('teddy', (-4.6, 4.3, 0), 1.6, 28)
    put('blocks', (-3.1, 3.9, 0), .95, -10)
    put('ball_toy', (3.2, 3.7, 0), .8)
    put('jackbox', (4.4, 4.5, 0), 1.35, -24)
    put('rocket', (5.0, 2.8, .1), 1.7, -30)
    put('xylophone', (2.0, 2.9, 0), .9, 12)
    put('crayons', (-1.9, 3.3, 0), .6, 0)
    put('knithat', (-5.0, 2.4, 0), .7)
    # ball pit
    torus(1.1, .22, (-4.3, 1.0, .22), mat('#4aa0f0', .3, coat=.6))
    random.seed(4)
    for i in range(110):
        a, r = random.random() * 6.28, 1.0 * math.sqrt(random.random())
        ball(.12, (-4.3 + r * math.cos(a), 1.0 + r * math.sin(a), .2 + random.random() * .22), mat(random.choice(['#e84a4a', '#ffd83a', '#5cc85a', '#4aa0f0', '#ff8ab0']), .2, coat=.9), seg=18)
    bunting((-W, W - .4, 4.3), (0, W - .4, 4.3), 14)
    bunting((0, W - .4, 4.3), (W, W - .4, 4.3), 14)
    bunting((W - .3, W, 4.3), (W - .3, -W, 4.2), 24)
    bunting((-W + .3, W, 4.3), (-W + .3, -W, 4.2), 24)
    cols = ['#e84a4a', '#3f8fe8', '#5cc04a', '#ff9a3a', '#a05ad6', '#ff7fb2']
    for w in (1, 2):
        for i in range(6):
            def art(i=i):
                for k in range(3):
                    ball((.12 + .05 * k, .01, .1), (-.15 + .15 * k, 0, -.08 + .1 * ((i + k) % 3)), mat(cols[(i + k) % 6], .8))
                tube([(-.25, -.01, -.2), (0, -.01, -.14), (.25, -.01, -.22)], .02, mat(cols[(i + 3) % 6]))
            painting(-3.9 + i * 1.55, 2.7 + .2 * (i % 2), .8, .62, art, w, frame=cols[i])
    for i, c in enumerate(('#e84a4a', '#ffd83a', '#5cc85a', '#4aa0f0')):
        stool((-3.6 + i * 2.4, -4.4 + .3 * (i % 2), 0), mat(c, .4, coat=.6), wood('#f0cf98', '#deb478'), .6, .34, True, 180)
    shelf((5.6, -1.5, 0), 3, 1.5, 2, m, rot=-90, depth=.6)
    for i, cid in enumerate(('kite', 'octopus', 'pig', 'penguin')):
        put(cid, (5.45, -2.6 + i * .75, 1.5), .62, -90)
    for x, y in ((-2.2, 0), (2.2, 0), (0, 3)):
        cyl(.5, .12, (x, y, 4.52), mat('#ffffff', emit=2.2), bevel=.05)
        point((x, y, 4.0), 62, .5, '#fff6e8')


@scene(target=(0, 3, 1.8))
def club():
    room(mat('#15121f', .15, coat=1), mat('#1c1430', .6), '#0c0a14', skirting='#3a1f6a')
    world('#2a1a5a', strength=.12)
    random.seed(7)
    cols = ['#ff2fa0', '#2fd0ff', '#ffd22f', '#7a3fff', '#2fff9a']
    for i in range(-5, 6):
        for j in range(-5, 6):
            c = random.choice(cols)
            on = random.random() < .55
            box((.92, .92, .08), (i, j, .0), mat(c, .12, coat=1, emit=1.1 if on else .06), bevel=.03, seg=2)
    # DJ booth
    box((3.4, .9, 1.25), (0, 4.7, .62), mat('#17131f', .2, coat=.9), bevel=.06)
    for i in range(13):
        h = .2 + .75 * abs(math.sin(i * 1.3 + .4))
        box((.16, .04, h), (-1.5 + i * .25, 4.23, .15 + h / 2), mat(cols[i % 5], emit=4), bevel=.01, seg=1)
    for s in (-1, 1):
        cyl(.42, .1, (s * 1.05, 4.7, 1.3), mat('#2a2a34', .3, metal=.7))
        cyl(.38, .05, (s * 1.05, 4.7, 1.38), mat('#0f0f13', .15, coat=1))
        cyl(.13, .06, (s * 1.05, 4.7, 1.39), mat('#ff2fa0', .3, emit=.6))
        tube([(s * 1.05 + .5, 5.0, 1.45), (s * 1.05 + .45, 4.7, 1.45), (s * 1.05 + .25, 4.55, 1.43)], .02, chrome())
        # speaker stacks
        for z in (.75, 2.15):
            with group('sp', (s * 3.2, 5.0, z), (0, 0, s * D(-14))):
                box((1.35, 1.0, 1.36), m=mat('#121017', .5), bevel=.05)
                for q, r in ((-.24, .42), (.42, .17)):
                    torus(r, .045, (0, -.51, q), mat(cols[0 if z < 1 else 1], emit=2.4), rot=(D(90), 0, 0))
                    cyl(r * .95, .06, (0, -.5, q), mat('#23202c', .5), rot=(D(90), 0, 0))
                    ball((r * .38, .1, r * .38), (0, -.52, q), chrome())
    box((.6, .4, .1), (0, 4.65, 1.32), mat('#23202c', .3), bevel=.02)
    for i in range(8):
        ball(.025, (-.2 + (i % 4) * .13, 4.55 + (i // 4) * .15, 1.38), mat(cols[i % 5], emit=4), seg=10)
    put('headphones', (0, 5.0, 1.35), .5)
    # neon: the sign, arrows and tubes
    text('NO MEMORY', .72, (0, W - .12, 2.4), mat('#ff2fa0', emit=5), .03)
    tube([(-2.3, W - .1, 1.95), (2.3, W - .1, 1.95)], .03, mat('#2fd0ff', emit=6), smooth=False)
    tube([(-2.3, W - .1, 2.88), (2.3, W - .1, 2.88)], .03, mat('#2fd0ff', emit=6), smooth=False)
    for s in (-1, 1):
        for k in range(5):
            tube([(s * (W - .1), 5 - k * 2.2, .4), (s * (W - .1), 4.2 - k * 2.2, 2.2), (s * (W - .1), 5 - k * 2.2, 4)], .03, mat(cols[k % 5], emit=5), smooth=False)
    # disco ball and beams
    put('discoball', (0, 2.3, 3.2), 1.25)
    tube([(0, 2.3, 4.4), (0, 2.3, 4.7)], .02, chrome(), smooth=False)
    for i in range(10):
        a = i * .628 + .2
        p0 = Vector((0, 2.3, 3.75))
        p1 = p0 + Vector((math.cos(a) * 5.4, math.sin(a) * 3.6, -1.2 - 2.4 * ((i * 7) % 5) / 5))
        tube([p0, p1], [.015, .1], mat(cols[i % 5], .5, emit=.9, alpha=.08, coat=0), smooth=False)
    for i, (x, y, c) in enumerate(((-4, 3, '#ff2fa0'), (4, 3, '#2fd0ff'), (-3, -3, '#7a3fff'), (3, -3, '#ffb02f'), (0, 1, '#ff6ad0'))):
        spot((x, y, 4.4), (x * .3, y * .4 + 1, 0), 420, .9, c, .2)
        cyl(.14, .3, (x, y, 4.35), mat('#23202c', .4), rot=(.3, .3, 0))
    # bar on the right, sofas on the left, the back wall
    box((.8, 5, 1.2), (5.2, -.5, .6), mat('#2a1a4a', .2, coat=.9), bevel=.05)
    box((1.0, 5.2, .08), (5.15, -.5, 1.24), mat('#0f0d16', .08, coat=1), bevel=.03)
    tube([(4.78, -3, .1), (4.78, 2, .1)], .03, mat('#2fd0ff', emit=5), smooth=False)
    for i in range(12):
        c = cols[i % 5]
        lathe([(0, 0), (.09, 0), (.09, .32), (.035, .42), (.035, .55), (0, .55)], (5.7, -2.8 + i * .42, 1.9), mat(c, .05, coat=1, emit=.5), smooth_profile=False, seg=20)
    box((.4, 5.2, .05), (5.75, -.5, 1.88), mat('#ffffff', emit=.8), bevel=0)
    put('cocktail', (4.95, 1.2, 1.28), .5)
    put('cocktail', (4.95, -1.4, 1.28), .5, 40)
    for y in (-2.2, -.7, .9):
        stool((4.1, y, 0), mat('#ff2fa0', .3, coat=.8), chrome(), .85, .3)
    sofa((-5.0, .2, 0), mat('#7a1f8a', .7, sheen=1), 3.2, 90, ('#ff2fa0', '#2fd0ff'))
    sofa((-1.6, -5.1, 0), mat('#2a2f9a', .7, sheen=1), 3.4, 180, ('#ffd22f', '#ff2fa0'))
    put('boombox', (2.6, -5.0, .1), 1.6, 180)
    put('platformshoe', (-4.0, 3.2, .05), .9, 20)
    for s in (-1, 1):
        point((s * 2.5, 3.2, 1.2), 60, .5, '#ff5ac0' if s < 0 else '#4ac8ff')


@scene(cam=(0, -5.6, 2.3), target=(0, 3, 1.7))
def garden():
    sky('#4aa4f0', '#d8f0ff', 1.0)
    sun((D(48), D(14), D(-38)), 4.2)
    cyl(60, .1, (0, 0, -.05), mat('#6cb83e', .9, coat=0, pattern='noise', color2='#8ad04e', pscale=.6), bevel=0)
    grass(52000, 9, k=1.15)
    # white picket fence
    w = mat('#ffffff', .4, coat=.3)
    for side in range(4):
        with group('fence', rot=(0, 0, D(90 * side))):
            for i in range(35):
                x = -8.5 + i * .5
                slab([(-.09, 0), (.09, 0), (.09, .95), (0, 1.1), (-.09, .95)], .05, (x, 8.5, 0), w, bevel=.012, seg=1)
            for z in (.35, .75):
                box((17.2, .05, .09), (0, 8.56, z), w, bevel=.01)
    tree((-5.4, 5.6, 0), 4.4, fruit='#e2202c', seed=1)
    tree((5.8, 6.6, 0), 4.0, '#5cb84a', seed=2)
    tree((6.6, -4.6, 0), 4.2, fruit='#ffb02e', seed=3)
    tree((-6.4, -5.2, 0), 4.6, '#4a9c44', seed=4)
    put('cottage', (0.7, 13.5, -.05), 7.5, -6)
    # flower beds
    random.seed(9)
    for i in range(150):
        side = i % 4
        x, y = (random.random() * 2 - 1) * 7.8, 7.6 - random.random() * .9
        if side == 0 and abs(x - .7) < 1.0:
            continue
        a = D(90 * side)
        flower((x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), 0), random.choice(['#ff5a8a', '#ffd23a', '#ffffff', '#a05ad6', '#ff8a3a', '#5a8aff']), .35 + random.random() * .45, .13 + random.random() * .07)
    for i in range(8):
        cyl(.38, .06, (.7 + .14 * math.sin(i), 8.2 - i * .75, .02), mat('#c0b8a8', .85, bump=.4), rot=(0, 0, i), bevel=.025, seg=9)
    put('gnome', (-2.6, 4.2, 0), 1.45, 18)
    put('sunflower', (-3.9, 5.2, .1), 2.3, 8)
    put('sunflower', (-3.1, 6.0, .1), 2.0, -8)
    put('wheelbarrow', (3.6, 4.7, 0), 1.7, 6)
    put('wateringcan', (2.2, 3.4, 0), .8, 12)
    put('birdhouse', (4.9, 3.4, 0), 2.1, -12)
    put('mushroom', (-4.5, 2.6, 0), .8, 24)
    put('mushroom', (-4.0, 2.3, 0), .5, 4)
    put('pumpkin', (4.4, 1.4, 0), .9, -30)
    put('frog', (1.0, 4.4, 0), .6, -20)
    put('boots', (-1.4, 5.0, 0), .8, 14)
    put('ladybird', (-.6, 3.4, .05), .35, 30)
    put('snail', (.2, 3.0, .03), .4, 10)
    put('flipflops', (3, -3, .1), .8, 0, -40)
    put('gnome', (-3.6, -4.6, 0), 1.4, 150)
    put('parasol', (3.8, -5.0, 0), 3.4, 170)
    bunting((-5.4, 5.4, 3.0), (5.6, 6.2, 3.0), 22, .8)
    bunting((-6.2, -7, 3.2), (6.4, -7, 3.2), 22, .6)
    for i, (x, y, z, s) in enumerate(((-15, 34, 17, 4), (12, 38, 20, 5), (34, 16, 17, 4.5), (-34, 8, 16, 4.5), (-20, -30, 18, 5), (18, -32, 16, 4), (1, 46, 13, 3.4))):
        with group('c', (x, y, z), (0, 0, math.atan2(y, x) - PI / 2)):
            cloud((0, 0, 0), s, i)


@scene(target=(0, 3, 2.0))
def cafe():
    brick = mat('#b8593e', .85, pattern='bricks', color2='#d8b8a0', pscale=1.6, bump=.3, bscale=14)
    room(mat('#f3ead8', .25, coat=.7, pattern='checker', color2='#5a3a2a', pscale=1), mat('#f2dcc0', .85), '#fff6e8', skirting='#4a2f20', windows=((3, -.5, 2.3, 4.2, 2.6), (1, -2.6, 2.3, 2.6, 2.4)), glow=4)
    world('#ffe6c8', strength=.35)
    with group('brick', (0, W - .06, 2.3), (D(90), 0, 0)):
        box((2 * W, 4.6, .06), m=brick, bevel=0)
    dark = wood('#6a4028', '#4a2a18', 2)
    # counter with pastry display
    box((6.4, 1.0, 1.25), (0, 4.0, .62), dark, bevel=.05)
    for i in range(6):
        slab(rrect(.88, .85, .04), .04, (-2.65 + i * 1.06, 3.48, .62), mat('#2f7a6a', .4, coat=.4), bevel=.02)
    box((6.7, 1.2, .1), (0, 4.0, 1.3), mat('#f8f0e4', .12, coat=1, pattern='noise', color2='#d8c8b4', pscale=2), bevel=.04)
    box((2.6, .8, .7), (1.6, 3.95, 1.72), mat('#dff4ff', .02, alpha=.14, coat=1), bevel=.02)
    for s in (-1, 1):
        box((.04, .82, .74), (1.6 + s * 1.3, 3.95, 1.72), gold(), bevel=.01)
    box((2.66, .84, .04), (1.6, 3.95, 2.08), gold(), bevel=.01)
    for i, cid in enumerate(('semla', 'cupcake', 'doughnut', 'cinnamonbun')):
        put(cid, (.65 + i * .63, 3.9, 1.37), .5)
    # espresso machine
    with group('esp', (-1.4, 4.1, 1.35)):
        box((1.5, .8, .5), (0, 0, .75), chrome(), bevel=.12)
        box((1.5, .8, .12), (0, 0, .08), chrome(), bevel=.04)
        for s in (-1, 1):
            box((.12, .6, .6), (s * .66, .05, .35), mat('#e23b4e', .1, coat=1), bevel=.04)
            cyl(.09, .14, (s * .3, -.3, .46), chrome())
            tube([(s * .3, -.35, .42), (s * .3, -.72, .4)], .035, ink(), smooth=False)
            lathe([(0, 0), (.08, 0), (.1, .14), (.09, .14), (0, .03)], (s * .3, -.3, .15), mat('#fff', .15, coat=1), smooth_profile=False)
        for i in range(4):
            lathe([(0, 0), (.1, 0), (.13, .17), (.11, .17), (0, .03)], (-.5 + i * .33, 0, 1.0), mat(['#e23b4e', '#fff', '#2f7a6a', '#ffcc33'][i], .15, coat=1), smooth_profile=False)
        cyl(.1, .04, (0, -.41, .8), mat('#fff', .2), rot=(D(90), 0, 0))
    # blackboard and shelves
    slab(rrect(3.0, 1.35, .03), .08, (0, W - .14, 3.35), dark, bevel=.02)
    slab(rrect(2.8, 1.15, .02), .04, (0, W - .19, 3.35), mat('#23302c', .8, pattern='noise', color2='#2f3f3a', pscale=2), bevel=0)
    text('KAFFE', .42, (-.55, W - .22, 3.6), mat('#fff6e0', .9), .004)
    text('& BULLE', .24, (-.5, W - .22, 3.2), mat('#ffb8c8', .9), .004)
    text('glömde priset', .15, (-.5, W - .22, 2.95), mat('#b8e8d8', .9), .004)
    with group('cup', (.95, W - .23, 3.3)):
        tube([(-.28, 0, .1), (-.22, 0, -.2), (.16, 0, -.2), (.22, 0, .1), (-.28, 0, .1)], .015, mat('#fff6e0'), smooth=False)
        torus(.1, .013, (.27, 0, -.03), mat('#fff6e0'), rot=(D(90), 0, 0))
        for k in (-1, 0, 1):
            tube([(k * .12, 0, .18), (k * .12 + .05, 0, .28), (k * .12 - .03, 0, .4)], .012, mat('#fff6e0'))
    for s in (-1, 1):
        for z in (2.4, 3.2):
            box((2.3, .4, .07), (s * 3.6, W - .3, z), dark, bevel=.02)
            for i in range(6):
                x = s * 3.6 - .9 + i * .36
                if (i + int(z)) % 3 == 0:
                    lathe([(0, 0), (.12, 0), (.14, .3), (.1, .36), (0, .36)], (x, W - .3, z + .04), mat(['#e8dcc8', '#c98a4a', '#2f7a6a'][i % 3], .3, coat=.6), smooth_profile=False)
                else:
                    lathe([(0, 0), (.09, 0), (.13, .2), (.11, .2), (0, .03)], (x, W - .3, z + .04), mat(['#fff', '#ffcc33', '#e23b4e'][i % 3], .15, coat=1), smooth_profile=False)
    for x, c in ((-2.7, '#2f7a6a'), (2.7, '#ffb02e')):
        pendant(x, 3.4, 2.95, c, power=120)
    for x, y in ((-3.6, -1.5), (3.6, -2.2), (0, -5.75)):
        pendant(x, y, 2.8, '#2f7a6a', power=100)
    for x, y in ((-3.9, 1.6), (3.9, 1.2), (-3.6, -2.2), (3.7, -3), (-.2, -4.6)):
        table((x, y, 0), wood('#c98a4a', '#a56a30', 2), ink(), .72, 1.0)
        put('coffee', (x + .15, y - .2, 1.04), .42, 20)
        stool((x - .95, y + .15, 0), mat('#e23b4e', .5, sheen=.4), dark, .68, .32, True, 90)
        stool((x + .95, y - .1, 0), mat('#2f7a6a', .5, sheen=.4), dark, .68, .32, True, -90)
    put('teapot', (3.65, 1.4, 1.04), .5)
    put('shrimpsandwich', (-4.2, 1.5, 1.04), .5)
    put('plant', (-5.3, 4.8, 0), 1.9)
    put('plant', (5.3, 4.8, 0), 2.1, 60)
    put('cat', (5.2, 2.9, 0), .95, -24)
    for w in (2,):
        for i, cid in enumerate((0, 1, 2, 3)):
            painting(-3.6 + i * 2.4, 2.6, 1.2, .95, lambda i=i: [ball((.2, .02, .2), (0, 0, 0), mat(['#6a3a1a', '#e23b4e', '#2f7a6a', '#ffb02e'][i], .7)), torus(.32, .03, m=mat('#6a3a1a'), rot=(D(90), 0, 0))], w)


@scene(target=(0, 3, 1.8))
def livingroom():
    room(wood('#c08a52', '#a87240', 1.2), mat('#6aa8a0', .85, pattern='stripes', color2='#74b2aa', pscale=.8), '#fffaf0', windows=((0, -3.4, 2.5, 2.0, 2.0), (1, .6, 2.4, 2.6, 2.0)), glow=5)
    world('#ffeeda', strength=.38)
    # fireplace
    with group('fire', (0, W - .3, 0)):
        st = mat('#f4ece0', .5, coat=.2)
        box((2.6, .7, 1.7), (0, 0, .85), st, bevel=.05)
        box((3.0, .9, .14), (0, -.05, 1.76), st, bevel=.04)
        box((1.5, .4, 1.15), (0, -.24, .62), mat('#2a1c18', .95), bevel=.02)
        box((1.62, .06, .08), (0, -.4, 1.2), gold(), bevel=.02)
        for i in range(3):
            cyl(.09, 1.0, (0, -.4 - .0 * i, .14 + .15 * (i == 2)), mat('#6a4028', .9), rot=(D(90 if False else 0), D(90), D(i * 14 - 14)))
        for i, (x, h, c) in enumerate(((-.3, .5, '#ff7a1e'), (0, .75, '#ffa01e'), (.28, .55, '#ff7a1e'), (-.12, .45, '#ffe06a'), (.14, .4, '#ffe06a'))):
            lathe([(0, 0), (.16, .1), (.1, .3), (0, .6)], (x, -.42 - .04 * (i > 2), .2), mat(c, emit=5), scale=(1, 1, h * 1.6))
        point((0, -.9, .6), 120, .3, '#ff9a4a')
        for x, cid, s in ((-1.1, 'alarmclock', .5), (-.45, 'candlearch', .75), (.5, 'dalahorse', .5), (1.1, 'teapot', .45)):
            put(cid, (x, -.08, 1.84), s, 10)
    painting(0, 3.2, 1.7, 1.15, lambda: [ball((.7, .02, .3), (0, 0, -.3), mat('#5cae3e', .8)), ball((.24, .02, .24), (.35, 0, .22), mat('#ffd23a', .8)), ball((.4, .02, .2), (-.35, -.005, -.25), mat('#3f8f3a', .8)), box((.3, .02, .22), (-.05, -.02, -.1), mat('#c0392b'), bevel=0), slab([(-.2, 0), (.2, 0), (0, .16)], .02, (-.05, -.02, .01), mat('#4a3a3a'), bevel=0)])
    # sofa, armchair, tv, shelves
    sofa((-3.9, 3.2, 0), mat('#e0803a', .85, sheen=.8, bump=.2, bscale=60), 2.6, 34)
    put('armchair', (3.6, 3.5, 0), 1.9, -44)
    put('tv', (5.0, 1.6, 0), 1.7, -72)
    put('plant', (-5.3, 4.9, 0), 1.9)
    put('lavalamp', (2.2, 4.9, .75), .9)
    table((2.2, 4.9, 0), wood(), wood(), .4, .72)
    m = wood('#9a6236', '#7a4a26', 2)
    shelf((4.4, W - .25, 0), 2.4, 3.4, 5, m, depth=.45)
    for i in range(5):
        z = .08 + 3.34 * i / 5
        books(3.3, 3.3 + [1.5, 1.0, 2.1, .8, 1.9][i], W - .3, z, .5, i)
    put('viking' + 'helmet', (4.9, W - .35, 2.08), .48)
    put('boombox', (4.95, W - .4, .75), .75)
    put('lightbulb', (5.3, W - .35, 0.08), .4)
    with group('rug', (0, 1.2, .01)):
        for i, c in enumerate(('#c0392b', '#fff0d8', '#e0a030', '#23586a', '#fff0d8', '#c0392b')):
            cyl(3.1 - i * .5, .03 + i * .006, (0, 0, 0), mat(c, .95, sheen=.6), bevel=.01, seg=80)
    # floor lamp
    tube([(-2.2, 4.7, 0), (-2.2, 4.7, 2.3)], .035, gold(), smooth=False)
    cyl(.3, .05, (-2.2, 4.7, .03), gold())
    lathe([(.42, 0), (.26, .5)], (-2.2, 4.7, 2.1), mat('#ffe9c0', .8, emit=1.2), solid=.02, smooth_profile=False)
    point((-2.2, 4.7, 2.2), 110, .2, '#ffd9a0')
    put('sock', (-1.4, 2.6, .05), .5, 30)
    put('cat', (1.6, 3.7, .04), .85, -14)
    put('book', (-1.9, 3.5, .04), .7)
    # other walls
    for i, cid in enumerate(range(5)):
        def art(i=i):
            ball((.16, .02, .2), (0, 0, .04), mat(['#f0b08c', '#e0803a', '#8a9ab8', '#ffd23a', '#b88ad0'][i], .8))
            for s in (-1, 1):
                ball(.025, (s * .06, -.02, .08), ink(), seg=8)
            ball((.24, .02, .12), (0, 0, -.22), mat(['#3f6fb0', '#c0392b', '#23405a', '#5cae3e', '#7a4a2a'][i], .8))
        painting(-3.8 + i * 1.8, 2.6 + .3 * (i % 2), .75, .9, art, 2)
        painting(-3.8 + i * 1.8, 2.7 - .2 * (i % 2), .7, .85, art, 3)
    sofa((-1.5, -4.9, 0), mat('#4a7ab0', .85, sheen=.8), 3, 180)
    put('guitar', (2.6, -5.2, 0), 2.0, 180)
    put('plant', (4.8, -4.9, 0), 2.2, 90)
    shelf((-5.7, -1.0, 0), 3.2, 1.3, 2, m, rot=90)
    for i, cid in enumerate(('vinyl', 'key', 'lavalamp', 'saturn')):
        put(cid, (-5.65, -2.1 + i * .75, 1.3), .65, 90)
    for x, y in ((0, 0.5),):
        cyl(.55, .16, (x, y, 4.5), mat('#fff4e0', emit=2.5), bevel=.06)
        point((x, y, 4.0), 260, .6, '#fff0dc')


@scene(cam=(0, -5.6, 2.1), target=(0, 6, 1.9))
def beach():
    sky('#2f94ec', '#dff4ff', 1.05)
    sun((D(42), D(-18), D(24)), 4.2)
    s = box((60, 26, .4), (0, -6, -.22), mat('#f5d99c', .95, coat=0, bump=.5, bscale=9, pattern='noise', color2='#ecc988', pscale=.8), bevel=0)
    # sea with waves
    bm = bmesh.new()
    n = 150
    vs = [[bm.verts.new((-110 + 220 * i / n, 6.0 + 190 * (j / n) ** 2.4, 0)) for i in range(n + 1)] for j in range(n + 1)]
    for r in vs:
        for v in r:
            d = v.co.y - 6
            v.co.z = -.12 + min(1, d * .12) * (.09 * math.sin(v.co.x * .9 + v.co.y * 1.7) + .07 * math.sin(v.co.x * 1.7 - v.co.y * 1.1) + .05 * math.sin(v.co.y * 2.9)) + min(.1, d * .03)
    for j in range(n):
        for i in range(n):
            bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
    me = bpy.data.meshes.new('sea')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('sea', me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat('#18a8c0', .06, coat=1, sss=.1, pattern='noise', color2='#2fc8c8', pscale=.15, bump=.25, bscale=2.5))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    for j, y in enumerate((6.1, 7.4, 9.4)):
        pts = [(x, y + .28 * math.sin(x * .8 + j * 2) + .16 * math.sin(x * 2.1 + j), .0 + j * .06) for x in [-26 + i * .5 for i in range(105)]]
        tube(pts, [.12 + .06 * math.sin(i * 1.3) for i in range(105)], mat('#ffffff', .8, sss=.3), sub=2, seg=8)
    put('palm', (-4.8, 3.6, -.5), 6.0, 10)
    put('palm', (6.2, 4.6, -.45), 5.4, 170)
    put('palm', (-7.5, -4.5, -.5), 6.4, 70)
    put('palm', (6.5, -5.5, -.5), 6.2, 210)
    put('parasol', (3.4, 3.4, -.22), 3.2, -10)
    put('bucket', (-2.3, 2.9, 0), .85, 10)
    put('crab', (-.8, 3.6, 0), .75, 12)
    put('starfish', (1.3, 2.6, -.05), .6, 0, -60)
    put('surfboard', (-3.3, 4.6, 0), 2.9, 8)
    put('seagull', (.9, 5.0, 0), .8, -20)
    put('seashell', (2.2, 2.2, -.03), .5, -20)
    put('flipflops', (4.4, 1.9, .1), .7, 30, -36)
    put('lighthouse', (7, 40, -.4), 11)
    put('sailboat', (-10, 26, -.25), 5.2, -12)
    put('sailboat', (4, 75, -.25), 6, 30)
    # sandcastle
    sand = mat('#ecc67e', .95, bump=.8, bscale=22)
    with group('castle', (-3.9, 1.7, 0)):
        for x, y, h, r in ((-.45, 0, .7, .2), (.45, 0, .7, .2), (0, .35, 1.0, .25), (0, -.1, .45, .4)):
            cyl(r, h, (x, y, h / 2), sand, r2=r * .85, bevel=.02)
            for k in range(7):
                a = k * .8976
                box((.08, .08, .09), (x + r * .74 * math.cos(a), y + r * .74 * math.sin(a), h + .03), sand, rot=(0, 0, a), bevel=.012)
        tube([(0, .35, 1.0), (0, .35, 1.5)], .012, wood(), smooth=False)
        slab([(0, 0), (.28, .09), (0, .18)], .015, (0, .35, 1.3), mat('#e23b4e', .6), bevel=0)
    # deck chairs
    for x, y, r, c in ((4.8, 3.2, -20, '#ff5a7a'), (-4.4, -4.2, 160, '#38c4d8'), (1.5, -5, 190, '#ffcc33')):
        with group('chair', (x, y, 0), (0, 0, D(r)), 1.2):
            for s_ in (-1, 1):
                tube([(s_ * .4, -.6, .05), (s_ * .4, .7, 1.15)], .03, wood(), smooth=False)
                tube([(s_ * .4, .5, .02), (s_ * .4, -.4, .62)], .03, wood(), smooth=False)
            tube([(-0, -.42, .5), (0, -.1, .3), (0, .3, .55), (0, .64, 1.08)], .36, mat(c, .8, sheen=.4, pattern='stripes', color2='#ffffff', pscale=2.2), flat=.06)
    # islands and clouds
    for i, (x, y, k) in enumerate(((-34, 85, 9), (40, 100, 12), (5, 130, 10))):
        displace(ball((k * 1.7, k, k * .55), (x, y, -1), mat('#5aa84a', .95, pattern='noise', color2='#7cc05a', pscale=.3), seg=64), 2.5, 2)
    for i, (x, y, z, q) in enumerate(((-26, 60, 24, 6), (18, 70, 30, 7), (46, 50, 25, 6), (-54, 20, 24, 6), (50, -10, 26, 7), (-10, -60, 24, 7), (0, 90, 20, 5))):
        with group('c', (x, y, z), (0, 0, math.atan2(y, x) - PI / 2)):
            cloud((0, 0, 0), q, i)
    for i in range(9):
        x = -30 + i * 7.5
        displace(ball((5, 3, 2.4), (x, -20 - (i % 2) * 3, 0), mat('#4f9e44', .9, pattern='noise', color2='#6cb84e', pscale=.6), seg=48), 1.2, .8)


@scene(target=(0, 3, 1.9))
def lounge():
    def city(cx, cz, ww, wh):
        random.seed(int(cx * 10) + 50)
        box((ww * 4, .02, wh * 4), (cx, 9, cz), mat('#1a1f52', emit=.7), bevel=0)
        ball(.5, (cx + ww * .3, 8.6, cz + wh * .55), mat('#fff4c8', emit=3))
        for i in range(16):
            h = 1.0 + random.random() * 2.6
            x = cx - ww * 1.3 + i * ww * .17
            y = 5 + random.random() * 3
            box((.6, .6, h), (x, y, cz - wh * .8 + h / 2), mat('#12142e', .5), bevel=0)
            for k in range(int(h * 5)):
                for q in range(3):
                    if random.random() < .5:
                        box((.09, .02, .1), (x - .18 + q * .18, y - .31, cz - wh * .8 + .15 + k * .2), mat(random.choice(['#ffd88a', '#ffc05a', '#a8d8ff']), emit=3), bevel=0)
    room(wood('#5a3626', '#43281a', 1.2), mat('#17463e', .7, sheen=.6), '#1c1a22', windows=((0, -3.0, 2.5, 2.8, 2.6), (0, 3.0, 2.5, 2.8, 2.6), (3, 0, 2.5, 3.4, 2.6)), glow=.5, skirting='#c89a3a', outside=city)
    world('#ffcf9a', strength=.3)
    # art deco fan
    for i in range(9):
        a = D(-80 + i * 20)
        tube([(0, W - .05, 1.7), (1.05 * math.sin(a), W - .05, 1.7 + 1.55 * math.cos(a))], .028, gold(), smooth=False)
    for r in (.5, .8, 1.05):
        torus(r, .022, (0, W - .05, 1.7), gold(), rot=(D(90), 0, 0), arc=PI, scale=(1, 1, 1))
    # bar
    box((2.9, .8, 1.25), (0, 4.9, .62), wood('#7a4426', '#5a2f18', 2), bevel=.06)
    box((3.1, 1.0, .09), (0, 4.88, 1.29), mat('#14231f', .06, coat=1, pattern='noise', color2='#2f6a5a', pscale=1.6), bevel=.035)
    tube([(-1.45, 4.42, .25), (1.45, 4.42, .25)], .035, gold(), smooth=False)
    for i in range(7):
        slab(rrect(.3, .75, .15), .03, (-1.2 + i * .4, 4.49, .7), gold() if i % 2 else mat('#17463e', .5), bevel=.01)
    for i in range(9):
        c = ['#c86a1e', '#2f8a5a', '#a02a3a', '#e0b030', '#4a6ac8'][i % 5]
        lathe([(0, 0), (.09, 0), (.1, .28), (.035, .4), (.035, .56), (0, .56)], (-1.2 + i * .3, 5.6, 1.62 + .0 * i), mat(c, .05, coat=1, emit=.25), smooth_profile=False, seg=20)
    box((2.9, .3, .05), (0, 5.6, 1.59), gold(), bevel=.01)
    put('cocktail', (-.7, 4.75, 1.33), .55)
    put('cocktail', (.9, 4.75, 1.33), .5, 60)
    for x in (-.95, 0, .95):
        stool((x, 3.9, 0), mat('#a02a3a', .6, sheen=.8), gold(), .85, .3)
    # grand piano
    with group('piano', (4.0, 3.3, 0), (0, 0, D(-32)), 1.15):
        b = mat('#0f0f13', .06, coat=1)
        out = [(-.8, -.7), (.8, -.7), (.8, .1), (.55, .6), (.2, .85), (-.05, 1.3), (-.45, 1.45), (-.8, 1.2)]
        slab(out, .34, (0, 0, .95), b, rot=(D(-90), 0, 0), smooth=False, bevel=.05)
        slab(out, .05, (-.1, .12, 1.62), b, rot=(D(-90), D(0), 0), bevel=.02) if False else None
        with group('lid', (-.8, 0, 1.14), (0, D(-38), 0)):
            slab([(x + .8, z) for x, z in out if z > -.2 or True], .04, m=b, rot=(D(-90), 0, 0), bevel=.015)
        tube([(.55, .3, 1.1), (.2, .3, 1.95)], .02, gold(), smooth=False)
        box((1.5, .3, .06), (0, -.82, .92), b, bevel=.02)
        for i in range(24):
            box((.056, .26, .05), (-.69 + i * .06, -.84, .98), mat('#fffdf4', .12, coat=1), bevel=.006, seg=1)
            if i % 7 not in (2, 6):
                box((.032, .16, .05), (-.66 + i * .06, -.79, 1.02), b, bevel=.006, seg=1)
        for x, y in ((-.65, -.5), (.65, -.5), (-.4, 1.1)):
            cone(.09, .82, (x, y, .4), b, rot=(D(180), 0, 0), tip=.05)
    stool((3.2, 2.0, 0), mat('#a02a3a', .6, sheen=.8), ink(), .6, .36)
    put('microphone', (5.3, 1.9, 0), 1.0)
    v = mat('#a02a3a', .8, sheen=1)
    sofa((-3.9, 3.4, 0), v, 2.8, 36, ('#e0b030', '#17463e'))
    sofa((-1.5, -4.9, 0), mat('#2a3f8a', .8, sheen=1), 3.2, 180, ('#e0b030', '#a02a3a'))
    sofa((5.0, -1.6, 0), v, 2.8, -90, ('#17463e', '#e0b030'))
    table((-2.6, 2.4, 0), mat('#14231f', .06, coat=1), gold(), .55, .7)
    put('lavalamp', (-2.6, 2.4, .73), .85)
    for x, y in ((-5.2, 5.2), (5.2, 5.2)):
        put('plant', (x, y, 0), 2.1)
    # chandelier and wall lamps
    with group('ch', (0, 2.2, 3.6)):
        for R, z, n in ((.9, 0, 14), (.55, .3, 9)):
            torus(R, .035, (0, 0, z), gold())
            for i in range(n):
                a = 2 * PI * i / n
                cyl(.03, .16, (R * math.cos(a), R * math.sin(a), z + .1), mat('#fff', .4))
                lathe([(0, 0), (.04, .05), (0, .16)], (R * math.cos(a), R * math.sin(a), z + .18), mat('#ffc060', emit=14), seg=10)
                ball((.03, .03, .06), (R * math.cos(a), R * math.sin(a), z - .1), mat('#e8f4ff', .02, coat=1, metal=.3), seg=10)
        tube([(0, 0, .3), (0, 0, 1.0)], .03, gold(), smooth=False)
    point((0, 2.2, 3.3), 620, .6, '#ffc98a')
    point((0, -2.5, 3.4), 420, .6, '#ffc98a')
    for w, r in ((1, 90), (2, 180)):
        for i in range(3):
            painting(-3.4 + i * 3.4, 2.6, 1.1, 1.3, lambda i=i: [slab(star2d(8, .4, .2), .02, m=gold(), bevel=0), ball((.18, .02, .18), (0, -.01, 0), mat(['#a02a3a', '#17463e', '#2a3f8a'][i], .6))], w)
    for x, y in ((-4.2, W - .25), (4.4, W - .25), (0, -W + .25), (W - .25, 2.5), (W - .25, -3.6)):
        lathe([(.06, 0), (.2, .3)], (x, y, 2.6), mat('#ffe0b0', .6, emit=2.2), solid=.01, smooth_profile=False)
        point((x * .95, y * .95, 2.95), 40, .15, '#ffb86a')
    with group('rug', (0, .6, .012)):
        for i, c in enumerate(('#a02a3a', '#e0b030', '#17463e', '#e0b030', '#a02a3a')):
            cyl(3.0 - i * .35, .03 + i * .006, m=mat(c, .95, sheen=.8), bevel=.01, seg=80)


def build(name):
    reset()
    SCENES[name]['fn']()
    return SCENES[name]


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('-o', default='web/assets/scenes')
    ap.add_argument('-s', type=int, default=48)
    ap.add_argument('-r', type=int, default=3840)
    ap.add_argument('-p', type=int, default=4096)
    ap.add_argument('names', nargs='*')
    a = ap.parse_args()
    import time
    for n in a.names or SCENES:
        t = time.time()
        c = build(n)
        if a.r:
            camera(c['cam'], c['target'], c['lens'])
            render(f'{a.o}/{n}.webp', a.r, a.r * 9 // 16, a.s, quality=84)
            os.system(f'convert {a.o}/{n}.webp -resize 480x270 -quality 80 {a.o}/{n}-small.webp')
        if a.p:
            camera((0, 0, 2.0), (0, 10, 2.0), pano=True)
            render(f'{a.o}/{n}-360.webp', a.p, a.p // 2, a.s, quality=84)
        print(n, round(time.time() - t, 1), flush=True)
