"""«اكتشف الغلط: قبل الصب»: one walk round a roof slab that is about to be poured, with four mistakes in it; then each is shown and put right, and the concrete goes in.

    python3 scripts/film/pourcheck.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     frames already there are skipped
    python3 scripts/film/pourcheck.py track                                                      writes src/motion/pour-track.json
"""
import json, sys
import room as R
from build import *

LOW = .026                         # how far the mesh sinks without its spacers
DECKZ = TOP - .16                  # top of the shuttering
GX = -.62                          # the gap in the front board
FIX = 1.35
PX = .02                           # the prop that stands on bricks


class Check(Build):
    def __init__(self):
        super().__init__()
        self.shell(cage=1, deck=1, rmesh=1, roof=0)
        self.bars = [o for o, k in self.rmesh if o.name.startswith(('sx', 'sy'))] + [o for o, k in self.rties]
        self.rest = [o.location.z for o in self.bars]
        r = random.Random(3)
        cube = slab('bis', (-.024, -.024, 0), (.024, .024, .0245), speckled('bism', '#c9c5bc', '#aaa69d', '#dedad1', 40, .9, .05, .4), .003); cube.location = (0, 0, -50)
        self.spacers = [copy(cube, (x, y, DECKZ + .001), (0, 0, r.random())) for x in np.arange(-1.45, 1.5, .36) for y in np.arange(.28, 2.8, .40)]
        self.spacers += [copy(cube, (x, y, DECKZ + .001), (0, 0, a), None, (1.25, 1.25, 1)) for x, y, a in ((-.735, .665, .3), (-.42, .93, .8), (-.80, 1.18, .1))]
        # front board with a gap in it
        for o in list(self.edge):
            b = [Vector(c) for c in o.bound_box]; lo, hi = o.location + b[0], o.location + b[6]
            if o.name.startswith('form') and hi.y < -C + .005 and lo.y < -C - .015 and hi.x - lo.x > 3: o.hide_render = True
        self.b1 = slab('fb1', (-X - C - .02, -C - .02, DROP - .02), (GX - .035, -C, TOP + .02), self.ply, .001)
        self.b2 = slab('fb2', (GX + .035, -C - .02, DROP - .02), (X + C + .02, -C, TOP + .02), self.ply, .001)
        self.b3 = slab('fb3', (GX - .10, -C - .042, DROP - .02), (GX + .10, -C - .021, TOP + .02), self.timber, .002)
        for o in self.edge:  # keep the uprights off the gap
            if o.name.startswith('wal') and abs(o.location.x - GX) < .13 and o.location.y < -C: o.location.x += -.16 if o.location.x < GX else .16
        # one prop on loose bricks
        for g in self.props:
            if abs(g.location.x) < .05 and g.location.y < 0: self.bad = g
        self.home = self.bad.location.copy()
        self.pile_ = [copy(self.proto[i % 4], (PX + a, -.10 + b, .06 + .0325 + k * .066), (0, 0, t)) for i, (a, b, k, t) in enumerate(((-.03, 0, 0, .15), (.03, .02, 1, -.35), (-.01, -.01, 2, .55)))]
        self.sole = slab('sole', (-.30, -.11, .0), (.30, .11, .045), self.timber, .003)
        # rubbish on the boards
        self.junk = []
        def add(o, x, y, t=0, z=0):
            o.location = (x, y, DECKZ + .050 + z); o.rotation_euler = (o.rotation_euler.x, o.rotation_euler.y, t); self.junk.append((o, o.location.copy(), r.random())); return o
        paper = bumpy(mat('kraft', '#c8a878', .85), 30, .6, .01)
        def crumple(w, h, seed):
            n = 26; v = []
            for j in range(n + 1):
                for i in range(n + 1):
                    x, y = (i / n - .5) * w, (j / n - .5) * h
                    v.append((x * .93, y * .93, .055 * abs(noise.fractal(Vector((x * 9 + seed, y * 9, 0)), 1, 2, 3)) + .03 * abs(noise.noise(Vector((x * 4, y * 4 + seed, 3))))))
            q = mesh('paper', v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], paper)
            q.modifiers.new('s', 'SOLIDIFY').thickness = .0012
            return q
        add(crumple(.50, .38, 1), .22, 1.02, .5); add(crumple(.30, .26, 5), .95, 1.45, 1.4); add(crumple(.34, .24, 9), -.55, 1.75, 2.2)
        for i in range(17):
            L = r.uniform(.06, .26); q = slab('off', (-L / 2, -.018, 0), (L / 2, .018, .022), r.choice((self.timber, self.dirty)), .002)
            add(q, r.uniform(-.5, 1.2), r.uniform(.6, 1.9), r.random() * 6)
        for i in range(90):
            q = slab('chip', (-.012, -.004, 0), (.012, .004, .002), self.timber, .0003); q.rotation_euler = (r.gauss(0, .3), r.gauss(0, .3), 0); add(q, r.gauss(.45, .35), r.gauss(1.15, .30), r.random() * 6, -.045)
        cup = lathe('cup', [(.001, 0), (.026, 0), (.036, .09), (.034, .09), (.024, .003), (.001, .003)], mat('cupp', '#f4f2ee', .4), None, 32); cup.rotation_euler = (1.45, 0, 0); add(cup, .62, .84, .8, .03)
        self.hose_ready = False

    def put(self, prop=0, gap=0, steel=0, junk=0):
        """Each 0 wrong .. 1 right."""
        p = inout(prop)
        self.bad.location = self.home + Vector((PX, -.05 * (1 - p), .22 * (1 - p) + .0))
        self.bad.location.z = .05 + .205 * (1 - p) + .045 * p
        self.bad.rotation_euler = (.030 * (1 - p), .055 * (1 - p), .6)
        self.bad.scale.z = 1 - .083 * (1 - p) - .018 * p
        for i, o in enumerate(self.pile_): o.hide_render = prop > .5
        self.sole.location.z = .0725; self.sole.location.x = self.home.x + PX - 1.0 * (1 - ease((prop - .35) / .65)); self.sole.location.y = self.home.y; self.sole.hide_render = prop < .35
        g = inout(gap); self.b3.location.x = GX - .55 * (1 - ease(gap)); self.b3.hide_render = gap <= 0
        self.b2.location.x = (GX + .035 + X + C + .02) / 2 - .070 * g
        s = inout(steel)
        for o, z in zip(self.bars, self.rest): o.location.z = z - LOW * (1 - s)
        for o in self.spacers: o.hide_render = steel < .45
        for o, at, k in self.junk:
            q = min(1, max(0, junk * 1.7 - k * .7)); o.hide_render = q >= 1
            o.location = at + Vector((1.1 * q + .3 * k * q, .5 * q, 1.5 * q * q + .3 * math.sin(q * 3)))
            if q: o.rotation_euler.x = q * 5 * (k + .3)


