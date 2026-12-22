"""The six opponents. Every character uses the same rig, both for the Cycles
renders (sprites, films) and for the browser's 3D view (web/js/actors.js):

  Body, Head, ArmL, ArmR        turned / squashed by the animation
  EyeL, EyeR                    turned for the gaze
  LidL, LidR                    x rotation: LID_OPEN .. LID_SHUT
  BrowL, BrowR                  raised and tilted
  Mouth_smile|open|sad|oh       one visible at a time
  Extra                         character specific (tail, trunk, fish ...)
"""
from cards import *  # noqa: F403

LID_OPEN, LID_SHUT = -52, 48
CHARACTERS = {}


def character(en, sv):
    def deco(fn):
        CHARACTERS[fn.__name__] = dict(en=en, sv=sv, fn=fn)
        return fn
    return deco


def eye(side, x, z, r, head, iris='#4a7ac8', lid='#ffffff', inset=.45, brow=None, brow_z=1.5, brow_len=1.0, brow_r=.2, y=None):
    p, n = surf(head, side * x, z)
    if y is not None:
        p.y = y
    c = p + Vector((0, r * inset, 0))
    s = 'L' if side < 0 else 'R'
    with group('Eye' + s, c):
        ball(r, m=mat('#fffdfa', .08, coat=1), name='white')
        ball((r * .60, r * .22, r * .60), (0, -r * .84, 0), mat('#1d1a28', .2, coat=1))
        ball((r * .54, r * .235, r * .54), (0, -r * .855, 0), mat(iris, .15, coat=1, pattern='noise', color2='#ffffff', pscale=3) if False else mat(iris, .1, coat=1))
        ball((r * .38, r * .24, r * .38), (0, -r * .865, r * -.1), mat(_lighter(iris), .1, coat=1))
        ball((r * .27, r * .25, r * .27), (0, -r * .885, 0), ink())
        ball(r * .12, (-r * .2, -r * 1.06, r * .24), mat('#ffffff', emit=2))
        ball(r * .06, (r * .16, -r * 1.08, -r * .18), mat('#ffffff', emit=1.5))
    with group('Lid' + s, c, (D(LID_OPEN), 0, 0)):
        lathe([(r * 1.09 * math.cos(t), r * 1.09 * math.sin(t)) for t in [PI / 2 * i / 10 for i in range(11)]], m=mat(lid, .45, sss=.1, coat=.2), smooth_profile=False, solid=r * .05)
        torus(r * 1.08, r * .045, m=mat(lid, .4, coat=.2))
    if brow:
        with group('Brow' + s, c + Vector((0, -r * .9, r * brow_z))):
            L = r * brow_len
            tube([(-L, .08 * L, -.12 * L), (0, -.1 * L, .1 * L), (L, .08 * L, -.12 * L)], [r * brow_r * .7, r * brow_r, r * brow_r * .7], mat(brow, .7))


def _lighter(h):
    h = h.lstrip('#')
    return '#' + ''.join('%02x' % min(255, int(int(h[i:i + 2], 16) * .6 + 102)) for i in (0, 2, 4))


def mouths(head, x, z, w, line='#5a1f24', open_w=.75, y=None):
    """The four mouth shapes, laid on the head's surface."""
    def on(px, pz, out=0.0):
        p, n = surf(head, px, pz)
        if y is not None:
            p.y = y
        return p + n * out
    m = mat(line, .35, coat=.4)
    r = w * .075
    with group('Mouth_smile'):
        tube([on(x + w * t, z + w * .38 * t * t - w * .16, r * .3) for t in (-1, -.66, -.33, 0, .33, .66, 1)], [r * .7, r, r, r, r, r, r * .7], m)
        for s in (-1, 1):
            ball(r * 1.3, on(x + s * w * 1.02, z + w * .24, r * .2), m)
    with group('Mouth_sad'):
        tube([on(x + w * .8 * t, z - w * .3 * t * t, r * .3) for t in (-1, -.66, -.33, 0, .33, .66, 1)], [r * .7, r, r, r, r, r, r * .7], m)
    p, n = surf(head, x, z - w * .15)
    if y is not None:
        p.y = y
    for name, sx, sz in (('Mouth_open', open_w, .62), ('Mouth_oh', .36, .48)):
        with group(name, p, look(n)):
            ball((w * sx * 1.1, w * .16, w * sz * 1.12), m=m)
            ball((w * sx, w * .2, w * sz), (0, -w * .02, 0), mat('#5c1020', .5))
            if name == 'Mouth_open':
                ball((w * sx * .62, w * .16, w * sz * .42), (0, -w * .1, -w * sz * .48), mat('#ff6f7f', .25, coat=.8, sss=.2))
                box((w * sx * 1.25, w * .12, w * .17), (0, -w * .155, w * sz * .62), mat('#ffffff', .15, coat=1), bevel=w * .05)


def arm(side, x, z, sleeve, hand, length=.62, r=.13, y=0, hand_r=.15, fingers=True, pose=0, hold=None, cuff=None):
    s = 'L' if side < 0 else 'R'
    with group('Arm' + s, (side * x, y, z), (0, 0, 0)):
        tube([(0, 0, 0), (side * .16, -.03, -length * .45), (side * .08, -.2, -length)], [r * 1.15, r, r * .85], sleeve)
        h = Vector((side * .05, -.3, -length * 1.1))
        if cuff:
            torus(r * .95, r * .28, Vector((side * .07, -.22, -length * .99)), cuff, rot=(D(25), 0, 0))
        with group('hand', h):
            ball((hand_r * .9, hand_r, hand_r * .85), m=hand)
            if fingers:
                for k in range(3):
                    tube([(side * (-.05 + k * .055), -hand_r * .5, -.02), (side * (-.055 + k * .06), -hand_r * 1.15, -.05), (side * (-.05 + k * .055), -hand_r * 1.3, -.12)], [hand_r * .36, hand_r * .33, hand_r * .26], hand)
                tube([(-side * hand_r * .5, -hand_r * .2, .02), (-side * hand_r * 1.0, -hand_r * .7, .06)], [hand_r * .36, hand_r * .3], hand)
            if hold:
                hold()


