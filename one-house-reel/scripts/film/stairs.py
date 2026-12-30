"""«السلم الخرسانة»: a stair in a raw stairwell, from the sloping shutter to marble, balustrade and lights. Usage: see games.py"""
from plot import *
from bath import marble

N, RS, TR, W, WAIST = 10, .17, .28, 1.15, .1755     # risers in a flight, rise, going, width, throat measured upright
RUN, H, BACK = (N - 1) * TR, N * RS, 3.85           # flight length, half a storey, the back wall
SL = RS / TR; ANG = math.atan(SL)
under = lambda y: y * SL - WAIST


class Stairs(Plot):
    def __init__(self):
        super().__init__()
        for o in [*self.stuff.children]:
            if abs(o.location.x) < 2.3 and -4.2 < o.location.y < -2.2: o.location.z = -50       # keeps the way to the camera clear
        self.flat = np.where((np.abs(self.gx) < 1.85) & (self.gy > -2.2) & (self.gy < 4.25), -.12, self.flat); self.land(0)
        self.shell_(); self.fl = [self.flight(empty('A', None, (-1.2, 0, 0)), 0), self.flight(empty('B', None, (1.2, RUN, H), ), 1)]
        self.fl[1]['g'].rotation_euler.z = math.pi
        self.landing(); self.finish_()
        self.fillin = light('fill', 'AREA', (1.0, -2.2, 3.0), (-.6, 1.4, .7), 0, 1.6, '#fff1de'); self.under = self.lamp((.62, 1.35, .22), (.62, 2.6, 1.2), 0, .15)
        self.warm = [self.lamp((-.6, 1.0, 3.3), (-.6, 1.6, .8), 0, .5), self.lamp((0, 3.0, 3.35), (0, 3.2, 1.6), 0, .5)]

    def shell_(self):
        c = self.conc; lean = bumpy(boxmap('lean', 'concrete_floor_02', 1.2, 1.5, .2), 50, .4, .005)
        slab('floor', (-1.75, -2.1, -.16), (1.75, 4.15, 0), lean, .008); had = set(bpy.data.objects)
        for x in (-1.35, 1.35):
            for y in (-.02, BACK + .12): slab('col', (x - .14, y - .14, 0), (x + .14, y + .14, 3.95), c, .008)
        slab('beam', (-1.21, -.16, 3.0), (1.21, 0, 2 * H), c, .008); slab('beam', (-1.21, BACK, 3.2), (1.21, BACK + .25, 3.6), c, .008); slab('beam', (-1.45, .12, 3.2), (-1.21, BACK, 3.6), c, .008)
        slab('stub', (-1.45, -.55, 2 * H - .16), (1.45, -.14, 2 * H), c, .008)
        self.raw = [o for o in bpy.data.objects if o not in had]
        self.win = (-.55, .55, 2.35, 3.1)
        self.walls = self.wall('y', .12, BACK - .02, -1.2 - BD / 2 - .008, 0, 3.2, seed=4) + self.wall('x', -1.21, 1.21, BACK + BD / 2 + .008, 0, 3.2, [self.win], 5)
        slab('lint', (self.win[0] - .2, BACK + .006, self.win[3]), (self.win[1] + .2, BACK + BD, self.win[3] + .1), c, .004)

    def flight(self, g, up):
        """One flight in its own axes: x across (0 at the wall, W at the well), y up the slope."""
        r = random.Random(3 + up); f = {'g': g}
        P = Vector((0, -math.sin(ANG), math.cos(ANG)))
        def rake(name, x0, x1, y0, y1, lo, hi, m, b=.003):   # a board lying along the slope, lo..hi above the soffit
            v = [(x, y, under(y) + h / math.cos(ANG)) for x in (x0, x1) for y in (y0, y1) for h in (lo, hi)]
            return mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, g)
        a = .30 if not up else -.02; e = 2.80
        def fit(o):                                          # scanned wood on a raking board
            return o
        # shutter: props, bearers, raking joists, sheets, side boards, riser boards
        f['form'] = []
        for y in (.95, 1.65, 2.35):
            for x in (.2, .95):
                h = under(y) - .018 - .10 - .09 + (H if up else 0); q = self.propped(x, y, h, -H if up else 0); q.parent = g; f['form'].append(q)
            f['form'].append(slab('bearer', (-.0, y - .04, under(y) - .018 - .10 - .095), (W + .06, y + .04, under(y) - .018 - .10), self.timber, .004, g))
        for x in (.1, .42, .74, 1.06): f['form'].append(rake('joist', x - .025, x + .025, a, e, -.105, -.018, self.timber))
        for k in range(3): f['form'].append(rake('sheet', .0, W, a + (e - a) * k / 3 + .002, a + (e - a) * (k + 1) / 3, -.018, 0, self.ply))
        sides = [W + .002] + ([-.027] if up else [])
        for x in sides:
            for k in range(3): f['form'].append(rake('side', x, x + .025, a - .25 * (not up), e - .28, -.10 + k * .145, .040 + k * .145, self.timber))
        f['risers'] = []
        for i in range(N):
            q = empty('rb', g); slab('rb', (.001, i * TR - .024, i * RS + .012), (W - .001, i * TR, (i + 1) * RS), self.ply, .001, q)
            for x in (.02, W - .06): slab('cl', (x, i * TR - .064, i * RS + .02), (x + .04, i * TR - .024, (i + 1) * RS + .02), self.timber, .002, q)
            f['risers'].append(q)
        # steel: ten bars up the slope into the top of the landing, bars across, ties
        f['bars'] = []; z = lambda y: under(y) + .03 / math.cos(ANG)
        top = (H - .035 + WAIST - .03 / math.cos(ANG)) / SL
        pts = [(0, .02 if up else .315, z(.315) if not up else z(.02)), (0, top, H - .035), (0, top + .62, H - .035)]
        if not up: pts = [(0, -.25, .03), (0, .285, .035)] + pts[1:]
        one = sweep('sb', arc(pts, .04), .0072, self.steel, True, 10); one.location = (0, 0, -50)
        for k in range(10): f['bars'].append(copy(one, (.05 + k * (W - .10) / 9 + r.gauss(0, .002), 0, 0), (0, 0, r.gauss(0, .002)), g))
        two = sweep('sd', [(.03, 0, 0), (W - .03, 0, 0)], .0055, self.steel, True, 8); two.location = (0, 0, -50)
        wire = tie(self.wire); wire.location = (0, 0, -50); f['cross'] = []
        for k in range(14):
            y = .36 + k * .185; q = empty('cr', g); f['cross'].append(q)
            copy(two, (0, y, z(y) + .015), (r.gauss(0, .01), 0, r.gauss(0, .006)), q)
            for j in range(k % 2, 10, 2): copy(wire, (.05 + j * (W - .10) / 9, y, z(y) + .010), (ANG + r.gauss(0, .2), r.gauss(0, .2), r.random() * 6), q)
        # the concrete: the finished flight, and one wet surface per step for the pour
        prof = [(0, 0)] if not up else [(0, -WAIST)]
        prof = ([(.289, 0), (0, 0)] if not up else [(0, under(0))]) + [q for i in range(N) for q in ((i * TR, (i + (0 if i else 0)) * RS), (i * TR, (i + 1) * RS))][(1 if not up else 0):] + [(RUN + .30, H), (RUN + .30, under(RUN + .30))]
        n = len(prof); v = [(x, y, zz) for x in (0, W) for y, zz in prof]
        f['conc'] = mesh('flight', v, [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], self.conc, g, False)
        f['wet'] = []
        for i in range(N):
            y1 = (i + 1) * TR if i < N - 1 else RUN + 1.33
            o, x, y = field('wet', (70, 24 if i < N - 1 else 80), .002, W - .002, i * TR + .001, y1, self.wetc); o.parent = g
            f['wet'].append((o, x, y, rough_(x, y, 9, 2 + i, 5), rough_(x, y, 30, 7 + i, 3)))
        # marble: riser then tread, on a bed; the skirting climbs with them
        f['stone'] = []; m, bed = self.marble, self.mortar
        for i in range(N):
            a_, b_ = empty('ri', g), empty('tr', g); y, t = i * TR, (i + 1) * RS
            slab('mr', (.003, y - .035, i * RS + .046), (W + .012, y - .015, t + .014), m, .002, a_); slab('md', (.01, y - .015, i * RS + .046), (W, y, t + .010), bed, .003, a_)
            y1 = (i + 1) * TR - .014 if i < N - 1 else RUN + .33
            slab('mt', (.003, y - .062, t + .015), (W + .022, y1, t + .045), m, .009, b_); slab('md', (.012, y - .012, t), (W, y1, t + .015), bed, .003, b_)
            f['stone'] += [(a_, i, 0), (b_, i, 1)]
            if not up:
                slab('sk', (.001, y - .036, t + .046), (.013, y1, t + .125), m, .002, b_); slab('sk', (.001, y - .115, i * RS + .125), (.013, y - .036, t + .125), m, .002, b_)
        f['led'] = []
        for i in range(N):
            f['led'].append(slab('led', (.04, i * TR - .058, (i + 1) * RS + .009), (W - .04, i * TR - .040, (i + 1) * RS + .0145), self.ledm[i], .0005, g))
        f['posts'], f['hand'] = [], []
        for x, on in ((W - .06, 1), (.06, up)):
            if not on: continue
            q = []
            for k in range(2 * (N - 1) + 1):
                y = -.0 + k * TR / 2; s = min(int((y + .062) / TR), N - 1); z0 = (s + 1) * RS + .045 if y > -.05 else 0
                q.append(slab('bar', (x - .008, y - .008 + .03, z0), (x + .008, y + .008 + .03, (y + .03) * SL + RS + .98), self.iron, .001, g))
            f['posts'] += q
            v = [(x + sx * .026, y, y * SL + RS + .98 + sz) for y in (-.06, RUN + .06) for sx, sz in ((-1, 0), (1, 0), (1, .045), (-1, .045))]
            o = mesh('hand', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], self.oak, g); bevel_(o, .010); f['hand'].append(o)
        return f

    def mats(self):
        super().mats()
        self.marble = own(marble('stairmarble', '#efe8dc', '#b39f82', .13, 1.5, (99, 99))); self.iron = mat('iron', '#17191c', .38, .6); self.oak = mat('oak', '#6b3f1f', .32, coat=.4)
        self.ledm = [mat(f'led{i}', '#ffd9a0', .5) for i in range(N)]
        for m in self.ledm: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = srgb('#ffc37a')

    def landing(self):
        c = self.conc; t = .16
        self.lform = [slab('ls', (-1.2, RUN + .29, H - t - .018), (1.2, BACK, H - t), self.ply, .001)] + [slab('lj', (-1.2, y - .03, H - t - .118), (1.2, y + .03, H - t - .018), self.timber, .003) for y in (2.95, 3.35, 3.7)]
        self.lform += [slab('le', (1.2, RUN - .0, H - t - .03), (1.225, BACK, H + .02), self.ply, .001)] + [self.propped(x, 3.35, H - t - .118) for x in (-.9, 0, .9)]
        self.lconc = [slab('land', (-1.2, RUN + .02, H - t), (1.2, BACK, H), c, .006)]
        s = self.steel; self.lbars = [sweep('lb', [(-1.18, y, H - t + .035), (1.18, y, H - t + .035)], .0072, s, True, 8) for y in [2.62 + i * .13 for i in range(10)]] + [sweep('lb', [(x, 2.6, H - t + .05), (x, BACK - .03, H - t + .05)], .0055, s, True, 8) for x in [-1.1 + i * .2 for i in range(12)]]
        self.lstone = [slab('lt', (-1.197 + i * .8, RUN + .335, H + .015), (-.399 + i * .8, BACK - .002, H + .045), self.marble, .002) for i in range(3)]

    def finish_(self):
        pl, pt = self.plas, bumpy(mat('stairpaint', '#efe4d2', .75), 260, .2, .0008)
        w = self.win; self.skins = {}; self.pt = pt
        for n, m, d in (('p', pl, .012), ('c', pt, .0135)):
            q = [slab(n, (-1.21, .0, 0), (-1.2 + d - .012, BACK, 2 * H), m, .0005)]
            for lo, hi in (((-1.2, H - .2), (w[0], 3.6)), ((w[1], H - .2), (1.2, 3.6)), ((w[0], H - .2), (w[1], w[2])), ((w[0], w[3]), (w[1], 3.6)), ((-1.2, 0), (1.2, H - .16))):
                q.append(slab(n, (lo[0], BACK - d, lo[1]), (hi[0], BACK + .010, hi[1]), m, .0005))
            self.skins[n] = q
        fr, gl = mat('alub', '#1d2126', .35, .5), glass(); self.window = empty('window'); y = BACK + .05
        for a, b, c, d in ((w[0], w[0] + .045, w[2], w[3]), (w[1] - .045, w[1], w[2], w[3]), (w[0], w[1], w[2], w[2] + .045), (w[0], w[1], w[3] - .045, w[3]), (-.022, .022, w[2], w[3])): slab('fr', (a, y, c), (b, y + .05, d), fr, .003, self.window)
        slab('gl', (w[0] + .04, y + .02, w[2] + .04), (w[1] - .04, y + .026, w[3] - .04), gl, .0005, self.window)
        self.done = empty('done'); r = random.Random(4)
        tl = pbr('ftile', 'concrete_floor_worn_001', 1.6, '#d9d0c2', .35, .22, 1.25, .4)
        for i in range(5):
            for j in range(9): slab('ft', (-1.75 + i * .7, -2.1 + j * .7, .0), (-1.753 + (i + 1) * .7, -2.103 + (j + 1) * .7, .045 + r.gauss(0, .0004)), tl, .002, self.done)
        for lo, hi in (((1.2, .12, 0), (1.32, BACK, 2 * H)), ((.02, 1.0, .045), (1.2, 1.06, .16))): slab('rw', lo, hi, self.pt, .002, self.done)
        peb = speckled('peb', '#e9e4da', '#cfc8bb', '#f6f3ec', 9, .6, .1, .2); one = ball('pebble', .024, (0, 0, -50), peb, None, (1, .8, .6), 10)
        for i in range(520): copy(one, (r.uniform(.04, 1.18), r.uniform(1.08, 2.5), .075 + r.random() * .03), (r.random(), r.random(), r.random() * 6), self.done, (r.uniform(.7, 1.3),) * 3)
        for x, y, k, t in ((-1.02, -.62, .85, 0), (.95, 1.55, 1.0, 2)):
            q = lathe('pot', [(.001, 0), (.13, 0), (.145, .02), (.17, .40), (.155, .40), (.135, .34), (.001, .34)], mat('potw', '#22262b', .5), self.done, 40); q.location, q.scale = (x, y, .045), (k,) * 3
            t = asset('pachira_aquatica_01', (0, 0, 0), t, 1, '_a' if k < 1 else '_a.001', 2); big(t, 1.35 * k); t.location = (x, y, .045 + .32 * k); t.parent = self.done

    def state(self, form=0, steel=0, risers=0, pour=0, conc=0, stone=0, rail=0, bricks=1, plaster=0, paint=0, done=0, led=0, night=0, drop=False):
        for k, f in enumerate(self.fl):
            q = lambda p: min(1, max(0, p * 2 - k))
            seq(f['form'], q(form)); seq(f['risers'], q(risers))
            a = q(steel); hid = conc >= 1
            for i, o in enumerate(f['bars']): o.hide_render = hid or not a * 1.7 > i / 10
            for i, o in enumerate(f['cross']): show(tree(o), not hid and (a * 1.7 - .7) > i / 14)
            f['conc'].hide_render = conc < 1
            p = q(pour) * (N + .35)
            for i, (o, x, y, n1, n2) in enumerate(f['wet']):
                t = min(1, max(0, p - i)); o.hide_render = conc >= 1 or t <= 0
                if o.hide_render: continue
                full = (i + 1) * RS; low = np.maximum(np.minimum(under(y), H - .16), 0 if k == 0 else -9) + .004
                d = np.hypot(x - W / 2, y - (i + .5) * TR); hump = .035 * np.exp(-(d / .3) ** 2) * (1 - smooth(t * 1.2 - .2))
                z = low + (full - low) * inout(t) ; lift(o, x, y, np.minimum(z + hump + n1 * .016 * (1.15 - t) + n2 * .006 * (1.2 - t), full + .004 * (t >= 1) + 1 * (t < 1)))
            s = q(stone) * 2 * N
            for i, (o, st, kind) in enumerate(f['stone']):
                show(tree(o), s > i); t = ease(min(1, max(0, (s - i) * (1 if drop else 9)))); o.location = (0, -.10 * (1 - t), .30 * (1 - t) if kind else .02 * (1 - t))
            seq(f['posts'], q(rail) * 1.25); show(f['hand'], q(rail) > .85)
            for i, o in enumerate(f['led']): o.hide_render = q(stone) < 1
        show([w for f in [0] for o in self.lform for w in tree(o)], form > .5 and conc < 1 or form >= .5 and conc < 1)
        show(self.lbars, steel > .45 and conc < 1); show(self.lconc, conc >= 1); show(self.lstone, stone > .5)
        for z, obs in self.walls: show(obs, bricks > z / 3.2 and paint < 1)
        show(self.skins['p'], 0 < plaster and paint < 1); show(self.skins['c'], paint >= 1); show(tree(self.window), paint >= 1 or plaster >= 1); show(tree(self.done), done > 0)
        show(tree(self.stuff), done <= 0)
        for i, m in enumerate(self.ledm): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 14 * min(1, max(0, led * (N + 1) - i))
        for l in self.warm: l.data.energy = 26 * night
        self.night(night * .9); self.fillin.data.energy = 90 * (1 - night)
        dry, wet = (self.conc, self.pt) if done > 0 else (self.pt, self.conc)
        swap(self.raw + [f['conc'] for f in self.fl] + self.lconc, dry, wet); show([o for f in self.fl for o in f['led']], led > 0)
        self.under.data.energy = 22 * night
        for o in (getattr(self, 'jet', None), getattr(self, 'hose', None), *getattr(self, 'bits', [])):
            if o: o.hide_render = True


