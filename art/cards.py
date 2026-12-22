"""The card pictures: decks of modelled objects in two series, one for kids
(cards.py, cards2.py) and one for grown-ups (cards3.py).

Each function models one object in the current group; `card()` registers it
with its deck and its English and Swedish names. render_cards.py renders the
pictures and exports the 3D models.
"""
from kit import *

DECKS = {
    'critters': ('Critters', 'Kryp & kräk', '#fff0d2', '#f0c27e'),
    'fika': ('Fika', 'Fika', '#ffd3dc', '#f58ca4'),
    'toys': ('Toy box', 'Leksakslådan', '#bfe3ff', '#5fa8ea'),
    'garden': ('Garden', 'Trädgård', '#d6f2b0', '#7cc05a'),
    'club': ('Night club', 'Nattklubb', '#c9b2ff', '#6a48c8'),
    'beach': ('Beach', 'Stranden', '#b4f0ea', '#37b7b8'),
    'home': ('Living room', 'Vardagsrum', '#f3dfc4', '#c99a6b'),
    'sweden': ('Swedish stuff', 'Svenska grejer', '#ffe98a', '#4a8fd6'),
    'space': ('Outer space', 'Yttre rymden', '#8fa4e8', '#2b2f6b'),
}
CARDS = {}


def card(deck, en, sv, size=2.0, rot=0, tilt=0):
    def deco(fn):
        CARDS[fn.__name__] = dict(deck=deck, en=en, sv=sv, fn=fn, size=size, rot=rot, tilt=tilt)
        return fn
    return deco


def D(a):
    return math.radians(a)


BLACK, WHITE = '#17151a', '#fbf7f0'


def gold(): return mat('#f7b733', .2, 1)
def chrome(): return mat('#dfe5ee', .12, 1)
def ink(): return mat(BLACK, .15, coat=1)
def wood(c='#b9793f', c2='#8a5226', s=3): return mat(c, .5, pattern='wood', color2=c2, pscale=s)


def eyes(o, x, z, r=.09, dx=0, white=True, iris=BLACK, lid=None, look_x=0):
    """Two glossy eyes placed on the surface of o."""
    for s in (-1, 1):
        p, n = surf(o, dx + s * x, z)
        d = (n + Vector((0, -1.2, 0))).normalized()
        if white:
            ball(r, p, mat('#ffffff', .1, coat=1), name='eye')
            ball((r * .6, r * .3, r * .6), p + d * r * .8 + Vector((look_x * r, 0, 0)), mat(iris, .1, coat=1), rot=look(d))
            ball(r * .16, p + d * r * 1.12 + Vector((-r * .2 + look_x * r, 0, r * .25)), mat('#ffffff', emit=1.5))
        else:
            ball(r, p, mat(iris, .06, coat=1), name='eye')
            ball(r * .28, p + d * r * .8 + Vector((-r * .3, 0, r * .45)), mat('#ffffff', emit=1.5))


def smile(o, x, z, w=.15, d=.06, r=.018, m=None):
    pts = []
    for i in range(7):
        t = i / 6 * 2 - 1
        p, n = surf(o, x + t * w, z - d * (1 - t * t))
        pts.append(p + n * r * .4)
    return tube(pts, r, m or ink())


def leaf(l=.8, w=.3, loc=(0, 0, 0), rot=(0, 0, 0), c='#4caf50', bend=.2):
    """A leaf growing along +Z from loc with a centre rib."""
    with group('leaf', loc, rot):
        bm = bmesh.new()
        n = 10
        rows = []
        for i in range(n + 1):
            t = i / n
            hw = w * math.sin(PI * min(1, t ** .8)) + .004
            rows.append([bm.verts.new((s * hw, -bend * l * t * t + abs(s) * w * .25, l * t)) for s in (-1, -.5, 0, .5, 1)])
        for a, b in zip(rows, rows[1:]):
            for k in range(4):
                bm.faces.new((a[k], a[k + 1], b[k + 1], b[k]))
        me = bpy.data.meshes.new('leaf')
        bm.to_mesh(me)
        bm.free()
        o = _leafobj(me, c)
        _m = o.modifiers.new('s', 'SOLIDIFY')
        _m.thickness = .02
        tube([(0, -bend * l * t * t - .01, l * t) for t in (0, .3, .6, .95)], [.018, .015, .012, .004], mat('#cfe8a0', .5))


def _leafobj(me, c):
    o = bpy.data.objects.new('leaf', me)
    bpy.context.scene.collection.objects.link(o)
    import kit
    o.parent = kit._stack[-1]
    me.materials.append(mat(c, .4, coat=.3, sss=.1))
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o


def star2d(n=5, r=1, r2=.45, a0=PI / 2):
    return [((r if i % 2 == 0 else r2) * math.cos(a0 + PI * i / n), (r if i % 2 == 0 else r2) * math.sin(a0 + PI * i / n)) for i in range(2 * n)]


def rrect(w, h, r=.1, n=5):
    out = []
    for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out += [(cx + r * math.cos(D(a + 90 * i / n)), cz + r * math.sin(D(a + 90 * i / n))) for i in range(n + 1)]
    return out


# =============================== critters ======================================

@card('critters', 'Penguin with a bow tie', 'Pingvin med fluga')
def penguin():
    b = blob([((0, 0, .8), (.62, .56, .8)), ((0, 0, 1.55), (.48, .45, .45))], mat('#23263a', .5, coat=.3), smooth=14)
    w = blob([((0, -.17, .72), (.48, .46, .62)), ((-.17, -.2, 1.52), (.24, .3, .26)), ((.17, -.2, 1.52), (.24, .3, .26))], mat(WHITE, .5), smooth=8)
    eyes(w, .17, 1.6, .075, white=False)
    cone(.14, .3, (0, -.58, 1.44), mat('#ff9d1e', .35), rot=(D(95), 0, 0), tip=.03)
    for s in (-1, 1):
        ball((.13, .3, .52), (s * .64, .02, .85), mat('#23263a', .5), rot=(0, s * D(-16), 0))
        ball((.24, .34, .09), (s * .27, -.25, .08), mat('#ff9d1e', .4))
        ball((.2, .1, .15), (s * .17, -.56, 1.14), mat('#e23b4e', .4, sheen=.6), rot=(0, s * D(12), 0))
        ball(.05, (s * .3, -.42, 1.44), mat('#ffb0a8', .8))
    ball(.08, (0, -.62, 1.14), mat('#b51f35', .4))


@card('critters', 'Smug pig', 'Nöjd gris')
def pig():
    m = mat('#ff9fb0', .45, sss=.2)
    b = blob([((0, 0, .75), (.85, .75, .62)), ((0, -.35, 1.2), (.6, .52, .52))], m, smooth=12)
    cyl(.24, .24, (0, -.92, 1.12), mat('#ff7f98', .4), rot=(D(90), 0, 0), bevel=.06)
    for s in (-1, 1):
        ball((.05, .03, .08), (s * .09, -1.04, 1.13), mat('#a83c55'))
        slab([(-.18, 0), (.18, 0), (.06, .34), (-.02, .38)], .1, (s * .4, -.3, 1.58), m, rot=(D(-25), s * D(25), 0), bevel=.045)
        for y in (-.35, .35):
            cyl(.18, .4, (s * .42, y, .2), m, bevel=.06)
            cyl(.185, .12, (s * .42, y, .06), mat('#7a4150', .5), bevel=.04)
    eyes(b, .24, 1.36, .085, white=True, look_x=.15)
    smile(b, .02, .95, .22, .08)
    tube([(.0, .7, .95), (.15, .9, 1.05), (.02, 1.0, 1.15), (-.1, .9, 1.05), (.05, .95, .95), (.15, 1.1, 1.05)], .045, m)