def bowtie(loc, c, c2, k=1):
    with group('bow', loc, (0, 0, 0), k):
        for s in (-1, 1):
            blob([((s * .1, 0, 0), (.09, .05, .06)), ((s * .2, 0, 0), (.09, .06, .11))], mat(c, .5, sheen=.6), voxel=.02, smooth=3)
            for q in (-.05, .02, .07):
                ball(.014, (s * .2, -.065, q), mat(c2, .5), seg=10)
        ball((.055, .06, .06), (0, -.02, 0), mat(c, .5, sheen=.6))


# ---------------------------------------------------------------------------------------------------

@character('Professor Goldie', 'Professor Guldis')
def goldie():
    brass, cop = mat('#e8a93a', .22, 1), mat('#c4683a', .28, 1)
    tweed = mat('#7a5a3c', .9, sheen=.6, pattern='checker', color2='#8f6d4a', pscale=22, bump=.3, bscale=60)
    with group('Body'):
        lathe([(0, .0), (.42, .02), (.62, .3), (.66, .7), (.52, 1.05), (.3, 1.18), (0, 1.18)], m=tweed)
        b = bpy.context.scene.objects[-1]
        # shirt front, waistcoat, lapels, buttons, pocket watch
        for z in (.35, .5, .65, .8, .95):
            p, n = surf(b, 0, z)
            ball((.16 + (z - .3) * .1, .03, .12), p - n * .0, mat('#fffaf0', .7), rot=look(n))
        for s in (-1, 1):
            pts = [surf(b, s * q, z)[0] + Vector((0, -.02, 0)) for q, z in ((.2, 1.08), (.3, .85), (.18, .6), (.12, .3))]
            tube(pts, [.03, .085, .06, .03], mat('#5f4229', .85, sheen=.5), flat=.5)
            p, n = surf(b, s * .4, .5)
            box((.2, .03, .12), p, mat('#5f4229', .85), rot=look(n), bevel=.012)
            for k in range(6):
                a = k * 1.047
                q, n2 = surf(b, s * .58 * math.cos(a * .1), .2 + k * .1)
        for z in (.36, .52, .68):
            p, n = surf(b, 0, z)
            ball((.035, .02, .035), p + n * .03, brass, rot=look(n))
        c0, c1 = surf(b, .06, .52)[0], surf(b, .4, .55)[0]
        tube([c0 + Vector((0, -.05, 0)), (c0 + c1) / 2 + Vector((0, -.1, -.12)), c1 + Vector((0, -.04, 0))], .012, brass)
        p, n = surf(b, .4, .6)
        slab([(-.09, 0), (.09, 0), (.05, .14), (0, .07), (-.06, .13)], .02, p + n * .03, mat('#e23b4e', .7), rot=look(n), bevel=.005)
        for i in range(12):
            a = i * .5236
            ball(.028, (.33 * math.cos(a), .33 * math.sin(a), 1.17), brass, seg=12)
        cyl(.36, .1, (0, 0, 1.17), brass)
        torus(.33, .05, (0, 0, 1.26), cop)
        # gauge and pipes on the back/side
        for s in (-1, 1):
            tube([(s * .3, .2, 1.1), (s * .55, .25, 1.2), (s * .62, .22, 1.45), (s * .5, .15, 1.6)], .04, cop)
            torus(.055, .02, (s * .62, .22, 1.42), brass)
        bowtie((0, -.36, 1.17), '#2f6fd0', '#ffe14d', 1.25)
        with group('Head', (0, 0, 1.25)):
            R = .74
            # sand, gravel, castle, weed
            random.seed(2)
            lathe([(0, .06), (.3, .07), (.46, .16), (.5, .24), (0, .3)], m=mat('#f0d79a', .9, bump=.6, bscale=30))
            for i in range(70):
                a, q = random.random() * 6.28, .47 * math.sqrt(random.random())
                ball(.022 + random.random() * .02, (q * math.cos(a), q * math.sin(a), .285 - q * .05), mat(random.choice(['#ff8a9a', '#8ad8ff', '#ffe14d', '#b8f08a', '#fff']), .2, coat=.8), seg=10)
            with group('castle', (.36, .16, .27)):
                for x, h in ((-.09, .24), (.09, .3), (0, .16)):
                    cyl(.055, h, (x, 0, h / 2), mat('#c9a8e8', .5), seg=16)
                    cone(.07, .11, (x, 0, h + .05), mat('#e23b6a', .4))
            for s, x in ((-1, -.42), (1, -.3)):
                tube([(x, .2, .25), (x + .05, .22, .5), (x - .05, .2, .75), (x + .03, .2, .95 + s * .06)], [.03, .04, .035, .01], mat('#3fae5a', .4, coat=.5), flat=.35)
            with group('Extra', (0, -.02, .72)):  # the fish
                o = mat('#ff7a14', .16, coat=1, sss=.12)
                h = blob([((0, 0, 0), (.4, .4, .34)), ((0, -.1, -.08), (.33, .36, .24)), ((0, .3, .02), (.2, .3, .2))], o, voxel=.03, smooth=10)
                ball((.26, .22, .15), (0, -.24, -.16), mat('#ffd9a8', .2, coat=1, sss=.15))
                for q in range(16):
                    a = q * 2.4
                    x, z = .3 * math.cos(a) * (q / 16) ** .5, .2 + .1 * math.sin(a)
                    p, n = surf(h, x, z)
                    if n.y < -.05:
                        ball((.05, .012, .045), p, mat('#ffa24a', .15, coat=1), rot=look(n), seg=14)
                for s in (-1, 1):
                    eye(s, .19, .1, .155, h, '#2f8ad0', '#ff7a14', .1, brow='#b8430a', brow_z=1.35, brow_len=.8, brow_r=.17)
                    with group('Fin' + ('L' if s < 0 else 'R'), (s * .36, -.02, -.08), (0, s * D(-20), 0)):
                        for k in range(4):
                            tube([(0, 0, 0), (s * .16, .02, .06 - k * .06), (s * .3, .05, .1 - k * .1)], [.035, .045, .025], mat('#ff5a0a', .25, coat=.8, sss=.3), flat=.5)
                for k in range(5):
                    tube([(0, .5, .02), (0, .68, (k - 2) * .1), (0, .82, (k - 2) * .19)], [.05, .06, .03], mat('#ff5a0a', .25, coat=.8, sss=.3), flat=.5)
                mouths(h, 0, -.12, .13, '#a83a08')
                # monocle and mortarboard
                torus(.175, .02, (.2, -.42, .1), brass, rot=(D(90), 0, D(14)))
                tube([(.36, -.36, .08), (.42, -.3, -.1), (.36, -.2, -.28)], .008, brass)
                with group('Hat', (0, 0, .33), (D(-6), D(7), 0)):
                    cyl(.24, .12, (0, 0, .02), mat('#23233a', .7, sheen=.4), r2=.22)
                    box((.62, .62, .035), (0, 0, .1), mat('#23233a', .7, sheen=.4), rot=(0, 0, D(45)), bevel=.012)
                    ball(.03, (0, 0, .125), gold())
                    tube([(0, 0, .13), (.2, -.17, .125), (.31, -.27, .08), (.32, -.29, -.08)], .012, gold())
                    cyl(.03, .1, (.32, -.29, -.1), gold(), r2=.018)
            cyl(.655, .015, (0, 0, 1.02), mat('#a8e8ff', .02, alpha=.35, coat=1), bevel=.002)
            lathe([(.02, .02), (.42, .04), (.68, .32), (R, .68), (.68, 1.02), (.52, 1.24), (.5, 1.3), (.56, 1.35)], m=mat('#cfefff', .01, alpha=.13, coat=1, name='glass'), seg=64)
            torus(.55, .028, (0, 0, 1.35), mat('#e8f8ff', .03, alpha=.5, coat=1))
            for x, y, z, r in ((-.2, -.3, .42, .03), (-.26, -.28, .58, .022), (.3, -.28, .95, .035), (.34, -.2, .82, .02)):
                ball(r, (x, y, z), mat('#e8fbff', .02, alpha=.5, coat=1), seg=14)
            tube([(-.52, -.42, .95), (-.6, -.38, .72), (-.56, -.4, .5)], [.01, .025, .01], mat('#ffffff', .1, emit=.8, alpha=.7))
        for s in (-1, 1):
            for k in range(4):
                torus(.12 - k * .006, .032, (s * (.6 + k * .02), 0, .96 - k * .05), brass, rot=(0, s * D(30), 0))

            def pointer():
                cyl(.014, .95, (.02, -.14, .3), wood('#f0cf98', '#d8ab66'), rot=(D(14), D(8), 0))
                ball(.03, (.09, -.25, .76), mat('#e23b4e', .2, coat=1))
            arm(s, .64, .9, tweed, mat('#ffffff', .6, sheen=.3), .55, hold=pointer if s > 0 else None, cuff=brass)


