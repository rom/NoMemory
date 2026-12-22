"""The film sequences. Characters are path traced on a transparent layer, twelve
frames a second (animated "on twos", like puppet animation), and laid over the
finished scene pictures with a slow camera move. Subtitles are added by the browser.

  python art/render_films.py [-o DIR] [film ...]      needs ffmpeg
"""
import argparse, os, shutil, sys, tempfile
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from render_actors import *  # noqa: F403
from scenes import put

FPS, FW, FH = 12, 1280, 720
ease = lambda t: t * t * (3 - 2 * t)
clamp = lambda t: max(0, min(1, t))
POSES = {}


def stage(cast):
    """cast: [(name, x, y, rot, scale)]. Returns the actors with their own rigs."""
    reset()
    floor = box((60, 40, .02), (0, 0, -.012), mat('#ffffff', .8), bevel=0)
    floor.is_shadow_catcher = True
    out = []
    for name, x, y, r, s in cast:
        seen = set(bpy.data.objects)
        with group('root', (x, y, 0), (0, 0, D(r)), s) as g:
            CHARACTERS[name]['fn']()
        new = [o for o in bpy.data.objects if o not in seen]
        rig_ = {o.name.split('.')[0]: (o, o.location.copy(), o.rotation_euler.copy()) for o in new if o.type == 'EMPTY'}
        out.append((name, g, rig_, moods(name)))
    area((-5, -7, 7), (0, 0, 1.2), 850, 3, '#fff2e0')
    area((6, -5, 4), (0, 0, 1.2), 420, 4, '#cfe0ff')
    area((2, 5, 5), (0, 0, 1.6), 600, 3, '#ffe6c8')
    world('#ffffff', strength=.4)
    return out


def act(actor, mood, t, x=None, z=0, rot=None, **over):
    import characters
    name, g, r, m = actor
    characters.BASE.clear()
    characters.BASE.update(r)
    k = m[mood](t % 1)
    k.update(over)
    pose(**k)
    if x is not None:
        g.location.x = x
    g.location.z = z
    if rot is not None:
        g.rotation_euler.z = D(rot)


def walk(t):
    return dict(z=.12 * abs(math.sin(t * PI * 5)), body=(0, 7 * math.sin(t * PI * 5), 0))


# every shot: seconds, backdrop, (zoom from, zoom to), setup() -> frame(t)
def s_goldie():
    a, = stage([('goldie', 0, 0, 0, 1)])
    camera((0, -11, 1.9), (0, 0, 1.75), 62)

    def f(t):
        if t < .25:
            act(a, 'gasp', t * 2, z=-3.4 * (1 - ease(t / .25)))
        elif t < .72:
            act(a, 'talk', t * 3)
        else:
            act(a, 'think', (t - .72) * 3)
    return f


def s_gnorman():
    a, b = stage([('gnorman', -1.2, 0, 8, 1), ('karin', 1.5, .4, -12, .95)])
    camera((0, -11, 1.9), (0, 0, 1.6), 52)

    def f(t):
        if t < .4:
            act(a, 'idle', t * 2, x=-6.5 + 5.3 * ease(t / .4), rot=40, **walk(t / .4))
            act(b, 'happy', t * 2)
        else:
            act(a, 'talk' if t < .7 else 'gasp', t * 3, x=-1.2, rot=14)
            act(b, 'think' if t < .75 else 'sad', t * 2)
    return f


def s_dennis():
    a, b = stage([('dennis', 1.1, 0, 0, 1), ('gunvor', -1.7, .5, 10, .95)])
    camera((0, -11, 1.9), (0, 0, 1.6), 52)

    def f(t):
        q = t * 4
        act(a, 'happy', q, x=1.1 + .35 * math.sin(q * PI), rot=20 * math.sin(q * PI), blink=.4)
        act(b, 'happy' if t > .45 else 'think', q, rot=10 + (360 * ease(clamp((t - .5) / .3))))
    return f


def s_ella():
    a, = stage([('ella', 0, 0, 0, 1)])
    camera((0, -11, 1.9), (0, 0, 1.6), 58)

    def f(t):
        if t < .55:
            act(a, 'talk', t * 3)
        elif t < .75:
            act(a, 'think', t * 2)
        else:
            act(a, 'gasp', t * 3)
    return f


def s_title():
    actors = stage([('gnorman', -4.3, 1.2, 14, .8), ('karin', -2.6, 1.5, 8, .8), ('goldie', -.85, 1.8, 0, .8), ('gunvor', .95, 1.8, 0, .8), ('dennis', 2.7, 1.5, -8, .8), ('ella', 4.5, 1.2, -14, .8)])
    camera((0, -12, 2.6), (0, 0, 1.5), 42)
    cols = ['#e84a4a', '#ff9a2a', '#ffd22f', '#4fc04a', '#2fa8f0', '#7a5af0', '#ff5aa8', '#2fc8b0']
    tiles = []
    for i, ch in enumerate('NOMEMORY'):
        with group('tile', (-3.68 + i * 1.05, -2.2, .62)) as g:
            box((.94, .16, 1.16), m=mat(cols[i], .25, coat=.9), bevel=.07)
            box((.8, .02, 1.02), (0, -.08, 0), mat('#fff8ea', .4, coat=.5), bevel=.01)
            text(ch, .92, (0, -.1, 0), mat(cols[i], .25, coat=.8), .035)
            box((.8, .02, 1.02), (0, .08, 0), mat('#fff8ea', .4), bevel=.01)
        tiles.append(g)

    def f(t):
        for i, a in enumerate(actors):
            act(a, 'happy' if t > .55 else 'gasp', t * 3 + i * .17)
        for i, g in enumerate(tiles):
            q = clamp((t * 1.9 - i * .11) / .42)
            g.location.z = .62 + 5.5 * (1 - q) ** 2 + (.28 * abs(math.sin(q * PI * 2)) * (1 - q))
            g.rotation_euler.z = D(540 * (1 - ease(q)))
    return f