@card('critters', 'Frog on duty', 'Groda i tjänst')
def frog():
    g = mat('#5cc04a', .25, coat=.7, sss=.1)
    b = blob([((0, 0, .55), (.72, .62, .5)), ((0, -.15, .98), (.62, .5, .36)), ((-.36, -.2, 1.3), .22), ((.36, -.2, 1.3), .22)], g, smooth=10)
    blob([((0, -.3, .5), (.5, .4, .4))], mat('#d8f0a0', .35, coat=.5))
    for s in (-1, 1):
        ball(.17, (s * .36, -.32, 1.36), mat('#ffe680', .08, coat=1))
        ball((.1, .05, .05), (s * .36, -.485, 1.37), ink())
        ball(.022, (s * .36 - .04, -.53, 1.42), mat('#fff', emit=1.5))
        blob([((s * .68, .1, .3), (.3, .42, .28)), ((s * .85, -.3, .1), (.16, .36, .09))], g, smooth=6)
        for k in (-1, 0, 1):
            ball(.07, (s * .85 + k * .11, -.66 + abs(k) * .05, .07), mat('#ff9d3c', .3, coat=.8))
        tube([(s * .4, -.45, .55), (s * .44, -.68, .3), (s * .38, -.72, .08)], [.12, .09, .08], g)
        for k in (-1, 0, 1):
            ball(.055, (s * .38 + k * .08, -.8, .05), mat('#ff9d3c', .3, coat=.8))
        ball((.06, .02, .05), (s * .46, -.56, .92), mat('#ff9aa0', .7))
    smile(b, 0, .98, .42, .14, .022, mat('#1f5a22'))
    cyl(.34, .1, (0, -.1, 1.42), mat('#28407c', .6), bevel=.03)
    cyl(.38, .2, (0, -.1, 1.55), mat('#28407c', .6), r2=.46, bevel=.06)
    slab(star2d(5, .1, .045), .04, (0, -.53, 1.55), gold(), bevel=.01)


@card('critters', 'Owl at 3 a.m.', 'Uggla klockan 03')
def owl():
    b = blob([((0, 0, .85), (.66, .58, .8)), ((0, -.02, 1.45), (.6, .52, .45)), ((-.4, 0, 1.85), (.13, .1, .24), (0, D(-20), 0)), ((.4, 0, 1.85), (.13, .1, .24), (0, D(20), 0))], mat('#8a5a3a', .7))
    fur(b, .07, 5000, '#7a4a2c', '#d9a878')
    for z, n in ((.95, 5), (.75, 6), (.55, 5), (.38, 4)):
        for i in range(n):
            p, nn = surf(b, (i - (n - 1) / 2) * .16, z)
            ball((.09, .035, .11), p + nn * .07, mat('#f1d9b0', .7), rot=look(nn))
    for s in (-1, 1):
        ball((.3, .1, .3), (s * .27, -.5, 1.5), mat('#f6e3c0', .7), rot=(0, 0, s * D(18)))
        ball(.2, (s * .27, -.52, 1.5), mat('#ffc928', .08, coat=1))
        ball((.13, .05, .13), (s * .27, -.7, 1.5), ink())
        ball(.035, (s * .27 - .05, -.75, 1.56), mat('#fff', emit=1.5))
        torus(.23, .035, (s * .27, -.6, 1.5), mat('#5a3420', .5), rot=(D(90), 0, 0))
        ball((.13, .38, .55), (s * .66, .05, .85), mat('#6a4028', .7), rot=(0, s * D(-10), 0))
        for k in (-1, 0, 1):
            ball((.05, .13, .05), (s * .25 + k * .09, -.52, .06), mat('#ffb02e', .4))
    cone(.09, .24, (0, -.66, 1.36), mat('#ffb02e', .35), rot=(D(150), 0, 0))


@card('critters', 'Cat judging you', 'Katt som dömer dig')
def cat():
    c, t = '#7f8796', '#d3d9e4'
    b = blob([((0, .1, .6), (.55, .55, .62)), ((0, -.05, 1.35), (.56, .48, .46)), ((-.36, -.02, 1.75), (.14, .1, .25), (0, D(-18), 0)), ((.36, -.02, 1.75), (.14, .1, .25), (0, D(18), 0)),
              ((-.22, -.4, .3), (.14, .15, .34)), ((.22, -.4, .3), (.14, .15, .34))], mat(c, .7))
    fur(b, .09, 7000, c, t)
    for s in (-1, 1):
        ball(.13, (s * .22, -.46, 1.42), mat('#b8e04a', .08, coat=1))
        ball((.035, .04, .1), (s * .22, -.58, 1.42), ink())
        ball(.02, (s * .22 - .04, -.6, 1.47), mat('#fff', emit=1.5))
        o = ball((.15, .15, .09), (s * .22, -.47, 1.53), mat('#5b6270', .7), rot=(D(10), s * D(20), 0))
        ball((.12, .1, .09), (s * .09, -.55, 1.2), mat('#e9edf4', .8))
        for k in (-1, 0, 1):
            tube([(s * .15, -.62, 1.2 + k * .03), (s * .45, -.68, 1.22 + k * .08), (s * .72, -.6, 1.2 + k * .15)], [.008, .007, .003], mat('#fff', .3))
        ball((.07, .04, .16), (s * .36, -.11, 1.76), mat('#ffb0b8', .7), rot=(0, s * D(18), 0))
    ball((.06, .04, .045), (0, -.64, 1.28), mat('#ff8a98', .2, coat=.8))
    tube([(-.12, -.62, 1.07), (0, -.65, 1.11), (.12, -.62, 1.07)], .014, ink())
    ta = tube([(.45, .4, .15), (.85, .2, .2), (.95, -.1, .5), (.8, -.1, .85)], [.13, .13, .12, .1], mat(c))
    fur(ta, .08, 2500, c, t)


@card('critters', 'Hedgehog, unbrushed', 'Okammad igelkott')
def hedgehog():
    b = blob([((0, .15, .7), (.82, .75, .68))], mat('#5a3d2b', .8))
    fur(b, .34, 2600, '#4a2f20', '#f0d8b0', clump=.9, rough=.1, radius=1.6, children=6, droop=0)
    f = blob([((0, -.42, .55), (.5, .42, .42)), ((0, -.85, .45), (.17, .25, .16))], mat('#f1cfa2', .7, sss=.1), smooth=10)
    ball(.095, (0, -1.1, .5), mat(BLACK, .1, coat=1))
    eyes(f, .2, .68, .07, white=False)
    smile(f, 0, .32, .1, .05)
    for s in (-1, 1):
        ball((.13, .07, .13), (s * .4, -.45, .92), mat('#e6b98a', .7))
        ball((.13, .2, .09), (s * .32, -.7, .08), mat('#e6b98a', .7))
        ball((.05, .02, .04), (s * .3, -.78, .5), mat('#ff9a9a', .8))


@card('critters', 'Octopus, eight-handed', 'Åttahänt bläckfisk')
def octopus():
    m = mat('#b05ad6', .25, coat=.6, sss=.15)
    b = blob([((0, 0, 1.35), (.62, .56, .62)), ((0, 0, .75), (.42, .4, .4))], m, smooth=12)
    for i in range(8):
        a = 2 * PI * i / 8 + .2
        ca, sa = math.cos(a), math.sin(a)
        curl = 1 if i % 2 else -1
        pts = [(ca * .2, sa * .2, .7), (ca * .55, sa * .55, .35), (ca * .9, sa * .9, .12), (ca * 1.15 - sa * .12 * curl, sa * 1.15 + ca * .12 * curl, .22), (ca * 1.1 - sa * .28 * curl, sa * 1.1 + ca * .28 * curl, .42)]
        tube(pts, [.2, .17, .13, .09, .04], m)
        for t in (0.5, .65, .8, .95):
            ball(.045, (ca * t, sa * t, .42 - .33 * t + .02), mat('#ffc3ee', .4))
    eyes(b, .22, 1.35, .16, look_x=.2)
    smile(b, 0, 1.05, .16, .08, .025)
    for x, z in ((-.3, 1.75), (.1, 1.88), (.36, 1.66)):
        p, n = surf(b, x, z)
        ball((.08, .02, .06), p, mat('#8a3db5', .3), rot=look(n))