@character('Gnorman the Gnome', 'Tomten Torsten')
def gnorman():
    skin = mat('#ffc4a0', .4, sss=.2, coat=.25)
    coat = mat('#2f63c0', .75, sheen=.6, bump=.2, bscale=50)
    beard = mat('#fffaf2', .75, sss=.1)
    red = mat('#d92626', .8, sheen=.7, bump=.25, bscale=45)
    with group('Body'):
        b = blob([((0, 0, .5), (.68, .6, .56)), ((0, 0, .95), (.5, .46, .4))], coat, smooth=10)
        t = torus(.665, .075, (0, 0, .5), mat('#4a2c18', .35, coat=.7), scale=(1, .9, 1))
        box((.26, .06, .2), (0, -.655, .5), gold(), bevel=.035)
        box((.14, .07, .09), (0, -.67, .5), mat('#4a2c18', .4), bevel=.02)
        for z in (.72, .3, .14):
            p, n = surf(b, 0, z)
            ball((.045, .025, .045), p, gold(), rot=look(n))
        p, n = surf(b, .36, .72)
        with group('patch', p, look(n)):
            box((.2, .03, .2), m=mat('#7a9a4a', .9, pattern='checker', color2='#c8d88a', pscale=14), bevel=.01)
            for k in (-1, 0, 1):
                for q in (-1, 1):
                    tube([(k * .06, -.02, q * .08), (k * .06, -.02, q * .125)], .008, mat('#ffe14d'), smooth=False, seg=6)
        for s in (-1, 1):
            blob([((s * .3, -.18, .1), (.22, .36, .15)), ((s * .3, -.42, .13), (.18, .16, .15))], mat('#4a2c18', .3, coat=.8), voxel=.035)
            torus(.09, .02, (s * .3, -.3, .22), gold(), rot=(D(25), 0, 0))
        with group('Head', (0, 0, 1.15)):
            h = blob([((0, 0, .2), (.45, .42, .38)), ((-.2, -.24, .1), (.17, .16, .14)), ((.2, -.24, .1), (.17, .16, .14))], skin, voxel=.035, smooth=8)
            ball((.135, .15, .125), (0, -.47, .17), mat('#ff9a80', .35, sss=.3, coat=.5))
            for s in (-1, 1):
                eye(s, .165, .265, .12, h, '#5a8a3a', '#f0b08c', .3, brow='#fffaf2', brow_z=1.45, brow_len=1.2, brow_r=.34)
                ball((.09, .06, .14), (s * .45, 0, .2), skin, rot=(0, s * D(16), 0))
                ball((.07, .02, .05), (s * .28, -.385, .12), mat('#ff8a7a', .7))
                tube([(s * .02, -.47, .05), (s * .16, -.5, .03), (s * .3, -.46, .06), (s * .42, -.4, .16), (s * .43, -.41, .25)], [.075, .085, .07, .04, .012], beard)
            mouths(h, 0, -.02, .13, '#7a2a2a', y=-.54)
            # the beard: strands from ear to ear
            f = blob([((0, -.28, -.2), (.4, .24, .26)), ((0, -.44, -.46), (.28, .2, .3)), ((0, -.52, -.72), (.15, .14, .24))], beard, voxel=.035)
            fur(f, .07, 2600, '#f2eadc', '#ffffff', clump=.8, droop=.8, children=6)
            for i in range(13):
                a = (i - 6) / 6 * 1.35
                if abs(i - 6) < 2:
                    continue
                tube([(.42 * math.sin(a), -.36 * math.cos(a), .1), (.45 * math.sin(a), -.44 * math.cos(a), -.18), (.3 * math.sin(a), -.5 * math.cos(a) - .02, -.5 + abs(a) * .12), (.16 * math.sin(a), -.5, -.78 + abs(a) * .3)], [.08, .1, .07, .015], beard)
            torus(.07, .025, (0, -.47, -.82), mat('#d92626', .5))
            with group('Hat', (0, .06, .53), (D(9), 0, 0)):
                lathe([(.5, -.05), (.52, .04), (.4, .4), (.26, .75), (.15, 1.0), (.1, 1.12)], m=red)
                tube([(0, 0, 1.05), (.02, 0, 1.3), (.16, -.02, 1.42), (.34, -.05, 1.34)], [.125, .1, .07, .045], red)
                torus(.5, .085, (0, 0, .0), mat('#fff6e8', .95, sheen=.6), scale=(1, .97, 1))
                ball(.085, (.38, -.06, 1.3), mat('#ffe14d', .2, metal=1))
                with group('shroom', (-.3, -.33, .3), (D(-38), D(-28), 0)):
                    cyl(.035, .14, (0, 0, .05), mat('#fff4e0', .6))
                    ball((.11, .11, .075), (0, 0, .14), mat('#ff7a2a', .3, coat=.7))
                    for a in (0, 2, 4):
                        ball(.02, (.06 * math.cos(a), .06 * math.sin(a), .19), mat('#fff'), seg=10)
                box((.17, .06, .17), (.34, -.4, .2), mat('#ffcc33', .8, sheen=.4), rot=(D(-14), D(12), D(38)), bevel=.012)
        for s in (-1, 1):
            def lantern():
                torus(.09, .012, (0, -.1, -.08), gold(), rot=(D(90), 0, 0))
                cyl(.11, .03, (0, -.1, -.19), gold())
                cyl(.09, .19, (0, -.1, -.3), mat('#ffe9a0', .05, emit=1.6, alpha=.85))
                cyl(.12, .03, (0, -.1, -.41), gold())
                for a in range(4):
                    cyl(.01, .2, (.1 * math.cos(a * 1.57), -.1 + .1 * math.sin(a * 1.57), -.3), gold(), seg=8)
            arm(s, .47, 1.0, coat, mat('#a86a34', .7, sheen=.3), .56, .145, hold=lantern if s < 0 else None, cuff=mat('#fff6e8', .95, sheen=.6))


