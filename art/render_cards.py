"""Renders card pictures and exports the 3D models of the cards.

  python art/render_cards.py [-o DIR] [-s SAMPLES] [-r SIZE] [--no-glb] [id ...]
"""
import argparse, sys, time
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import cards
from kit import *

ap = argparse.ArgumentParser()
ap.add_argument('-o', default='web/assets')
ap.add_argument('-s', type=int, default=40)
ap.add_argument('-r', type=int, default=560)
ap.add_argument('--no-glb', action='store_true')
ap.add_argument('--no-png', action='store_true')
ap.add_argument('ids', nargs='*')
a = ap.parse_args()


def build(cid):
    c = cards.CARDS[cid]
    s = reset()
    with group('model', rot=(math.radians(c['tilt']), 0, math.radians(c['rot']))) as m:
        c['fn']()
    fit(m, c['size'])
    return s, c, m


def picture(cid, path):
    s, c, m = build(cid)
    _, _, light, dark = cards.DECKS[c['deck']]
    # a seamless studio sweep in the deck's colours
    bg = mat(dark, .9, coat=0)
    pts = [(-30, -14), (30, -14)]
    box((60, 24, .02), (0, -8, -.012), mat(light, .85, coat=0), bevel=0)
    box((60, .02, 40), (0, 4, 10), bg, bevel=0)
    lo, hi = bounds(list(m.children_recursive))
    zc = (lo.z + hi.z) / 2
    area((-3.6, -4.2, 5.4), (0, 0, zc), 420, 2.4, '#fff4e6')
    area((4.8, -2.6, 2.6), (0, 0, zc), 120, 3, '#d4e4ff')
    area((1.5, 3.2, 4.4), (0, 0, zc + .3), 330, 1.8, '#fff0dc')
    area((0, 2.6, 1.5), (0, 4, 2.0), 160, 1.5, light)
    world('#ffffff', strength=.42)
    camera((0, -8.6, zc + 2.1), (0, 0, zc + .02), 118 if True else 60)
    render(path, a.r, a.r, a.s, quality=90)


def model(cid, path):
    build(cid)
    export_glb(path)


if __name__ == '__main__':
    import json
    ids = a.ids or list(cards.CARDS)
    for i, cid in enumerate(ids):
        t = time.time()
        try:
            if not a.no_png:
                picture(cid, f'{a.o}/cards/{cid}.webp')
            if not a.no_glb:
                from export import export_glb
                model(cid, f'{a.o}/models/{cid}.glb')
        except Exception as e:
            import traceback
            traceback.print_exc()
            print('FAILED', cid, e)
        print(f'{i + 1}/{len(ids)} {cid} {time.time() - t:.1f}s', flush=True)