def bevel_(o, w):
    b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments = w, 3


WIDE = ((-.15, -4.6, 1.65), (.02, 1.4, 1.78))
def s_hook(s, u, n):
    p = u / n * 8.6
    if p < 1: s.state(form=p)
    elif p < 2: s.state(form=1, steel=p - 1)
    elif p < 3: s.state(form=1, steel=1, risers=p - 2)
    elif p < 4: s.state(form=1, steel=1, risers=1, pour=p - 3)
    elif p < 5: s.state(conc=1)
    elif p < 6: s.state(conc=1, plaster=1, stone=p - 5)
    elif p < 7: s.state(conc=1, plaster=1, stone=1, rail=p - 6)
    else: s.state(conc=1, paint=1, stone=1, rail=1, done=1, led=inout(p - 7), night=inout((p - 7) * 1.2))
    k = u / n; s.look(mixv((-.35, -4.55, 1.75), (-.10, -4.0, 1.6), k) + s.hand(u, .01), (.02, 1.4, 1.62), 24, (-.5, .3, 1), 8)

def s_form(s, u, n):
    s.state(form=.04 + .96 * min(1, u / (n - .8)) * .62); k = inout(u / n)
    s.look(mixv((1.55, -1.95, 1.05), (.75, -2.45, 1.35), k) + s.hand(u, .008), mixv((-.55, 1.1, .75), (-.35, 1.2, 1.15), k), 24, (-.6, 1, .8), 6)