@card('critters', 'Ladybird', 'Nyckelpiga')
def ladybird():
    r = mat('#e5262b', .12, coat=1)
    b = blob([((0, .15, .55), (.85, .9, .62))], r, voxel=.04)
    ball((.88, .92, .3), (0, .15, .3), mat(BLACK, .4))
    ball((.42, .36, .36), (0, -.72, .5), ink())
    tube([(0, -.62, .82), (0, -.2, 1.13), (0, .3, 1.18), (0, .9, .85)], .018, ink())
    for x, y in ((.38, -.35), (.55, .15), (.3, .5), (.2, -.02)):
        for s in (-1, 1):
            p, n = surf(b, s * x, y, front=5, d=(0, 0, -1)) if False else (None, None)
            z = .55 + .62 * math.sqrt(max(0, 1 - (x / .85) ** 2 - ((y - .15) / .9) ** 2))
            nn = Vector((s * x / .72, (y - .15) / .81, (z - .55) / .38)).normalized()
            ball((.13, .03, .13), (s * x, y, z), ink(), rot=look(nn))
    for s in (-1, 1):
        ball(.13, (s * .19, -.98, .6), mat('#fff', .1, coat=1))
        ball((.07, .04, .07), (s * .18, -1.09, .6), ink())
        tube([(s * .15, -.85, .8), (s * .25, -1.0, 1.1), (s * .4, -1.05, 1.2)], .025, ink())
        ball(.06, (s * .4, -1.05, 1.21), ink())
        for y in (-.35, .1, .55):
            tube([(s * .7, y, .3), (s * 1.0, y - .05, .28), (s * 1.12, y - .1, .03)], [.06, .05, .04], ink())
    tube([(-.12, -1.03, .4), (0, -1.07, .36), (.12, -1.03, .4)], .018, mat('#fff'))


@card('critters', 'Snail with a mortgage', 'Snigel med bolån', rot=-55)
def snail():
    m = mat('#f3c178', .25, coat=.8, sss=.15)
    blob([((0, .3, .16), (.3, 1.0, .16)), ((0, -.65, .4), (.24, .28, .4), (D(15), 0, 0)), ((0, -.8, .8), (.25, .25, .23))], m, smooth=10)
    pts, rad = [], []
    for i in range(34):
        a = i / 33 * 5 * PI
        r = .78 * (1 - i / 36) ** 1.1
        pts.append((.06 * math.sin(a * .3), .35 + r * math.cos(a + 2.6), .92 + r * math.sin(a + 2.6)))
        rad.append(.3 * (1 - i / 38) ** .9)
    tube(pts, rad, mat('#e8663c', .2, coat=.9, pattern='stripes', color2='#f7a65a', pscale=1.2), sub=4)
    for s in (-1, 1):
        tube([(s * .1, -.85, .95), (s * .16, -.95, 1.2), (s * .2, -1.0, 1.35)], [.05, .04, .04], m)
        ball(.11, (s * .2, -1.02, 1.42), mat('#fff', .1, coat=1))
        ball((.06, .03, .06), (s * .2, -1.115, 1.42), ink())
    tube([(-.1, -1.03, .74), (0, -1.06, .69), (.1, -1.03, .74)], .016, ink())
    # the house on top
    box((.36, .36, .3), (0, .35, 1.82), mat('#fff3dc', .5), bevel=.02)
    slab([(-.28, 0), (.28, 0), (0, .25)], .44, (0, .35, 1.96), mat('#c03a30', .5), bevel=.015)
    box((.1, .02, .16), (0, .165, 1.76), wood())


@card('critters', 'Goldfish', 'Guldfisk', rot=-62)
def goldfish():
    m = mat('#ff8a1e', .15, coat=1, sss=.15)
    with group('fish', (0, 0, .35)):
        b = blob([((0, -.1, .6), (.38, .72, .52))], m, voxel=.04)
        for i, y in enumerate((-.2, .02, .24, .45)):
            for z in (.35, .55, .75):
                for s in (-1, 1):
                    q = 1 - ((y + .1) / .72) ** 2 - ((z - .6) / .52) ** 2
                    if q > .1:
                        ball((.02, .1, .1), (s * .38 * math.sqrt(q), y, z), mat('#ffb04a', .15, coat=1), rot=(0, 0, s * D(y * 25)))
        for a, l in ((35, .75), (90, .55), (145, .75)):
            ball((.04, .36 * l, .22), (0, .72 + .3 * math.sin(D(a)), .6 + .38 * math.cos(D(a))), mat('#ff6a10', .3, coat=.6, sss=.3), rot=(D(90 - a), 0, 0))
        slab([(0, 0), (.25, .3), (.7, .25), (.55, 0)], .06, (0, -.3, 1.03), mat('#ff6a10', .3, coat=.6), rot=(0, 0, D(90)), smooth=True)
        for s in (-1, 1):
            ball(.17, (s * .27, -.55, .72), mat('#fff', .08, coat=1))
            ball((.05, .1, .1), (s * .42, -.58, .72), ink(), rot=(0, 0, s * D(-15)))
            ball((.03, .22, .14), (s * .4, -.05, .42), mat('#ff6a10', .3, coat=.6), rot=(D(25), s * D(30), s * D(20)))
        torus(.09, .035, (0, -.82, .55), mat('#ffb08a', .3), rot=(D(90), 0, 0))
    for x, y, z, r in ((0, -1.1, 1.3, .09), (.05, -1.2, 1.6, .06), (-.04, -1.05, 1.8, .11)):
        ball(r, (x, y, z), mat('#c8f0ff', glass=True, ior=1.1))


@card('critters', 'Very busy bee', 'Mycket upptaget bi', rot=-35)
def bee():
    with group('b', (0, 0, .2)):
        b = blob([((0, .2, .8), (.5, .72, .5))], mat('#ffc21e', .6))
        fur(b, .05, 4500, '#ffb300', '#ffe58a')
        for y in (.05, .38, .68):
            r = .52 * math.sqrt(max(.05, 1 - ((y - .2) / .74) ** 2))
            torus(r * .97, .07, (0, y, .8), mat(BLACK, .8, sheen=1), rot=(D(90), 0, 0))
        h = ball(.38, (0, -.6, .85), mat('#3a2a20', .6, sheen=.5))
        for s in (-1, 1):
            ball((.13, .1, .17), (s * .17, -.88, .92), mat('#fff', .08, coat=1))
            ball((.07, .04, .09), (s * .16, -.98, .92), ink())
            tube([(s * .1, -.7, 1.18), (s * .2, -.85, 1.4), (s * .32, -.95, 1.45)], .025, ink())
            ball(.055, (s * .32, -.95, 1.45), ink())
            ball((.45, .25, .025), (s * .5, .15, 1.4), mat('#dff4ff', .1, alpha=.55, coat=1), rot=(D(-15), s * D(-35), s * D(20)))
            ball((.3, .18, .02), (s * .42, .5, 1.28), mat('#dff4ff', .1, alpha=.55, coat=1), rot=(D(-15), s * D(-25), s * D(-15)))
        tube([(-.1, -.96, .72), (0, -.99, .68), (.1, -.96, .72)], .018, mat('#fff'))
        cone(.07, .25, (0, 1.0, .75), ink(), rot=(D(-90), 0, 0))
        # briefcase
        box((.42, .16, .3), (.45, -.45, .28), mat('#7a4422', .4, coat=.6), bevel=.04)
        torus(.09, .025, (.45, -.45, .45), gold(), rot=(D(90), 0, 0))
        tube([(.25, -.3, .55), (.4, -.42, .5), (.45, -.45, .5)], .035, ink())