@character('Kaffe-Karin', 'Kaffe-Karin')
def karin():
    c, t = '#d9741e', '#ffc27a'
    o = mat(c, .7)
    with group('Body'):
        b = blob([((0, 0, .5), (.54, .48, .52)), ((0, 0, .95), (.4, .36, .4))], o, smooth=10)
        fur(b, .06, 5000, c, t, clump=.5)
        # apron
        ap = mat('#2f7a6a', .85, sheen=.4, bump=.15, bscale=70)
        a = blob([((0, -.07, .52), (.47, .47, .46)), ((0, -.1, .92), (.28, .33, .24))], ap, voxel=.03, smooth=6)
        p, n = surf(a, 0, .45)
        with group('pocket', p, look(n)):
            slab(rrect(.44, .26, .05), .03, m=mat('#256355', .85), bevel=.01)
            for x, h, cc in ((-.1, .2, '#c9ced8'), (.04, .16, '#ffcc33')):
                box((.05, .02, h), (x, -.01, .16), mat(cc, .3), bevel=.008)
        p, n = surf(a, 0, .8)
        with group('logo', p, look(n)):
            cyl(.13, .02, m=mat('#fff3dc', .5), rot=(D(90), 0, 0), bevel=.005)
            slab([(-.055, .04), (.045, .04), (.03, -.05), (-.04, -.05)], .015, (0, -.015, 0), mat('#6a3a1a', .5), bevel=.004)
            torus(.025, .007, (.05, -.018, 0), mat('#6a3a1a'), rot=(D(90), 0, 0))
        for s in (-1, 1):
            tube([(s * .2, -.38, 1.05), (s * .26, -.22, 1.24), (s * .2, .1, 1.3)], .028, ap, flat=.4)
            f = blob([((s * .26, -.32, .1), (.18, .27, .12))], o, voxel=.035)
            fur(f, .05, 900, '#fff0dc', '#ffffff')
        with group('Extra', (.3, .35, .25)):
            tl = tube([(0, 0, 0), (.35, .1, .1), (.62, .02, .45), (.55, 0, .85), (.72, 0, 1.1)], [.12, .13, .13, .12, .07], o)
            fur(tl, .08, 2600, c, t)
        with group('Head', (0, -.02, 1.3)):
            h = blob([((0, 0, .32), (.52, .44, .42)), ((-.22, -.18, .2), (.24, .24, .2)), ((.22, -.18, .2), (.24, .24, .2)),
                      ((-.34, .02, .68), (.13, .08, .22), (0, D(-22), 0)), ((.34, .02, .68), (.13, .08, .22), (0, D(22), 0))], o, voxel=.035, smooth=8)
            fur(h, .065, 7500, c, t, clump=.5)
            mz = blob([((-.1, -.42, .16), (.13, .1, .1)), ((.1, -.42, .16), (.13, .1, .1)), ((0, -.4, .05), (.1, .09, .08))], mat('#fff6ea', .8), voxel=.025)
            fur(mz, .03, 1500, '#fff0dc', '#ffffff')
            slab([(-.055, .03), (.055, .03), (0, -.045)], .06, (0, -.54, .24), mat('#ff7f90', .2, coat=.9), bevel=.02)
            for s in (-1, 1):
                eye(s, .2, .38, .135, h, '#4fae3e', c, .42, brow='#8a3f0c', brow_z=1.5, brow_len=.85, brow_r=.16)
                ball((.075, .035, .15), (s * .345, -.05, .69), mat('#ffa8a0', .8, sss=.2), rot=(0, s * D(22), 0))
                for k in (-1, 0, 1):
                    tube([(s * .18, -.5, .16 + k * .025), (s * .46, -.56, .17 + k * .07), (s * .74, -.5, .12 + k * .13)], [.008, .007, .003], mat('#fff', .4))
                for k in range(3):
                    p, n = surf(h, s * (.4 - k * .02), .3 - k * .09)
                    tube([p + n * .05 + Vector((s * -.08, 0, 0)), p + n * .07, p + n * .03 + Vector((s * .08, .06, .01))], [.01, .022, .008], mat('#9a480e', .8))
            mouths(h, 0, .07, .1, '#6a2a20', y=-.51)
            torus(.045, .012, (.45, -.02, .62), gold(), rot=(D(90), 0, 0))
            # barista cap
            with group('Hat', (0, -.02, .7), (D(-8), D(-6), 0)):
                ball((.3, .3, .15), (0, .02, .05), ap)
                ball((.24, .16, .025), (0, -.28, .0), ap)
                ball(.03, (0, .02, .2), mat('#fff3dc', .5))
                slab(star2d(5, .06, .028), .02, (0, -.28, .1), gold(), rot=(D(-20), 0, 0), bevel=.004)
        torus(.33, .06, (0, -.02, 1.24), mat('#e23b4e', .85, sheen=.6), scale=(1, .95, 1))
        ball((.07, .05, .09), (-.12, -.38, 1.14), mat('#e23b4e', .85, sheen=.6), rot=(0, D(20), 0))
        for s in (-1, 1):
            def cup():
                w = mat('#fdfbf6', .12, coat=1)
                lathe([(0, 0), (.09, 0), (.12, .06), (.16, .22), (.15, .22), (.1, .05), (0, .04)], (0, -.12, .06), w, smooth_profile=False)
                cyl(.145, .015, (0, -.12, .255), mat('#5a2c12', .1, coat=1), bevel=.002)
                ball((.07, .07, .008), (0, -.12, .264), mat('#f3dcb8', .5))
                torus(.06, .018, (.17, -.12, .17), w, rot=(D(90), 0, 0))
                lathe([(0, 0), (.12, .0), (.24, .04), (.12, .025)], (0, -.12, .03), w, smooth_profile=False)
                for k in (-1, 1):
                    tube([(k * .05, -.12, .3), (k * .05 + .04, -.12, .42), (k * .05 - .03, -.12, .55), (k * .05 + .02, -.12, .68)], [.012, .028, .02, .004], mat('#fff', .9, alpha=.35, coat=0))
            arm(s, .42, 1.06, o, mat('#fff0dc', .8), .52, .115, hold=cup if s > 0 else None, hand_r=.13)


