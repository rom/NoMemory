"""The other six decks: garden, club, beach, home, sweden and space."""
from cards import *  # noqa: F403  (helpers defined before this module is imported)

# =============================== garden ===============================================


@card('garden', 'Garden gnome', 'Trädgårdstomte')
def gnome():
    blob([((0, 0, .5), (.52, .46, .5))], mat('#2f6fd0', .3, coat=.6))
    torus(.5, .07, (0, 0, .5), mat('#3a2418', .3, coat=.6))
    box((.2, .06, .16), (0, -.5, .5), gold(), bevel=.02)
    h = ball((.38, .36, .36), (0, -.02, 1.12), mat('#ffc9a3', .35, sss=.25, coat=.3))
    for i in range(9):
        a = (i - 4) * .27
        tube([(.34 * math.sin(a), -.3 * math.cos(a) - .02, 1.12), (.36 * math.sin(a), -.44 * math.cos(a), .9), (.22 * math.sin(a), -.5 * math.cos(a), .58 + abs(a) * .22)], [.1, .12, .03], mat('#fffaf2', .6, sss=.2))
    for s in (-1, 1):
        tube([(0, -.4, 1.06), (s * .15, -.45, 1.04), (s * .32, -.4, 1.12)], [.07, .06, .015], mat('#fffaf2', .6))
        ball((.17, .27, .12), (s * .22, -.2, .1), mat('#4a2a18', .3, coat=.7))
        tube([(s * .44, 0, .82), (s * .66, -.12, .6), (s * .5, -.42, .55)], [.14, .13, .1], mat('#2f6fd0', .3, coat=.6))
        ball(.1, (s * .46, -.5, .55), mat('#e23b3b', .4))
    ball(.1, (0, -.42, 1.13), mat('#ff9a86', .3, sss=.4, coat=.5))
    eyes(h, .13, 1.2, .05, white=False)
    lathe([(.41, 0), (.42, .08), (.3, .4), (.15, .75), (.03, 1.02), (0, 1.03)], (0, 0, 1.28), mat('#e02a2a', .35, coat=.5), rot=(D(6), D(-5), 0))
    torus(.4, .05, (0, 0, 1.3), mat('#c01f1f', .4))
    tube([(.5, -.55, .02), (.5, -.55, 1.5)], .03, wood(), smooth=False)
    for k in (-1, 0, 1):
        tube([(.5 + k * .1, -.55, 1.45), (.5 + k * .12, -.55, 1.75)], .018, chrome(), smooth=False)
    box((.28, .04, .05), (.5, -.55, 1.47), chrome(), bevel=.015)


@card('garden', 'Watering can', 'Vattenkanna')
def wateringcan():
    m = mat('#2fae9a', .22, metal=.3, coat=.9)
    lathe([(0, 0), (.55, 0), (.58, .05), (.52, .9), (.48, .95), (.44, .9), (.46, .1), (0, .08)], m=m, smooth_profile=False)
    for z in (.12, .82):
        torus(.565 - z * .05, .03, (0, 0, z), gold())
    tube([(-.48, 0, .25), (-.85, 0, .6), (-1.15, 0, 1.1)], [.12, .08, .06], m)
    cyl(.07, .2, (-1.2, 0, 1.18), gold(), rot=(0, D(-35), 0), r2=.2)
    tube([(.42, 0, .85), (.85, 0, .95), (.95, 0, .55), (.52, 0, .22)], .055, m)
    tube([(-.3, 0, .9), (-.15, 0, 1.4), (.2, 0, 1.4), (.35, 0, .9)], .05, m)
    for x, z, c in ((-.1, .5, '#ff7fb2'), (.2, .35, '#ffd23a'), (-.25, .28, '#fff')):
        y = -.55
        for i in range(5):
            a = i * 1.2566
            ball((.07, .02, .07), (x + .08 * math.cos(a), y, z + .08 * math.sin(a)), mat(c, .3, coat=.6))
        ball((.05, .03, .05), (x, y - .02, z), mat('#ff9a1e', .3))
    for i in range(7):
        ball((.03, .03, .045), (-1.3 - i * .03 + .05 * (i % 3), .06 * (i % 3 - 1), 1.05 - i * .15), mat('#aee6ff', .02, coat=1, sss=.3))


@card('garden', 'Sunflower', 'Solros')
def sunflower():
    tube([(0, .1, 0), (.05, .1, .6), (0, .05, 1.35)], [.05, .045, .05], mat('#5cae3e', .5))
    leaf(.7, .24, (0, .1, .35), (D(20), D(65), 0), '#4caf50', .3)
    leaf(.6, .2, (.04, .1, .55), (D(20), D(-60), 0), '#5cc04a', .3)
    with group('head', (0, 0, 1.5), (D(-12), 0, 0)):
        for ring, n, l, c in ((0, 16, .55, '#ffb81e'), (1, 16, .47, '#ffd83a')):
            for i in range(n):
                a = 2 * PI * (i + ring * .5) / n
                with group('p', (.26 * math.cos(a), -.02 * ring, .26 * math.sin(a)), (0, PI / 2 - a, 0)):
                    leaf(l, .11, c=c, bend=.12)
        ball((.36, .14, .36), (0, -.05, 0), mat('#5a3214', .7))
        for i in range(120):
            r, a = .33 * math.sqrt(i / 120), i * 2.39996
            ball(.022, (r * math.cos(a), -.05 - .14 * math.sqrt(1 - (r / .36) ** 2), r * math.sin(a)), mat('#8a5a24' if i > 60 else '#c98a2a', .5), seg=8)
    lathe([(0, 0), (.38, 0), (.48, .42), (.54, .42), (.54, .55), (.46, .55), (0, .5)], (0, .1, -.5), mat('#d2693c', .7, bump=.2), smooth_profile=False)


@card('garden', 'Hug-me cactus', 'Kramgo kaktus')
def cactus():
    g = mat('#4fae5a', .4, coat=.3, sss=.1)
    lathe([(0, 0), (.42, 0), (.52, .45), (.6, .45), (.6, .62), (.5, .62), (0, .56)], m=mat('#e8713c', .5, coat=.3), smooth_profile=False)
    slab([(-.3, 0), (-.15, .12), (0, 0), (.15, .12), (.3, 0), (.15, -.12), (0, 0), (-.15, -.12)][:4] + [(.3, 0), (.15, -.12), (0, -.02), (-.15, -.12)], .03, (0, -.5, .26), mat('#ffe9c0', .4), rot=(D(12), 0, 0), bevel=.008)
    cyl(.48, .06, (0, 0, .58), mat('#5a3a24', .9, bump=1, bscale=14))
    b = blob([((0, 0, 1.15), (.34, .32, .68)), ((0, 0, .8), (.32, .3, .35))], g)
    tube([(.25, 0, 1.05), (.62, 0, 1.08), (.68, 0, 1.42)], [.14, .14, .13], g)
    tube([(-.25, 0, 1.2), (-.6, 0, 1.22), (-.68, 0, 1.62)], [.13, .13, .12], g)
    random.seed(3)
    for i in range(80):
        p, n = surf(b, -.3 + .6 * random.random(), .75 + random.random())
        if n.y < -.15:
            cyl(.006, .1, p + n * .04, mat('#fff8d8', .4), rot=Vector(n).to_track_quat('Z', 'Y').to_euler(), seg=6, bevel=0, r2=.001)
    eyes(b, .13, 1.4, .06, white=False)
    smile(b, 0, 1.28, .09, .05)
    for i in range(7):
        a = i * .8976
        ball((.12, .05, .07), (.1 * math.cos(a), .1 * math.sin(a), 1.86), mat('#ff5a9a', .4, sss=.3), rot=(0, D(-30), a))
    ball(.06, (0, 0, 1.89), mat('#ffd23a', .4))


@card('garden', 'Suspicious mushroom', 'Misstänkt svamp')
def mushroom():
    s = blob([((0, 0, .45), (.36, .34, .5)), ((0, 0, .12), (.44, .42, .18))], mat('#fff4e0', .5, sss=.3))
    lathe([(0, .02), (.5, -.04), (.88, 0), (.95, .08), (.82, .45), (.45, .72), (0, .8)], (0, 0, .85), mat('#e0282a', .12, coat=1, sss=.1))
    lathe([(0, 0), (.85, 0), (.4, -.05), (0, -.06)], (0, 0, .86), mat('#ffe9cc', .7))
    random.seed(12)
    for a, t, r in ((-1.57, .55, .15), (-.7, .85, .12), (-2.4, .9, .13), (-1.3, 1.1, .08), (-1.9, 1.15, .1), (0, .6, .13), (3.1, .6, .12), (-1.1, .2, .1), (1.2, .7, .14), (-2.0, .25, .07), (-.2, 1.1, .09)):
        x, y, z = .93 * math.sin(t) * math.cos(a), .93 * math.sin(t) * math.sin(a), .88 + .78 * math.cos(t) ** .9
        ball((r, r, .035), (x, y, z), mat('#fffaf0', .5), rot=(0, t * .9, a))
    torus(.36, .06, (0, 0, .68), mat('#fff', .6, sss=.2), scale=(1, 1, .5))
    eyes(s, .14, .5, .075, look_x=.45)
    tube([(-.08, -.36, .3), (.02, -.37, .31), (.1, -.35, .34)], .015, ink())
    for x in (-.65, -.5, .6, .72, .5):
        leaf(.4, .05, (x, -.2 + abs(x) * .2, 0), (D(-10), D(x * 30), 0), '#5cc04a', .3)


@card('garden', 'Carrot (it saw you)', 'Morot (den såg dig)')
def carrot():
    lathe([(0, 0), (.05, .04), (.2, .5), (.36, 1.1), (.38, 1.32), (.2, 1.44), (0, 1.42)], m=mat('#ff7a14', .35, coat=.5, sss=.2))
    c = bpy.context.scene.objects[-1]
    for z, x, w in ((.4, -.05, .1), (.62, .1, .1), (.8, -.18, .12), (.35, .06, .06), (.98, .22, .1)):
        p, n = surf(c, x, z)
        tube([p + Vector((-w, .015, 0)), p + Vector((0, -.012, -.01)), p + Vector((w, .015, 0))], .013, mat('#d85a08', .5))
    eyes(c, .13, 1.12, .085)
    tube([(-.09, -.37, .94), (0, -.375, .91), (.09, -.37, .94)], .016, ink())
    for i in range(9):
        a = i * .698
        with group('t', (.07 * math.cos(a), .07 * math.sin(a), 1.4), (D(-18 * math.sin(a)), D(18 * math.cos(a)), 0)):
            h = .6 + .15 * math.sin(i * 2)
            tube([(0, 0, 0), (.02, 0, h * .5), (.05, 0, h)], [.03, .022, .012], mat('#5cae3e', .5))
            for k in range(5):
                for s in (-1, 1):
                    leaf(.2, .06, (0, 0, h * (.35 + k * .14)), (0, s * D(50), 0), '#5cc04a', .1)


@card('garden', 'Tulip', 'Tulpan')
def tulip():
    tube([(0, 0, 0), (.04, 0, .6), (0, 0, 1.2)], .045, mat('#5cae3e', .5))
    leaf(1.15, .2, (0, 0, 0), (D(8), D(22), 0), '#4caf50', .25)
    leaf(1.0, .18, (0, .02, 0), (D(8), D(-26), 0), '#5cc04a', .25)
    for ring, r, sc in ((0, .17, 1), (1, .2, .95)):
        for i in range(3):
            a = 2 * PI * i / 3 + ring * PI / 3 + .5
            ball((.27, .12, .46 * sc), (r * math.cos(a), r * math.sin(a), 1.55), mat('#ff4f8a' if ring else '#ff2f70', .3, coat=.5, sss=.35), rot=(D(10), 0, a + PI / 2))
    ball((.26, .26, .3), (0, 0, 1.4), mat('#ff2f70', .3, coat=.5))


@card('garden', 'Birdhouse', 'Fågelholk', rot=16)
def birdhouse():
    slab([(-.42, 0), (.42, 0), (.42, .7), (0, 1.12), (-.42, .7)], .75, (0, 0, .75), mat('#4ab0e0', .5, pattern='planks', color2='#2f87b8', pscale=2), bevel=.03)
    for s in (-1, 1):
        box((.82, .95, .08), (s * .29, 0, 1.68), mat('#e84a4a', .4, coat=.3), rot=(0, s * D(45), 0), bevel=.03)
    cyl(.17, .06, (0, -.37, 1.25), mat('#1b1420', .9), rot=(D(90), 0, 0))
    torus(.18, .03, (0, -.4, 1.25), mat('#fff3dc', .4), rot=(D(90), 0, 0))
    cyl(.03, .28, (0, -.5, .98), wood(), rot=(D(90), 0, 0))
    cyl(.07, .78, (0, 0, .38), wood())
    ball((.16, .15, .15), (0, -.42, 1.27), mat('#ffb01e', .6))
    cone(.05, .12, (0, -.6, 1.25), mat('#ff6a1e', .3), rot=(D(90), 0, 0))
    for s in (-1, 1):
        ball(.03, (s * .07, -.55, 1.31), ink())
    slab([(-.14, .1), (0, -.08), (.14, .1), (.07, .17), (0, .11), (-.07, .17)], .03, (0, -.4, 1.56), mat('#fff', .4), bevel=.01)
    for x in (-.3, -.1, .15, .32):
        leaf(.35, .05, (x, -.2, 0), (0, D(x * 60), 0), '#5cc04a', .2)


@card('garden', 'Pumpkin', 'Pumpa')
def pumpkin():
    for i in range(10):
        a = 2 * PI * i / 10
        ball((.42, .36, .66), (.5 * math.cos(a), .5 * math.sin(a), .66), mat('#ff8416', .3, coat=.5, sss=.15), rot=(0, 0, a))
    tube([(0, 0, 1.15), (.02, 0, 1.4), (.14, 0, 1.62), (.26, 0, 1.66)], [.14, .1, .08, .1], mat('#5f8a34', .6, bump=.4))
    with group('g', (0, -.02, 0)):
        for s in (-1, 1):
            slab([(-.13, -.1), (.13, -.1), (0, .13)], .08, (s * .27, -.86, .84), mat('#3a1604', .6), rot=(0, 0, s * D(16)), bevel=.02)
        slab([(-.42, .06), (-.25, -.06), (-.1, .0), (0, -.1), (.1, 0), (.25, -.06), (.42, .06), (.22, -.2), (0, -.26), (-.22, -.2)], .1, (0, -.86, .5), mat('#3a1604', .6), bevel=.015)
    leaf(.5, .24, (.05, -.05, 1.25), (D(65), 0, D(35)), '#5cae3e', .4)
    tube([(.0, 0, 1.25), (-.3, -.2, 1.4), (-.45, -.25, 1.25), (-.35, -.3, 1.15), (-.5, -.35, 1.05)], .02, mat('#6fbf4a', .5))