@card('critters', 'Freshly hatched chick', 'Nykläckt kyckling')
def chick():
    b = blob([((0, 0, .85), (.56, .54, .5)), ((0, -.02, 1.35), (.46, .44, .42))], mat('#ffd83a'))
    fur(b, .1, 8000, '#ffc400', '#fff0a0')
    eyes(b, .17, 1.42, .075, white=False)
    cone(.1, .34, (0, -.56, 1.32), mat('#ff6a1e', .3), rot=(D(95), 0, 0))
    for s in (-1, 1):
        w = ball((.1, .26, .22), (s * .55, 0, .95), mat('#ffd83a'), rot=(D(-20), s * D(-25), 0))
        fur(w, .07, 900, '#ffc400', '#fff0a0')
    n = 9
    sh = [(.02, 0), (.35, .05), (.62, .28), (.72, .55)]
    o = lathe(sh, m=mat('#fdf6ea', .55, bump=.1), solid=.03, seg=n * 4)
    for v in o.data.vertices:
        if v.co.z > .5:
            k = round((math.atan2(v.co.y, v.co.x) + PI) / (2 * PI) * n * 4)
            v.co.z += [0, .1, .18, .08][k % 4]
    cap = lathe([(.0, .4), (.2, .36), (.36, .2), (.44, 0)], (0.05, 0, 1.72), mat('#fdf6ea', .55), solid=.03, rot=(0, D(10), 0), seg=20)
    for i, v in enumerate(cap.data.vertices):
        if v.co.z < .02:
            v.co.z -= .1 * (i % 3)


# =============================== fika ============================================

@card('fika', 'Cinnamon bun', 'Kanelbulle', tilt=28)
def cinnamonbun():
    pts, rad = [], []
    for i in range(46):
        a = i / 45 * 6 * PI
        r = .12 + .72 * i / 45
        pts.append((r * math.cos(a), r * math.sin(a), .34 + .22 * (1 - i / 45)))
        rad.append(.17)
    o = tube(pts, rad, mat('#c97a35', .5, coat=.3, sss=.1, pattern='noise', color2='#e8a860', pscale=4, bump=.3, bscale=8), sub=3, flat=1.6)
    tube([(x * .93, y * .93, z + .2) for x, y, z in pts], .045, mat('#6b3414', .5), sub=3)
    cyl(.92, .2, (0, 0, .14), mat('#e2a35c', .6), bevel=.1)
    random.seed(3)
    for i in range(110):
        a, r = random.random() * 6.28, .8 * math.sqrt(random.random())
        z = .34 + .22 * (1 - r / .84) + .235
        box((.07, .07, .06), (r * math.cos(a), r * math.sin(a), z), mat('#ffffff', .3, sss=.3), rot=(random.random() * 3, random.random() * 3, random.random() * 3), bevel=.012, seg=1)


@card('fika', 'Semla', 'Semla', tilt=8)
def semla():
    lathe([(0, 0), (.6, .02), (.86, .25), (.84, .5), (.7, .58), (0, .58)], m=mat('#b86a2c', .4, coat=.4, pattern='noise', color2='#d98f48', pscale=3))
    n = 12
    for i in range(n):
        a = 2 * PI * i / n
        ball((.24, .2, .2), (.6 * math.cos(a), .6 * math.sin(a), .7), mat('#fffaf0', .45, sss=.4), rot=(0, 0, a))
    ball((.65, .65, .2), (0, 0, .75), mat('#fffaf0', .45, sss=.4))
    lathe([(.62, 0), (.66, .06), (.55, .28), (.3, .42), (0, .46)], (.04, 0, .88), mat('#b86a2c', .4, coat=.5, pattern='noise', color2='#d08a44', pscale=3), rot=(D(-4), D(6), 0))
    random.seed(1)
    for i in range(160):
        a, r = random.random() * 6.28, .55 * math.sqrt(random.random())
        ball(.014 + random.random() * .012, (r * math.cos(a) + .04, r * math.sin(a), .9 + .44 * math.sqrt(max(0, 1 - (r / .67) ** 2)) + .02), mat('#ffffff', .8), seg=8)


@card('fika', 'Coffee, lots of it', 'Kaffe, mycket kaffe')
def coffee():
    lathe([(0, 0), (.3, 0), (.34, .06), (.7, .14), (.95, .24), (.93, .27), (.6, .18), (0, .12)], m=mat('#3b7bd6', .15, coat=1), smooth_profile=False)
    c = mat('#fdfbf6', .12, coat=1)
    lathe([(0, .14), (.36, .14), (.42, .2), (.6, .6), (.66, 1.05), (.62, 1.05), (.55, .62), (.38, .26), (0, .24)], m=c, smooth_profile=False)
    torus(.645, .03, (0, 0, 1.05), mat('#3b7bd6', .15, coat=1))
    cyl(.6, .04, (0, 0, .95), mat('#4a2410', .08, coat=1), bevel=.005)
    ball((.34, .34, .02), (0, 0, .97), mat('#c98f58', .4, pattern='noise', color2='#f3dcb8', pscale=5))
    tube([(.58, 0, .92), (.85, 0, .98), (1.0, 0, .78), (.88, 0, .5), (.54, 0, .42)], .075, c)
    for k, x in enumerate((-.22, .02, .25)):
        tube([(x, 0, 1.2), (x + .1, 0, 1.4), (x - .08, 0, 1.62), (x + .06, 0, 1.85)], [.02, .045, .035, .008], mat('#ffffff', .9, alpha=.35, coat=0))
    slab([(.11 * math.sin(t) ** 3 * 1.4, .08 * (1.3 * math.cos(t) - .5 * math.cos(2 * t) - .2 * math.cos(3 * t))) for t in [i / 24 * 2 * PI for i in range(24)]], .05, (0, -.555, .6), mat('#e23b4e', .2, coat=1), rot=(D(-14), 0, 0), bevel=.012)
    for x, y in ((-.7, -.35), (-.55, -.55)):
        box((.17, .17, .15), (x, y, .33), mat('#fff', .5, sss=.4), rot=(.1, .1, x * 3), bevel=.02)


@card('fika', 'Doughnut with sprinkles', 'Munk med strössel', tilt=35)
def doughnut():
    torus(.62, .34, (0, 0, .36), mat('#d9954a', .5, sss=.1), scale=(1, 1, .95))
    ic = torus(.62, .345, (0, 0, .42), mat('#ff7fb2', .18, coat=1, sss=.15), scale=(1, 1, .92))
    for v in ic.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        lim = .03 + .06 * math.sin(a * 5) + .04 * math.sin(a * 9 + 1)
        if v.co.z < lim:
            r = math.hypot(v.co.x, v.co.y)
            k = .62 + (r - .62) * .93
            v.co.x *= k / r
            v.co.y *= k / r
            v.co.z = max(lim - .05, v.co.z * .3)
    random.seed(5)
    for i in range(90):
        a, t = random.random() * 6.28, (random.random() - .5) * 2.2
        r = .62 + .35 * math.sin(t)
        c = random.choice(['#ffe14d', '#5fd0ff', '#ffffff', '#8ee06a', '#a06bff', '#ff4d4d'])
        with group('s', (r * math.cos(a), r * math.sin(a), .42 + .33 * math.cos(t)), (0, 0, random.random() * 6.28)):
            tube([(-.05, 0, 0), (.05, 0, 0)], .02, mat(c, .25, coat=1), smooth=False, seg=8)


@card('fika', 'Strawberry', 'Jordgubbe')
def strawberry():
    b = lathe([(0, 0), (.22, .1), (.55, .6), (.72, 1.1), (.6, 1.45), (.25, 1.55), (0, 1.5)], m=mat('#e8202e', .18, coat=1, sss=.2))
    for i in range(8):
        z = .22 + i * .16
        n = [5, 8, 10, 12, 12, 12, 11, 8][i]
        for k in range(n):
            a = 2 * PI * (k + (i % 2) * .5) / n
            p, nn = surf(b, 0, z)
            r = abs(p.y)
            ball((.022, .014, .04), (r * math.sin(a), -r * math.cos(a), z), mat('#ffd95e', .3, coat=.6), rot=(0, 0, a), seg=10)
    for i in range(9):
        leaf(.62, .13, (0, 0, 1.5), (D(68 + (i % 3) * 14), 0, 2 * PI * i / 9), '#4fae3e', .35)
    tube([(0, 0, 1.5), (.02, 0, 1.7), (.12, 0, 1.88)], [.05, .04, .045], mat('#6fbf4a', .5))