def mixv(a, b, k):
    return Vector(a).lerp(Vector(b), k)


def path(keys, u):
    for a, b in zip(keys, keys[1:]):
        if u <= b[0] or b is keys[-1]:
            k = inout((u - a[0]) / (b[0] - a[0])); return mixv(a[1], b[1], k), mixv(a[2], b[2], k), a[3] + (b[3] - a[3]) * k


def walk(s, u, n):
    """Up from the props, past the edge board, over the steel."""
    s.put()
    c, q, l = path([(0, (-2.9, -4.7, 1.25), (-.35, 0, 1.75), 26), (2.4, (-1.9, -3.7, 1.15), (-.20, 0, 1.45), 26), (4.6, (-1.75, -2.75, 3.05), (-.45, .1, 2.70), 26), (8.0, (-.75, -1.45, 4.25), (.15, 1.05, 2.86), 26)], u)
    s.look(c + s.hand(u, .01), q, l, None, 9)


def prop(s, u, n):
    s.put(prop=(u - FIX) / .8)
    k = inout(u / n); s.look(mixv((-.95, -1.95, .70), (-.72, -1.72, .62), k), mixv((.02, -.06, .50), (.02, -.06, .42), k), 30, None, 5)


def gap(s, u, n):
    s.put(1, gap=(u - FIX) / .7)
    k = inout(u / n); s.look(mixv((-1.35, -1.55, 2.62), (-1.18, -1.42, 2.72), k), (GX + .03, -.15, 2.80), 30, None, 6)