@card('garden', 'Apple with a tenant', 'Äpple med hyresgäst')
def apple():
    lathe([(0, .1), (.25, .0), (.6, .25), (.8, .8), (.68, 1.25), (.35, 1.4), (.1, 1.28), (0, 1.2)], m=mat('#d9202c', .1, coat=1, sss=.1, pattern='noise', color2='#ff6a3a', pscale=1.3))
    a = bpy.context.scene.objects[-1]
    tube([(0, 0, 1.2), (.03, 0, 1.5), (.12, 0, 1.68)], [.035, .03, .045], mat('#6a4020', .6))
    leaf(.55, .18, (.05, 0, 1.45), (D(20), D(60), 0), '#5cc04a', .25)
    p, n = surf(a, -.3, .75)
    cyl(.15, .06, p, mat('#5a1410', .8), rot=(n).to_track_quat('Z', 'Y').to_euler())
    g = mat('#9be04a', .25, coat=.7, sss=.3)
    for i, q in enumerate(((-.32, -.72, .75), (-.4, -.95, .78), (-.48, -1.08, .92), (-.5, -1.08, 1.08))):
        ball(.13 - (i == 0) * .01, q, g)
    for s in (-1, 1):
        ball(.055, (-.5 + s * .06, -1.19, 1.13), mat('#fff', .1, coat=1))
        ball(.028, (-.5 + s * .06, -1.235, 1.13), ink())
        tube([(-.5 + s * .05, -1.08, 1.18), (-.5 + s * .1, -1.1, 1.32)], .012, ink())
    cyl(.09, .1, (-.5, -1.06, 1.24), mat('#23263a', .4), bevel=.01)
    cyl(.14, .02, (-.5, -1.06, 1.2), mat('#23263a', .4), bevel=.005)


@card('garden', 'Wheelbarrow', 'Skottkärra', rot=-30)
def wheelbarrow():
    m = mat('#2f9e5a', .25, coat=.8)
    o = box((.95, 1.2, .55), (0, 0, .85), m, bevel=0)
    for v in o.data.vertices:
        if v.co.z < 0:
            v.co.x *= .6
            v.co.y = v.co.y * .6 + .08
    _ = o.modifiers.new('b', 'BEVEL')
    _.width, _.segments = .05, 3
    displace(ball((.42, .52, .25), (0, 0, 1.12), mat('#5a3a24', .95, bump=1, bscale=10)), .12, .2)
    for x, y, c in ((-.18, -.15, '#ff5a8a'), (.2, .05, '#ffd23a'), (-.05, .3, '#a05ad6'), (.12, -.32, '#ffffff')):
        tube([(x, y, 1.2), (x, y, 1.55)], .02, mat('#5cae3e'))
        leaf(.25, .07, (x, y, 1.25), (0, D(50), 0))
        for i in range(6):
            a = i * 1.047
            ball((.08, .03, .055), (x + .085 * math.cos(a), y - .02, 1.6 + .085 * math.sin(a)), mat(c, .4, sss=.2), rot=(0, -a, 0))
        ball(.05, (x, y - .04, 1.6), mat('#ff9a1e'))
    cyl(.28, .12, (0, -.95, .28), mat('#2a2a30', .6), rot=(0, D(90), 0))
    cyl(.17, .14, (0, -.95, .28), gold(), rot=(0, D(90), 0))
    for s in (-1, 1):
        tube([(s * .12, -.98, .28), (s * .26, -.3, .58), (s * .4, .6, .72), (s * .42, 1.25, .85)], .04, wood())
        cyl(.055, .25, (s * .42, 1.2, .84), mat('#e23b3b', .4), rot=(D(80), 0, 0))
        tube([(s * .33, .35, .62), (s * .36, .45, .02)], .04, chrome(), smooth=False)


@card('garden', 'Rubber boots', 'Gummistövlar', rot=-25)
def boots():
    for s, c, r in ((-1, '#ffcc1e', 0), (1, '#ffcc1e', 8)):
        with group('b', (s * .36, s * .12, 0), (0, 0, D(r))):
            y = mat(c, .12, coat=1, sss=.1)
            blob([((0, .1, .25), (.25, .28, .24)), ((0, -.3, .2), (.24, .33, .19)), ((0, .14, .6), (.23, .25, .4))], y)
            lathe([(.24, 0), (.25, .3), (.3, .62), (.27, .62), (.2, .1)], (0, .14, .65), y, smooth_profile=False)
            torus(.285, .035, (0, .14, 1.26), mat('#e8a800', .15, coat=1))
            slab([(-.28, 0), (.28, 0), (.28, .1), (-.28, .1)], .05, (0, 0, 0), mat('#7a5a10', .5)) if False else None
            blob([((0, .1, .03), (.27, .3, .06)), ((0, -.3, .03), (.26, .36, .06))], mat('#7a5a10', .6), voxel=.03, smooth=2)
            slab([(-.1, 0), (0, -.1), (.1, 0), (.05, .08), (0, .03), (-.05, .08)], .03, (0, -.14, .95), mat('#e23b3b', .2, coat=1), bevel=.01)
    leaf(.8, .2, (-.36, .2, 1.0), (0, D(-15), 0))
    leaf(.75, .18, (-.36, .28, 1.0), (0, D(12), 0), '#5cc04a')
    tube([(-.34, .25, .9), (-.32, .22, 1.75)], .025, mat('#5cae3e'))
    for i in range(8):
        a = i * .785
        ball((.13, .04, .065), (-.32 + .15 * math.cos(a), .18, 1.85 + .15 * math.sin(a)), mat('#fff', .4, sss=.2), rot=(0, -a, 0))
    ball((.09, .05, .09), (-.32, .15, 1.85), mat('#ffb01e'))


# =============================== club ====================================================

