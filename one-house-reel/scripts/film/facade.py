"""«واجهة البيت»: a two-storey front from red brick to its night lights. Usage: see games.py"""
from plot import *
from bath import marble
from mistakes import thin

W, F1, TOP, PAR = 3.2, 3.2, 6.45, 7.15       # half width, first floor slab, roof slab top, parapet
OPEN = dict(door=(-2.35, -1.15, .15, 2.60), low=(.35, 2.55, .95, 2.60), balc=(-2.65, -.75, 3.42, 5.75), up=(.35, 2.55, 4.25, 5.75))
HOLES = list(OPEN.values()); BX = (-3.2, -.25)


def tiles_of(x0, x1, z0, z1, holes):
    """The wall around its openings, as plain rectangles."""
    xs = sorted({x0, x1, *(min(max(v, x0), x1) for h in holes for v in h[:2])}); zs = sorted({z0, z1, *(min(max(v, z0), z1) for h in holes for v in h[2:])}); out = []
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in holes): out.append((a, b, c, d))
    return out


class Facade(Plot):
    def __init__(self):
        super().__init__()
        for o in [*self.stuff.children]:
            if abs(o.location.x) < 3.6: o.location.z = -50
        self.pile *= (self.gx > 3.9) & (self.gy > 1); self.land(0)
        self.front = np.where((np.abs(self.gx) < 5), -.06, self.flat)
        far = bpy.data.objects['far']; far.data.materials.clear(); far.data.materials.append(self.soilm)      # the near ground runs out into the far one
        self.rim = np.clip((-4.2 - self.gy) / .85, 0, 1) ** 2
        self.shell(); self.layers(); self.stonework(); self.trim(); self.alu(); self.scaff(); self.garden(); self.lamps()

    def shell(self):
        c, r = self.conc, random.Random(4)
        for k, (z0, z1) in enumerate(((0, F1 - .25), (F1 + .2, TOP - .25))): self.wall('x', -W, W, BD / 2, z0, z1, HOLES, 3 + k)
        for z0, z1 in ((0, F1 - .25), (F1 + .2, TOP - .25)): self.wall('y', .12, 3.4, W - BD / 2, z0, z1, (), 8); self.wall('y', .12, 3.4, -W + BD / 2, z0, z1, (), 9)
        self.wall('x', -W, W, BD / 2, TOP, PAR, (), 12); self.wall('y', .12, 3.4, W - BD / 2, TOP, PAR, (), 13); self.wall('y', .12, 3.4, -W + BD / 2, TOP, PAR, (), 14)
        for x in (-W, -.40, W - .25):
            for z0, z1 in ((-.2, F1 - .25), (F1 + .2, TOP - .25)): slab('col', (x, -.004, z0), (x + .25, .25, z1), c, .006)
        for z0, z1 in ((F1 - .25, F1 + .2), (TOP - .25, TOP)): slab('beam', (-W, -.004, z0), (W, .25, z1), c, .006); slab('sl', (-W + .01, .2, z1 - .16), (W - .01, 3.4, z1), c, .004)
        for x in (-W, W - .12):  # side beams, or the sky shows over the side walls
            for z0, z1 in ((F1 - .25, F1 + .2), (TOP - .25, TOP)): slab('beam', (x, .25, z0), (x + .12, 3.4, z1), c, .006)
        for n in OPEN: h = OPEN[n]; slab('lintel', (h[0] - .18, -.003, h[3]), (h[1] + .18, .13, h[3] + .13), c, .005)
        slab('balc', (BX[0], -1.15, F1 + .02), (BX[1], .1, F1 + .18), c, .006); slab('gf', (-W + .01, .1, -.1), (W - .01, 3.4, .12), c, .01); slab('step', (-2.75, -.62, -.1), (-.75, .02, .13), c, .008)
        slab('bk', (-W + .01, 3.4, 0), (W - .01, 3.5, TOP), mat('in', '#d9cdb9', .9), .002); self.inner = [self.lamp((x, 1.6, z), (x, 1.8, z - 2), 0, .7, '#ffc58a') for x, z in ((-1.7, 2.75), (1.45, 2.75), (-1.7, 5.9), (1.45, 5.9))]
        li = mat('lining', '#e6dac6', .9); self.lining = [slab('ln', a, b, li, 0) for a, b in (((-W + .125, .14, .12), (-W + .14, 3.39, TOP)), ((W - .14, .14, .12), (W - .125, 3.39, TOP)), ((-W + .14, 3.385, .12), (W - .14, 3.398, TOP)), ((-W + .13, .26, F1 - .02), (W - .13, 3.39, F1 + .035)), ((-W + .13, .26, TOP - .18), (W - .13, 3.39, TOP - .161)))]
        self.cur = []; cu = mat('cur', '#efe5d3', .95)
        for n in ('low', 'balc', 'up'):
            h = OPEN[n]
            for a, b in ((h[0] - .1, h[0] + .42), (h[1] - .42, h[1] + .1)): self.cur.append(sweep_sheet(a, b, h[2] - .3, h[3] + .12, .42, cu))

    def layers(self):
        sp = bumpy(speckled('dash', '#77726b', '#67625b', '#8a857d', 30, .95, .05, .9, .004), 90, 1, .006)
        self.k = {}; self.sk = {}
        paint = bumpy(speckled('paintw', '#ece4d6', '#e8dfd0', '#f0e9dd', 2, .8, 0, .5, .002), 240, .35, .0009); self.paintm = paint
        for name, m, d, pat, z0, lo, hi in (('dash', sp, .007, 7, 0, TOP + .7, -.1), ('plas', self.plas, .024, None, 0, TOP + .7, -.1), ('paint', paint, .0255, None, F1 + .2, TOP + .7, F1 + .2)):
            q, k = coating(name, 2, lo, hi, m, pat, 2.0 if name != 'paint' else 4, wet=4 if name != 'dash' else None); self.k[name] = k
            obs = [slab(name, (a, -d, c), (b, -.001, e), q, 0) for a, b, c, e in tiles_of(-W - d, W + d, z0, PAR, HOLES)]
            for x in (-1, 1): obs.append(slab(name, tuple(sorted((x * (W + d), x * W)))[:1] + (-d, z0), (max(x * (W + d), x * W), 3.4, PAR), q, 0))
            if name != 'dash':
                for h in HOLES:
                    if h[3] < z0: continue
                    for lo_, hi_ in (((h[0], -d, h[2]), (h[0] + .014, .13, h[3])), ((h[1] - .014, -d, h[2]), (h[1], .13, h[3])), ((h[0], -d, h[3] - .014), (h[1], .13, h[3])), ((h[0], -d, h[2]), (h[1], .13, h[2] + .014))): obs.append(slab(name, lo_, hi_, q, 0))
                if name == 'plas': obs += [slab(name, (BX[0] - .02, -1.17, F1), (BX[1] + .02, 0, F1 + .20), q, .004)]
                else: obs += [slab(name, (BX[0] - .021, -1.171, F1 - .001), (BX[1] + .021, 0, F1 + .201), q, .004)]
            self.sk[name] = obs
        self.dots, self.belts, r = [], [], random.Random(2); xs = (-3.0, -2.5, -.95, -.05, .2, 1.45, 2.72, 3.05)
        for x in xs:
            for z in (.35, 1.6, 2.85, 3.75, 4.9, 6.0, 6.85):
                if any(h[0] - .06 < x < h[1] + .06 and h[2] < z < h[3] for h in HOLES): continue
                self.dots.append(ball('dot', .052, (x, -.004, z), self.plas, None, (1, .40, 1), 18))
            for a, b in ((.1, 3.0), (3.5, 6.9)):
                hs = [h for h in HOLES if h[0] - .06 < x < h[1] + .06 and h[2] < b and h[3] > a]; segs = [(a, b)] if not hs else [(a, hs[0][2] - .05), (hs[0][3] + .05, b)]
                for s0, s1 in segs:
                    if s1 - s0 > .1: self.belts.append(slab('belt', (x - .05, -.0225, s0), (x + .05, -.002, s1), self.plas, .004))
        self.belts.sort(key=lambda o: o.location.x)

    def stonework(self):
        """Pale limestone on the ground floor: coursed, every piece slightly its own."""
        m = own(bumpy(speckled('lime1', '#d8c4a0', '#ccb58d', '#e4d3b3', 5, .82, .03, .8, .003), 28, 1, .010), 31); m2 = own(bumpy(speckled('lime2', '#cdb78f', '#bda67c', '#dcc8a4', 5, .85, .03, .8, .003), 24, 1, .012), 19)
        self.st, r = [], random.Random(9); n = 11; h = (F1 - .02) / n
        for j in range(n):
            z = .0 + j * h; x = -W - .03 - r.random() * .4; 
            while x < W + .03:
                L = r.uniform(.34, .72); lo, hi = max(x, -W - .03) + .004, min(x + L, W + .03) - .004; x += L
                if hi - lo < .05: continue
                for a, b, c, d in tiles_of(lo, hi, z + .004, z + h - .004, [(q[0] - .11, q[1] + .11, q[2] - .02, q[3] + .11) for q in HOLES[:2]]):
                    if b - a < .03 or d - c < .03: continue
                    t = .035 + r.random() * .012; self.st.append(slab('st', (a, -.026 - t, c), (b, -.024, d), m if r.random() < .7 else m2, .006))
        for o in self.st: o['p'] = o.location.z * 1.0 + (o.location.x + W) * .10 + r.random() * .10; o['at'] = tuple(o.location)
        v = [o['p'] for o in self.st]; a, b = min(v), max(v)
        for o in self.st: o['p'] = (o['p'] - a) / (b - a)
        self.grout = [slab('jg', (a, -.036, c), (b, -.024, d), self.mortar, 0) for a, b, c, d in tiles_of(-W - .02, W + .02, 0, F1 - .02, HOLES[:2])]
        for o in self.grout: o['p'] = 0
        self.gk = coating('jgk', 2, -.05, F1, self.mortar, None, 3); 
        for o in self.grout: o.data.materials[0] = self.gk[0]

    def trim(self):
        w = self.white = bumpy(mat('cast', '#f4efe5', .7), 180, .3, .0008); self.tr = []
        def prof(z, d, pts, x0, x1):  # a moulding running along x
            v = [(x, -p, z + q) for x in (x0, x1) for p, q in pts]; n = len(pts)
            f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))]; g = empty('trim'); mesh('mo', v, f, w, None, False).parent = g; self.tr.append((g, d))
        crown = [(-.02, 0), (.05, 0), (.06, .05), (.10, .07), (.11, .13), (.17, .17), (.20, .25), (.20, .30), (-.02, .30)]
        for i in range(4): a = -W - .2 + i * (2 * W + .4) / 4; prof(TOP + .42, Vector((0, 0, 1.0)), crown, a, a + (2 * W + .4) / 4 - .002)
        for i in range(3): a = BX[1] + .03 + i * (W + .08 - BX[1] - .03) / 3; prof(F1 - .02, Vector((0, -.9, 0)), [(-.02, 0), (.07, 0), (.09, .04), (.09, .16), (.06, .20), (-.02, .20)], a, a + (W + .05 - BX[1]) / 3 - .002)
        for n in ('balc', 'up', 'low', 'door'):
            h = OPEN[n]; e, y = .10, -.055 if n in ('up', 'balc') else -.075; sill = n in ('up', 'low')
            for lo, hi, d in (((h[0] - e, y, h[2] - (0 if sill else 0)), (h[0], .0, h[3] + e), (-1, 0, 0)), ((h[1], y, h[2]), (h[1] + e, .0, h[3] + e), (1, 0, 0)), ((h[0], y, h[3]), (h[1], .0, h[3] + e), (0, 0, 1))) + ((((h[0] - e - .05, y - .06, h[2] - .07), (h[1] + e + .05, .06, h[2]), (0, 0, -1)),) if sill else ()):
                g = empty('trim'); slab('fr', lo, hi, w, .010, g); self.tr.append((g, Vector(d) * .5 + Vector((0, -.7, 0))))

    def alu(self):
        fr, gl = mat('aluf', '#1d2023', .35, .5), thin('fglass', '#dbe8ea', .10); self.win = []
        for n, k in (('low', 3), ('up', 3), ('balc', 2)):
            h = OPEN[n]; g = empty('win', None, (0, 0, 0)); a, b, c, d = h[0] + .012, h[1] - .012, h[2] + .012, h[3] - .012
            for lo, hi in (((a, .03, c), (a + .05, .10, d)), ((b - .05, .03, c), (b, .10, d)), ((a, .03, c), (b, .10, c + .05)), ((a, .03, d - .05), (b, .10, d))): slab('al', lo, hi, fr, .003, g)
            for i in range(k):
                p, q = a + .05 + (b - a - .1) * i / k, a + .05 + (b - a - .1) * (i + 1) / k; y = .045 if i % 2 else .07
                for lo, hi in (((p, y, c + .05), (p + .035, y + .022, d - .05)), ((q - .035, y, c + .05), (q, y + .022, d - .05)), ((p, y, c + .05), (q, y + .022, c + .09)), ((p, y, d - .09), (q, y + .022, d - .05))): slab('as', lo, hi, fr, .002, g)
                slab('ag', (p + .03, y + .008, c + .08), (q - .03, y + .014, d - .08), gl, 0, g)
            self.win.append((g, Vector((0, -1.4, 0))))
        wd = pbr('doorw', 'oak_veneer_01', 1.1, '#8a5a34', .8, .4); g = empty('win'); h = OPEN['door']; a, b, c, d = h[0] + .012, h[1] - .012, h[2], h[3] - .012
        slab('dl', (a, .03, c), (b, .08, d), wd, .004, g)
        for i in range(9): slab('dg', (a + .06, .026, c + .15 + i * .26), (b - .06, .031, c + .157 + i * .26), fr, .0005, g)
        sweep('dh', arc([(b - .12, .03, c + .75), (b - .12, -.03, c + .75), (b - .12, -.03, c + 1.55), (b - .12, .03, c + 1.55)], .02), .011, self.galv, sides=16, parent=g); self.win.append((g, Vector((0, -1.4, 0))))
        g = empty('rail'); x0, x1, y0, z0, z1 = BX[0] + .03, BX[1] - .03, -1.12, F1 + .20, F1 + 1.18
        for q in ([(x0, 0, z1), (x0, y0, z1), (x1, y0, z1), (x1, 0, z1)], [(x0, 0, z0 + .08), (x0, y0, z0 + .08), (x1, y0, z0 + .08), (x1, 0, z0 + .08)]): sweep('ra', arc(q, .02), .016, fr, sides=12, parent=g)
        n = 26
        for i in range(n + 1): x = x0 + (x1 - x0) * i / n; slab('rb', (x - .006, y0 - .006, z0 + (0 if i % 13 == 0 else .08)), (x + .006, y0 + .006, z1), fr, .001, g)
        for i in range(1, 10):
            for x in (x0, x1): slab('rb', (x - .006, y0 + i * .112 - .006, z0 + .08), (x + .006, y0 + i * .112 + .006, z1), fr, .001, g)
        self.win.append((g, Vector((0, -.9, .5))))

    def scaff(self):
        g = self.sc = empty('scaff'); r = random.Random(1)
        for x in (.05, 1.6, 3.15):
            for y in (-1.15, -.30): sweep('sp', [(x, y, 0), (x, y, 7.4)], .024, self.galv, sides=12, parent=g); slab('spb', (x - .07, y - .07, -.02), (x + .07, y + .07, .01), self.galv, .002, g)
            for z in (1.72, 3.55, 5.35): sweep('st', [(x, -1.30, z), (x, -.16, z)], .022, self.galv, sides=10, parent=g)
        for y in (-1.15, -.30):
            for z in (1.72, 2.6, 3.55, 4.4, 5.35, 6.2):
                if y > -.5 and z in (2.6, 4.4, 6.2): continue
                sweep('sl', [(-.15, y - .045, z + .045), (3.35, y - .045, z + .045)], .022, self.galv, sides=10, parent=g)
        for a, b in (((.05, -1.2, .3), (1.6, -1.2, 3.5)), ((1.6, -1.2, 3.6), (3.15, -1.2, 7.0))): sweep('sd', [a, b], .020, self.galv, sides=10, parent=g)
        for z in (1.79, 3.62, 5.42):
            for i in range(3): slab('pk', (-.25 + r.gauss(0, .06), -1.10 + i * .26, z), (3.45 + r.gauss(0, .06), -.86 + i * .26, z + .045), self.timber, .004, g)
        q = asset('wooden_bucket_02', (2.4, -.75, 3.67), .4, 1); big(q, .34); q.location = (2.4, -.75, 3.665); q.parent = g
        rl = self.roller = empty('roller'); o = sweep('rc', [(-.12, 0, 0), (.12, 0, 0)], .034, bumpy(mat('fleece', '#f0eadf', .95), 220, 1, .003), sides=26, parent=rl)
        sweep('rh', arc([(.135, 0, 0), (.165, 0, 0), (.165, -.06, -.10), (0, -.10, -.16), (0, -.14, -.34)], .02), .005, self.galv, sides=10, parent=rl); sweep('rg', [(0, -.14, -.34), (0, -.62, -1.6)], .014, mat('pole', '#c98f4e', .5), sides=12, parent=rl)

    def garden(self):
        g = self.gd = empty('garden'); r = random.Random(5); m = pbr('pav3', 'concrete_pavement', 2.4, value=1.3, sat=.5); s = .8
        for i in range(-5, 5):
            for j in range(6):
                x, y = i * s, -.95 - (j + 1) * s
                if j == 0 and (x < -2.8 or x > -.9): continue
                slab('pv', (x + .003, y + .003, -.04), (x + s - .003, y + s - .003, .03 + r.gauss(0, .0008)), m, .005, g)
        for a, b in ((-.45, 4.0), (-4.0, -2.85)):
            slab('kerb', (a, -.97, -.05), (b, -.90, .16), self.white, .006, g); slab('earth', (a, -.90, -.05), (b, -.02, .10), self.soilm, .01, g)
            n = int((b - a) / .62)
            for i in range(n): t = plant(i * 1.9 + a); big(t, r.choice((.62, .78, .55))); t.location = (a + .35 + i * .62, -.50 + r.gauss(0, .07), .09); t.parent = g
        for x, k, y, nm in ((-2.62, 1.45, -.36, '_a'), (-.92, 1.45, -.36, '_a.001')):
            t = asset('pachira_aquatica_01', (0, 0, 0), x, 1, nm, 2); big(t, 1.15); t.location = (x, y - .05, .30); t.parent = g; slab('pot', (x - .16, y - .21, .13), (x + .16, y + .11, .46), self.black, .012, g)

    def lamps(self):
        self.fix, self.lit = [], []; em = self.em = mat('emw', '#ffd9a0', .5); b = em.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .62, .28, 1); self.emk = b.inputs['Emission Strength']
        def wall_(x, z, y):
            self.fix.append(slab('wl', (x - .045, y - .09, z - .10), (x + .045, y, z + .10), self.black, .005))
            for s in (-1, 1): self.fix.append(slab('we', (x - .03, y - .075, z + s * .101 - .001), (x + .03, y - .015, z + s * .101 + .001), em, 0)); q = self.lamp((x, y - .06, z + s * .12), (x, y - .035, z + s * 2), 0, .05); q.data.spread = math.radians(75); self.lit.append((q, 9))
        for x in (-2.85, -.62, .02, 2.95): wall_(x, 1.95, -.07)
        for x in (-.05, 2.90): wall_(x, 4.95, -.026)
        for x in (-1.6, 1.6): q = self.lamp((x, -.10, TOP + .40), (x, -.02, TOP - 1.4), 0, 1); q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = 3.1, .03; self.lit.append((q, 42))
        q = self.lamp((-1.7, -.55, F1), (-1.7, -.5, 0), 0, .25); self.lit.append((q, 26)); self.fix.append(slab('dl', (-1.76, -.61, F1 - .004), (-1.64, -.49, F1 + .001), em, 0))
        for x in (.6, 1.7, 2.8, -3.3): q = self.lamp((x, -.86, .14), (x, -.05, 1.3), 0, .05); self.lit.append((q, 5)); self.fix.append(slab('sp', (x - .03, -.89, .09), (x + .03, -.83, .15), self.black, .004))

    def state(self, dash=0, dots=0, belts=0, plas=0, grout=0, stone=0, trim=0, paint=0, alu=0, scaff=0, garden=0, led=0, night=0, fix=0, room=0):
        for n, v in (('dash', dash), ('plas', plas), ('paint', paint)): self.k[n].default_value = v; show(self.sk[n], v > 0)
        seq(self.dots, dots if plas < 1 else 0); seq(self.belts, belts if plas < 1 else 0)
        show(self.grout, grout > 0); self.gk[1].default_value = grout
        for o in self.st:
            t = (stone * 1.12 - o['p']) / .12; o.hide_render = t <= 0
            if t > 0: q = 1 - ease(min(1, t)); a = Vector(o['at']); o.location = a + Vector((0, -.75 * q, .18 * q)); o.rotation_euler.x = -.5 * q
        n = len(self.tr)
        for i, (g, d) in enumerate(self.tr): t = trim * 1.3 - i / n; show(tree(g), t > 0); g.location = d * (1 - ease(min(1, max(0, t / .3))))
        n = len(self.win)
        for i, (g, d) in enumerate(self.win): t = alu * 1.45 - i / n; show(tree(g), t > 0); g.location = d * (1 - ease(min(1, max(0, t / .45))))
        show(self.cur, alu >= 1); show(self.lining, alu > 0); show(tree(self.sc), scaff > 0); show(tree(self.roller), False); show(tree(self.gd), garden > 0); show(self.fix, fix > 0); show(tree(self.stuff), garden <= 0)
        for o, i in self.stones: o.hide_render = garden > 0 and abs(o.location.x) < 5
        h = self.front if garden else self.flat + self.pile; lift(self.soil, self.gx, self.gy, h * (1 - self.rim) - .102 * self.rim)
        for q, e in self.lit: q.data.energy = e * led
        self.emk.default_value = 14 * led
        for q in self.inner: q.data.energy = 60 * room
        self.night(night)