def s_steel(s, u, n):
    s.state(form=1, steel=.5 * min(1, .06 + u / (n - .7))); k = inout(u / n)
    s.look(mixv((-.30, -.95, 1.30), (-.42, -.55, 1.62), k) + s.hand(u, .005), mixv((-.68, .75, .32), (-.66, 1.35, .72), k), 30, mixv((-.68, .6, .3), (-.68, 1.1, .6), k), 4)

def s_risers(s, u, n):
    s.state(form=1, steel=1, risers=.5 * min(1, .05 + u / (n - .6))); k = inout(u / n)
    s.look(mixv((-.15, -1.75, 1.55), (-.25, -1.45, 1.75), k) + s.hand(u, .006), mixv((-.62, .75, .55), (-.62, 1.1, .85), k), 27, (-.62, .5, .5), 5)

def s_pour(s, u, n):
    p = .5 * min(1, .06 + .94 * u / (n - .4)); s.state(form=1, steel=1, risers=1, pour=p); k = u / n
    st = min(N - 1, p * 2 * (N + .35)); y, z = st * TR + .13, (st + .4) * RS
    s.stream(-.62 + .16 * math.sin(u * 2.1), y, z, u, 1 - inout((u - n + .5) / .4), z + .62); s.hose.location.z = z + .60
    s.look(mixv((-.12, -1.15, 1.25), (-.25, -.10, 2.35), k) + s.hand(u, .006), mixv((-.62, .35, .30), (-.62, 1.95, 1.20), k), 27, (-.62, y, z), 4.5)