@character('Granny Gunvor', 'Farmor Gunvor')
def gunvor():
    skin = mat('#f7c3a2', .42, sss=.22, coat=.2, bump=.12, bscale=12)
    knit = mat('#a04ab8', .92, sheen=.9, bump=.6, bscale=38)
    with group('Body'):
        b = blob([((0, 0, .5), (.66, .56, .56)), ((0, -.06, .92), (.52, .44, .36)), ((0, 0, 1.15), (.24, .22, .2))], knit, smooth=10)
        for i in range(5):
            p, n = surf(b, 0, .25 + i * .17)
            ball((.05, .025, .05), p, mat('#fff3dc', .15, coat=1), rot=look(n))
            for s in (-1, 1):
                p, n = surf(b, s * .27, .25 + i * .17)
                with group('fl', p, look(n)):
                    for k in range(5):
                        a = k * 1.2566
                        ball((.035, .015, .035), (.045 * math.cos(a), 0, .045 * math.sin(a)), mat(['#ffcc33', '#ff8ab0'][i % 2], .8))
                    ball(.022, m=mat('#fff', .8))
        for i in range(20):
            a = D(-200 + i * 220 / 19)
            ball(.048, (.29 * math.cos(a), .24 * math.sin(a) - .06, 1.17 - .09 * max(0, -math.sin(a))), mat('#fffaf5', .08, coat=1, metal=.1), seg=16)
        slab([(-.3, .05), (-.1, .1), (0, 0), (.1, .1), (.3, .05), (.22, -.08), (.06, -.1), (0, -.03), (-.06, -.1), (-.22, -.08)], .04, (0, -.38, 1.17), mat('#fffaf0', .85, sheen=.4), rot=(D(-32), 0, 0), bevel=.015)
        with group('Head', (0, -.02, 1.28)):
            h = blob([((0, 0, .34), (.44, .4, .44)), ((0, -.1, .13), (.33, .32, .22)), ((-.2, -.26, .2), (.16, .15, .15)), ((.2, -.26, .2), (.16, .15, .15)), ((0, -.27, .02), (.13, .12, .1))], skin, voxel=.032, smooth=7)
            blob([((0, -.43, .28), (.075, .13, .085)), ((0, -.4, .38), (.045, .08, .1)), ((-.06, -.41, .26), .05), ((.06, -.41, .26), .05)], mat('#f5a88a', .4, sss=.25, coat=.3), voxel=.02, smooth=4)
            for s in (-1, 1):
                eye(s, .175, .42, .115, h, '#5a86c8', '#c8a0d8', .5, brow='#d8d2e4', brow_z=2.0, brow_len=.95, brow_r=.2)
                ball((.075, .02, .055), (s * .25, -.4, .2), mat('#ff8a92', .7))
                ball((.06, .05, .12), (s * .43, .02, .3), skin)
                ball(.035, (s * .46, -.02, .16), mat('#fffaf5', .08, coat=1), seg=16)
                torus(.17, .024, (s * .19, -.53, .4), mat('#c0263a', .12, coat=1), rot=(D(90), 0, s * D(9)))
                ball((.155, .012, .155), (s * .19, -.53, .4), mat('#dff0ff', .02, alpha=.14, coat=1, name='glass'), rot=(0, 0, s * D(9)))
                tube([(s * .36, -.5, .42), (s * .44, -.25, .4), (s * .46, 0, .38)], .016, mat('#c0263a', .12, coat=1))
                for k in range(3):
                    p, n = surf(h, s * .36, .5 - k * .04)
                    tube([p + Vector((s * -.02, 0, 0)), p + Vector((s * .05, .03, (1 - k) * .03))], .006, mat('#d8967a', .6), smooth=False, seg=6)
            tube([(-.04, -.55, .43), (0, -.57, .45), (.04, -.55, .43)], .02, mat('#c0263a', .12, coat=1))
            tube([(-.46, 0, .36), (-.44, -.2, .02), (-.3, -.35, -.18)], .008, gold())
            tube([(.46, 0, .36), (.44, -.2, .02), (.3, -.35, -.18)], .008, gold())
            mouths(h, 0, .09, .13, '#b8283e')
            with group('Hat', (0, .04, .5)):
                hair = blob([((0, .08, .08), (.48, .4, .36)), ((0, -.1, .26), (.38, .3, .2)), ((0, .12, .42), (.24, .24, .2))], mat('#ded8ee', .7), voxel=.04)
                fur(hair, .07, 5000, '#cfc6e6', '#ffffff', clump=.9, rough=1.6, children=6)
                for i in range(7):
                    a = D(-90 + (i - 3) * 27)
                    with group('curler', (.42 * math.cos(a), .38 * math.sin(a) + .06, .22 + .13 * math.cos((i - 3) * .47)), (0, D(0), a + PI / 2)):
                        cyl(.085, .26, m=mat(['#ff7fb2', '#5fd0c8', '#ffcc4d'][i % 3], .3, coat=.6), rot=(0, D(90), 0), bevel=.02)
                        for k in range(4):
                            torus(.087, .013, (-.09 + k * .06, 0, 0), mat('#efeaf8', .8), rot=(0, D(90), 0), seg=20)
                for s in (-1, 1):
                    with group('needle', (s * .1, .12, .5), (0, s * D(42), 0)):
                        cyl(.015, 1.0, m=chrome())
                        ball(.04, (0, 0, .5), mat('#e23b4e', .15, coat=1))
                ball(.17, (0, .12, .6), mat('#5fd0c8', .95, sheen=.9))
                for i in range(9):
                    torus(.172, .012, (0, .12, .6), mat('#4ab8b0', .95), rot=(i * .7, i * 1.1, 0), seg=30)
        for s in (-1, 1):
            def rollpin():
                with group('pin', (0, -.1, .0), (0, D(90 - 25), 0)):
                    cyl(.085, .62, m=wood('#e8bd7e', '#c8955a'))
                    for q in (-1, 1):
                        cyl(.035, .16, (0, 0, q * .38), mat('#e23b4e', .3, coat=.6))
            arm(s, .5, 1.0, knit, skin, .56, .15, hold=rollpin if s > 0 else None, cuff=mat('#7a3490', .92, sheen=.8))


