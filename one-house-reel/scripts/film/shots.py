"""The film's shots, timed to the voice (24 fps; seconds in the film are in SHOTS).

    python3 scripts/film/shots.py <out dir> <pct> <samples> <shot> [step]     frames already there are skipped
"""
import sys
import room as R
from room import *


def look(s, c, q, lens, f=8, focus=None):
    s.cam.location, s.cam.rotation_euler = c, (q - c).to_track_quat('-Z', 'Y').to_euler()
    s.cam.data.lens, s.cam.data.dof.aperture_fstop, s.cam.data.dof.focus_distance = lens, f, focus or (q - c).length


def hook(s, u, n):
    """Bare brick, low and slow."""
    s.pose(.02)
    k = u / n
    look(s, Vector((-1.35 + .55 * k, -2.6 + .75 * k, .62 + .25 * k)), Vector((.25, 2.4, 1.25)), 20, 5)


def phone(s, u, n):
    s.pose((u - 1.75) * 1.13)


def house(s, u, n):
    s.pose(u * 1.02)


def flat(s, u, n):
    s.pose(u * 1.1)


def corner(s, u, n):
    """Close on the leather chair, the plant and the walnut slats."""
    s.pose(9)
    k = u / n
    look(s, Vector((.10 - .12 * k, -.75, 1.05 + .06 * k)), Vector((1.42, 1.5, 1.18)), 27, 2, 2.0)


def table(s, u, n):
    """Across the marble table to the sofa."""
    s.pose(9)
    k = u / n
    look(s, Vector((-1.15 + .22 * k, -.55, .78)), Vector((-.30, 1.5, .62)), 30, 2, 2.0)


def end(s, u, n):
    s.pose(5.8)


def unit(s, u, n):
    s.pose(.6 + u * 1.1)


def model(s, u, n):
    """The finished plan, the camera rising off the living room to show the whole flat."""
    s.pose(3.25)
    k = inout((u + .5) / (n + .8))
    a = .55 - .75 * k
    r = .55 + .42 * k
    q = Vector((.0, .30, .02))
    look(s, q + Vector((r * math.sin(a), -r * math.cos(a), .66 + .50 * k)), q, 34, 4)


# name: module, class, first second in the film, last, move
SHOTS = {
    'hook': ('room', 'Room', 0, 2.9, hook), 'phone': ('plan', 'Plan', 2.9, 9.0, phone), 'house': ('house', 'House', 9.0, 14.6, house),
    'flat': ('room', 'Room', 14.6, 20.9, flat), 'corner': ('room', 'Room', 20.9, 22.0, corner), 'table': ('room', 'Room', 22.0, 23.0, table), 'unit': ('bath', 'Bath', 23.0, 28.8, unit), 'model': ('plan', 'Plan', 28.8, 32.8, model), 'end': ('house', 'House', 32.8, 32.8 + 1 / FPS, end),
}

if __name__ == '__main__':
    out, pct, samples, name = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    mod, cls, a, b, fn = SHOTS[name]
    R.setup(pct, samples)
    s = getattr(__import__(mod), cls)()
    n = round((b - a) * FPS)
    os.makedirs(f'{out}/{name}', exist_ok=True)
    for f in range(0, n, step):
        p = f'{out}/{name}/f{f:04d}.png'
        if not os.path.exists(p):
            fn(s, f / FPS, b - a)
            render(p)