def s_strip(s, u, n):
    a = inout((u - .5) / 1.3)
    s.state(form=1 - a if a < 1 else 0, conc=1, risers=1 - min(1, u / .7)); k = inout(u / n)
    show([w for o in s.lform for w in tree(o)], a < .35)
    s.look(mixv((.55, -2.55, 1.15), (.25, -3.1, 1.55), k) + s.hand(u, .008), mixv((-.35, 1.2, 1.0), (-.15, 1.3, 1.35), k), 24, (-.5, .8, 1), 7)

def s_marble(s, u, n):
    i0 = 3.0; q = i0 * 2 + (u - .15) / (n - .5) * 7.0
    s.state(conc=1, plaster=1, stone=min(i0 * 2 + 7, max(q, i0 * 2)) / (4 * N), drop=True); s.fillin.data.energy = 180; k = inout(u / n)
    s.look(mixv((.02, .08, 1.28), (-.10, .45, 1.62), k) + s.hand(u, .003), mixv((-.68, .98, .60), (-.70, 1.62, 1.05), k), 34, mixv((-.62, .85, .62), (-.62, 1.5, 1.05), k), 4)

def s_rail(s, u, n):
    s.state(conc=1, plaster=1, stone=1, rail=min(1, .04 + u / (n - .5)) * .62 + (.38 if u > n - .5 else 0)); k = inout(u / n)
    s.look(mixv((-.95, -1.35, 1.35), (-.80, -1.75, 1.60), k) + s.hand(u, .006), mixv((-.20, 1.1, 1.15), (-.10, 1.3, 1.5), k), 26, (-.12, .6, 1.2), 5)

def s_end(s, u, n):
    s.state(conc=1, paint=1, stone=1, rail=1, done=1, led=min(1, max(0, (u - .7) / 1.5)), night=inout(u / 1.1)); k = inout(u / n)
    s.look(mixv((-.55, -2.7, 1.35), (-.10, -3.75, 1.55), k) + s.hand(u, .008), mixv((-.35, 1.2, 1.2), (.0, 1.4, 1.60), k), 23, (-.5, .8, 1), 7)

SHOTS = {'hook': (3.6, '', s_hook), 'form': (4.0, '', s_form), 'steel': (4.0, '', s_steel), 'risers': (3.2, '', s_risers), 'pour': (4.6, '', s_pour), 'strip': (3.6, '', s_strip), 'marble': (5.0, '', s_marble), 'rail': (3.6, '', s_rail), 'end': (4.8, '', s_end)}

if __name__ == '__main__': main('stairs', SHOTS, lambda k: Stairs())