@card('fika', 'Ice cream emergency', 'Glassnödläge')
def icecream():
    cone_m = mat('#e0a050', .6, pattern='checker', color2='#c47f33', pscale=9)
    lathe([(0, 0), (.06, .02), (.44, 1.0), (.5, 1.05), (.42, 1.05), (0, .9)], m=cone_m, smooth_profile=False)
    for loc, r, c in (((-.2, -.05, 1.25), .4, '#ff9cc0'), ((.24, .02, 1.28), .38, '#fff2cc'), ((.02, 0, 1.68), .38, '#7a4526')):
        o = displace(ball(r, loc, mat(c, .4, coat=.2, sss=.3, bump=.4, bscale=9)), .06, .18)
        for i in range(9):
            a = i / 9 * 6.28
            ball((.12, .12, .07), (loc[0] + r * .9 * math.cos(a), loc[1] + r * .9 * math.sin(a), loc[2] - r * .42), mat(c, .4, coat=.2, sss=.3))
    ball(.13, (.02, 0, 2.12), mat('#d3122a', .08, coat=1))
    tube([(.02, 0, 2.2), (.1, 0, 2.38), (.22, 0, 2.45)], .014, mat('#5a8a30'))
    cyl(.07, .9, (.4, .1, 1.85), mat('#f3c078', .5, pattern='stripesz', color2='#7a4526', pscale=2.4), rot=(0, D(25), 0))
    tube([(-.42, -.35, 1.1), (-.42, -.38, .9), (-.4, -.33, .8)], [.06, .05, .065], mat('#ff9cc0', .3, coat=.6))


@card('fika', 'Burger of regret', 'Ångerburgaren')
def burger():
    bun = mat('#d98a3a', .3, coat=.6, sss=.1, pattern='noise', color2='#e8a452', pscale=2)
    lathe([(0, 0), (.75, 0), (.86, .12), (.84, .28), (0, .3)], m=bun)
    o = cyl(.88, .24, (0, 0, .42), mat('#5a2d18', .6, bump=.9, bscale=6), bevel=.1)
    box((1.3, 1.3, .06), (0, 0, .58), mat('#ffb820', .3, coat=.6, sss=.2), rot=(0, 0, D(40)), bevel=.02)
    for s in ((-.62, -.56), (.62, -.56)):
        slab([(-.2, 0), (.2, 0), (.03, -.24)], .05, (s[0] * .62, -.86, .57), mat('#ffb820', .3, coat=.6, sss=.2), bevel=.015)
    for i in range(5):
        a = i * 1.26
        cyl(.32, .08, (.48 * math.cos(a), .48 * math.sin(a), .66), mat('#e32a22', .15, coat=1), bevel=.03)
    pts = [((.82 + .1 * math.sin(i * 2.1)) * math.cos(i / 40 * 6.28) * 1.02, (.82 + .1 * math.sin(i * 2.1)) * math.sin(i / 40 * 6.28) * 1.02, .75 + .06 * math.sin(i * 1.7)) for i in range(40)]
    tube(pts, .07, mat('#7ccf3a', .35, coat=.4, sss=.2), closed=True, sub=3)
    lathe([(0, .78), (.88, .78), (.93, .9), (.8, 1.2), (.45, 1.42), (0, 1.48)], m=bun)
    random.seed(2)
    for i in range(70):
        a, t = random.random() * 6.28, random.random() * 1.0
        r = .86 * math.sin(t)
        ball((.045, .025, .018), (r * math.cos(a), r * math.sin(a), .84 + .66 * math.cos(t)), mat('#fff3d0', .4), rot=(0, t, a), seg=10)


@card('fika', 'Banana, slightly smug', 'Lite mallig banan', rot=0)
def banana():
    y = mat('#ffd62e', .3, coat=.4, sss=.1, pattern='noise', color2='#ffdf5a', pscale=2)
    pts = [(-.95, 0, 1.25), (-.75, 0, .75), (-.3, 0, .38), (.25, 0, .35), (.72, 0, .68), (.98, 0, 1.2)]
    b = tube(pts, [.1, .25, .31, .31, .25, .09], y, seg=6)
    m = b.modifiers.new('b', 'BEVEL')
    m.width, m.segments, m.limit_method = .05, 3, 'ANGLE'
    b = bake(b)
    tube([(.97, 0, 1.18), (1.02, 0, 1.4), (1.0, 0, 1.55)], [.08, .06, .075], mat('#8a7a2a', .6))
    ball(.1, (-.96, 0, 1.3), mat('#4a3518', .7))
    eyes(b, .13, .5, .085, look_x=-.2)
    smile(b, .08, .3, .15, .06)
    for s in (-1, 1):
        tube([(s * .24 - .12, -.33, .72), (s * .13 , -.33, .7)], .02, ink())
        tube([(s * .22, 0, .1), (s * .24, 0, -.25)], .035, ink())
        ball((.12, .18, .08), (s * .25, -.07, -.28), mat('#e23b4e', .2, coat=1))
    random.seed(4)
    for i in range(9):
        p, n = surf(b, -.6 + i * .15, .42 + .1 * math.sin(i * 7))
        ball((.02 + .01 * (i % 3), .008, .03), p, mat('#7a4d16', .6), rot=look(n), seg=10)


@card('fika', 'Pizza slice', 'Pizzabit', tilt=0)
def pizza():
    with group('p', (0, 0, 0), (D(-12), 0, 0)):
        slab([(0, 0), (.85, 1.75), (.5, 1.88), (0, 1.93), (-.5, 1.88), (-.85, 1.75)], .14, (0, 0, 0), mat('#e6b066', .6), bevel=.04)
        ch = slab([(0, .08), (.12, .3), (.74, 1.66), (.4, 1.75), (0, 1.8), (-.4, 1.75), (-.74, 1.66), (-.14, .32)], .1, (0, -.08, 0), mat('#ffc23a', .3, coat=.5, sss=.3, pattern='noise', color2='#ff9a2a', pscale=3), bevel=.045)
        tube([(-.9, -.03, 1.74), (-.45, -.03, 1.93), (0, -.03, 1.99), (.45, -.03, 1.93), (.9, -.03, 1.74)], [.15, .17, .18, .17, .15], mat('#d2853c', .5, pattern='noise', color2='#a85a22', pscale=3))
        for x, z in ((-.32, 1.45), (.3, 1.36), (0, .95), (.02, 1.62), (-.08, .5)):
            cyl(.17 if z > .6 else .1, .06, (x, -.15, z), mat('#c42a20', .25, coat=.8, pattern='noise', color2='#e05038', pscale=8), rot=(D(90), 0, 0), bevel=.02)
        for x, z, a in ((-.05, 1.25, 20), (.42, 1.6, -40), (-.5, 1.62, 50)):
            leaf(.24, .08, (x, -.15, z), (D(60), D(a), 0), '#3f9a35', .3)
        for x, z in ((-.17, 1.12), (.2, 1.12), (.12, .72)):
            torus(.07, .03, (x, -.15, z), mat('#2a2a30', .2, coat=1), rot=(D(90), 0, 0))
        for x, l in ((-.3, .28), (.22, .4), (-.52, .2)):
            zt = abs(x) * 2.05
            tube([(x, -.1, zt + .12), (x, -.12, zt - l * .5), (x, -.1, zt - l)], [.06, .035, .05], mat('#ffc23a', .3, coat=.5, sss=.3))


@card('fika', 'Fried egg', 'Stekt ägg', tilt=38)
def friedegg():
    cyl(1.05, .1, (0, 0, .05), mat('#2b2d33', .35, metal=.6), bevel=.03)
    torus(1.05, .07, (0, 0, .13), mat('#3a3d45', .3, metal=.7))
    tube([(1.05, 0, .14), (1.5, 0, .2), (2.1, 0, .24)], [.08, .1, .12], wood('#7a4422', '#5a2f14'))
    random.seed(8)
    p = [((.68 + random.random() * .2) * math.cos(i / 13 * 6.28), (.68 + random.random() * .2) * math.sin(i / 13 * 6.28)) for i in range(13)]
    slab(p, .1, (0, 0, .16), mat('#fffdf6', .2, coat=.8, sss=.5), rot=(D(-90), 0, 0), smooth=True, bevel=.045)
    ball((.36, .36, .25), (-.08, .05, .2), mat('#ffb000', .08, coat=1, sss=.3))
    for i in range(40):
        a, r = random.random() * 6.28, random.random() * .75
        ball(.012, (r * math.cos(a), r * math.sin(a), .225 + (.22 * math.sqrt(max(0, 1 - ((r) / .36) ** 2)) if r < .3 else 0)), mat('#222', .6), seg=6)


