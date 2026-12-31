"""What the January games share (verdict.py, guess.py, order.py): the command line, and small things that move.

    python3 scripts/film/<game>.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2 | shot:1,2;shot:3]     frames already there are skipped
    python3 scripts/film/<game>.py track                                                        writes src/motion/<game>-track.json
"""
import json, sys
import room as R
from build import *


def mixv(a, b, k):
    return Vector(a).lerp(Vector(b), k)


def aim(c, at, lens, focus=None, f=6):
    cam = camera(c, at, lens); cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = (Vector(focus or at) - Vector(c)).length; cam.data.dof.aperture_fstop = f
    return cam


def hand(u, a=.004):
    return Vector((math.sin(u * 1.7) + .5 * math.sin(u * 2.9 + 1), .4 * math.sin(u * 1.3 + 2), .7 * math.sin(u * 2.1 + .5) + .4 * math.sin(u * 3.3))) * a


def drop(u, at, h=.45, t=.22):
    """Height still to fall for something that lands at 'at', with a small bounce."""
    if u < at - t: return None
    if u < at: return h * (1 - ((u - at + t) / t) ** 2)
    q = (u - at) / .16
    return .018 * 4 * q * (1 - q) if q < 1 else 0


def stone(name, m, r=.5, seed=0, parent=None, bump_=.35, seg=16):
    q = ball(name, r, (0, 0, 0), m, parent, seg=seg)
    for v in q.data.vertices: v.co *= 1 + bump_ * noise.noise(v.co * (1.6 / r) + Vector((seed * 7.3, 0, 0)))
    return q


def chunk(name, x0, x1, y0, y1, z0, z1, m, rag=0, end='both', seed=0, n=(9, 9), parent=None):
    """A box whose chosen ends are broken, not cut; the same seed gives two faces that fit each other."""
    ny, nz = n; v, f = [], []
    for e, x in enumerate((x0, x1)):
        for j in range(nz):
            for i in range(ny):
                y, z = y0 + (y1 - y0) * i / (ny - 1), z0 + (z1 - z0) * j / (nz - 1)
                d = rag * (noise.noise(Vector((seed, y * 26, z * 26))) + .6 * noise.noise(Vector((seed + 9, y * 70, z * 70)))) if end == 'both' or end == ('left', 'right')[e] else 0
                v.append((x + d, y, z))
    k = ny * nz; at = lambda e, i, j: e * k + j * ny + i
    for e in (0, 1):
        for j in range(nz - 1):
            for i in range(ny - 1):
                q = (at(e, i, j), at(e, i + 1, j), at(e, i + 1, j + 1), at(e, i, j + 1)); f.append(q if e else q[::-1])
    rim = [(i, 0) for i in range(ny)] + [(ny - 1, j) for j in range(1, nz)] + [(i, nz - 1) for i in range(ny - 2, -1, -1)] + [(0, j) for j in range(nz - 2, 0, -1)]
    f += [(at(0, *a), at(0, *b), at(1, *b), at(1, *a)) for a, b in zip(rim, rim[1:] + rim[:1])]
    return mesh(name, v, f, m, parent, False)


def main(name, shots, make, spots=None):
    """shots: {shot: (seconds, set, fn(scene, u, seconds))}; make(set) builds the scene; spots: {shot: {mark: point}}."""
    if sys.argv[1] == 'track':
        from bpy_extras.object_utils import world_to_camera_view as seen
        out, now = {}, None
        for one, marks in spots.items():
            sec, kind, fn = shots[one]
            if kind != now: R.setup(100, 1); s, now = make(kind), kind
            out[one] = {k: [] for k in marks}
            for f in range(round(sec * FPS)):
                fn(s, f / FPS, sec); bpy.context.view_layer.update()
                for k, at in marks.items():
                    p = seen(bpy.context.scene, bpy.context.scene.camera, Vector(at(s) if callable(at) else at)); out[one][k].append([round(p.x * 1080), round((1 - p.y) * 1920)])
        json.dump(out, open(f'{ROOT}/src/motion/{name}-track.json', 'w')); return
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg, now = sys.argv[5] if len(sys.argv) > 5 else '1', None
    for one in sorted(names.split(','), key=lambda o: list(shots).index(o)):
        sec, kind, fn = shots[one]; os.makedirs(f'{out}/{one}', exist_ok=True)
        todo = [f for f in (map(int, dict(q.split(':') for q in arg.split(';'))[one].split(',')) if ':' in arg else map(int, arg[2:].split(',')) if arg.startswith('f=') else range(0, round(sec * FPS), int(arg))) if not os.path.exists(f'{out}/{one}/f{f:04d}.png')]
        if not todo: continue
        if kind != now: R.setup(pct, samples); s, now = make(kind), kind
        for f in todo: fn(s, f / FPS, sec); render(f'{out}/{one}/f{f:04d}.png')