@character('Disco Dennis', 'Disco-Dennis')
def dennis():
    c, t = '#7a5638', '#c9a47a'
    f = mat(c, .7)
    shirt = mat('#7a2ae0', .22, sheen=1, coat=.6)
    with group('Body'):
        b = blob([((0, 0, .5), (.58, .5, .54)), ((0, 0, .98), (.48, .4, .36))], shirt, smooth=10)
        ch = blob([((0, -.16, .95), (.2, .3, .28)), ((0, -.14, .68), (.12, .36, .24))], f, voxel=.03)
        fur(ch, .07, 2200, c, t)
        for s in (-1, 1):
            tube([(s * .1, -.3, 1.24), (s * .28, -.42, 1.05), (s * .2, -.51, .8), (s * .1, -.53, .5)], [.05, .1, .07, .03], mat('#ffcc33', .2, metal=.6, coat=.8), flat=.4)
            slab([(0, 0), (s * .34, .1), (s * .42, -.18), (s * .12, -.24)], .04, (s * .06, -.3, 1.26), shirt, rot=(D(-35), 0, 0), bevel=.012)
            for k in range(9):
                x, z = (.3 + .2 * ((k * 37) % 10) / 10), .2 + k * .1
                p, n = surf(b, s * x, z)
                if n.y < -.1:
                    slab(star2d(5, .05, .022), .012, p + n * .005, mat('#ffe14d', .15, metal=.7, emit=.2), rot=look(n), bevel=.002)
            blob([((s * .3, -.18, .1), (.2, .32, .13))], mat('#fff', .15, coat=1), voxel=.035)
            box((.3, .5, .1), (s * .3, -.18, .0), mat('#ff3fa0', .2, coat=1), bevel=.04)
        pts = [(.33 * math.cos(a), .12 + .52 * math.sin(a) * 1.05, 1.2 + .3 * min(0, math.sin(a)) * 1.2) for a in [2 * PI * i / 34 for i in range(34)]]
        for i, q in enumerate(pts):
            torus(.032, .012, q, gold(), rot=(D(90 * (i % 2)), D(30), math.atan2(q[1], q[0])), seg=14)
        with group('medal', (0, -.47, .78), (D(-10), 0, 0)):
            cyl(.15, .04, m=gold(), rot=(D(90), 0, 0))
            torus(.15, .02, m=gold(), rot=(D(90), 0, 0))
            text('D', .22, (0, -.03, 0), mat('#ff3fa0', .2, coat=1), .01)
        with group('Head', (0, -.04, 1.28)):
            h = blob([((0, 0, .32), (.46, .4, .4)), ((0, -.16, .24), (.36, .28, .28))], f, voxel=.035)
            fur(h, .06, 3500, c, t, clump=.6)
            fa = blob([((0, -.14, .3), (.4, .32, .3)), ((0, -.36, .2), (.2, .14, .14))], mat('#ecd2a8', .75), voxel=.03, smooth=7)
            fur(fa, .025, 3500, '#e2c494', '#fff0d0', children=3)
            ball((.1, .06, .07), (0, -.5, .28), mat('#2a1a18', .15, coat=1))
            for s in (-1, 1):
                pt = blob([((s * .2, -.33, .33), (.13, .09, .12), (0, s * D(35), 0)), ((s * .31, -.27, .24), (.09, .08, .1))], mat('#5a3c26', .8), voxel=.025)
                fur(pt, .025, 1200, '#4a2f1c', '#7a5638', children=3)
                eye(s, .175, .36, .105, pt, '#c87a2a', '#5a3c26', .42, brow='#3a2414', brow_z=1.65, brow_len=1.0, brow_r=.22)
            mouths(fa, 0, .13, .15, '#4a2018')
            with group('Hat', (0, .08, .5)):
                af = ball((.62, .52, .48), (0, .06, .16), mat('#3a2014', .9))
                fur(af, .13, 7500, '#2e180e', '#7a4a2a', clump=0, rough=1.4, children=8, droop=0)
                with group('shades', (0, -.52, .06), (D(-24), 0, 0)):
                    for s in (-1, 1):
                        slab(star2d(5, .23, .13), .05, (s * .23, 0, .02), mat('#ff3fa0', .1, coat=1), bevel=.02)
                        slab(star2d(5, .16, .09), .06, (s * .23, -.005, .02), mat('#2a1040', .03, coat=1, metal=.4), bevel=.01)
                    tube([(-.08, 0, .04), (.08, 0, .04)], .025, mat('#ff3fa0', .1, coat=1), smooth=False)
                with group('comb', (.34, -.24, .56), (D(-18), D(32), 0)):
                    box((.2, .03, .1), (0, 0, .1), mat('#5fe0ff', .15, coat=1), bevel=.02)
                    for k in range(5):
                        cyl(.011, .2, (-.075 + k * .037, 0, -.04), mat('#5fe0ff', .15, coat=1), seg=8)
        for s in (-1, 1):
            def claws():
                for k in range(3):
                    tube([((k - 1) * .06, -.1, -.02), ((k - 1) * .075, -.22, .0), ((k - 1) * .08, -.32, -.07)], [.034, .028, .008], mat('#f0e4c8', .2, coat=.8))
                if s < 0:
                    torus(.15, .03, (0, .07, .07), mat('#5fe0ff', .1, emit=1.4), rot=(D(40), 0, 0))
            arm(s, .47, 1.06, shirt, mat(c, .8), .62, .125, hold=claws, fingers=False, cuff=mat('#ffcc33', .2, metal=.6, coat=.8))