@card('club', 'Disco ball', 'Discokula')
def discoball():
    ball(.86, (0, 0, .9), mat('#555a66', .4, metal=.8))
    for i in range(13):
        t = PI * (i + 1) / 14
        n = max(4, int(26 * math.sin(t)))
        for k in range(n):
            a = 2 * PI * k / n
            nn = Vector((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
            box((.18, .03, .165), nn * .87 + Vector((0, 0, .9)), mat(['#eef2ff', '#ffd0f0', '#c8f0ff', '#e8dcff'][(i * 7 + k * 3) % 4], .06, 1), rot=look(nn), bevel=.008, seg=1)
    cyl(.12, .14, (0, 0, 1.8), gold())
    torus(.07, .02, (0, 0, 1.92), gold(), rot=(D(90), 0, 0))


@card('club', 'Electric guitar', 'Elgitarr')
def guitar():
    with group('g', (0, 0, 0), (0, D(24), 0)):
        slab([(0, .02), (.35, .0), (.58, .22), (.45, .55), (.5, .85), (.62, 1.12), (.42, 1.1), (.2, .92), (-.15, .95), (-.35, 1.18), (-.5, 1.0), (-.42, .62), (-.6, .3), (-.4, .04)], .16, m=mat('#e2263a', .08, coat=1), smooth=True, bevel=.05)
        slab([(-.25, .2), (.2, .15), (.3, .5), (.2, .85), (-.1, .8), (-.05, .5)], .02, (0, -.09, 0), mat('#fdf6ea', .2, coat=1), smooth=True, bevel=.006)
        box((.15, .08, 1.45), (0, -.09, 1.5), wood('#c98a4a', '#a56a30'), bevel=.02)
        box((.14, .02, 1.3), (0, -.14, 1.45), mat('#3a2014', .4), bevel=.005)
        for i in range(11):
            box((.14, .012, .012), (0, -.152, .95 + i * .11), chrome(), bevel=0)
        for z in (1.1, 1.32, 1.54):
            cyl(.022, .01, (0, -.151, z), mat('#fff', .2), rot=(D(90), 0, 0), bevel=0)
        slab([(-.1, 0), (.1, 0), (.16, .32), (.02, .42), (-.1, .3)], .08, (0, -.09, 2.2), mat('#e2263a', .08, coat=1), bevel=.02)
        for i in range(6):
            x = -.05 + i * .02
            tube([(x, -.165, .3), (x, -.165, 2.3)], .003, chrome(), smooth=False, seg=5)
            ball(.03, ((-.13 if i < 3 else .17), -.09, 2.26 + (i % 3) * .1), chrome())
        for z in (.42, .62, .8):
            box((.26, .04, .07), (0, -.11, z), mat('#23232a', .3, coat=.8), bevel=.015)
        box((.24, .05, .08), (0, -.11, .28), chrome(), bevel=.02)
        for x, z in ((.24, .3), (.33, .42), (.28, .56)):
            cyl(.04, .05, (x, -.12, z), gold(), rot=(D(90), 0, 0))


@card('club', 'Microphone', 'Mikrofon')
def microphone():
    with group('m', (0, 0, .1), (0, D(22), 0)):
        cyl(.2, 1.15, (0, 0, .6), mat('#23232c', .25, coat=.8), r2=.27, bevel=.05)
        torus(.3, .055, (0, 0, 1.22), gold())
        ball((.4, .4, .42), (0, 0, 1.52), mat('#8a909c', .3, metal=1))
        for i in range(9):
            a = PI * i / 9
            torus(.41, .012, (0, 0, 1.52), chrome(), rot=(D(90), 0, a), seg=40)
        for i in range(1, 9):
            t = PI * i / 9
            torus(.41 * math.sin(t), .012, (0, 0, 1.52 + .42 * math.cos(t)), chrome(), seg=40)
        torus(.42, .04, (0, 0, 1.52), chrome())
        box((.1, .06, .2), (0, -.235, .85), mat('#e23b4e', .2, coat=1), bevel=.025)
        cyl(.1, .12, (0, 0, 0), chrome())
    tube([(-.02, 0, .08), (-.2, -.1, .04), (-.6, -.3, .04), (-.8, .1, .04), (-.4, .4, .04), (.3, .35, .04), (.7, .1, .04)], .035, mat('#23232c', .4))


@card('club', 'Vinyl record', 'Vinylskiva')
def vinyl():
    with group('v', (0, 0, 1.0), (D(-8), 0, D(12))):
        box((1.75, .06, 1.75), (-.16, .1, -.05), mat('#ff7a3a', .5, pattern='checker', color2='#ffcc33', pscale=2.4), bevel=.01, rot=(0, D(-6), 0))
        cyl(.95, .04, (.14, 0, 0), mat('#121216', .18, coat=1), rot=(D(90), 0, 0), bevel=.01, seg=96)
        for i in range(14):
            torus(.4 + i * .038, .008, (.14, -.018, 0), mat('#2a2a32', .15, coat=1), rot=(D(90), 0, 0), seg=90)
        cyl(.32, .05, (.14, -.005, 0), mat('#e23b8a', .3, coat=.6), rot=(D(90), 0, 0), bevel=.005)
        torus(.25, .008, (.14, -.03, 0), mat('#fff'), rot=(D(90), 0, 0))
        cyl(.035, .07, (.14, 0, 0), mat('#fff'), rot=(D(90), 0, 0))
        text('NO', .14, (.14, -.035, .14), mat('#fff'), .005)
        text('MEMORY', .09, (.14, -.035, -.14), mat('#fff'), .005)


@card('club', 'Headphones', 'Hörlurar')
def headphones():
    tube([(.78 * math.cos(t), 0, .95 + .95 * math.sin(t)) for t in [PI * i / 12 for i in range(13)]], .07, mat('#23232c', .3, coat=.7), flat=2)
    tube([(.72 * math.cos(t), 0, .95 + .87 * math.sin(t)) for t in [PI * (.2 + .6 * i / 10) for i in range(11)]], .06, mat('#ff5a9a', .6, sheen=.5), flat=2.2)
    for s in (-1, 1):
        with group('e', (s * .78, 0, .62), (0, 0, s * D(-14))):
            cyl(.44, .2, (0, 0, 0), mat('#38c4d8', .12, coat=1), rot=(0, D(90), 0), bevel=.08)
            cyl(.33, .24, (s * .02, 0, 0), chrome(), rot=(0, D(90), 0))
            cyl(.25, .27, (s * .02, 0, 0), mat('#ff5a9a', .12, coat=1), rot=(0, D(90), 0))
            torus(.32, .13, (-s * .17, 0, 0), mat('#23232c', .7), rot=(0, D(90), 0))
        box((.09, .12, .3), (s * .79, 0, 1.08), chrome(), bevel=.03)
    tube([(-.78, 0, .2), (-.75, -.1, .05), (-.4, -.35, .04), (.1, -.2, .04), (.4, -.5, .04), (.8, -.45, .04)], .025, mat('#23232c', .4))


@card('club', 'Boombox', 'Bergsprängare', rot=12)
def boombox():
    b = mat('#7a3ee0', .2, coat=.9)
    box((2.1, .5, 1.05), (0, 0, .55), b, bevel=.09)
    box((2.0, .06, .95), (0, -.24, .55), mat('#23232c', .4), bevel=.03)
    for s in (-1, 1):
        cyl(.36, .06, (s * .62, -.28, .5), chrome(), rot=(D(90), 0, 0))
        cyl(.31, .08, (s * .62, -.29, .5), mat('#15151a', .6), rot=(D(90), 0, 0))
        for r in (.24, .16):
            torus(r, .018, (s * .62, -.335, .5), mat('#3a3a46', .4), rot=(D(90), 0, 0))
        ball((.11, .08, .11), (s * .62, -.32, .5), mat('#ff5a9a', .15, coat=1))
        cyl(.09, .07, (s * .3, -.29, .88), gold(), rot=(D(90), 0, 0))
    box((.5, .06, .36), (0, -.29, .5), mat('#dfe5ee', .2, metal=.8), bevel=.03)
    box((.4, .05, .2), (0, -.31, .53), mat('#15151a', .1, coat=1), bevel=.02)
    for s in (-1, 1):
        torus(.055, .02, (s * .1, -.34, .53), mat('#fff'), rot=(D(90), 0, 0))
    for i in range(5):
        box((.08, .06, .05), (-.2 + i * .1, -.31, .23), mat(['#ff5a4a', '#ffd23a', '#6ee06a', '#38c4d8', '#fff'][i], .2, coat=1, emit=.3), bevel=.012)
    for i in range(9):
        h = .06 + .1 * abs(math.sin(i * 1.7))
        box((.035, .02, h), (-.18 + i * .045, -.3, .8 + h / 2), mat('#6ee06a' if h < .12 else '#ffd23a', emit=2), bevel=0)
    tube([(-.8, 0, 1.05), (-.78, 0, 1.38), (0, 0, 1.46), (.78, 0, 1.38), (.8, 0, 1.05)], .055, chrome())
    tube([(.9, .15, 1.05), (1.15, .15, 2.0)], .014, chrome(), smooth=False)


@card('club', 'Trumpet', 'Trumpet', rot=10)
def trumpet():
    g = mat('#ffb92e', .12, 1)
    with group('t', (0, 0, .9), (0, D(-14), 0)):
        cyl(.045, 1.4, (.1, 0, .22), g, rot=(0, D(90), 0))
        lathe([(.045, 0), (.06, .3), (.12, .52), (.3, .68), (.46, .72), (.44, .73), (.28, .7), (.05, .5)], (-.6, 0, .22), g, rot=(0, D(-90), 0))
        tube([(.8, 0, .22), (1.0, 0, .22), (1.08, 0, .05), (1.0, 0, -.12), (.6, 0, -.12), (-.35, 0, -.12), (-.5, 0, .0), (-.42, 0, .1)], .045, g)
        tube([(.8, 0, -.12), (.9, 0, -.12)], .06, g)
        for i in range(3):
            x = .0 + i * .2
            cyl(.085, .5, (x, 0, .02), g)
            cyl(.03, .16, (x, 0, .34), chrome())
            cyl(.07, .035, (x, 0, .43), mat('#fff', .1, coat=1))
        cyl(.05, .3, (1.25, 0, .22), chrome(), rot=(0, D(90), 0))
        cyl(.05, .12, (1.42, 0, .22), chrome(), rot=(0, D(90), 0), r2=.11)
        torus(.1, .022, (.58, 0, .36), g, rot=(D(90), 0, 0))
    for x, z, c in ((-1.25, 1.55, '#ff5a9a'), (-.95, 1.85, '#38c4d8')):
        ball((.12, .06, .09), (x, -.1, z), mat(c, .1, coat=1))
        cyl(.018, .42, (x + .1, -.1, z + .2), mat(c, .1, coat=1))
        box((.18, .03, .06), (x + .19, -.1, z + .38), mat(c, .1, coat=1), rot=(0, D(20), 0), bevel=.015)


@card('club', 'Drum kit, one drum', 'Trumset, en trumma')
def drum():
    r = mat('#e2263a', .1, coat=1, metal=.3)
    cyl(.8, .75, (0, 0, .5), r, bevel=.02)
    for z in (.14, .86):
        torus(.81, .05, (0, 0, z), chrome())
    cyl(.78, .03, (0, 0, .88), mat('#fffaf0', .5, sss=.2), bevel=.005)
    for i in range(10):
        a = i * .628
        box((.07, .07, .24), (.84 * math.cos(a), .84 * math.sin(a), .5), chrome(), rot=(0, 0, a), bevel=.02)
        tube([(.87 * math.cos(a), .87 * math.sin(a), .12), (.87 * math.cos(a), .87 * math.sin(a), .88)], .012, chrome(), smooth=False, seg=8)
    slab(star2d(5, .24, .11), .03, (0, -.8, .5), gold(), bevel=.01)
    for s in (-1, 1):
        with group('s', (s * .1, -.05, .95), (0, 0, s * D(35))):
            tube([(0, .7, .28), (0, -.55, .03)], [.035, .022], wood('#f0cf98', '#d8ab66'), smooth=False)
            ball((.045, .07, .045), (0, -.58, .03), wood('#f0cf98', '#d8ab66'))


@card('club', 'Mixtape', 'Blandband', rot=0)
def cassette():
    with group('c', (0, 0, .75), (D(-6), D(-9), 0)):
        slab(rrect(2.1, 1.35, .1), .26, m=mat('#ff8a3a', .25, coat=.8), bevel=.04)
        slab(rrect(1.8, .85, .07), .03, (0, -.13, .12), mat('#fff6e0', .5), bevel=.01)
        for i, c in enumerate(('#e23b4e', '#ffcc33', '#2bb8b0')):
            box((1.8, .02, .07), (0, -.148, -.1 - i * .07), mat(c, .5), bevel=0)
        slab(rrect(1.05, .36, .16), .03, (0, -.15, .1), mat('#3a3a46', .2, coat=1), bevel=.01)
        for s in (-1, 1):
            cyl(.13, .05, (s * .33, -.16, .1), mat('#fff', .3), rot=(D(90), 0, 0))
            for i in range(6):
                a = i * 1.047
                box((.03, .04, .05), (s * .33 + .1 * math.cos(a), -.175, .1 + .1 * math.sin(a)), mat('#3a3a46'), rot=(0, -a, 0), bevel=0)
        text('BEST OF ???', .16, (0, -.15, .41), mat('#23263a', .6), .006)
        slab([(-.62, 0), (.62, 0), (.52, .24), (-.52, .24)], .32, (0, 0, -.67), mat('#e8722a', .3, coat=.6), bevel=.02)
    tube([(-.3, -.1, .12), (-.5, -.4, .05), (.1, -.5, .05), (.5, -.35, .05), (.9, -.5, .05), (1.2, -.2, .05)], .02, mat('#4a2a1a', .2, coat=1), flat=2.4)


@card('club', 'Platform shoe', 'Platåsko', rot=-68)
def platformshoe():
    p = mat('#ff3fa0', .1, coat=1, metal=.2)
    box((.55, .8, .42), (0, -.55, .21), mat('#ffd23a', .12, coat=1), bevel=.08)
    box((.48, .42, .85), (0, .55, .42), mat('#ffd23a', .12, coat=1), bevel=.07)
    blob([((0, -.6, .55), (.27, .42, .2)), ((0, -.1, .75), (.23, .4, .19), (D(28), 0, 0)), ((0, .5, 1.05), (.26, .28, .3)), ((0, .55, 1.4), (.24, .24, .35))], p, smooth=10)
    torus(.25, .05, (0, .55, 1.68), mat('#fff', .5), scale=(1, 1, 1))
    for i in range(4):
        t = i / 3
        tube([(-.17, -.35 + t * .5, .78 + t * .3), (0, -.38 + t * .5, .83 + t * .3), (.17, -.35 + t * .5, .78 + t * .3)], .025, mat('#fff', .4))
    for s in (-1, 1):
        slab(star2d(5, .17, .08), .03, (s * .27, .52, 1.12), mat('#38e0ff', .1, coat=1, emit=.4), rot=(0, 0, s * D(90)), bevel=.01)
        for i in range(4):
            ball(.045, (s * .28, -.82 + i * .18, .24), mat('#38e0ff', .1, coat=1, emit=.5))


@card('club', 'Fancy drink', 'Paraplydrink')
def cocktail():
    lathe([(0, 0), (.42, .02), (.4, .05), (.06, .1), (.045, .5), (.05, .72), (.12, .78), (.78, 1.42), (.75, 1.43), (.08, .82), (0, .8)], m=mat('#e8f8ff', glass=True, ior=1.2), smooth_profile=False)
    lathe([(0, .83), (.08, .84), (.62, 1.32), (0, 1.32)], m=mat('#ff5a7a', .05, coat=1, sss=.4, alpha=.92), smooth_profile=False)
    cyl(.6, .02, (0, 0, 1.325), mat('#ffb03a', .05, coat=1), bevel=.002)
    with group('o', (.62, -.08, 1.5), (0, D(30), D(10))):
        cyl(.26, .05, m=mat('#ff8a1e', .4), rot=(D(90), 0, 0), bevel=.015)
        cyl(.21, .06, m=mat('#ffc25a', .3, coat=.6, sss=.3), rot=(D(90), 0, 0), bevel=.01)
        for i in range(3):
            box((.42, .065, .012), m=mat('#fff0d0'), rot=(0, i * 1.047, 0), bevel=0)
    with group('u', (-.2, .05, 1.3), (D(8), D(-24), 0)):
        cyl(.013, 1.0, (0, 0, .3), wood('#f0cf98', '#d8ab66'))
        o = lathe([(0, .82), (.12, .8), (.46, .6)], m=mat('#38c4d8', .5, pattern='checker', color2='#ff5a9a', pscale=4), smooth_profile=False, seg=10, solid=.012)
        ball(.03, (0, 0, .83), mat('#e23b3b'))
    ball(.1, (.12, -.1, 1.36), mat('#d3122a', .06, coat=1))
    tube([(.12, -.1, 1.44), (.2, -.1, 1.6)], .01, mat('#5a8a30'))
    tube([(.2, .15, 1.0), (.42, .2, 1.85), (.62, .15, 1.98)], .035, mat('#fff', .3, coat=.6, pattern='stripesz', color2='#e23b4e', pscale=2.5))


@card('club', 'Maracas', 'Maracas')
def maracas():
    for s, c, c2 in ((-1, '#ff8a1e', '#e23b3b'), (1, '#2bb8b0', '#ffcc33')):
        with group('m', (s * .35, s * .1, .05), (0, D(s * 26), 0)):
            tube([(0, 0, 0), (0, 0, .95)], [.075, .055], wood(), smooth=False)
            ball(.09, m=wood())
            b = ball((.4, .4, .5), (0, 0, 1.35), mat(c, .12, coat=1))
            for z, r in ((1.22, .392), (1.5, .386)):
                torus(r, .03, (0, 0, z), mat(c2, .2, coat=1))
            for i in range(9):
                a = i * .698
                ball((.055, .055, .055), (.385 * math.cos(a), .385 * math.sin(a), 1.36), mat('#fff', .2, coat=1))
            torus(.13, .035, (0, 0, .9), mat(c2, .2, coat=1))


# =============================== beach =======================================================

@card('beach', 'Palm tree', 'Palm')
def palm():
    displace(ball((.95, .8, .2), (0, 0, .05), mat('#f3d79a', .9, bump=.5, bscale=20)), .04, .3)
    pts = [(-.2, 0, .1), (-.12, 0, .6), (.05, 0, 1.1), (.3, 0, 1.6)]
    tube(pts, [.13, .1, .085, .08], mat('#a5713e', .7))
    for i in range(12):
        t = i / 12
        q = _bez(pts, t)
        torus(.125 - t * .04, .025, q, mat('#8a5a2e', .7), rot=(0, D(10 + t * 14), 0))
    for i in range(9):
        a = i * .698 + .2
        with group('f', (.3, 0, 1.62), (0, 0, a)):
            c = '#3fae4a' if i % 2 else '#5cc04a'
            sp = [(0, 0, 0), (.35, 0, .2), (.72, 0, .08), (.98, 0, -.25)]
            tube(sp, [.03, .025, .018, .008], mat('#7ab83e', .5))
            for k in range(13):
                t = .12 + k * .068
                q = _bez(sp, min(t, .99))
                for s in (-1, 1):
                    leaf(.3 * math.sin(PI * (.15 + t * .8)) + .08, .045, q, (s * D(-62), D(35 + 30 * t), 0), c, .35 * s * 0 + .2)
    for a in (0, 2, 4):
        ball(.1, (.3 + .11 * math.cos(a), .11 * math.sin(a) - .04, 1.52), mat('#7a4a24', .5))


def _bez(p, t):
    n = len(p) - 1
    i = min(int(t * n), n - 1)
    f = t * n - i
    return Vector(p[i]).lerp(Vector(p[i + 1]), f)


@card('beach', 'Crab doing push-ups', 'Krabba som gör armhävningar')
def crab():
    m = mat('#ee4030', .2, coat=.8, sss=.1)
    b = blob([((0, 0, .6), (.78, .5, .42))], m)
    for s in (-1, 1):
        tube([(s * .25, -.3, .9), (s * .28, -.36, 1.2)], .05, m)
        ball(.14, (s * .28, -.38, 1.32), mat('#fff', .08, coat=1))
        ball((.07, .04, .07), (s * .27, -.5, 1.33), ink())
        for i in range(3):
            y = -.15 + i * .2
            tube([(s * .6, y, .5), (s * 1.0, y - .03, .62), (s * 1.18, y - .05, .05)], [.08, .07, .025], m)
        tube([(s * .6, -.25, .7), (s * .95, -.4, .95), (s * .95, -.45, 1.25)], [.09, .09, .08], m)
        with group('c', (s * .95, -.45, 1.45), (0, s * D(-12), 0)):
            ball((.2, .13, .24), m=m)
            tube([(s * -.1, 0, .1), (s * -.2, 0, .32), (s * -.05, 0, .46)], [.1, .08, .025], m)
            tube([(s * .1, 0, .12), (s * .16, 0, .3), (s * .04, 0, .42)], [.08, .06, .02], m)
    smile(b, 0, .62, .22, .09, .024)
    for x, z in ((-.45, .8), (.4, .84), (.1, .95), (-.12, .9)):
        p, n = surf(b, x, z)
        ball((.06, .015, .045), p, mat('#ff8a6a', .3), rot=look(n))
    torus(.79, .05, (0, 0, .85), mat('#ffd23a', .5, sheen=.5), scale=(.72, .5, .8))


@card('beach', 'Starfish', 'Sjöstjärna', tilt=0)
def starfish():
    m = mat('#ff8a3a', .4, coat=.4, sss=.2, bump=.6, bscale=14)
    with group('s', (0, 0, .95), (D(-8), D(8), 0)):
        parts = [((0, 0, 0), (.36, .16, .36))]
        for i in range(5):
            a = PI / 2 + i * 2 * PI / 5
            for t, r in ((.35, .24), (.58, .19), (.8, .13), (.96, .08)):
                parts.append(((t * math.cos(a), 0, t * math.sin(a)), (r, r * .62, r)))
        b = blob(parts, m, voxel=.035)
        for i in range(5):
            a = PI / 2 + i * 2 * PI / 5
            for k in range(6):
                t = .3 + k * .12
                p, n = surf(b, t * math.cos(a), t * math.sin(a))
                if abs(p.x - t * math.cos(a)) < .01:
                    ball(.04 - k * .004, p, mat('#ffd8a0', .4))
        eyes(b, .13, .08, .09)
        smile(b, 0, -.08, .13, .07, .02)


@card('beach', 'Bucket and spade', 'Hink och spade')
def bucket():
    lathe([(0, 0), (.48, 0), (.66, .95), (.72, .95), (.72, 1.02), (.6, 1.02), (.45, .08), (0, .06)], m=mat('#e23b4e', .15, coat=1), smooth_profile=False)
    lathe([(0, .9), (.6, .92), (.5, 1.08), (0, 1.16)], m=mat('#f0cf8a', .95, bump=.8, bscale=25))
    tube([(.68 * math.cos(t), -.1, .95 + .75 * math.sin(t)) for t in [PI * i / 10 for i in range(11)]], .035, mat('#fff', .3, coat=.6))
    slab(star2d(5, .22, .11), .04, (0, -.6, .5), mat('#ffd23a', .15, coat=1), rot=(D(11), 0, 0), bevel=.015)
    with group('s', (.2, .2, 1.0), (D(6), D(22), 0)):
        slab([(-.2, 0), (.2, 0), (.24, .4), (.0, .56), (-.24, .4)], .05, (0, 0, .75), mat('#3f8fe8', .15, coat=1), bevel=.02)
        cyl(.05, .8, (0, 0, .4), mat('#3f8fe8', .15, coat=1))
    displace(ball((.95, .75, .14), (0, 0, 0), mat('#f3d79a', .9, bump=.5, bscale=20)), .04, .3)
    ball((.13, .1, .1), (-.72, -.42, .15), mat('#ffb8c8', .3, coat=.6))
    slab(star2d(5, .15, .07), .05, (.65, -.5, .16), mat('#ff8a3a', .5), rot=(D(-50), 0, 0), bevel=.02)


@card('beach', 'Sunglasses', 'Solglasögon')
def sunglasses():
    with group('g', (0, 0, .75), (D(-8), 0, D(12))):
        f = mat('#ff3f8a', .1, coat=1)
        for s in (-1, 1):
            pts = [(.42 * math.cos(t) * (1.06 if math.sin(t) > 0 else .95) + s * .5, 0, .34 * math.sin(t) + (.06 * s * math.cos(t) if math.sin(t) > 0 else 0)) for t in [2 * PI * i / 16 for i in range(16)]]
            tube(pts, .065, f, closed=True)
            ball((.4, .045, .32), (s * .5, .01, .01), mat('#15203a', .04, coat=1, metal=.3))
            tube([(s * .5 - .2, -.045, .16), (s * .5 - .05, -.05, .2)], .022, mat('#fff', emit=1))
            tube([(s * .92, .02, .14), (s * .96, .5, .14), (s * .92, 1.0, .1), (s * .9, 1.25, -.15)], [.055, .045, .045, .05], f)
            for k in range(3):
                slab(star2d(5, .05, .022), .02, (s * (.86 - k * .15), -.07, .33 - k * 0.0 + .01 * k), mat('#ffe14d', .2, coat=1), bevel=.004)
        tube([(-.12, 0, .1), (0, -.03, .16), (.12, 0, .1)], .05, f)


@card('beach', 'Surfboard', 'Surfbräda')
def surfboard():
    with group('s', (0, 0, 1.15), (D(-6), D(12), 0)):
        out = [(.0, 1.15), (.22, .85), (.33, .3), (.32, -.4), (.2, -.95), (0, -1.08), (-.2, -.95), (-.32, -.4), (-.33, .3), (-.22, .85)]
        slab(out, .1, m=mat('#2bc4c0', .08, coat=1), smooth=True, bevel=.045)
        slab([(x * .82, z * .9) for x, z in out], .03, (0, -.045, 0), mat('#fff6e0', .1, coat=1), smooth=True, bevel=.01)
        box((.04, .02, 1.9), (0, -.065, 0), mat('#e23b4e', .2, coat=1), bevel=0)
        for z, c in ((.35, '#ff8a1e'), (.2, '#ffd23a'), (.05, '#e23b4e')):
            box((.5, .02, .09), (0, -.066, z), mat(c, .2, coat=1), bevel=0)
        for i in range(6):
            a = i * 1.047
            ball((.1, .015, .06), (.1 * math.cos(a), -.068, -.42 + .1 * math.sin(a)), mat('#ff5a9a', .3, coat=.6), rot=(0, -a, 0))
        ball((.05, .02, .05), (0, -.075, -.42), mat('#ffd23a'))
        slab([(0, 0), (.0, .25), (.2, -.12)], .03, (0, .1, -.85), mat('#e23b4e'), rot=(0, 0, D(90)), bevel=.01)
    displace(ball((.85, .65, .16), (0, 0, 0), mat('#f3d79a', .9, bump=.5, bscale=20)), .04, .3)


@card('beach', 'Seashell', 'Snäcka')
def seashell():
    with group('s', (0, 0, .2), (D(-14), 0, 0)):
        n = 13
        for i in range(n):
            a = D(-68 + 136 * i / (n - 1))
            l = 1.45 - .28 * abs(a)
            tube([(0, 0, 0), (l * .5 * math.sin(a), -.2, l * .5 * math.cos(a)), (l * math.sin(a), -.04, l * math.cos(a))], [.05, .14, .15], mat(['#ffb0c0', '#ffd6c8'][i % 2], .25, coat=.8, sss=.3))
        for s in (-1, 1):
            slab([(0, 0), (s * .45, -.02), (s * .4, .24), (s * .1, .25)], .12, (0, .02, -.08), mat('#ff9ab0', .25, coat=.8), bevel=.04)
    ball(.2, (.45, -.62, .2), mat('#fffaf5', .06, coat=1, sss=.2, metal=.15))
    displace(ball((1.1, .85, .14), (0, -.1, 0), mat('#f3d79a', .9, bump=.5, bscale=20)), .04, .3)


@card('beach', 'Sailing boat', 'Segelbåt', rot=18)
def sailboat():
    o = ball((.95, .4, .5), (0, 0, .5), mat('#e23b4e', .15, coat=1))
    for v in o.data.vertices:
        v.co.z = min(v.co.z, .1 + abs(v.co.x) * .12)
    slab([(-.75, 0), (.75, 0), (.6, .06), (-.6, .06)], .5, (0, 0, .53), wood('#d8a566', '#b9803e'), bevel=.02)
    torus(.92, .035, (0, 0, .58), mat('#fff', .3, coat=.6), scale=(1, .42, 1))
    cyl(.035, 1.65, (0, 0, 1.35), wood())
    slab([(.06, 0), (.85, .05), (.62, .5), (.06, 1.35)], .035, (0, 0, .78), mat('#fffaf0', .7, sheen=.3), bevel=.01)
    slab([(-.06, 0), (-.7, .02), (-.06, 1.1)], .035, (0, 0, .78), mat('#ffcc33', .7, sheen=.3), bevel=.01)
    slab(star2d(5, .15, .07), .02, (.3, -.03, 1.15), mat('#3f8fe8', .5), bevel=.005)
    slab([(0, 0), (.32, .09), (0, .18)], .02, (0, 0, 2.02), mat('#3f8fe8', .5), bevel=.004)
    for i in range(7):
        a = -1.2 + i * .4
        ball((.3, .22, .1 + .03 * (i % 2)), (a, -.12 + .1 * (i % 2), .12), mat('#38b4e8', .06, coat=1, sss=.2))
        ball((.12, .08, .05), (a + .1, -.24 + .1 * (i % 2), .2), mat('#ffffff', .6, sss=.3))
    for x in (-.35, .1, .45):
        torus(.08, .025, (x, -.38, .38), gold(), rot=(D(75), 0, 0))


@card('beach', 'Flip-flops', 'Flipflops', tilt=42)
def flipflops():
    for s, c in ((-1, '#38c4d8'), (1, '#38c4d8')):
        with group('f', (s * .43, s * .12, .08), (0, 0, s * D(-9))):
            out = [(0, .95), (.3, .8), (.36, .35), (.24, -.15), (.26, -.6), (0, -.82), (-.26, -.6), (-.24, -.15), (-.32, .35), (-.28, .8)]
            slab([(x, z) for x, z in out], .12, m=mat(c, .5), rot=(D(-90), 0, 0), smooth=True, bevel=.03)
            slab([(x * .93, z * .95) for x, z in out], .04, (0, 0, .06), mat('#ffe9a0', .7, pattern='noise', color2='#ffd05a', pscale=3), rot=(D(-90), 0, 0), smooth=True, bevel=.01)
            for k in (-1, 1):
                tube([(0, .5, .1), (k * .16, .3, .26), (k * .27, -.1, .12)], [.04, .06, .05], mat('#ff5a7a', .2, coat=.9))
            for i in range(6):
                a = i * 1.047
                ball((.09, .05, .035), (.1 * math.cos(a), .42 + .1 * math.sin(a), .24), mat('#fff', .3, coat=.6), rot=(0, 0, a))
            ball(.055, (0, .42, .26), mat('#ffb01e', .3, coat=.6))


@card('beach', 'Lighthouse', 'Fyr')
def lighthouse():
    displace(ball((.85, .7, .3), (0, 0, .05), mat('#8a8f98', .8, bump=.6, bscale=5)), .15, .35)
    for i in range(5):
        r = .42 - i * .045
        cyl(r, .28, (0, 0, .38 + i * .28), mat('#e23b3b' if i % 2 == 0 else '#fbf7f0', .25, coat=.7), r2=r - .045, bevel=.005)
    cyl(.32, .06, (0, 0, 1.67), mat('#23263a', .4))
    for i in range(12):
        a = i * .5236
        tube([(.29 * math.cos(a), .29 * math.sin(a), 1.7), (.29 * math.cos(a), .29 * math.sin(a), 1.85)], .01, mat('#23263a'), smooth=False, seg=6)
    torus(.29, .014, (0, 0, 1.85), mat('#23263a'))
    cyl(.15, .28, (0, 0, 1.83), mat('#fff2a0', .3, emit=3))
    cyl(.18, .3, (0, 0, 1.84), mat('#dff4ff', .05, alpha=.3, coat=1))
    lathe([(.25, 0), (.18, .1), (.05, .22), (0, .23)], (0, 0, 1.98), mat('#e23b3b', .2, coat=.9))
    ball(.045, (0, 0, 2.24), gold())
    slab([(-.09, 0), (.09, 0), (.09, .18), (0, .26), (-.09, .18)], .04, (0, -.42, .26), mat('#3a6ea8', .4), bevel=.01)
    for z, x in ((.85, 0), (1.35, .05)):
        ball((.06, .03, .08), (x, -.36 + (z - .85) * .12, z), mat('#ffe9a0', emit=1))
    for x, y, r in ((-.6, -.35, .14), (.62, -.3, .17), (.3, -.55, .1)):
        displace(ball(r, (x, y, .12), mat('#9aa0aa', .8)), .06, .15)


@card('beach', 'Seagull, chip thief', 'Fiskmås, pommestjuv')
def seagull():
    w = blob([((0, .05, .9), (.4, .65, .36), (D(12), 0, 0)), ((0, -.4, 1.35), (.3, .3, .28)), ((0, -.25, 1.1), (.27, .28, .3))], mat('#ffffff', .5, sss=.1), smooth=12)
    for s in (-1, 1):
        ball((.1, .58, .26), (s * .38, .18, .98), mat('#9aa6b8', .5), rot=(D(14), 0, s * D(6)))
        ball((.05, .26, .1), (s * .33, .72, .82), mat('#23263a', .5), rot=(D(14), 0, s * D(-6)))
        tube([(s * .15, .05, .6), (s * .15, .02, .08)], .035, mat('#ff9a1e', .4), smooth=False)
        for k in (-1, 0, 1):
            tube([(s * .15, 0, .06), (s * .15 + k * .12, -.22, .04)], [.035, .025], mat('#ff9a1e', .4), smooth=False)
    eyes(w, .14, 1.42, .06, iris=BLACK)
    for s in (-1, 1):
        tube([(s * .22, -.66, 1.54), (s * .07, -.7, 1.48)], .018, ink())
    tube([(0, -.65, 1.34), (0, -.85, 1.33), (0, -1.02, 1.25)], [.08, .06, .025], mat('#ffb01e', .25, coat=.7))
    ball((.03, .04, .03), (0, -.94, 1.24), mat('#e23b3b'))
    for i in range(2):
        box((.5, .06, .06), (.04 * i, -.95 - i * .05, 1.23 + i * .02), mat('#ffd05a', .5, sss=.2), rot=(0, D(8 - i * 10), D(i * 9)), bevel=.018)


@card('beach', 'Parasol', 'Parasoll')
def parasol():
    displace(ball((.85, .65, .16), (0, 0, 0), mat('#f3d79a', .9, bump=.5, bscale=20)), .04, .3)
    with group('p', (0, 0, .05), (0, D(12), 0)):
        cyl(.035, 1.9, (0, 0, .95), mat('#fff', .3, coat=.6))
        n = 48
        o = lathe([(0, .55), (.35, .5), (.72, .32), (.98, 0)], (0, 0, 1.4), None, seg=n, solid=.02)
        o.data.materials.append(mat('#ff5a5a', .5, sheen=.3))
        o.data.materials.append(mat('#fffaf0', .5, sheen=.3))
        for f in o.data.polygons:
            c = f.center
            f.material_index = int(((math.atan2(c.y, c.x) / (2 * PI)) % 1) * 8) % 2
        for i, v in enumerate(o.data.vertices):
            r = math.hypot(v.co.x, v.co.y)
            if r > .3:
                a = math.atan2(v.co.y, v.co.x) * 8
                v.co.z += .05 * (r / .98) ** 2 * math.cos(a) * -1
        ball(.06, (0, 0, 1.98), mat('#ff5a5a', .2, coat=1))
    box((.75, .42, .05), (.35, -.42, .16), mat('#38c4d8', .8, sheen=.6, pattern='stripes', color2='#fff', pscale=1.8), rot=(0, 0, D(12)), bevel=.02)
    ball(.17, (-.45, -.42, .28), mat('#ffcc33', .15, coat=1, pattern='stripes', color2='#3f8fe8', pscale=2))


# =============================== home ==============================================================

@card('home', 'Television, 3 channels', 'Teve med 3 kanaler', rot=10)
def tv():
    box((1.7, .8, 1.15), (0, .05, .85), wood('#b9793f', '#96602c', 1.5), bevel=.09)
    slab(rrect(1.12, .92, .16), .06, (-.2, -.36, .85), mat('#2a2c34', .3, coat=.6), bevel=.02)
    ball((.52, .12, .42), (-.2, -.34, .85), mat('#5ad0e8', .05, coat=1, emit=.5))
    for s in (-1, 1):
        ball((.055, .02, .075), (-.2 + s * .16, -.47, .94), ink())
    tube([(-.4, -.45, .78), (-.2, -.48, .68), (0, -.45, .78)], .022, ink())
    for z, c in ((1.15, '#ffcc33'), (.85, '#e8e2d4')):
        cyl(.1, .09, (.6, -.38, z), mat(c, .2, coat=.8), rot=(D(90), 0, 0))
        box((.02, .03, .1), (.6, -.44, z), ink(), bevel=0)
    for i in range(4):
        box((.26, .03, .025), (.6, -.36, .62 - i * .06), ink(), bevel=.005)
    for s in (-1, 1):
        tube([(s * .08, .1, 1.42), (s * .55, .1, 2.05)], .018, chrome(), smooth=False)
        ball(.045, (s * .55, .1, 2.05), mat('#e23b4e', .2, coat=1))
        for y in (-.2, .3):
            tube([(s * .6, y, .3), (s * .72, y, 0)], [.055, .035], wood('#8a5226', '#6a3a18'), smooth=False)
    ball((.14, .14, .06), (0, .1, 1.44), ink())


@card('home', 'Granny\'s armchair', 'Farmors fåtölj', rot=16)
def armchair():
    m = mat('#2f9e8a', .8, sheen=.8, bump=.2, bscale=60)
    box((1.15, .95, .38), (0, 0, .42), m, bevel=.12)
    box((.92, .85, .24), (0, -.08, .68), mat('#38b39c', .8, sheen=.8, bump=.2, bscale=60), bevel=.1)
    box((1.15, .3, 1.15), (0, .42, 1.05), m, rot=(D(-8), 0, 0), bevel=.14)
    for s in (-1, 1):
        box((.26, .98, .62), (s * .58, -.02, .62), m, bevel=.12)
        cyl(.16, 1.0, (s * .6, -.03, .94), m, rot=(D(90), 0, 0), bevel=.05)
        torus(.1, .015, (s * .6, -.535, .94), gold(), rot=(D(90), 0, 0))
        for y in (-.35, .35):
            cone(.06, .26, (s * .5, y, .11), wood(), rot=(D(180), 0, 0), tip=.03)
        for z in (1.0, 1.3):
            ball((.035, .02, .035), (s * .2, .235 + (z - 1) * .14, z), gold())
    ball((.035, .02, .035), (0, .255, 1.15), gold())
    box((.46, .16, .46), (.18, .08, 1.0), mat('#ffcc33', .8, sheen=.6), rot=(D(-14), D(18), D(-6)), bevel=.08)
    slab([(-.35, 0), (.35, 0), (.3, -.24), (.2, -.17), (.1, -.26), (0, -.18), (-.1, -.26), (-.2, -.17), (-.3, -.24)], .02, (0, .3, 1.62), mat('#fff', .8, sheen=.3), rot=(D(-8), 0, 0), bevel=.005)


@card('home', 'Alarm clock', 'Väckarklocka')
def alarmclock():
    r = mat('#e23b4e', .12, coat=1)
    cyl(.72, .42, (0, 0, .95), r, rot=(D(90), 0, 0), bevel=.1)
    cyl(.6, .04, (0, -.21, .95), mat('#fffaf0', .3), rot=(D(90), 0, 0))
    torus(.62, .04, (0, -.21, .95), gold(), rot=(D(90), 0, 0))
    for i in range(12):
        a = i * PI / 6
        box((.035 if i % 3 else .055, .02, .09 if i % 3 else .13), (.49 * math.sin(a), -.235, .95 + .49 * math.cos(a)), ink(), rot=(0, a, 0), bevel=.005)
    box((.05, .02, .32), (.1, -.245, 1.06), ink(), rot=(0, D(42), 0), bevel=.015)
    box((.035, .02, .44), (-.14, -.255, 1.1), ink(), rot=(0, D(-42), 0), bevel=.012)
    ball((.05, .03, .05), (0, -.26, .95), gold())
    for s in (-1, 1):
        ball((.26, .2, .17), (s * .42, 0, 1.72), gold(), rot=(0, s * D(38), 0))
        tube([(s * .3, 0, 1.5), (s * .38, 0, 1.62)], .03, chrome(), smooth=False)
        cone(.09, .32, (s * .42, 0, .2), gold(), rot=(D(180), s * D(-24), 0), tip=.05)
    tube([(0, 0, 1.6), (0, 0, 1.85)], .025, chrome(), smooth=False)
    ball(.08, (0, 0, 1.88), chrome())
    tube([(-.2, 0, 1.9), (-.12, 0, 2.05), (.12, 0, 2.05), (.2, 0, 1.9)], .03, chrome())


@card('home', 'Teapot', 'Tekanna')
def teapot():
    m = mat('#f4f0fa', .1, coat=1, sss=.1)
    b = lathe([(0, 0), (.4, .0), (.45, .06), (.78, .4), (.8, .72), (.55, 1.08), (.4, 1.14), (0, 1.12)], m=m)
    lathe([(.42, 0), (.4, .06), (.2, .18), (0, .2)], (0, 0, 1.13), m)
    ball(.1, (0, 0, 1.4), gold())
    tube([(-.65, 0, .5), (-.98, 0, .65), (-1.05, 0, .98), (-1.25, 0, 1.15)], [.17, .12, .08, .07], m)
    tube([(.68, 0, .85), (1.1, 0, 1.0), (1.18, 0, .62), (.72, 0, .38)], .07, m)
    torus(.43, .025, (0, 0, 1.13), gold())
    for x, z, c, r in ((0, .62, '#ff7fb2', .15), (-.36, .8, '#7aa6ff', .1), (.38, .5, '#ffd23a', .1), (.32, .88, '#ff9a5a', .08), (-.33, .42, '#a05ad6', .09)):
        p, n = surf(b, x, z)
        with group('f', p, look(n)):
            for i in range(6):
                a = i * 1.047
                ball((r * .5, .02, r * .5), (r * .6 * math.cos(a), 0, r * .6 * math.sin(a)), mat(c, .2, coat=1))
            ball((r * .35, .03, r * .35), (0, -.01, 0), gold())
    for k in range(2):
        tube([(-1.27, 0, 1.22), (-1.34 + k * .12, 0, 1.4), (-1.22, 0, 1.58), (-1.3 + k * .08, 0, 1.75)], [.02, .04, .03, .008], mat('#ffffff', .9, alpha=.35, coat=0))


@card('home', 'The lost sock', 'Den borttappade strumpan', rot=0)
def sock():
    c, d = mat('#ff5a8a', .8, sheen=.8, bump=.3, bscale=50), mat('#ffe14d', .8, sheen=.8, bump=.3, bscale=50)
    tube([(.15, 0, 1.75), (.15, 0, 1.2), (.1, 0, .7), (-.2, 0, .42), (-.6, 0, .35), (-.82, 0, .38)], [.33, .32, .33, .34, .3, .22], c)
    torus(.33, .07, (.15, 0, 1.72), d, scale=(1, 1, 1.6))
    torus(.32, .05, (.15, 0, 1.45), mat('#38c4d8', .8, sheen=.8), scale=(1.03, 1.03, 1.2))
    torus(.32, .05, (.14, 0, 1.25), d, scale=(1.03, 1.03, 1.2))
    ball((.24, .32, .28), (-.72, 0, .37), d)
    ball((.24, .33, .27), (.22, 0, .52), d, rot=(0, D(40), 0))
    ball((.1, .03, .12), (-.52, -.32, .55), mat('#fff', .1, coat=1))
    ball((.1, .03, .12), (-.3, -.35, .6), mat('#fff', .1, coat=1))
    ball((.05, .02, .06), (-.55, -.35, .53), ink())
    ball((.05, .02, .06), (-.33, -.38, .58), ink())
    tube([(-.52, -.32, .28), (-.42, -.34, .33), (-.3, -.35, .3)], .02, ink())
    ball((.05, .025, .08), (-.22, -.4, .45), mat('#8ad8ff', .05, coat=1))


@card('home', 'Toilet paper, precious', 'Dyrbart toapapper', rot=-24)
def toiletroll():
    w = mat('#fffdf8', .85, bump=.15, bscale=40)
    with group('roll', (0, 0, .78), (D(90), 0, 0)):
        lathe([(.26, -.5), (.72, -.5), (.77, -.45), (.77, .45), (.72, .5), (.26, .5), (.26, -.5)], m=w, smooth_profile=False)
        lathe([(.21, -.5), (.26, -.51), (.26, .51), (.21, .5), (.21, -.5)], m=mat('#b98a52', .8), smooth_profile=False)
        cyl(.21, .02, (0, 0, .2), mat('#4a3018', .9))
        for i in range(6):
            torus(.33 + i * .07, .006, (0, 0, .503), mat('#d8cfc0', .8))
    for i, (y0, y1) in enumerate(((.62, .3), (.28, 0))):
        box((.03, .92, .5), (.78 + i * .05, 0, .82 - i * .5), w, rot=(0, D(-6 - i * 6), 0), bevel=.01)
    box((.6, .92, .03), (1.12, 0, .03), w, bevel=.01)
    with group('crown', (-.06, -.05, 1.52), (0, D(-9), 0)):
        cr = gold()
        lathe([(.36, 0), (.38, .22)], m=cr, solid=.03, smooth_profile=False)
        torus(.37, .045, m=cr)
        ball((.3, .3, .16), (0, 0, .12), mat('#a8203a', .8, sheen=1))
        for i in range(8):
            a = i * .785
            cone(.075, .28, (.38 * math.cos(a), .38 * math.sin(a), .32), cr)
            ball(.05, (.38 * math.cos(a), .38 * math.sin(a), .47), mat(['#e23b4e', '#3f8fe8'][i % 2], .05, coat=1))


@card('home', 'Bright idea', 'Ljus idé')
def lightbulb():
    lathe([(.0, 2.0), (.35, 1.95), (.62, 1.6), (.6, 1.2), (.38, .85), (.26, .6), (.26, .5)], m=mat('#ffd21e', .05, coat=1, alpha=.72, emit=.55))
    for i in range(5):
        torus(.27 - i * .012, .035, (0, 0, .48 - i * .07), chrome(), rot=(D(4), 0, 0))
    cyl(.25, .36, (0, 0, .33), mat('#aeb6c2', .25, metal=1))
    cyl(.18, .12, (0, 0, .1), ink(), r2=.22)
    ball((.09, .09, .06), (0, 0, .03), chrome())
    for s in (-1, 1):
        tube([(s * .1, 0, .55), (s * .17, 0, 1.15)], .014, chrome(), smooth=False)
    tube([(-.17, 0, 1.15), (-.1, 0, 1.38), (-.05, 0, 1.18), (0, 0, 1.4), (.05, 0, 1.18), (.1, 0, 1.38), (.17, 0, 1.15)], .022, mat('#ffb01e', emit=8))
    for i in range(7):
        a = D(-100 + i * 33)
        tube([(.85 * math.sin(a), 0, 1.4 + .85 * math.cos(a)), (1.05 * math.sin(a), 0, 1.4 + 1.05 * math.cos(a))], .035, mat('#ffcc1e', .3, emit=.8), smooth=False)


@card('home', 'Book nobody finished', 'Boken ingen läst klart', rot=24)
def book():
    with group('b', (0, 0, .1), (0, 0, 0)):
        for i, (c, w, r) in enumerate((('#3f6fd8', 1.6, 6), ('#5cae3e', 1.5, -8))):
            z = .16 + i * .3
            with group('x', (0, 0, z), (0, 0, D(r))):
                box((w, 1.1, .2), (0, 0, 0), mat('#fff6e0', .8, pattern='stripesz', color2='#e8dcc0', pscale=6), bevel=.01)
                for s in (-1, 1):
                    box((w + .1, 1.18, .035), (0, 0, s * .115), mat(c, .4, coat=.4), bevel=.012)
                box((w + .1, .05, .26), (0, -.58, 0), mat(c, .4, coat=.4), bevel=.02)
                for q in (-.5, .5):
                    box((.05, .02, .24), (q, -.605, 0), gold(), bevel=0)
        with group('open', (0, -.05, .82), (D(38), 0, 0)):
            for s in (-1, 1):
                with group('p', rot=(0, s * D(-14), 0)):
                    box((.95, 1.2, .05), (s * .49, 0, 0), mat('#d0342c', .4, coat=.5), bevel=.015)
                    box((.88, 1.1, .12), (s * .46, 0, .08), mat('#fffaf0', .8), bevel=.025)
                    for k in range(7):
                        box((.6 - .15 * (k % 3 == 2), .03, .008), (s * .46, .38 - k * .12, .143), mat('#9a9084'), bevel=0)
            box((.09, .7, .01), (.12, -.4, .15), mat('#ffcc33', .5), bevel=0)


@card('home', 'Mystery key', 'Mystisk nyckel')
def key():
    g = gold()
    with group('k', (0, 0, .95), (0, D(38), 0)):
        for i in range(3):
            a = D(90 + i * 120)
            torus(.2, .065, (.2 * math.cos(a), 0, .62 + .2 * math.sin(a)), g, rot=(D(90), 0, 0))
        ball((.1, .08, .1), (0, -.02, .62), mat('#e23b6a', .04, coat=1))
        cyl(.065, 1.25, (0, 0, -.2), g)
        for z in (.32, .22):
            torus(.08, .035, (0, 0, z), g)
        slab([(0, 0), (.36, 0), (.36, .13), (.24, .13), (.24, .2), (.36, .2), (.36, .36), (0, .36)], .1, (.03, 0, -.78), g, bevel=.02)
        ball(.075, (0, 0, -.84), g)
    slab(rrect(.55, .34, .06), .03, (-.62, -.05, .75), mat('#fff3dc', .6), rot=(0, D(12), 0), bevel=.008)
    text('???', .24, (-.62, -.08, .75), mat('#a03020'), .01, rot=(PI / 2, D(12), 0))
    tube([(-.42, 0, 1.38), (-.6, -.02, 1.2), (-.66, -.04, .9)], .015, mat('#e23b3b', .7))


@card('home', 'Lava lamp', 'Lavalampa')
def lavalamp():
    lathe([(0, 0), (.42, 0), (.44, .05), (.24, .36), (.3, .5), (0, .5)], m=chrome(), smooth_profile=False)
    lathe([(.29, .5), (.42, .85), (.34, 1.4), (.19, 1.8)], m=mat('#7a4aff', .03, alpha=.38, coat=1, emit=.25))
    lathe([(.2, 1.8), (.14, 2.08), (0, 2.1)], m=chrome(), smooth_profile=False)
    l = mat('#ff5a2a', .15, coat=1, emit=1.6)
    blob([((0, 0, .62), (.27, .26, .13)), ((.02, 0, .82), (.13, .13, .17)), ((.05, 0, 1.0), .11)], l, voxel=.03)
    ball((.16, .15, .19), (-.07, -.02, 1.27), l)
    ball(.08, (.09, -.02, 1.45), l)
    ball((.1, .1, .07), (-.01, 0, 1.68), l)


@card('home', 'House plant (alive?)', 'Krukväxt (lever den?)')
def plant():
    lathe([(0, 0), (.4, 0), (.52, .62), (.58, .62), (.58, .74), (.5, .74), (0, .68)], m=mat('#fffaf0', .25, coat=.8), smooth_profile=False)
    cyl(.5, .04, (0, 0, .7), mat('#4a3020', .95, bump=1, bscale=14))
    o = ball((.05, .02, .07), (-.13, -.5, .42), ink())
    ball((.05, .02, .07), (.13, -.5, .42), ink())
    tube([(-.09, -.49, .28), (0, -.5, .25), (.09, -.49, .28)], .015, ink())
    for i in range(9):
        a, l = i * .698 + .3, .75 + .28 * (i % 3)
        k = .25 + .08 * (i % 3)
        ca, sa = math.cos(a), math.sin(a)
        tip = (ca * k * 1.7, sa * k * 1.4, .7 + l * .75)
        tube([(0, 0, .68), (ca * k * .6, sa * k * .5, .7 + l * .45), tip], [.03, .025, .02], mat('#5cae3e', .5))
        with group('l', tip, (D(28) * sa * -1, D(30) * ca, 0)):
            leaf(.55, .27, (0, 0, -.04), (D(12), D(ca * 35), 0), ['#3f9e4a', '#5cc04a', '#2f8a44'][i % 3], .35)


@card('home', 'Plunger, golden', 'Vaskrensare i guld')
def plunger():
    lathe([(.55, 0), (.6, .06), (.55, .3), (.32, .52), (.14, .6), (.13, .72), (0, .74)], m=mat('#e23b3b', .2, coat=.8), solid=.05)
    cyl(.065, 1.4, (0, 0, 1.35), gold())
    ball(.1, (0, 0, 2.05), gold())
    with group('bow', (0, -.12, 1.05)):
        for s in (-1, 1):
            ball((.2, .07, .13), (s * .18, 0, 0), mat('#ff7fb2', .3, sheen=.5), rot=(0, s * D(-18), 0))
            tube([(0, 0, 0), (s * .1, -.03, -.2), (s * .16, -.02, -.36)], [.04, .04, .02], mat('#ff7fb2', .3, sheen=.5))
        ball(.075, (0, -.03, 0), mat('#e8488a', .3))


# =============================== sweden ==============================================================

@card('sweden', 'Dala horse', 'Dalahäst', rot=-62)
def dalahorse():
    m = mat('#d9281e', .22, coat=.8)
    b = blob([((0, .15, .95), (.34, .68, .34)), ((0, -.42, 1.35), (.24, .28, .45), (D(24), 0, 0)), ((0, -.72, 1.72), (.19, .36, .18), (D(28), 0, 0)),
              *[((s * .17, y, .4), (.13, .16, .45)) for s in (-1, 1) for y in (-.35, .62)]], m, voxel=.04)
    for s in (-1, 1):
        cone(.06, .2, (s * .1, -.52, 1.98), m)
        ball((.03, .06, .06), (s * .165, -.82, 1.75), mat('#fff', .2, coat=1))
        ball((.02, .035, .035), (s * .19, -.83, 1.75), ink())
        tube([(s * .355, .1, 1.18), (s * .37, -.08, .95), (s * .355, .15, .75), (s * .37, .35, .95), (s * .355, .12, 1.17)], .03, mat('#fff', .3))
        for i, (y, z, c) in enumerate(((.12, .96, '#ffd23a'), (-.1, .8, '#3f8fe8'), (.38, .78, '#3f9e4a'), (.42, 1.12, '#3f8fe8'), (-.15, 1.14, '#3f9e4a'))):
            ball((.03, .085, .085), (s * .345, y, z), mat(c, .3, coat=.6))
        tube([(s * .25, -.32, 1.1), (s * .29, -.45, 1.3), (s * .22, -.5, 1.6)], [.02, .035, .02], mat('#ffd23a', .3))
        tube([(s * .17, -.62, 1.6), (s * .2, -.75, 1.58), (s * .16, -.88, 1.52)], .02, mat('#3f8fe8', .3))
        for y in (-.35, .62):
            cyl(.15, .1, (s * .17, y, .04), ink())
    for i in range(6):
        t = i / 5
        ball((.05, .1, .1), (0, -.38 + t * .28, 1.95 - t * .52), mat('#fff' if i % 2 else '#3f8fe8', .3), rot=(D(30), 0, 0))


@card('sweden', 'Moose, unimpressed', 'Oimponerad älg')
def moose():
    c = mat('#7a4c2c', .7)
    b = blob([((0, .1, .55), (.55, .5, .55)), ((0, -.12, 1.15), (.34, .36, .4)), ((0, -.5, .92), (.3, .34, .26))], c, smooth=12)
    fur(b, .05, 6000, '#6a3f22', '#b07a4a')
    ball((.27, .2, .2), (0, -.76, .86), mat('#a8764a', .6))
    for s in (-1, 1):
        ball((.05, .03, .065), (s * .11, -.93, .92), mat('#3a2010', .4))
        ball(.095, (s * .15, -.42, 1.32), mat('#fff', .08, coat=1))
        ball((.05, .03, .05), (s * .15, -.51, 1.3), ink())
        ball((.11, .1, .06), (s * .15, -.43, 1.39), mat('#6a3f22', .7))
        ball((.2, .06, .1), (s * .42, -.05, 1.38), c, rot=(0, s * D(-20), 0))
        slab([(0, 0), (.2, .08), (.45, .0), (.72, .12), (.95, .1), (.9, .32), (1.0, .5), (.8, .5), (.72, .72), (.58, .56), (.42, .68), (.34, .45), (.12, .2)], .1, (s * .12, -.05, 1.45), mat('#e8c890', .5), smooth=True, bevel=.04, scale=(s, 1, 1))
        ball((.16, .2, .3), (s * .3, -.4, .28), c)
        ball((.17, .2, .1), (s * .3, -.52, .08), mat('#2a1a10', .4))
    tube([(-.12, -.93, .75), (0, -.95, .77), (.12, -.93, .75)], .016, mat('#3a2010'))


@card('sweden', 'Red cottage', 'Röd stuga', rot=22)
def cottage():
    r = mat('#a8281e', .7, pattern='stripes', color2='#8a1e16', pscale=3)
    slab([(-.75, 0), (.75, 0), (.75, .75), (0, 1.4), (-.75, .75)], 1.1, (0, 0, .1), r, bevel=.01)
    w = mat('#fffaf0', .5)
    for s in (-1, 1):
        box((1.12, 1.3, .08), (s * .42, 0, 1.17), mat('#3a3c44', .7, pattern='tiles', color2='#5a5c66', pscale=5), rot=(0, s * D(41), 0), bevel=.02)
        box((.09, .06, .78), (s * .73, -.55, .47), w, bevel=.01)
        box((1.08, .05, .1), (s * .42, -.62, 1.15), w, rot=(0, s * D(41), 0), bevel=.01)
        box((.36, .04, .38), (s * .42, -.56, .52), w, bevel=.01)
        box((.28, .05, .3), (s * .42, -.565, .52), mat('#ffe08a', .1, emit=.8), bevel=.005)
        box((.03, .06, .3), (s * .42, -.57, .52), w, bevel=0)
        box((.28, .06, .03), (s * .42, -.57, .52), w, bevel=0)
        box((.4, .14, .08), (s * .42, -.62, .28), w, bevel=.02)
        for k in range(4):
            ball(.055, (s * .42 - .14 + k * .095, -.64, .36), mat(['#ff5a7a', '#ffd23a'][k % 2], .5))
    box((.34, .05, .62), (0, -.56, .42), mat('#3f7a5a', .4, coat=.4), bevel=.01)
    ball(.03, (.11, -.6, .42), gold())
    box((.5, .3, .1), (0, -.7, .07), mat('#b0aca4', .8), bevel=.02)
    cyl(.13, .03, (0, -.56, 1.02), mat('#ffe08a', .1, emit=.8), rot=(D(90), 0, 0))
    torus(.14, .025, (0, -.57, 1.02), w, rot=(D(90), 0, 0))
    box((.24, .24, .5), (.35, .25, 1.45), mat('#a85a44', .8, pattern='bricks', color2='#d8c0b0', pscale=4), bevel=.01)
    cyl(1.25, .1, (0, 0, .04), mat('#6fbf4a', .9, bump=.6, bscale=20), bevel=.05)
    cyl(.03, 1.75, (-1.0, -.35, .9), mat('#fff', .4))
    ball(.05, (-1.0, -.35, 1.8), gold())
    slab(rrect(.5, .3, .005), .015, (-.74, -.35, 1.58), mat('#1f66b0', .6), bevel=0)
    box((.5, .02, .06), (-.74, -.35, 1.58), mat('#ffcc1e', .6), bevel=0)
    box((.06, .02, .3), (-.82, -.35, 1.58), mat('#ffcc1e', .6), bevel=0)


@card('sweden', 'Viking helmet (wrong)', 'Vikingahjälm (fel)')
def vikinghelmet():
    m = mat('#9aa3b0', .3, 1)
    lathe([(.8, 0), (.8, .25), (.7, .65), (.42, .95), (0, 1.05)], (0, 0, .25), m)
    torus(.8, .09, (0, 0, .3), gold())
    for r in (0, 90):
        tube([(.83 * math.cos(t), 0, .27 + 1.02 * math.sin(t)) for t in [PI * i / 12 for i in range(13)]], .055, gold(), rot=(0, 0, D(r)))
    for i in range(16):
        a = i * .3927
        ball(.045, (.88 * math.cos(a), .88 * math.sin(a), .3), chrome())
    slab([(-.1, .1), (.1, .1), (.07, -.42), (0, -.5), (-.07, -.42)], .08, (0, -.86, .3), gold(), bevel=.02)
    for s in (-1, 1):
        cyl(.24, .16, (s * .76, 0, .7), gold(), rot=(0, D(90), 0))
        tube([(s * .8, 0, .7), (s * 1.15, 0, .78), (s * 1.35, 0, 1.12), (s * 1.25, -.05, 1.6)], [.2, .17, .11, .015], mat('#fff3d8', .25, coat=.7, sss=.2, pattern='noise', color2='#d8b888', pscale=1.5))


@card('sweden', 'Crayfish party', 'Kräftskiva')
def crayfish():
    r = mat('#e8321e', .15, coat=1, sss=.1)
    with group('c', (0, 0, 1.0), (D(66), 0, 0)):
        ball((.36, .55, .28), (0, .1, .2), r)
        for i in range(5):
            ball((.3 - i * .03, .17, .22 - i * .02), (0, -.45 - i * .2, .18 - i * .01), r)
        for a in (-40, -20, 0, 20, 40):
            ball((.09, .24, .04), (.35 * math.sin(D(a)), -1.35 - .1 * math.cos(D(a)), .1), r, rot=(0, 0, D(a)))
        for s in (-1, 1):
            tube([(s * .15, .55, .35), (s * .18, .68, .42)], .035, r)
            ball(.07, (s * .18, .72, .44), ink())
            tube([(s * .08, .62, .28), (s * .35, 1.1, .4), (s * .75, 1.25, .3)], [.02, .012, .005], r)
            tube([(s * .28, .4, .2), (s * .62, .6, .22), (s * .66, .9, .24)], [.09, .1, .08], r)
            ball((.17, .27, .1), (s * .64, 1.12, .24), r)
            tube([(s * .55, 1.25, .24), (s * .5, 1.48, .24), (s * .6, 1.62, .24)], [.08, .06, .02], r)
            tube([(s * .74, 1.25, .24), (s * .78, 1.42, .24), (s * .68, 1.58, .24)], [.07, .05, .02], r)
            for i in range(4):
                y = .3 - i * .18
                tube([(s * .28, y, .15), (s * .62, y + .06, .25), (s * .8, y - .08, .02)], [.045, .035, .015], r)
    for i, (x, z) in enumerate(((-.75, .1), (.8, .05))):
        with group('d', (x, -.4, z), (0, D(10 * (1 if x > 0 else -1)), 0)):
            tube([(0, 0, 0), (0, 0, .5)], .015, mat('#5cae3e'), smooth=False)
            for k in range(12):
                a = k * .52
                tube([(0, 0, .5), (.16 * math.cos(a), .16 * math.sin(a), .66)], [.008, .004], mat('#7ab83e'), smooth=False, seg=6)
                ball(.03, (.17 * math.cos(a), .17 * math.sin(a), .67), mat('#e8d84a'))
    with group('hat', (0, -.12, 1.78), (0, D(10), 0)):
        cone(.24, .55, (0, 0, .2), mat('#3f8fe8', .4, pattern='spots', color2='#ffe14d', pscale=5))
        ball(.07, (0, 0, .5), mat('#fff', .8))


@card('sweden', 'Maypole', 'Midsommarstång')
def maypole():
    g = mat('#4caf50', .7, bump=1, bscale=14)
    tube([(0, 0, 0), (0, 0, 2.05)], .075, g, smooth=False)
    tube([(-.72, 0, 1.55), (.72, 0, 1.55)], .07, g, smooth=False)
    for s in (-1, 1):
        torus(.26, .065, (s * .55, 0, 1.16), g, rot=(D(90), 0, 0))
        for i in range(8):
            a = i * .785
            ball(.055, (s * .55 + .26 * math.cos(a), -.06, 1.16 + .26 * math.sin(a)), mat(['#ff7fb2', '#ffd23a', '#fff', '#7a8cff'][i % 4], .5))
        for k, c in enumerate(('#1f66b0', '#ffcc1e')):
            tube([(s * (.2 + k * .1), -.08, 1.52), (s * (.25 + k * .12), -.12, 1.0), (s * (.18 + k * .1), -.1, .7), (s * (.3 + k * .1), -.12, .4)], .028, mat(c, .4, sheen=.3), flat=.3)
    for i in range(12):
        t = i / 11
        a = i * 2.2
        ball(.06, (.08 * math.cos(a), -abs(.08 * math.sin(a)) - .02, .25 + t * 1.75), mat(['#ff7fb2', '#ffd23a', '#fff', '#7a8cff'][i % 4], .5))
    for i in range(9):
        ball(.055, (-.65 + i * .163, -.07, 1.57), mat(['#fff', '#ff7fb2', '#ffd23a', '#7a8cff'][i % 4], .5))
    ball(.11, (0, 0, 2.12), mat('#ffd23a', .3, coat=.6))
    cyl(.8, .1, (0, 0, .03), mat('#7ccf5a', .9, bump=.6, bscale=20), bevel=.05)
    random.seed(4)
    for i in range(18):
        a, r = random.random() * 6.28, .2 + .5 * random.random()
        ball(.035, (r * math.cos(a), r * math.sin(a), .1), mat(random.choice(['#fff', '#ffd23a', '#ff7fb2']), .5))


@card('sweden', 'Fermented herring. Run.', 'Surströmming. Spring.')
def surstromming():
    cyl(.8, .55, (0, 0, .3), mat('#e23b2e', .25, coat=.8), bevel=.03)
    cyl(.81, .2, (0, 0, .3), mat('#ffcc1e', .3, coat=.6), bevel=.01)
    ball((.8, .8, .22), (0, 0, .56), mat('#c8ced8', .2, 1))
    torus(.8, .035, (0, 0, .57), chrome())
    torus(.8, .035, (0, 0, .03), chrome())
    with group('f', (0, -.83, .3)):
        ball((.24, .03, .1), m=mat('#3f6fa8', .2, coat=.8))
        slab([(0, 0), (.16, .12), (.16, -.12)], .03, (.2, 0, 0), mat('#3f6fa8', .2, coat=.8), bevel=.01)
        ball((.025, .02, .025), (-.14, -.03, .03), mat('#fff'))
    for s, a in ((-.25, .0), (.28, .4), (0, .9)):
        tube([(s, -.1, .78), (s + .14, -.1, 1.05), (s - .12, -.1, 1.32), (s + .1, -.1, 1.6), (s - .04, -.1, 1.8)], [.03, .07, .08, .06, .01], mat('#8fd04a', .8, alpha=.6, coat=0))
    with group('skull', (.02, -.25, 1.6)):
        ball((.17, .13, .16), m=mat('#e6ffc8', .6))
        box((.17, .15, .1), (0, -.01, -.14), mat('#e6ffc8', .6), bevel=.03)
        for s in (-1, 1):
            ball((.045, .04, .055), (s * .07, -.115, .0), ink())
    for i, x in enumerate((-.95, .98)):
        ball((.06, .09, .05), (x, -.3, 1.2 + i * .25), ink())
        for s in (-1, 1):
            ball((.08, .05, .015), (x + s * .07, -.27, 1.25 + i * .25), mat('#dff4ff', .1, alpha=.6), rot=(0, s * D(-25), 0))


@card('sweden', 'Meatballs, exactly 7', 'Köttbullar, exakt 7', tilt=26)
def meatballs():
    lathe([(0, 0), (.6, 0), (.75, .05), (1.1, .16), (1.08, .2), (.72, .1), (0, .08)], m=mat('#f4f7ff', .1, coat=1), smooth_profile=False)
    torus(1.0, .012, (0, 0, .178), mat('#3f6fd8', .2, coat=1))
    ball((.42, .36, .2), (-.36, .18, .16), mat('#fff0c0', .6, sss=.3, bump=.4, bscale=6))
    mb = mat('#7a4420', .35, coat=.6, bump=.7, bscale=9)
    for x, y, z in ((.12, -.25, .24), (.45, -.32, .24), (.35, .05, .24), (.68, -.02, .24), (.3, -.18, .48), (.55, -.15, .48), (.42, -.12, .7)):
        ball(.17, (x, y, z), mb)
    slab([(-.6, 0), (-.2, .12), (.4, .1), (.7, 0), (.5, -.2), (0, -.16), (-.4, -.22)], .05, (.35, -.1, .11), mat('#b07a48', .1, coat=1, sss=.2), rot=(D(-90), 0, 0), smooth=True, bevel=.02)
    random.seed(2)
    for i in range(16):
        ball(.075, (-.5 + random.random() * .42, -.55 + random.random() * .32, .17 + .09 * (i % 2)), mat('#c01028', .08, coat=1, sss=.2))
    for i in range(5):
        cyl(.13, .03, (-.55 + i * .12, .55 - i * .02, .2 + i * .02), mat('#8fd04a', .3, coat=.6), rot=(D(-20), D(10), 0), bevel=.01)
    with group('flag', (.42, -.12, .82), (0, D(8), 0)):
        cyl(.012, .7, (0, 0, .3), wood('#f0cf98', '#d8ab66'))
        slab(rrect(.42, .26, .004), .012, (.22, 0, .5), mat('#1f66b0', .6), bevel=0)
        box((.42, .016, .05), (.22, 0, .5), mat('#ffcc1e', .6), bevel=0)
        box((.05, .016, .26), (.15, 0, .5), mat('#ffcc1e', .6), bevel=0)


@card('sweden', 'Pick & mix candy', 'Lösgodis')
def candy():
    o = lathe([(0, 0), (.45, 0), (.5, .1), (.62, 1.15), (.58, 1.16), (.45, .1), (0, .08)], m=mat('#fff', .5, pattern='stripes', color2='#ff5a8a', pscale=1.3), smooth_profile=False, seg=40)
    for i, v in enumerate(o.data.vertices):
        if v.co.z > 1.1:
            v.co.z += .05 * (round(math.atan2(v.co.y, v.co.x) / (2 * PI) * 40) % 2)
    random.seed(11)
    cols = ['#ff3f5a', '#ffd23a', '#5cc04a', '#38c4d8', '#a05ad6', '#ff8a1e']
    for i in range(26):
        a, r = random.random() * 6.28, .5 * math.sqrt(random.random())
        q = (r * math.cos(a), r * math.sin(a), 1.12 + .18 * (1 - r) + random.random() * .12)
        ro = (random.random() * 2, random.random() * 2, random.random() * 6)
        k = i % 5
        c = mat(random.choice(cols), .12, coat=1, sss=.4)
        if k == 0:
            with group('fish', q, ro):
                ball((.22, .05, .1), m=mat('#e2203a', .1, coat=1, sss=.4))
                slab([(0, 0), (.13, .1), (.13, -.1)], .06, (.17, 0, 0), mat('#e2203a', .1, coat=1, sss=.4), bevel=.02)
        elif k == 1:
            torus(.1, .045, q, c, rot=ro)
        elif k == 2:
            box((.2, .2, .13), q, mat('#23232a', .3, coat=.8), rot=ro, bevel=.03)
        elif k == 3:
            ball(.11, q, c)
        else:
            tube([(-.13, 0, 0), (0, .05, 0), (.13, 0, 0)], .05, c, loc=q, rot=ro)
    with group('fish', (.2, -.45, 1.5), (0, D(-65), 0)):
        ball((.32, .08, .15), m=mat('#e2203a', .1, coat=1, sss=.4))
        slab([(0, 0), (.2, .16), (.2, -.16)], .09, (.25, 0, 0), mat('#e2203a', .1, coat=1, sss=.4), bevel=.03)
        ball((.025, .02, .025), (-.18, -.08, .04), ink())


@card('sweden', 'Santa\'s porridge', 'Tomtegröt', tilt=14)
def porridge():
    lathe([(0, 0), (.42, 0), (.46, .05), (.9, .5), (.98, .8), (.92, .82), (.8, .5), (0, .3)], m=wood('#c98a4a', '#a56a30', 2))
    displace(ball((.88, .88, .16), (0, 0, .72), mat('#fff6e2', .4, coat=.4, sss=.4)), .05, .2, 0)
    slab(rrect(.34, .34, .05), .12, (.0, 0, .9), mat('#ffd84a', .2, coat=.8, sss=.4), rot=(D(-90), 0, D(20)), bevel=.035)
    random.seed(7)
    for i in range(90):
        a, r = random.random() * 6.28, .7 * math.sqrt(random.random())
        ball(.02, (r * math.cos(a), r * math.sin(a), .73 + .16 * math.sqrt(1 - (r / .88) ** 2)), mat('#8a4a1e', .8), seg=8)
    ball((.09, .06, .05), (-.35, -.35, .88), mat('#a86a34', .5))
    with group('spoon', (.45, .1, .8), (0, D(38), D(-20))):
        tube([(0, 0, 0), (0, 0, 1.25)], [.04, .06], wood('#e0b070', '#c08a48'), smooth=False)
        ball((.15, .06, .2), (0, 0, -.08), wood('#e0b070', '#c08a48'))
    with group('nisse', (-.85, -.2, 0)):
        ball((.16, .15, .2), (0, 0, .18), mat('#6a7484', .7))
        ball(.12, (0, 0, .44), mat('#ffc9a3', .4, sss=.2))
        cone(.14, .4, (0, 0, .68), mat('#e02a2a', .6))
        ball((.1, .06, .13), (0, -.09, .34), mat('#fff', .8))
        ball(.03, (0, -.12, .45), mat('#ff9a86'))


@card('sweden', 'Candle arch', 'Adventsljusstake')
def candlearch():
    w = mat('#d8322a', .3, coat=.6)
    slab([(-1.0, 0), (1.0, 0), (.95, .16), (-.95, .16)], .36, m=w, bevel=.03)
    for i in range(7):
        x = -.84 + i * .28
        h = .3 + .55 * math.cos((i - 3) / 3 * 1.2)
        box((.1, .14, h), (x, 0, .14 + h / 2), w, bevel=.02)
        cyl(.075, .05, (x, 0, .16 + h), gold())
        cyl(.05, .34, (x, 0, .34 + h), mat('#fffaf0', .4, sss=.3))
        lathe([(0, 0), (.05, .07), (.025, .17), (0, .24)], (x, 0, .52 + h), mat('#ffb82e', .3, emit=5))
    for i in range(6):
        x = -.7 + i * .28
        h0 = .3 + .55 * math.cos((i - 3) / 3 * 1.2)
        h1 = .3 + .55 * math.cos((i - 2) / 3 * 1.2)
        tube([(x - .14, 0, .08 + h0), (x + .14, 0, .08 + h1)], .045, w, smooth=False)
    for s in (-1, 1):
        slab([(-.09, .06), (0, -.09), (.09, .06), (.05, .11), (0, .07), (-.05, .11)], .03, (s * .62, -.19, .08), mat('#fff', .4), bevel=.008)


@card('sweden', 'Knitted hat', 'Stickad mössa')
def knithat():
    c = [mat('#1f66b0', .9, sheen=.8, bump=.5, bscale=30), mat('#ffcc1e', .9, sheen=.8, bump=.5, bscale=30)]
    for i in range(9):
        t = i / 8 * 1.35
        r = .8 * math.cos(t) ** .7
        n = max(8, int(34 * r / .8))
        for k in range(n):
            a = 2 * PI * (k + .5 * (i % 2)) / n
            zz = .42 + .95 * math.sin(t)
            m = c[1] if i in (2, 3) and k % 4 < 2 or i == 5 else c[0]
            for s in (-1, 1):
                ball((.055, .04, .095), (r * math.cos(a + s * .035), r * math.sin(a + s * .035), zz), m, rot=(0, s * D(24), a - PI / 2), seg=10)
    lathe([(.78, .3), (.8, .5), (.62, 1.0), (.3, 1.3), (0, 1.36)], m=c[0])
    for k in range(34):
        a = 2 * PI * k / 34
        tube([(.83 * math.cos(a), .83 * math.sin(a), .05), (.86 * math.cos(a), .86 * math.sin(a), .25), (.83 * math.cos(a), .83 * math.sin(a), .44)], .075, c[1] if k % 2 else c[0], seg=8, sub=3)
    p = ball(.27, (0, 0, 1.55), mat('#ffcc1e', .9))
    fur(p, .16, 2500, '#ffc21e', '#ffe890', clump=0)


# =============================== space ============================================================

@card('space', 'Saturn, showing off', 'Saturnus som skryter')
def saturn():
    with group('s', (0, 0, 1.0), (D(18), D(18), 0)):
        b = lathe([(.68 * math.sin(t), -.68 * math.cos(t)) for t in [PI * i / 30 for i in range(31)]], None, None, smooth_profile=False)  if False else None
        cols = ['#e8b060', '#f6d490', '#d99a4a', '#ffe2a8', '#e8b060', '#c98838', '#f6d490', '#e8b060', '#ffe2a8']
        n = len(cols)
        for i, c in enumerate(cols):
            t0, t1 = PI * i / n, PI * (i + 1) / n
            lathe([(.7 * math.sin(t0 + (t1 - t0) * k / 6), -.7 * math.cos(t0 + (t1 - t0) * k / 6)) for k in range(7)], m=mat(c, .4, coat=.4), smooth_profile=False)
        for r, w, c in ((.98, .1, '#ffcf8a'), (1.16, .07, '#c98a5a'), (1.3, .05, '#ffe6bc')):
            torus(r, w, m=mat(c, .3, coat=.6), scale=(1, 1, .12), seg=90)
    e = ball(.001, (0, 0, 1))
    for s in (-1, 1):
        ball((.1, .05, .13), (s * .19, -.63, 1.27), mat('#fff', .08, coat=1))
        ball((.055, .03, .07), (s * .18, -.68, 1.27), ink())
    tube([(-.13, -.7, 1.06), (0, -.73, 1.0), (.17, -.7, 1.1)], .02, ink())


@card('space', 'UFO on lunch break', 'UFO på lunch')
def ufo():
    m = mat('#aab4c8', .15, 1)
    with group('u', (0, 0, .95), (D(10), D(-10), 0)):
        lathe([(0, -.22), (.45, -.2), (1.0, 0), (1.05, .05), (.95, .1), (.5, .26), (0, .3)], m=m, smooth_profile=False)
        torus(1.03, .05, (0, 0, .04), mat('#ff5a9a', .15, coat=1))
        lathe([(.5, .25), (.48, .5), (.3, .72), (0, .8)], m=mat('#9af0ff', .03, alpha=.3, coat=1))
        for i in range(12):
            a = i * .5236
            ball(.075, (.78 * math.cos(a), .78 * math.sin(a), .17), mat(['#ffe14d', '#6ee06a', '#ff5a5a'][i % 3], .1, emit=1.8))
        g = mat('#7ee05a', .3, coat=.6, sss=.2)
        ball((.2, .18, .22), (0, 0, .48), g)
        for s in (-1, 1):
            ball((.075, .05, .1), (s * .08, -.15, .52), ink())
            tube([(s * .06, 0, .65), (s * .12, 0, .72)], .012, g)
        tube([(-.05, -.18, .38), (0, -.185, .36), (.05, -.18, .38)], .01, ink())
    lathe([(.3, .75), (.7, 0)], m=mat('#c8ff9a', .5, alpha=.25, emit=.6), smooth_profile=False)
    with group('burger', (0, 0, .25), (0, D(14), 0)):
        ball((.2, .2, .09), (0, 0, .1), mat('#d98a3a', .3, coat=.6))
        cyl(.2, .05, (0, 0, .04), mat('#5a2d18', .6))
        cyl(.21, .03, (0, 0, .08), mat('#7ccf3a', .4))
        cyl(.19, .06, (0, 0, -.02), mat('#d98a3a', .3, coat=.6))


@card('space', 'Alien tourist', 'Utomjordisk turist')
def alien():
    g = mat('#7ee05a', .25, coat=.7, sss=.25)
    b = blob([((0, 0, 1.42), (.6, .48, .5)), ((0, -.05, 1.05), (.3, .28, .25))], g, smooth=12)
    lathe([(0, 0), (.4, .02), (.42, .5), (.28, .85), (0, .9)], m=mat('#ff8a3a', .6, pattern='spots', color2='#ffe14d', pscale=4))
    for s in (-1, 1):
        ball((.19, .1, .26), (s * .25, -.4, 1.5), ink(), rot=(0, s * D(-24), 0))
        ball(.04, (s * .25 - .06, -.52, 1.6), mat('#fff', emit=2))
        tube([(s * .2, 0, 1.85), (s * .3, 0, 2.1)], .025, g)
        ball(.075, (s * .3, 0, 2.14), mat('#ffe14d', .1, coat=1, emit=.6))
        tube([(s * .33, 0, .72), (s * .55, -.1, .5), (s * .3, -.42, .58)], [.08, .07, .06], g)
        ball((.13, .2, .08), (s * .2, -.1, .04), g)
    smile(b, 0, 1.08, .1, .04, .014)
    box((.34, .16, .24), (0, -.5, .58), mat('#23232c', .3, coat=.6), bevel=.03)
    cyl(.09, .1, (0, -.6, .58), chrome(), rot=(D(90), 0, 0))
    ball((.065, .03, .065), (0, -.65, .58), mat('#3f8fe8', .03, coat=1))
    box((.08, .06, .05), (.09, -.52, .73), mat('#e23b4e'), bevel=.01)
    tube([(-.16, -.45, .68), (-.26, -.25, .95), (0, .2, 1.05), (.26, -.25, .95), (.16, -.45, .68)], .018, mat('#e23b4e', .5))


@card('space', 'Astronaut helmet', 'Astronauthjälm')
def astronaut():
    w = mat('#f6f8fc', .2, coat=.9)
    ball((.85, .82, .85), (0, 0, 1.05), w)
    ball((.64, .3, .5), (0, -.6, 1.1), mat('#ffb030', .03, 1, coat=1))
    torus(.62, .07, (0, -.58, 1.1), w, rot=(D(90), 0, 0), scale=(1.05, .82, 1))
    for s in (-1, 1):
        cyl(.24, .16, (s * .82, 0, 1.05), mat('#e23b3b', .2, coat=.9), rot=(0, D(90), 0))
        cyl(.14, .2, (s * .85, 0, 1.05), chrome(), rot=(0, D(90), 0))
    torus(.6, .1, (0, 0, .3), chrome())
    cyl(.66, .16, (0, 0, .14), w, r2=.6)
    tube([(.85, 0, .95), (.75, -.5, .7), (.25, -.85, .62)], .025, ink())
    ball((.07, .05, .05), (.22, -.86, .62), ink())
    box((.16, .1, .12), (0, -.05, 1.9), mat('#e23b3b', .2, coat=.9), bevel=.03)
    slab(star2d(5, .1, .045), .03, (-.38, -.68, 1.62), gold(), rot=(D(-35), 0, 0), bevel=.01)
    tube([(-.35, -.86, 1.28), (-.2, -.89, 1.36)], .03, mat('#fff', emit=1.5))


@card('space', 'Sleepy moon', 'Sömnig måne')
def moon():
    n = 24
    pts = [(math.cos(a), math.sin(a)) for a in [D(50 + 260 * i / n) for i in range(n + 1)]]
    inn = [(.42 + .72 * math.cos(a), .72 * math.sin(a)) for a in [D(292 - 224 * i / n) for i in range(n + 1)]]
    o = slab([(x * 1.0, z + 1.05) for x, z in pts + inn[2:-2]], .42, m=mat('#ffe27a', .4, coat=.5, sss=.2, bump=.3, bscale=6), bevel=.16, seg=6)
    for x, z, r in ((-.72, 1.55, .09), (-.6, .55, .12), (-.2, .22, .08), (-.35, 1.85, .06)):
        torus(r, .025, (x, -.2, z), mat('#e8bc4a', .5), rot=(D(90), 0, 0))
    tube([(-.62, -.24, 1.18), (-.52, -.25, 1.11), (-.4, -.24, 1.16)], .024, ink())
    tube([(-.58, -.24, .92), (-.48, -.25, .87), (-.38, -.24, .92)], .02, ink())
    ball((.07, .02, .05), (-.68, -.21, .98), mat('#ffa07a', .7))
    with group('cap', (-.05, 0, 2.0), (0, D(28), 0)):
        cyl(.32, .14, (0, 0, -.02), mat('#fff', .8, sheen=.6), bevel=.06)
        tube([(0, 0, 0), (.05, 0, .32), (.32, 0, .55), (.62, 0, .4)], [.28, .2, .11, .04], mat('#3f6fd8', .7, sheen=.5, pattern='spots', color2='#ffe14d', pscale=6))
        ball(.09, (.64, 0, .34), mat('#fff', .8, sheen=.6))
    for i, s in enumerate((.24, .17, .12)):
        text('Z', s * 1.6, (.45 + i * .02 - .1 * i, -.1, .75 + i * .3), mat('#8ab4ff', .3, coat=.6), .03)
    for x, z in ((.78, 1.3), (.68, .4)):
        slab(star2d(5, .13, .06), .05, (x, 0, z), mat('#fff4b0', .3, emit=.6), bevel=.02)


@card('space', 'Sun on holiday', 'Sol på semester')
def sunny():
    y = mat('#ffc21e', .3, coat=.6, sss=.2, emit=.25)
    b = ball((.62, .4, .62), (0, 0, 1.05), y)
    for i in range(12):
        a = i * .5236
        l = .3 if i % 2 else .22
        cone(.13, l, ((.72 + l / 2 - .02) * math.cos(a), 0, 1.05 + (.72 + l / 2 - .02) * math.sin(a)), mat('#ff8a1e', .3, coat=.6), rot=(0, PI / 2 - a, 0), tip=.04)
    for s in (-1, 1):
        ball((.2, .06, .15), (s * .22, -.36, 1.18), mat('#15203a', .04, coat=1))
        torus(.19, .03, (s * .22, -.36, 1.18), mat('#e23b4e', .15, coat=1), rot=(D(90), 0, 0), scale=(1.05, .8, 1))
        tube([(s * .22 - .1, -.425, 1.25), (s * .22 - .02, -.43, 1.27)], .014, mat('#fff', emit=1.5))
        ball((.09, .03, .06), (s * .4, -.3, .95), mat('#ff8a5a', .8))
    tube([(-.04, -.4, 1.2), (.04, -.4, 1.2)], .025, mat('#e23b4e'))
    smile(b, 0, .92, .24, .13, .026, mat('#a03a10'))


@card('space', 'Ray gun', 'Strålpistol')
def raygun():
    r = mat('#e23b4e', .12, coat=1, metal=.3)
    with group('g', (0, 0, .25), (0, D(-8), 0)):
        ball((.62, .3, .34), (.25, 0, .95), r)
        cyl(.13, .75, (-.6, 0, .97), chrome(), rot=(0, D(90), 0))
        for i, q in enumerate((.3, .25, .2, .15)):
            torus(q, .035, (-.42 - i * .16, 0, .97), mat('#38e0ff', .1, coat=1, emit=1.2), rot=(0, D(90), 0))
        ball(.13, (-1.05, 0, .97), mat('#6eff6a', .1, emit=3))
        slab([(.25, .72), (.6, .72), (.82, .0), (.45, -.04)], .24, m=mat('#ffcc33', .2, coat=.9), bevel=.07)
        torus(.15, .035, (.2, 0, .58), chrome(), rot=(D(90), 0, 0))
        tube([(.22, 0, .7), (.17, 0, .52)], .035, chrome())
        slab([(0, 0), (.5, .0), (.42, .3)], .06, (.4, 0, 1.22), mat('#38c4d8', .15, coat=1), bevel=.025)
        slab([(0, 0), (.4, .0), (.38, .22)], .06, (-.05, 0, 1.25), mat('#38c4d8', .15, coat=1), bevel=.025)
        cyl(.13, .5, (.28, 0, .98), mat('#6eff6a', .05, alpha=.9, emit=.8), rot=(D(90), 0, 0))
        torus(.15, .03, (.28, -.27, .98), gold(), rot=(D(90), 0, 0))
    for z, l in ((1.45, .25), (1.2, .35), (.95, .25)):
        tube([(-1.35, 0, z), (-1.35 - l, 0, z + (z - 1.2) * .5)], .03, mat('#6eff6a', emit=2), smooth=False)


@card('space', 'Telescope', 'Teleskop')
def telescope():
    with group('t', (0, 0, 1.25), (0, D(-62), D(-24))):
        cyl(.27, 1.1, (0, 0, -.35), mat('#2f5fc0', .15, coat=1))
        cyl(.21, .55, (0, 0, .4), gold())
        cyl(.15, .35, (0, 0, .78), mat('#2f5fc0', .15, coat=1))
        for z, r in ((-.9, .3), (.17, .29), (.67, .23)):
            torus(r, .04, (0, 0, z), gold())
        ball((.25, .25, .07), (0, 0, -.9), mat('#aee6ff', .03, coat=1))
        cyl(.1, .12, (0, 0, 1.0), ink())
        cyl(.05, .4, (.33, 0, .0), gold())
        for i in range(5):
            a = i * 1.3
            slab(star2d(5, .06, .028), .012, (.272 * math.cos(a), .272 * math.sin(a), -.6 + i * .16), mat('#ffe14d', .2, emit=.5), rot=(0, 0, a + PI / 2), bevel=.003)
    cyl(.12, .2, (0, 0, 1.0), chrome())
    for i in range(3):
        a = D(30 + 120 * i)
        tube([(.05 * math.cos(a), .05 * math.sin(a), .95), (.6 * math.cos(a), .6 * math.sin(a), 0)], [.05, .035], wood(), smooth=False)
        ball(.055, (.6 * math.cos(a), .6 * math.sin(a), .03), gold())


@card('space', 'Shooting star', 'Stjärnfall')
def comet():
    with group('s', (.42, 0, .72), (0, D(14), 0)):
        slab(star2d(5, .62, .32), .3, m=mat('#ffd21e', .15, coat=1, emit=.25), bevel=.12, seg=6)
        for s in (-1, 1):
            ball((.075, .05, .11), (s * .13, -.16, .07), ink())
            ball(.022, (s * .13 - .02, -.21, .12), mat('#fff', emit=2))
            ball((.06, .02, .04), (s * .25, -.15, -.06), mat('#ff8a5a', .8))
        tube([(-.08, -.17, -.08), (0, -.18, -.13), (.08, -.17, -.08)], .016, ink())
    for i, (c, dz, l) in enumerate((('#ff5a5a', .3, 1.35), ('#ffa01e', .16, 1.5), ('#ffe14d', .02, 1.55), ('#5cd05a', -.12, 1.45), ('#38b4f0', -.26, 1.3), ('#a05ad6', -.38, 1.1))):
        tube([(.3 - dz * .5, .1, .8 + dz * .8), (-.2 - dz * .6, .1, 1.05 + dz), (-.2 - l * .55, .1, 1.05 + dz * 1.2 + l * .5)], [.085, .075, .02], mat(c, .15, coat=1, emit=.2))
    for x, z, r in ((-.75, .85, .1), (.85, 1.6, .12), (.45, 1.9, .07), (-.35, .5, .07), (1.0, 1.2, .06)):
        slab(star2d(4, r, r * .35), .04, (x, 0, z), mat('#fff', .3, emit=1), bevel=.01)


@card('space', 'Satellite', 'Satellit')
def satellite():
    with group('s', (0, 0, 1.0), (D(16), D(-20), D(16))):
        box((.55, .5, .62), m=mat('#ffb92e', .3, 1, bump=.5, bscale=8), bevel=.04)
        for s in (-1, 1):
            cyl(.03, .3, (s * .4, 0, 0), chrome(), rot=(0, D(90), 0))
            for k in range(2):
                box((.4, .04, .62), (s * (.72 + k * .43), 0, 0), chrome(), bevel=.01)
                for i in range(2):
                    for j in range(4):
                        box((.17, .03, .13), (s * (.72 + k * .43) - .095 + i * .19, -.015, -.22 + j * .148), mat('#1f3fa8', .06, coat=1, metal=.4), bevel=.005)
        lathe([(0, 0), (.2, .04), (.36, .16), (.42, .26)], (0, 0, .36), mat('#f6f8fc', .2, coat=.9), solid=.025)
        cyl(.015, .32, (0, 0, .52), chrome())
        ball(.04, (0, 0, .69), mat('#e23b3b', emit=1.5))
        cyl(.13, .1, (0, -.27, .08), ink(), rot=(D(90), 0, 0))
        ball((.1, .04, .1), (0, -.31, .08), mat('#38c4d8', .03, coat=1))
        for i in range(3):
            box((.08, .03, .05), (-.15 + i * .15, -.26, -.18), mat(['#e23b3b', '#6ee06a', '#fff'][i], emit=.8), bevel=.01)
        tube([(-.2, 0, -.3), (-.4, 0, -.65)], .012, chrome(), smooth=False)
        tube([(.2, 0, -.3), (.4, 0, -.65)], .012, chrome(), smooth=False)


@card('space', 'Space cat', 'Rymdkatt')
def spacecat():
    c, t = '#e88a3a', '#ffd8a0'
    w = mat('#f6f8fc', .3, coat=.7)
    blob([((0, 0, .5), (.42, .36, .45))], w)
    b = blob([((0, -.02, 1.25), (.4, .35, .34)), ((-.25, 0, 1.55), (.1, .08, .18), (0, D(-16), 0)), ((.25, 0, 1.55), (.1, .08, .18), (0, D(16), 0))], mat(c, .7), voxel=.04)
    fur(b, .045, 5000, c, t)
    ball((.66, .62, .62), (0, 0, 1.3), mat('#cfeeff', .02, alpha=.16, coat=1))
    torus(.45, .07, (0, 0, .86), mat('#e23b4e', .2, coat=.9))
    for s in (-1, 1):
        ball(.09, (s * .15, -.32, 1.31), mat('#6ee08a', .08, coat=1))
        ball((.03, .03, .07), (s * .15, -.4, 1.31), ink())
        ball((.09, .07, .065), (s * .07, -.37, 1.15), mat('#fff', .8))
        tube([(s * .34, 0, .7), (s * .6, -.12, .85), (s * .72, -.18, 1.1)], [.13, .12, .1], w)
        ball(.12, (s * .74, -.18, 1.18), mat('#e23b4e', .3, coat=.6))
        ball((.17, .24, .14), (s * .22, -.12, .1), w)
        torus(.13, .035, (s * .64, -.13, .92), mat('#3f8fe8', .3), rot=(0, s * D(25), 0))
    ball((.04, .03, .03), (0, -.44, 1.2), mat('#ff8a98', .2))
    box((.3, .08, .2), (0, -.36, .55), mat('#aab4c8', .3, metal=.6), bevel=.03)
    for i, k in enumerate(('#e23b3b', '#ffd23a', '#6ee06a')):
        ball(.03, (-.08 + i * .08, -.41, .57), mat(k, .1, emit=1.2))
    tube([(.2, .35, .2), (.55, .5, .15), (.85, .3, .4), (.8, .15, .65)], [.09, .09, .08, .06], w)


@card('space', 'Black hole (it\'s hungry)', 'Svart hål (det är hungrigt)')
def blackhole():
    with group('b', (0, 0, 1.0), (D(26), D(-14), 0)):
        ball(.46, m=mat('#050308', .9, coat=0))
        for i, (r, w, c) in enumerate(((.62, .07, '#fff2c0'), (.76, .08, '#ffc23a'), (.92, .08, '#ff7a1e'), (1.07, .06, '#d8306a'), (1.2, .04, '#7a3ee0'))):
            torus(r, w, m=mat(c, .4, emit=3.2 - i * .55), scale=(1, 1, .14), seg=90)
        torus(.5, .03, m=mat('#fff2c0', emit=3), rot=(D(64), 0, 0))
    for s in (-1, 1):
        ball((.1, .05, .1), (s * .16, -.44, 1.12), mat('#fff', .2, emit=.5))
        ball((.05, .03, .05), (s * .15, -.49, 1.12), ink())
    slab([(-.14, .05), (.14, .05), (.07, -.07), (-.07, -.07)], .04, (0, -.47, .9), mat('#e23b4e', .3, emit=.5), bevel=.012)
    for x, z, a in ((-.95, 1.65, 20), (.95, .4, 60)):
        with group('sock', (x, -.1, z), (0, D(a), 0), .16):
            tube([(.15, 0, 1.6), (.12, 0, .8), (-.3, 0, .4), (-.8, 0, .4)], [.33, .32, .34, .25], mat('#ff5a8a', .8))
            torus(.33, .1, (.15, 0, 1.55), mat('#ffe14d', .8))