@card('fika', 'Cupcake', 'Muffins')
def cupcake():
    w = lathe([(0, 0), (.5, 0), (.72, .75), (.66, .76), (0, .6)], m=mat('#4ac0c0', .5, coat=.2), smooth_profile=False, seg=60)
    for i, v in enumerate(w.data.vertices):
        a = math.atan2(v.co.y, v.co.x)
        k = 1 + .045 * (1 if round(a / (2 * PI) * 60) % 2 else -1)
        v.co.x *= k
        v.co.y *= k
    ball((.7, .7, .25), (0, 0, .72), mat('#a5623a', .7, bump=.4, bscale=8))
    pts, rad = [], []
    for i in range(50):
        t = i / 49
        r = .6 * (1 - t) ** .8 + .01
        pts.append((r * math.cos(t * 7 * PI), r * math.sin(t * 7 * PI), .82 + t * .85))
        rad.append(.23 * (1 - t * .75))
    tube(pts, rad, mat('#fff0f5', .35, coat=.4, sss=.4), sub=3)
    ball(.14, (0, 0, 1.75), mat('#d3122a', .08, coat=1))
    tube([(0, 0, 1.85), (.06, 0, 2.02), (.18, 0, 2.1)], .013, mat('#5a8a30'))
    random.seed(9)
    for i in range(60):
        t, a = random.random() * .8, random.random() * 6.28
        r = .6 * (1 - t) ** .8 + .2 * (1 - t * .75)
        ball(.028, (r * math.cos(a), r * math.sin(a), .86 + t * .85), mat(random.choice(['#ffd23a', '#5fd0ff', '#ff5a8a', '#8ee06a']), .15, coat=1), seg=10)


@card('fika', 'Shrimp sandwich', 'Räkmacka', tilt=22)
def shrimpsandwich():
    slab([(-1.0, -.45), (1.0, -.45), (1.08, 0), (.95, .5), (0, .62), (-.95, .5), (-1.08, 0)], .24, (0, 0, .12), mat('#c98a4a', .7, pattern='noise', color2='#e6b878', pscale=9, bump=.4), rot=(D(-90), 0, 0), smooth=True, bevel=.05)
    for i in range(5):
        a = -1 + i * .5
        with group('l', (a * .85, .1 * (i % 2), .28), (D(-70), 0, D(-30 + i * 20))):
            leaf(.55, .35, c='#8fd04a', bend=-.2)
    for x in (-.7, -.35, .0):
        ball((.26, .22, .05), (x - .1, .15, .38), mat('#fff', .3, coat=.5))
        ball((.13, .12, .05), (x - .1, .13, .42), mat('#ffb000', .3, coat=.3))
    random.seed(6)
    for i in range(22):
        x, y, z = -.75 + random.random() * 1.55, -.32 + random.random() * .55, .42 + random.random() * .22
        with group('s', (x, y, z), (random.random() * .8 - .4, random.random() * .8 - .4, random.random() * 6.28)):
            tube([(.15 * math.cos(t), .15 * math.sin(t), 0) for t in (0, .8, 1.6, 2.4, 3.2, 4)], [.075, .08, .075, .065, .05, .025], mat('#ff8a6a', .2, coat=.9, sss=.3, pattern='stripes', color2='#ffd8c8', pscale=5), sub=4)
    ball((.24, .22, .16), (.35, 0, .72), mat('#fff8dc', .25, coat=.8, sss=.3))
    for a in (0, .9, 2.0, 3.1):
        tube([(.35, 0, .85), (.35 + .13 * math.cos(a), .1 * math.sin(a), 1.08), (.35 + .3 * math.cos(a), .2 * math.sin(a), 1.2)], [.012, .01, .02], mat('#4fae3e', .5))
    with group('lem', (.78, -.2, .68), (D(70), 0, D(20))):
        cyl(.24, .05, m=mat('#ffe033', .3, coat=.6), bevel=.015)
        cyl(.2, .06, m=mat('#fff6a8', .3, coat=.6, sss=.3), bevel=.015)


# =============================== toys ===============================================

@card('toys', 'Rubber duck', 'Badanka', rot=-28)
def duck():
    y = mat('#ffd01e', .15, coat=1, sss=.15)
    b = blob([((0, .1, .5), (.68, .85, .48)), ((0, .85, .75), (.25, .3, .2), (D(35), 0, 0)), ((0, -.35, 1.2), (.46, .46, .44)), ((0, -.25, .85), (.35, .35, .3))], y, smooth=12)
    ball((.2, .26, .075), (0, -.85, 1.13), mat('#ff7a1e', .2, coat=1), rot=(D(-6), 0, 0))
    ball((.17, .2, .05), (0, -.8, 1.04), mat('#e8601a', .2, coat=1), rot=(D(8), 0, 0))
    eyes(b, .2, 1.32, .09, white=False)
    for s in (-1, 1):
        ball((.12, .42, .26), (s * .62, .2, .62), y, rot=(D(15), 0, s * D(8)))
    with group('hat', (0, -.3, 1.6), (D(-10), D(6), 0)):
        cyl(.33, .04, m=ink(), bevel=.015)
        cyl(.22, .32, (0, 0, .16), ink(), r2=.24)
        cyl(.235, .07, (0, 0, .06), mat('#e23b4e', .4))


@card('toys', 'Teddy bear', 'Nalle')
def teddy():
    c, t = '#a5682f', '#e2b27a'
    b = blob([((0, 0, .6), (.52, .46, .52)), ((0, -.02, 1.35), (.5, .46, .44))], mat(c))
    fur(b, .06, 7000, c, t, clump=.6)
    for s in (-1, 1):
        for loc, r, ro in (((s * .4, .02, 1.72), (.19, .12, .19), 0), ((s * .6, -.12, .78), (.17, .17, .34), s * -50), ((s * .38, -.42, .2), (.21, .38, .2), 0)):
            fur(ball(r, loc, mat(c), rot=(0, D(ro), 0)), .05, 1700, c, t, clump=.6)
        ball((.11, .05, .11), (s * .4, -.1, 1.72), mat('#e8c08a', .8))
        ball((.13, .04, .13), (s * .38, -.8, .2), mat('#e8c08a', .8, sheen=.6))
        ball(.065, (s * .17, -.47, 1.46), ink())
        ball(.017, (s * .17 - .02, -.53, 1.49), mat('#fff', emit=1.5))
    mu = ball((.22, .16, .17), (0, -.44, 1.25), mat('#e8c08a', .8, sheen=.6))
    ball((.08, .05, .06), (0, -.6, 1.32), ink())
    tube([(0, -.61, 1.27), (0, -.61, 1.2)], .012, ink())
    smile(mu, 0, 1.22, .08, .05, .012)
    for s in (-1, 1):
        ball((.2, .08, .14), (s * .17, -.47, .98), mat('#3b7bd6', .4, sheen=.5), rot=(0, s * D(-15), 0))
    ball(.075, (0, -.52, .98), mat('#245aa8', .4))


@card('toys', 'Building blocks', 'Byggklossar', rot=12)
def blocks():
    for (x, y, z, a, c, ch, cc) in ((-.44, 0, .4, -6, '#ffcc33', 'A', '#d03030'), (.44, .05, .4, 8, '#e84545', 'B', '#ffffff'), (0.02, 0, 1.21, 14, '#3f8fe8', 'C', '#ffe14d')):
        with group('b', (x, y, z), (0, 0, D(a))):
            box((.8, .8, .8), m=mat(c, .35, coat=.5), bevel=.06)
            for r in (0, 90, -90):
                with group('f', rot=(0, 0, D(r))):
                    slab(rrect(.6, .6, .08), .03, (0, -.4, 0), wood('#f0d5a6', '#e2bf88'), bevel=.01)
                    text(ch if r == 0 else {'A': '3', 'B': '7', 'C': '?'}[ch], .5, (0, -.42, 0), mat(cc, .3, coat=.6), .02)
    slab([(-.4, 0), (.4, 0), (0, .5)], .5, (0, 0, 1.62), mat('#5cc04a', .35, coat=.5), bevel=.05, rot=(0, 0, D(-8)))