def sweep_sheet(x0, x1, z0, z1, y, m):
    """A hanging curtain with soft folds."""
    n = 60; v = [(x0 + (x1 - x0) * i / n, y + .035 * math.sin(i * .95) + .012 * math.sin(i * 2.3), z) for z in (z0, z1) for i in range(n + 1)]
    return mesh('curtain', v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], m, None, True)


FULL = dict(dash=1, plas=1)
DONE = dict(dash=1, plas=1, grout=1, stone=1, trim=1, paint=1, alu=1)

def s_hook(s, u, n):
    p = u / n * 7.6
    if p < 1: s.state(dash=p)
    elif p < 2: s.state(dash=1, plas=p - 1)
    elif p < 3: s.state(**FULL, grout=1, stone=p - 2)
    elif p < 4: s.state(**FULL, grout=1, stone=1, trim=p - 3)
    elif p < 5: s.state(**FULL, grout=1, stone=1, trim=1, paint=p - 4)
    elif p < 6: s.state(**{**DONE, 'alu': p - 5})
    else: q = inout((p - 6) / 1.0); s.state(**DONE, garden=1, fix=1, night=q, led=q, room=q)
    k = u / n; s.look(mixv((-2.2, -8.6, 1.5), (-1.3, -8.9, 1.55), k) + s.hand(u, .010), mixv((0, 0, 3.35), (0, 0, 3.40), k), 21, None, 11)

