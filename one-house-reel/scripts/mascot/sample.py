"""Beeto's 8-second look test: he lands and waves, then throws water at the bathroom unit.
python3 scripts/mascot/sample.py <out dir> <pct> [first last step]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from props import *

FPS, CUT, END = 24, 3.3, 8.0
PI = math.pi


def k(t, *keys):
    """Value at t through (time, value) keys, eased in and out; values may be tuples."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = (t - a) / (b - a)
            u = u * u * (3 - 2 * u)
            return tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return keys[-1][1]


def spring(t, amp, freq=3.2, damp=5):
    return amp * math.exp(-damp * t) * math.cos(2 * PI * freq * t) if t >= 0 else 0


def blink(t, *at):
    return max((max(0, 1 - abs(t - a) / .09) for a in at), default=0)


def hand(at, rot=(0, 0, 0), curl=.25, thumb=.5, elbow=None, **kw):
    d = dict(at=at, rot=rot, curl=curl, thumb=thumb, **kw)
    if elbow:
        d['elbow'] = elbow
    return d


def talk(t, a, b, seed=0):
    """Stand-in mouth movement until there is a voice."""
    if not a < t < b:
        return 0
    return max(0, .32 + .34 * math.sin(t * 23 + seed) + .22 * math.sin(t * 37 + seed * 2)) * min(1, (t - a) / .08, (b - t) / .08)


def shot1(b, t):
    land = .42
    z = 4.2 * (1 - (t / land) ** 2) if t < land else 0
    s = spring(t - land, .24, 2.6, 5.5)
    if t < land:
        s = -.10
    up = k(t, (.75, 0.), (1.1, 1.), (2.75, 1.), (3.1, 0.))
    wag = math.sin((t - 1.1) * 2 * PI * 2.1) * up
    r0, r1 = Vector((.66, -.10, .66)), Vector((1.24 + .10 * wag, -.32, 1.82))
    at = r0.lerp(r1, up) + Vector((.25, 0, 0)) * math.sin(up * PI)
    air = 1 if t < land else math.exp(-(t - land) * 9)
    b.pose(loc=(0, 0, z), squash=s, turn=.06 * math.sin(t * 1.3), lean=(0, -.05 * up),
           head=(-.03 + .10 * s, .09 * up + .025 * wag, .05), blink=max(blink(t, 1.55, 2.95), 1 if land < t < land + .1 else 0),
           brow=(.2 + .6 * up, .2 + .6 * up), smile=.9, open_=max(talk(t, 1.0, 2.6), .45 * air, .16),
           right=hand(tuple(at), (0, -.2 + (PI + .02) * up + .28 * wag, 0), .25 * (1 - up), .8, (.7, .15, -1)),
           left=hand((-.66 - .5 * air, -.10, .66 + .75 * air), (0, .2 + 1.3 * air, 0), .3 * (1 - air), .6))
    camera((k(t, (0, -.25), (CUT, .1)), k(t, (0, -9.4), (CUT, -8.5)), 1.75), (0, 0, k(t, (0, 1.62), (CUT, 1.76))), 57)


def shot2(b, w, t):
    throw, hitt = 1.45, 1.95
    w.pose(t - throw)
    pt = k(t, (.1, 0.), (.45, 1.), (1.2, 1.), (1.55, 0.))      # shows the unit
    sh = k(t, (1.75, 0.), (1.95, 1.), (2.5, 1.), (2.85, 0.))   # flinches from the splash
    th = k(t, (2.8, 0.), (3.2, 1.))                            # thumbs up
    pop = spring(t - 3.2, .05, 3, 6) if t > 3.2 else 0
    rest = Vector((.62, -.14, .68))
    at = rest.lerp(Vector((.98, -.42, 1.02)), pt).lerp(Vector((.70, -.62, 1.35)), sh).lerp(Vector((.86, -.60, 1.22)), th)
    rot = (k(pt, (0, 0.), (1, -.7)) - .2 * sh, -.2 + pt * 1.5 + sh * 2.4, 0)
    if th > 0:
        rot = tuple(p + (q - p) * th for p, q in zip(rot, (-.15, PI / 2 + .12, 0)))
    lat = Vector((-.62, -.14, .68)).lerp(Vector((-.45, -.62, 1.45)), sh)
    b.pose(loc=(-.86, -.05, 0), turn=.18 + .18 * pt - .10 * th, squash=.07 * sh + pop, lean=(0, .06 * pt - .08 * sh),
           head=(.10 * sh, .07 * pt - .06 * sh + .08 * th, .20 * pt + .28 * sh - .1 * th), look=(.7 * pt + .8 * sh * (t > 2.3), 0),
           blink=max(blink(t, .8, 3.9), k(t, (1.85, 0.), (1.95, 1.), (2.25, 1.), (2.38, 0.))), brow=(.3 + .5 * th - .5 * sh, .3 + .9 * th - .5 * sh), brow_tilt=-.12 * sh,
           smile=.75 + .25 * th - .5 * sh, open_=max(talk(t, .15, 1.4, 2), .14 + .5 * th, .25 * sh), wide=1 - .25 * sh,
           right=hand(tuple(at), rot, .1 + .1 * sh + .9 * th, .3 + .7 * th, (.9, .2, -.8)),
           left=hand(tuple(lat), (0, .2 - 2.6 * sh, 0), .3 - .2 * sh, .5))
    camera((k(t, (0, .5), (4.7, .1)), k(t, (0, -9.6), (4.7, -8.6)), 1.9), (.16, .3, 1.66), 43)


if __name__ == '__main__':
    out, pct = sys.argv[1], int(sys.argv[2])
    a, z, step = (int(x) for x in sys.argv[3:6]) if len(sys.argv) > 5 else (0, round(END * FPS), 1)
    s = reset(samples=8, pct=pct)
    studio('#2360b4')
    b, w = Beeto(), Water()
    sets = [wall(), unit()]
    kids = [c for e in sets for c in e.children_recursive]
    for f in range(a, z, step):
        t = f / FPS
        p = f'{out}/f{f:04d}.png'
        if os.path.exists(p):
            continue
        two = t >= CUT
        for c in kids:
            c.hide_render = not two
        if two:
            shot2(b, w, t - CUT)
        else:
            w.pose(-1)
            shot1(b, t)
        render(p)