@card('toys', 'Beach-proof ball', 'Badboll')
def ball_toy():
    cols = ['#e84545', '#ffffff', '#3f8fe8', '#ffffff', '#ffcc33', '#ffffff']
    with group('b', (0, 0, 1), (D(35), D(20), 0)):
        for i in range(6):
            o = ball(1, m=mat(cols[i], .15, coat=1), seg=48)
            bm = bmesh.new()
            bm.from_mesh(o.data)
            kill = [f for f in bm.faces if not (i / 6 <= ((math.atan2(f.calc_center_median().y, f.calc_center_median().x) / (2 * PI)) % 1) < (i + 1) / 6)]
            bmesh.ops.delete(bm, geom=kill, context='FACES')
            bm.to_mesh(o.data)
            bm.free()
            a = i / 6 * 2 * PI
            tube([(math.sin(t) * math.cos(a) * 1.0, math.sin(t) * math.sin(a) * 1.0, math.cos(t)) for t in [PI * k / 14 for k in range(15)]], .012, mat('#e8e8e8', .2, coat=1), sub=2)
        cyl(.2, .06, (0, 0, .99), mat('#ffffff', .15, coat=1))
        cyl(.07, .1, (0, 0, 1.02), mat('#e0e0e0', .15, coat=1))


@card('toys', 'Spinning top', 'Snurra')
def spintop():
    with group('t', (0, 0, 0), (0, D(13), 0)):
        for prof, c in (([(0, 0), (.05, .03), (.2, .35), (.5, .6)], '#ffcc33'), ([(.5, .6), (.85, .8), (.98, .98)], '#e84545'), ([(.98, .98), (.96, 1.08), (.8, 1.2)], '#ffffff'), ([(.8, 1.2), (.5, 1.32), (.2, 1.42), (0, 1.44)], '#3f8fe8')):
            lathe(prof, m=mat(c, .12, coat=1))
        for i in range(10):
            a = i * .628
            slab(star2d(5, .1, .045), .02, (.9 * math.cos(a), .9 * math.sin(a), .9), gold(), rot=(D(-40), 0, a + PI / 2), bevel=.005)
        cyl(.06, .55, (0, 0, 1.6), chrome())
        ball(.15, (0, 0, 1.92), mat('#5cc04a', .12, coat=1))
        torus(.98, .035, (0, 0, .98), gold())


@card('toys', 'Choo-choo train', 'Tuff-tuff-tåg', rot=-40)
def train():
    r, b, k, g = mat('#e23b3b', .2, coat=.9), mat('#2f6fd0', .2, coat=.9), mat('#2a2c34', .3, coat=.5), gold()
    box((.75, 1.9, .16), (0, 0, .42), k, bevel=.05)
    cyl(.36, 1.05, (0, -.38, .85), r, rot=(D(90), 0, 0), bevel=.06)
    for y in (-.75, -.35, .05):
        torus(.365, .025, (0, y, .85), g, rot=(D(90), 0, 0))
    cyl(.3, .06, (0, -.93, .85), g, rot=(D(90), 0, 0))
    ball((.05, .03, .05), (-.11, -.97, .92), ink())
    ball((.05, .03, .05), (.11, -.97, .92), ink())
    tube([(-.13, -.97, .76), (0, -.98, .7), (.13, -.97, .76)], .018, ink())
    box((.72, .7, .85), (0, .5, .95), b, bevel=.06)
    box((.86, .85, .1), (0, .5, 1.42), r, bevel=.045)
    for s in (-1, 1):
        box((.02, .36, .32), (s * .365, .5, 1.12), mat('#ffe9a0', .1, emit=.6), bevel=.01)
        for y, rr in ((-.62, .22), (-.12, .22), (.5, .34)):
            cyl(rr, .1, (s * .43, y, rr), mat('#ffcc33', .25, coat=.8), rot=(0, D(90), 0))
            cyl(rr * .72, .12, (s * .43, y, rr), r, rot=(0, D(90), 0))
            ball(.05, (s * .5, y, rr), g)
        tube([(s * .52, -.62, .2), (s * .52, .5, .24)], .03, chrome(), smooth=False)
    cyl(.11, .35, (0, -.65, 1.32), k)
    cyl(.12, .16, (0, -.65, 1.55), k, r2=.2)
    ball((.12, .12, .14), (0, -.2, 1.22), g)
    for i, (y, z, rr) in enumerate(((-.62, 1.82, .16), (-.45, 2.0, .2), (-.2, 2.18, .24))):
        displace(ball(rr, (0, y, z), mat('#ffffff', .9, sss=.4, coat=0)), .1, .15)
    slab([(-.4, 0), (.4, 0), (.25, .22), (-.25, .22)], .12, (0, -1.0, .2), g, rot=(D(-30), 0, 0))


@card('toys', 'Tin robot', 'Plåtrobot')
def robot():
    t, r = mat('#62b8c9', .25, metal=.7, coat=.5), mat('#e84a3a', .3, coat=.8)
    box((.9, .6, .85), (0, 0, .95), t, bevel=.08)
    box((.7, .55, .52), (0, 0, 1.7), t, bevel=.08)
    cyl(.14, .16, (0, 0, 1.41), chrome())
    slab(rrect(.6, .42, .06), .04, (0, -.31, 1.05), mat('#23263a', .3, coat=1))
    for i, c in enumerate(('#ff5a4a', '#ffd23a', '#6ee06a')):
        ball((.065, .04, .065), (-.18 + i * .18, -.34, 1.15), mat(c, .1, coat=1, emit=.8))
    tube([(-.22, -.34, .95), (-.1, -.34, .95), (-.04, -.34, 1.02), (.04, -.34, .9), (.1, -.34, .95), (.22, -.34, .95)], .014, mat('#6ee06a', emit=2), smooth=False)
    for s in (-1, 1):
        cyl(.12, .08, (s * .17, -.28, 1.77), chrome(), rot=(D(90), 0, 0))
        ball((.085, .05, .085), (s * .17, -.31, 1.77), mat('#fff27a', emit=2))
        ball((.03, .02, .03), (s * .17, -.36, 1.77), ink())
        cyl(.08, .1, (s * .39, 0, 1.7), r, rot=(0, D(90), 0))
        for k in range(5):
            torus(.085, .04, (s * (.52 + .02 * k), 0, 1.2 - k * .09), chrome())
        torus(.13, .05, (s * .62, 0, .66), r, rot=(D(90), 0, 0), arc=4.6)
        cyl(.13, .3, (s * .24, 0, .38), chrome())
        box((.34, .55, .22), (s * .24, -.06, .13), r, bevel=.07)
    box((.36, .03, .1), (0, -.28, 1.54), mat('#23263a'), bevel=.01)
    for i in range(5):
        box((.03, .04, .1), (-.13 + i * .065, -.29, 1.54), chrome(), bevel=.005)
    tube([(0, 0, 1.95), (0, 0, 2.18)], .025, chrome(), smooth=False)
    ball(.075, (0, 0, 2.22), r)
    torus(.13, .035, (.0, .42, 1.0), gold(), rot=(0, D(90), 0))