def s_dash(s, u, n):
    s.state(dash=min(1, .10 + u / (n - .5)), scaff=1); k = inout(u / n)
    s.look(mixv((-1.55, -3.5, 1.5), (-1.1, -3.9, 2.0), k) + s.hand(u, .008), mixv((1.2, 0, 4.7), (1.1, 0, 3.0), k), 23, None, 8)

def s_plas(s, u, n):
    s.state(dash=1, dots=u / .9, belts=(u - .8) / 1.1, plas=min(1, max(0, (u - 1.8) / (n - 2.2)))); k = inout(u / n)
    s.look(mixv((-.9, -2.1, 1.45), (-1.5, -4.3, 1.8), k) + s.hand(u, .008), mixv((1.0, 0, 1.75), (.55, 0, 2.7), k), 24, None, 8)

def s_stone(s, u, n):
    s.state(**FULL, grout=min(1, .1 + u / (n * .72)), stone=min(1, .05 + u / (n - .5))); k = inout(u / n)
    s.look(mixv((-.75, -2.0, 1.0), (-1.35, -3.6, 1.55), k) + s.hand(u, .007), mixv((.75, 0, .75), (.35, 0, 1.75), k), 25, None, 7)

def s_trim(s, u, n):
    s.state(**FULL, grout=1, stone=1, trim=min(1, .04 + u / (n - .5))); k = inout(u / n)
    s.look(mixv((-1.6, -4.7, 2.2), (-.7, -4.9, 2.7), k) + s.hand(u, .008), mixv((.55, 0, 4.7), (.75, 0, 4.2), k), 24, None, 8)