def steel(s, u, n):
    s.put(1, 1, (u - FIX) / .6, 1)
    k = inout(u / n); s.look(mixv((-1.10, .10, 3.17), (-1.02, .18, 3.08), k), mixv((-.62, .92, 2.83), (-.62, .90, 2.845), k), 34, (-.75, .70, 2.85), 6)


def junk(s, u, n):
    s.put(1, 1, 0, (u - FIX) / 1.0)
    k = inout(u / n); s.look(mixv((-.35, -.35, 3.95), (-.20, -.12, 3.80), k), (.38, 1.12, 2.86), 28, None, 8)


def pour(s, u, n):
    if u < 1e-6 or not getattr(s, 'poured', False): s.put(1, 1, 1, 1); s.poured = True
    p = .20 + .34 * min(1, u / n)
    t = (s.wx + X + C) / (2 * X + 2 * C) + s.wn * .10
    h = smooth((p * 1.35 - .1 - t) / .10); ruff = np.exp(-((p * 1.35 - .16 - t) / .09) ** 2)
    s.wet.hide_render = False
    lift(s.wet, s.wx, s.wy, TOP - .185 + .185 * h + s.wn * .05 * ruff + s.wn2 * .012 * (.25 + ruff))
    fx = -X - C + (p * 1.35 - .16) * (2 * X + 2 * C)
    s.stream(fx + .10, .95 + .35 * math.sin(u * 1.5), TOP - .06, u, 1, top=TOP + .55)
    s.hose.rotation_euler.x += .10
    k = inout(u / n); s.look(mixv((-1.95, -1.65, 4.20), (-1.35, -1.75, 4.30), k) + s.hand(u, .01), mixv((-.70, .85, 2.98), (-.20, .90, 2.98), k), 26, None, 9)


SHOTS = {'walk': (8.0, walk), 'prop': (3.0, prop), 'gap': (3.0, gap), 'steel': (3.0, steel), 'junk': (3.0, junk), 'pour': (4.5, pour)}
SPOTS = {'prop': (PX, -.10, .20), 'gap': (GX, -.16, 2.80), 'steel': (-.70, .80, 2.84), 'junk': (.40, 1.10, 2.88)}

if __name__ == '__main__':
    if sys.argv[1] == 'track':
        from bpy_extras.object_utils import world_to_camera_view as seen
        R.setup(100, 1); s, out = Check(), {}
        for name, at in SPOTS.items():
            sec, fn = SHOTS[name]; rows = []
            for f in range(round(sec * FPS)):
                fn(s, f / FPS, sec); bpy.context.view_layer.update()
                p = seen(bpy.context.scene, s.cam, Vector(at)); rows.append([round(p.x * 1080), round((1 - p.y) * 1920)])
            out[name] = rows
        json.dump(out, open(f'{ROOT}/src/motion/pour-track.json', 'w'))
    else:
        out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        arg = sys.argv[5] if len(sys.argv) > 5 else '1'
        R.setup(pct, samples); s = Check()
        for one in names.split(','):
            sec, fn = SHOTS[one]; os.makedirs(f'{out}/{one}', exist_ok=True)
            for f in (map(int, arg[2:].split(',')) if arg.startswith('f=') else range(0, round(sec * FPS), int(arg))):
                p = f'{out}/{one}/f{f:04d}.png'
                if not os.path.exists(p):
                    fn(s, f / FPS, sec); render(p)