@card('toys', 'Rocket', 'Raket')
def rocket():
    with group('r', rot=(0, D(10), 0)):
        lathe([(.3, .35), (.46, .6), (.5, 1.0), (.4, 1.55), (.3, 1.75)], m=mat('#fbf7f0', .15, coat=1))
        lathe([(.3, 1.75), (.2, 1.95), (.06, 2.15), (0, 2.2)], m=mat('#e23b3b', .15, coat=1))
        torus(.44, .035, (0, 0, .58), mat('#e23b3b', .15, coat=1))
        cyl(.26, .14, (0, 0, .3), mat('#555a66', .3, metal=.8), r2=.3)
        torus(.2, .05, (0, -.47, 1.2), gold(), rot=(D(88), 0, 0))
        ball((.19, .08, .19), (0, -.45, 1.2), mat('#5fc8ff', .05, coat=1))
        ball((.03, .02, .05), (-.07, -.525, 1.27), mat('#fff', emit=1))
        for a in (-90, 30, 150):
            with group('f', rot=(0, 0, D(a + 90))):
                slab([(.38, .9), (.95, .35), (.95, 0), (.75, .15), (.36, .45)], .09, m=mat('#3f8fe8', .15, coat=1), bevel=.035)
        for h, r, c in ((.5, .22, '#ff7a1e'), (.38, .15, '#ffd23a'), (.24, .08, '#fff8d0')):
            cone(r, h, (0, 0, .24 - h / 2), mat(c, .5, emit=2.5), rot=(D(180), 0, 0))
    for x, y, r in ((-.45, -.1, .2), (.25, -.15, .24), (-.15, -.25, .22), (.0, .2, .25), (.55, .05, .16), (-.7, .05, .14)):
        displace(ball(r, (x - .05, y, -.12), mat('#fff', .9, sss=.4, coat=0)), .1, .15)


@card('toys', 'Crayons', 'Kritor')
def crayons():
    lathe([(0, 0), (.6, 0), (.62, .1), (.62, .95), (.57, .95), (.55, .1), (0, .08)], m=mat('#ffcc33', .3, coat=.6), smooth_profile=False)
    for z in (.15, .8):
        torus(.625, .025, (0, 0, z), mat('#e23b3b', .3, coat=.6))
    slab(star2d(5, .22, .1), .05, (0, -.63, .48), mat('#e23b3b', .2, coat=1), bevel=.015)
    cs = ['#e23b3b', '#3f8fe8', '#5cc04a', '#a05ad6', '#ff8a1e', '#ff7fb2', '#2bb8b0']
    for i, c in enumerate(cs):
        a = i * 2 * PI / 6
        r = 0 if i == 6 else .34
        with group('c', (r * math.cos(a), r * math.sin(a), .1), (D(-9 * math.sin(a)), D(9 * math.cos(a)), 0)):
            h = 1.35 + .2 * math.sin(i * 2.4)
            cyl(.12, h, (0, 0, h / 2), mat(c, .5), bevel=.02)
            cyl(.125, h * .62, (0, 0, h * .56), mat(c, .7, pattern='stripesz', color2='#fff3dc', pscale=.9), bevel=.01)
            cyl(.1, .22, (0, 0, h + .1), mat(c, .35, coat=.5), r2=.035, bevel=.02)


@card('toys', 'Jack-in-the-box', 'Gubben i lådan', rot=14)
def jackbox():
    for i, c in enumerate(('#e23b3b', '#ffcc33', '#3f8fe8', '#5cc04a')):
        with group('s', (0, 0, .42), (0, 0, D(90 * i))):
            slab(rrect(.92, .8, .05), .08, (0, -.44, 0), mat(c, .3, coat=.7), bevel=.025)
            slab(star2d(5, .26, .12), .04, (0, -.5, 0), mat('#fff', .3, coat=.7), bevel=.012)
    box((.9, .9, .06), (0, 0, .06), mat('#e23b3b', .3), bevel=.02)
    box((.95, .08, .85), (0, .72, 1.12), mat('#ffcc33', .3, coat=.7), rot=(D(-28), 0, 0), bevel=.03)
    pts = [(.2 * math.cos(t), .2 * math.sin(t), .5 + t * .021) for t in [i * .45 for i in range(64)]]
    tube(pts, .03, chrome(), sub=2, seg=8)
    h = ball((.33, .31, .33), (0, 0, 1.6), mat('#ffd9b8', .4, sss=.2))
    ball(.1, (0, -.33, 1.58), mat('#e23b3b', .1, coat=1))
    eyes(h, .13, 1.7, .07, look_x=.1)
    smile(h, 0, 1.45, .17, .09, .025, mat('#c0202a'))
    for s in (-1, 1):
        ball((.06, .02, .05), (s * .24, -.24, 1.53), mat('#ff8a8a', .8))
        tube([(s * .1, 0, 1.85), (s * .35, 0, 2.05), (s * .58, 0, 1.85)], [.18, .12, .05], mat('#3f8fe8' if s < 0 else '#5cc04a', .4))
        ball(.08, (s * .6, 0, 1.8), gold())
    for i in range(12):
        a = i * .5236
        ball((.13, .05, .06), (.24 * math.cos(a), .24 * math.sin(a), 1.3), mat('#ffcc33' if i % 2 else '#fff', .5), rot=(0, 0, a))
    tube([(.5, 0, .42), (.68, 0, .42), (.68, -.0, .62)], .03, chrome(), smooth=False)
    ball(.08, (.68, 0, .66), mat('#e23b3b', .2, coat=1))


@card('toys', 'Xylophone', 'Xylofon', tilt=36)
def xylophone():
    cols = ['#e23b3b', '#ff8a1e', '#ffd23a', '#5cc04a', '#2bb8b0', '#3f8fe8', '#a05ad6']
    for s in (-1, 1):
        box((2.1, .12, .16), (0, s * .38, .1), wood(), rot=(0, 0, s * D(-7)), bevel=.03)
    for i, c in enumerate(cols):
        l = 1.5 - i * .13
        x = -.87 + i * .29
        box((.25, l, .08), (x, 0, .24), mat(c, .15, metal=.35, coat=.9), bevel=.035)
        for s in (-1, 1):
            cyl(.035, .05, (x, s * (l / 2 - .28), .295), chrome())
    for x, a, c in ((-.2, 28, '#e23b3b'), (.35, -20, '#3f8fe8')):
        with group('m', (x, -.1, .45), (D(4), 0, D(a))):
            cyl(.03, 1.3, (0, -.2, 0), wood('#e0b070', '#c89050'), rot=(D(90), 0, 0))
            ball(.12, (0, .48, 0), mat(c, .12, coat=1))


@card('toys', 'Kite', 'Drake')
def kite():
    with group('k', (0, 0, .5), (D(-10), D(14), 0)):
        for poly, c in (([(0, .9), (0, 2.0), (-.7, 1.3), (-.7, 1.3)], '#e23b3b'), ([(0, .9), (.7, 1.3), (0, 2.0)], '#ffcc33'), ([(0, .0), (.7, 1.3), (0, 1.3)], '#3f8fe8'), ([(0, .0), (0, 1.3), (-.7, 1.3)], '#5cc04a')):
            p = list(dict.fromkeys(poly))
            if c in ('#e23b3b', '#ffcc33'):
                p = [(0, 1.3)] + [q for q in p if q != (0, .9)]
            slab(p, .035, m=mat(c, .5, sheen=.3), bevel=.008)
        tube([(0, -.03, 0), (0, -.03, 2.0)], .025, wood(), smooth=False)
        tube([(-.7, -.03, 1.3), (.7, -.03, 1.3)], .025, wood(), smooth=False)
        for s in (-1, 1):
            ball((.09, .03, .11), (s * .2, -.05, 1.45), mat('#fff', .2, coat=1))
            ball((.05, .02, .06), (s * .19, -.08, 1.44), ink())
        tube([(-.2, -.05, 1.12), (0, -.05, 1.02), (.2, -.05, 1.12)], .025, ink())
        pts = [(0, 0, 0), (.25, 0, -.25), (-.1, 0, -.5), (.35, 0, -.75), (.8, 0, -.6), (1.0, 0, -.3)]
        tube(pts, .015, mat('#fff'))
        for (x, _, z), c in zip(pts[1:], ('#e23b3b', '#ffcc33', '#3f8fe8', '#5cc04a', '#ff7fb2')):
            for s in (-1, 1):
                cone(.09, .2, (x + s * .1, -.02, z), mat(c, .5), rot=(0, s * D(-90), 0))


from cards2 import *  # noqa: E402,F401,F403  (the other six kids' decks)
from cards3 import *  # noqa: E402,F401,F403  (the grown-up series)