@character('Ella Phant', 'Elle Fant')
def ella():
    sk = mat('#8f9fc0', .55, coat=.15, sss=.08, bump=.5, bscale=9)
    dress = mat('#c2264a', .75, sheen=.8, bump=.15, bscale=60)
    with group('Body'):
        b = blob([((0, 0, .55), (.78, .66, .6)), ((0, 0, 1.02), (.56, .48, .36))], dress, smooth=10)
        for i in range(26):
            a = 2 * PI * i / 26
            ball((.11, .09, .07), (.76 * math.cos(a), .65 * math.sin(a), .16), mat('#fffaf0', .85, sheen=.5), rot=(0, 0, a))
        for i in range(24):
            a = 2 * PI * i / 24
            ball(.058, (.4 * math.cos(a), .36 * math.sin(a) - .06, 1.27 - .12 * max(0, -math.sin(a))), mat('#fffaf5', .06, coat=1, metal=.15), seg=18)
        ball((.075, .05, .09), (0, -.47, 1.07), mat('#38c4a0', .03, coat=1))
        torus(.08, .018, (0, -.47, 1.07), gold(), rot=(D(80), 0, 0), scale=(1, 1, 1.0))
        for s in (-1, 1):
            blob([((s * .34, -.2, .1), (.26, .32, .16))], sk, voxel=.04)
            for k in (-1, 0, 1):
                ball((.07, .04, .05), (s * .34 + k * .12, -.5 + abs(k) * .04, .07), mat('#f7ecd8', .3, coat=.6))
        with group('Head', (0, -.04, 1.32)):
            h = blob([((0, 0, .42), (.54, .48, .48)), ((0, -.2, .22), (.36, .3, .28)), ((-.24, -.22, .16), (.18, .18, .16)), ((.24, -.22, .16), (.18, .18, .16))], sk, voxel=.036, smooth=9)
            for s in (-1, 1):
                with group('Ear' + ('L' if s < 0 else 'R'), (s * .44, .08, .5), (0, 0, s * D(-16))):
                    out = [(0, .3), (s * .3, .46), (s * .68, .4), (s * .84, .08), (s * .74, -.3), (s * .5, -.56), (s * .2, -.48), (0, -.2)]
                    slab(out, .1, m=sk, smooth=True, bevel=.045)
                    slab([(x * .82 + s * .06, z * .8) for x, z in out], .03, (0, -.05, 0), mat('#f0a2ae', .6, sss=.2), smooth=True, bevel=.012)
                    ball(.05, (s * .42, -.08, -.5), gold())
                    ball((.06, .05, .08), (s * .42, -.08, -.6), mat('#38c4a0', .03, coat=1))
                eye(s, .22, .5, .13, h, '#8a5ac8', '#7d8db0', .45, brow='#5a6a90', brow_z=1.7, brow_len=.95, brow_r=.2)
                for k in range(3):
                    tube([(s * (.27 + k * .035), -.53, .6 - k * .025), (s * (.32 + k * .045), -.6, .66 - k * .02)], [.012, .004], ink())
                tube([(s * .24, -.36, .1), (s * .3, -.56, .02), (s * .32, -.7, .08)], [.07, .055, .015], mat('#fff8e6', .15, coat=.9))
                ball((.085, .02, .06), (s * .37, -.36, .26), mat('#f08a9a', .7))
            mouths(h, 0, -.02, .13, '#6a2a3a', y=-.44)
            with group('Extra', (0, -.42, .32)):
                pts = [(0, .1, .02), (0, -.1, -.02), (.02, -.24, -.2), (.1, -.32, -.46), (.28, -.42, -.6), (.5, -.46, -.52), (.6, -.46, -.32)]
                tube(pts, [.2, .18, .145, .115, .095, .08, .085], sk)
                for i in range(9):
                    q = _along(pts, .12 + i * .085)
                    tk = _along(pts, .14 + i * .085) - q
                    torus(.165 - i * .0095, .012, q, mat('#7484a8', .6), rot=tk.to_track_quat('Z', 'Y').to_euler(), seg=26)
                with group('quill', (.6, -.46, -.3), (0, D(18), 0)):
                    tube([(0, 0, -.05), (0, 0, .3), (.05, 0, .72)], [.012, .012, .006], mat('#fff'))
                    leaf(.62, .1, (0, -.01, .14), (0, D(4), 0), '#38c4a0', .05)
            with group('Hat', (.06, .02, .86), (D(-6), D(12), 0)):
                cyl(.44, .035, m=dress, bevel=.015)
                cyl(.26, .2, (0, 0, .1), dress, r2=.23, bevel=.05)
                torus(.265, .035, (0, 0, .05), gold())
                for k, (x, cc) in enumerate(((-.2, '#ffcc33'), (-.05, '#ff8ab0'), (.1, '#ffffff'))):
                    for i in range(6):
                        a = i * 1.047
                        ball((.05, .025, .05), (x + .06 * math.cos(a), -.28, .09 + .06 * math.sin(a)), mat(cc, .6, sss=.2), seg=14)
                    ball(.032, (x, -.3, .09), mat('#ffb01e', .5), seg=12)
                tube([(.2, 0, .12), (.36, .05, .4), (.6, .05, .5)], [.05, .08, .015], mat('#38c4a0', .8, sheen=.8), flat=.4)
        for s in (-1, 1):
            def note():
                with group('nb', (-.12, -.3, .14), (D(-14), D(-6), D(8))):
                    box((.4, .07, .5), m=mat('#2f6fd0', .4, coat=.5), bevel=.02)
                    box((.36, .075, .46), (.015, 0, 0), mat('#fffaf0', .8), bevel=.008)
                    for k in range(5):
                        torus(.022, .007, (-.2, 0, -.18 + k * .09), chrome(), seg=14)
                        box((.05, .02, .055), (.215, 0, -.19 + k * .095), mat(['#e23b4e', '#ffcc33', '#5cc04a', '#ff8ab0', '#38c4d8'][k], .5), bevel=.005)
                    text('ALLT', .1, (0, -.045, .1), mat('#fff'), .004)
                    text('1974-', .08, (0, -.045, -.03), mat('#ffe14d'), .004)
            arm(s, .53, 1.12, dress, sk, .56, .17, hold=note if s < 0 else None, hand_r=.17, fingers=False, cuff=mat('#fffaf0', .85, sheen=.5))