def s_paint(s, u, n):
    q = min(1, .08 + u / (n - .4)); s.state(**{**DONE, 'alu': 0, 'paint': q}); k = inout(u / n); show(tree(s.roller), q < 1)
    z = TOP + .7 - (1.4 * q - .2) * (TOP + .7 - F1 - .2); s.roller.location = (2.0 + .75 * math.sin(u * 1.4), -.062, min(TOP + .35, z + .16 + .13 * math.sin(u * 7)))
    s.look(mixv((.15, -3.1, 3.6), (-.35, -3.9, 3.2), k) + s.hand(u, .008), mixv((1.6, 0, 5.75), (1.25, 0, 4.85), k), 24, None, 7)

def s_alu(s, u, n):
    s.state(**{**DONE, 'alu': min(1, .06 + u / (n - .6))}); k = inout(u / n)
    s.look(mixv((-2.9, -5.2, 1.7), (-1.9, -5.9, 1.9), k) + s.hand(u, .008), mixv((-.05, 0, 3.0), (-.05, 0, 3.15), k), 21, None, 8)

def s_light(s, u, n):
    q = inout((u - .3) / 1.5); s.state(**DONE, garden=1, fix=1, night=q); k = inout(u / n)
    for i, (l, e) in enumerate(s.lit): l.data.energy = e * inout((u - 1.0 - i * .07) / .25)
    s.emk.default_value = 14 * inout((u - 1.0) / .8); s.look(mixv((-.75, -2.9, 1.15), (-.35, -4.1, 1.45), k) + s.hand(u, .007), mixv((.95, 0, 1.75), (.8, 0, 2.7), k), 23, None, 6)
    for l in s.inner: l.data.energy = 60 * inout((u - 2.2) / .5)

def s_end(s, u, n):
    s.state(**DONE, garden=1, fix=1, led=1, night=1, room=1); k = inout(u / n); s.look(mixv((.9, -6.3, 1.25), (-.7, -8.7, 1.5), k) + s.hand(u, .008), mixv((-.2, 0, 2.7), (0, 0, 3.35), k), 21, None, 8)

SHOTS = {'hook': (3.6, '', s_hook), 'dash': (3.4, '', s_dash), 'plas': (4.8, '', s_plas), 'stone': (4.6, '', s_stone), 'trim': (3.8, '', s_trim), 'paint': (3.8, '', s_paint), 'alu': (4.0, '', s_alu), 'light': (3.8, '', s_light), 'end': (5.0, '', s_end)}

if __name__ == '__main__': main('facade', SHOTS, lambda k: Facade())
