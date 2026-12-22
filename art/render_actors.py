"""Sprite strips (2D view) and GLB models (3D view) of the six opponents.

  python art/render_actors.py [-o DIR] [--no-glb] [--no-sprites] [name ...]

Each mood is a strip of FRAMES frames that loops: web/assets/actors/<name>-<mood>.webp
"""
import argparse, os, tempfile, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import numpy as np
from characters import *  # noqa: F403

FRAMES, W, H = 10, 640, 600
S = lambda t, k=1, p=0: math.sin(2 * PI * (t * k + p))
UP = lambda t, k=1: abs(math.sin(PI * t * k))


def moods(name):
    sleepy = .38 if name == 'dennis' else 0
    blink = lambda t, at=.7: max(sleepy, 1 - min(1, abs(t - at) * 9))
    return {
        'idle': lambda t: dict(blink=blink(t), bob=.02 * S(t), squash=.012 * S(t), head=(1.5 * S(t), 0, 4 * S(t, 1, .1)), gaze=(12 * S(t, 1, .2), 0), arm_l=4 * S(t), arm_r=4 * S(t, 1, .3), extra=7 * S(t)),
        'think': lambda t: dict(blink=blink(t, .2), gaze=(16 * S(t), -20), brow=.7, frown=.25, mouth='oh' if .3 < t < .7 else 'smile', head=(-6, 9 + 3 * S(t), 10 * S(t, 1, .1)), arm_rx=-62 + 5 * S(t, 2), arm_r=-14, extra=12 * S(t)),
        'happy': lambda t: dict(blink=.1 + sleepy, mouth='open', brow=1, bob=(.08 if name == 'goldie' else .26) * UP(t, 2), squash=.06 * S(t, 2, .25), head=(-7, 6 * S(t), 0), arm_l=95 + 22 * S(t, 2), arm_r=95 - 22 * S(t, 2), extra=16 * S(t, 2), ears=10 * S(t, 2)),
        'sad': lambda t: dict(blink=max(.42, blink(t, .5)), mouth='sad', brow=-.4, frown=-1, gaze=(5 * S(t), 18), head=(15 + 2 * S(t), 0, 9 * S(t)), body=(5, 0, 0), squash=.035, arm_l=-3, arm_r=-3, extra=3 * S(t)),
        'gasp': lambda t: dict(blink=0, mouth='oh', brow=1.5, gaze=(4 * S(t, 3), 0), head=(-10, 2 * S(t, 3), 0), body=(-4, 0, 0), bob=.03 * UP(t, 3), arm_l=46 + 5 * S(t, 3), arm_r=46 - 5 * S(t, 3), arm_lx=-40, arm_rx=-40, extra=20 * S(t), ears=16),
        'talk': lambda t: dict(blink=blink(t, .9), mouth=('open', 'smile', 'oh', 'open', 'smile')[int(t * 10) % 5], brow=.3 + .4 * S(t), head=(3 * S(t, 2), 4 * S(t), 5 * S(t, 1, .3)), arm_r=34 + 16 * S(t, 2), arm_rx=-34, arm_l=8 * S(t), extra=8 * S(t)),
    }


def lights():
    area((-3.5, -5, 5), (0, 0, 1.4), 500, 2.5, '#fff2e0')
    area((4.5, -3, 2.5), (0, 0, 1.4), 180, 3, '#cfe0ff')
    area((1.5, 3.5, 4), (0, 0, 1.8), 420, 2, '#ffe6c8')
    world('#ffffff', strength=.45)


def load(p):
    im = bpy.data.images.load(p)
    a = np.empty(im.size[0] * im.size[1] * 4, 'f')
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)
    bpy.data.images.remove(im)
    return a


def sprites(name, out, only=None):
    reset()
    with group('root') as r:
        CHARACTERS[name]['fn']()
    rig()
    lights()
    lo, hi = bounds(list(r.children_recursive))
    h = hi.z + .5
    camera((0, -13, h * .5 + .35), (0, 0, h * .5 - .06), 36 * 13 / (h * 1.02) * (W / H if W > H else 1))
    os.makedirs(out + '/actors', exist_ok=True)
    tmp = tempfile.mkdtemp()
    for mood, fn in moods(name).items():
        if only and mood != only:
            continue
        fr = []
        for i in range(FRAMES):
            pose(**fn(i / FRAMES))
            p = f'{tmp}/{mood}{i}.png'
            render(p, W, H, 64 if name == 'goldie' else 16, transparent=True)  # the glass bowl needs more
            fr.append(p)
        os.system('montage %s -tile %dx1 -geometry +0+0 -background none -define webp:alpha-quality=85 -quality 82 %s/actors/%s-%s.webp' % (' '.join(fr), FRAMES, out, name, mood))
        print(name, mood, flush=True)


def model(name, out):
    from export import export_glb
    reset()
    with group('root') as r:
        CHARACTERS[name]['fn']()
    export_glb(f'{out}/actors/{name}.glb', r, tris=26000)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('-o', default='web/assets')
    ap.add_argument('--no-glb', action='store_true')
    ap.add_argument('--no-sprites', action='store_true')
    ap.add_argument('names', nargs='*')
    a = ap.parse_args()
    for n in a.names or CHARACTERS:  # "karin", or "karin:happy" for one strip
        n, _, only = n.partition(':')
        if not a.no_glb:
            model(n, a.o)
        if not a.no_sprites:
            sprites(n, a.o, only)