def _along(p, t):
    n = len(p) - 1
    i = min(int(t * n), n - 1)
    return Vector(p[i]).lerp(Vector(p[i + 1]), t * n - i)


# --- posing ----------------------------------------------------------------------------------------------

BASE = {}


def rig():
    """Finds the rig nodes and remembers their rest pose."""
    BASE.clear()
    for o in bpy.context.scene.objects:
        if o.type == 'EMPTY':
            BASE[o.name] = (o, o.location.copy(), o.rotation_euler.copy())
    return BASE


def pose(blink=0, gaze=(0, 0), mouth='smile', brow=0, frown=0, head=(0, 0, 0), body=(0, 0, 0), bob=0, arm_l=0, arm_r=0, arm_lx=0, arm_rx=0, extra=0, squash=0, ears=0):
    """Angles in degrees; blink 0..1; brow -1..1 raises; frown tilts the brows."""
    def add(name, loc=(0, 0, 0), rot=(0, 0, 0)):
        if name in BASE:
            o, l, r = BASE[name]
            o.location = l + Vector(loc)
            o.rotation_euler = (r.x + D(rot[0]), r.y + D(rot[1]), r.z + D(rot[2]))
    add('Body', (0, 0, bob), body)
    if 'Body' in BASE:
        BASE['Body'][0].scale = (1 + squash * .5, 1 + squash * .5, 1 - squash)
    add('Head', (0, 0, 0), head)
    for s, k in (('L', -1), ('R', 1)):
        add('Eye' + s, rot=(gaze[1], 0, gaze[0]))
        add('Lid' + s, rot=((LID_SHUT - LID_OPEN) * blink, 0, 0))
        add('Brow' + s, (0, 0, .06 * brow), (0, k * -22 * frown, 0))
        add('Ear' + s, rot=(0, 0, -k * ears))
        add('Fin' + s, rot=(0, k * ears, 0))
    add('ArmL', rot=(arm_lx, arm_l, 0))
    add('ArmR', rot=(arm_rx, -arm_r, 0))
    add('Extra', (0, 0, 0), (0, extra, extra * .6))
    for n in ('smile', 'open', 'sad', 'oh'):
        if 'Mouth_' + n in BASE:
            for o in BASE['Mouth_' + n][0].children_recursive:
                o.hide_render = n != mouth