def s_win():
    actors = stage([('goldie', -2.5, .6, 10, .9), ('karin', 0, 1.2, 0, .9), ('dennis', 2.5, .6, -10, .9)])
    camera((0, -11, 1.9), (0, 0, 1.55), 50)
    put('trophy', (0, -1.1, 0), 1.2)
    random.seed(3)
    conf = []
    for i in range(90):
        o = box((.12, .012, .08), (random.uniform(-4.6, 4.6), random.uniform(-2.5, 1.5), 0), mat(random.choice(['#e84a4a', '#ffd22f', '#4fc04a', '#2fa8f0', '#ff5aa8']), .4), bevel=0)
        conf.append((o, random.random(), random.uniform(1, 3)))

    def f(t):
        for i, a in enumerate(actors):
            act(a, 'happy', t * 3 + i * .3)
        for o, p, v in conf:
            o.location.z = 5.2 - ((t * 1.4 * (v / 2) + p) % 1) * 5.2
            o.rotation_euler = (t * 9 * v + p * 6, t * 5 * v, p * 6)
    return f


def s_lose():
    a, b = stage([('gnorman', -1.4, 0, 6, 1), ('ella', 1.7, .3, -8, .95)])
    camera((0, -11, 1.9), (0, 0, 1.6), 52)

    def f(t):
        act(a, 'think' if t < .5 else 'sad', t * 2)
        act(b, 'talk' if t < .5 else 'happy', t * 3)
    return f


def s_parade(cast):
    def setup():
        actors = stage([(n, 0, i * .25, 50, .95) for i, n in enumerate(cast)])
        camera((0, -11, 1.9), (0, 0, 1.6), 50)

        def f(t):
            for i, a in enumerate(actors):
                w = walk(t * 1.6 + i * .2)
                act(a, 'happy', t * 5 + i * .3, x=-9 + 14 * t + i * 2.2 - 2.2, rot=48, z=w['z'], body=w['body'])
        return f
    return setup


FILMS = {
    'intro': [(4, 'livingroom', (1.0, 1.1), s_goldie), (4, 'cafe', (1.12, 1.0), s_gnorman), (3.5, 'club', (1.0, 1.14), s_dennis), (3.5, 'beach', (1.1, 1.02), s_ella), (4, 'garden', (1.0, 1.06), s_title)],
    'win': [(4, 'club', (1.0, 1.1), s_win)],
    'lose': [(4, 'kindergarten', (1.08, 1.0), s_lose)],
    'finale': [(4, 'beach', (1.0, 1.08), s_parade(['goldie', 'gnorman', 'karin'])), (4, 'garden', (1.08, 1.0), s_parade(['gunvor', 'dennis', 'ella'])), (4, 'lounge', (1.0, 1.05), s_title)],
}


def film(name, out, samples):
    tmp = tempfile.mkdtemp()
    n = 0
    for sec, back, (z0, z1), setup in FILMS[name]:
        f = setup()
        count = round(sec * FPS)
        for i in range(count):
            t = i / count
            f(t)
            p = f'{tmp}/l.png'
            render(p, FW, FH, samples, transparent=True, bounces=4)
            z = z0 + (z1 - z0) * ease(t)
            w, h = round(FW * z / 2) * 2, round(FH * z / 2) * 2
            os.system(f'convert {out}/scenes/{back}.webp -resize {w}x{h}! -gravity center -crop {FW}x{FH}+0+0 +repage {p} -composite -quality 95 {tmp}/f{n:04d}.jpg')
            n += 1
        print(name, back, flush=True)
    os.makedirs(out + '/films', exist_ok=True)
    src = f'-y -loglevel error -framerate {FPS} -i {tmp}/f%04d.jpg'
    os.system(f'ffmpeg {src} -c:v libvpx-vp9 -crf 33 -b:v 0 -row-mt 1 -pix_fmt yuv420p {out}/films/{name}.webm')
    os.system(f'ffmpeg {src} -c:v libx264 -crf 23 -preset slow -pix_fmt yuv420p -movflags +faststart {out}/films/{name}.mp4')
    shutil.copy(f'{tmp}/f{int(n * .85):04d}.jpg', f'{out}/films/{name}.jpg')
    shutil.rmtree(tmp)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('-o', default='web/assets')
    ap.add_argument('-s', type=int, default=8)
    ap.add_argument('names', nargs='*')
    a = ap.parse_args()
    for n in a.names or FILMS:
        film(n, a.o, a.s)
