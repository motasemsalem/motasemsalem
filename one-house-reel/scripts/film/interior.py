"""What the January indoor films share: a brick room open towards the camera, its services, coats, floor, window, and things that arrive one by one.
A film subclasses Inside, adds groups with add(), and describes a moment with put(name=0..1, ...)."""
from plot import *
from bath import marble
from facade import tiles_of, sweep_sheet
from villa import pane

F = .04                                         # finished floor


class Inside(Plot):
    def __init__(self, w=1.9, y0=-2.6, y1=2.6, h=2.9, win=(-.5, .7, 1.15, 2.25), beams=(), paint=('#ece5d8', '#e8e0d2', '#f0eade'), rubble=16, seed=3):
        super().__init__(yard=False); self.W, self.Y0, self.Y1, self.H, self.WIN = w, y0, y1, h, win; r = self.r = random.Random(seed); self.k, self.sk, self.grp, self.lit = {}, {}, {}, []
        rough = bumpy(boxmap('screed', 'concrete_floor_02', 1.6, 1.45, .3), 45, .6, .006); c = self.conc; holes = [win] if win else []
        slab('fl', (-w - .3, y0 - .3, -.2), (w + .3, y1 + 1.6, 0), rough, 0); slab('so', (-w - .3, y0 - .3, h), (w + .3, y1 + .3, h + .2), c, 0)
        for y in beams: slab('bm', (-w, y - .13, h - .16), (w, y + .13, h + .01), c, .006)
        self.wall('y', y0, y1, -w - BD / 2, 0, h, (), 4); self.wall('y', y0, y1, w + BD / 2, 0, h, (), 5); self.wall('x', -w, w, y1 + BD / 2, 0, h, holes, 6)
        for x in (-w - BD, w): slab('cn', (x, y1, 0), (x + BD, y1 + BD, h), self.brk, 0)
        if win: slab('li', (win[0] - .15, y1 - .003, win[3]), (win[1] + .15, y1 + .125, win[3] + .14), c, .005)
        self.junk = [copy(r.choice(self.proto), (r.uniform(-w + .4, w - .4), r.uniform(y0 + 1.8, y1 - .3), .035), (r.choice((0, math.pi / 2)), 0, r.random() * 6)) for _ in range(rubble)]
        self.coats(paint); em = self.em = mat('led', '#ffe2b8', .5); q = em.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .60, .27, 1); self.emk = q.inputs['Emission Strength']
        self.fill = light('fill', 'AREA', (0, y0 + .1, h * .65), (0, y1, 1.2), 0, 2.4, '#f6f3ff'); self.fill.visible_glossy = False; self.port = light('port', 'AREA', ((win[0] + win[1]) / 2 if win else 0, y1 + .5, 1.6), (0, y0, .8), 0, 1.6, '#dbe7ff')
        self.dayw = 1.; self.build()

    # ---- services: lines chased into the wall -------------------------------------------------
    def line(self, pts, rad, m, name='pipes'):
        """A pipe through pts, lying in a mortared chase; its pieces join group `name` in order."""
        G = self.grp.setdefault(name, []); P = [Vector(p) for p in pts]; w, y1 = self.W, self.Y1
        for a, z in zip(P, P[1:]):
            n = max(1, int((z - a).length / .2))
            for i in range(n):
                p, q = a.lerp(z, i / n), a.lerp(z, (i + 1) / n + .004); g = empty('run'); e = rad + .035
                lo = [min(p[j], q[j]) - (e if abs(p[j] - q[j]) < .05 else 0) for j in range(3)]; hi = [max(p[j], q[j]) + (e if abs(p[j] - q[j]) < .05 else 0) for j in range(3)]
                if abs(p.x) > w - .05 and abs(q.x) > w - .05: s = -1 if p.x < 0 else 1; lo[0], hi[0] = sorted((s * (w - .006), s * (w + .001)))
                elif p.y > y1 - .05 and q.y > y1 - .05: lo[1], hi[1] = y1 - .006, y1 + .001
                else: lo = None
                if lo: slab('gr', lo, hi, self.mortar, 0, g)
                sweep('pi', [p, q], rad, m, sides=12, parent=g); G.append(g)

    def back(self, x, z): return (x, self.Y1 - .008, z)
    def side(self, s, y, z): return (s * (self.W - .008), y, z)

    def socket(self, s, u, z, name='pipes'):
        """A switch box: on a side wall (s = -1, 1; u is y) or the back wall (s = 0; u is x)."""
        b, i = mat('box', '#1f5fa8', .5), mat('boxin', '#0c2747', .7); g = empty('bx')
        if s: x = s * self.W; slab('b', (min(x, x - s * .012), u - .045, z - .045), (max(x, x - s * .012), u + .045, z + .045), b, .004, g); slab('bi', (min(x - s * .012, x - s * .013), u - .036, z - .036), (max(x - s * .012, x - s * .013), u + .036, z + .036), i, 0, g)
        else: y = self.Y1; slab('b', (u - .045, y - .012, z - .045), (u + .045, y, z + .045), b, .004, g); slab('bi', (u - .036, y - .013, z - .036), (u + .036, y - .012, z + .036), i, 0, g)
        self.grp.setdefault(name, []).append(g)

    def drop_(self, s, u, z, name='pipes'):
        """An electrical conduit from the ceiling down to a socket."""
        o = bumpy(mat('cond', '#d9701c', .45), 40, .1); p = self.side(s, u, self.H - .02) if s else self.back(u, self.H - .02); q = self.side(s, u, z + .04) if s else self.back(u, z + .04); self.line([p, q], .014, o, name); self.socket(s, u, z, name)

    # ---- coats --------------------------------------------------------------------------------
    def coats(self, col):
        w, y0, y1, h, win = self.W, self.Y0, self.Y1, self.H, self.WIN; pl = self.plas; pa = bumpy(speckled('wp', *col, 2, .8, 0, .5, .002), 240, .3, .0008); self.dots, self.belts = [], []
        for s in (-1, 1):
            for y in np.arange(y0 + .5, y1, .95):
                for z in np.arange(.3, h, .8): self.dots.append(ball('d', .05, (s * w, y, z), pl, None, (.4, 1, 1), 18))
                a, b = sorted((s * (w + .001), s * (w - .021))); self.belts.append(slab('be', (a, y - .05, .05), (b, y + .05, h - .02), pl, .004))
        self.dots.sort(key=lambda o: o.location.y); self.pocket = []
        for name, m, d in (('plas', pl, .023), ('paint', pa, .0245)):
            q, k = coating(name, 2, h + .3, -.1, m, None, 2. if name == 'plas' else 4, wet=4); self.k[name] = k
            ob = [slab(name, (-w - .001, y0, 0), (-w + d, y1, h), q, 0), slab(name, (w - d, y0, 0), (w + .001, y1, h), q, 0)] + [slab(name, (a, y1 - d, c), (b, y1 + .001, e), q, 0) for a, b, c, e in tiles_of(-w, w, 0, h, [win] if win else [])]
            if win:
                t = .014 + (.0015 if name == 'paint' else 0)
                for lo, hi in (((win[0], y1 - d, win[2]), (win[0] + t, y1 + .13, win[3])), ((win[1] - t, y1 - d, win[2]), (win[1], y1 + .13, win[3])), ((win[0], y1 - d, win[3] - t), (win[1], y1 + .13, win[3])), ((win[0], y1 - d, win[2]), (win[1], y1 + .13, win[2] + t))): ob.append(slab(name, lo, hi, q, 0))
            self.sk[name] = ob

    # ---- floor, ceiling, window ---------------------------------------------------------------
    def tiles(self, m, s=.6, clip=False, joint='#b9b1a3'):
        """Large tiles on a mortar bed, laid from the back towards the camera."""
        w, y0, y1 = self.W, self.Y0, self.Y1; mo = bumpy(speckled('bedm', '#85817a', '#74706a', '#97938b', 20, .95, .05, .8, .005), 30, 1, .01); nx = math.ceil(2 * w / s); ox = (nx * s - 2 * w) / 2; self.tl = []
        for k in range(math.ceil((y1 - y0) / s)):
            for i in range(nx):
                a, b = max(-w, -w - ox + i * s), min(w, -w - ox + (i + 1) * s); q1 = y1 - k * s; q0 = max(y0, q1 - s)
                self.tl.append([slab('ti', (a + .001, q0 + .001, F - .010), (b - .001, q1 - .001, F), m, .0008), slab('mb', (a, q0, 0), (b, q1, F - .0105), mo, 0)])
        self.grout = slab('gt', (-w, y0, F - .0104), (w, y1, F - .0008), mat('gj', joint, .9), 0)

    def lid(self, z=None, spots=(), e=12):
        """A flat gypsum ceiling with recessed lamps."""
        z = z or self.H - .16; wh = bumpy(mat('gyp', '#f3efe8', .75), 200, .2, .0006); self.zc = z
        for y0 in np.arange(self.Y0 - .2, self.Y1, .9): self.add('lid', slab('gb', (-self.W, y0, z), (self.W, min(self.Y1, y0 + .9), z + .0125), wh, 0), (0, 0, -.7))
        for x, y in spots:
            o = lathe('sp', [(.028, z - .003), (.045, z - .003), (.045, z + .004), (.028, z + .004)], self.black, None, 24); o.location = (x, y, 0); q = lathe('se', [(.001, z - .001), (.028, z - .001)], self.em, None, 24); q.location = (x, y, 0); self.add('spot', o); self.add('spot', q)
            l = self.lamp((x, y, z - .01), (x, y, 0), 0, .05); l.data.spread = math.radians(85); self.lit.append((l, e))

    def window(self, n=2, name='alu', col='#1d2023'):
        x0, x1, z0, z1 = self.WIN; fr, gl = mat('aluf', col, .35, .5), pane(); g = empty('win'); a, b, c, d = x0 + .015, x1 - .015, z0 + .015, z1 - .015; y = self.Y1 + .03
        for lo, hi in (((a, y, c), (a + .05, y + .08, d)), ((b - .05, y, c), (b, y + .08, d)), ((a + .049, y + .001, c), (b - .049, y + .079, c + .05)), ((a + .049, y + .001, d - .05), (b - .049, y + .079, d))): slab('al', lo, hi, fr, .003, g)
        for i in range(n):
            p, q = a + .05 + (b - a - .1) * i / n, a + .05 + (b - a - .1) * (i + 1) / n; t = y + (.015 if i % 2 else .045)
            for lo, hi in (((p, t, c + .05), (p + .04, t + .025, d - .05)), ((q - .04, t, c + .05), (q, t + .025, d - .05)), ((p + .039, t + .001, c + .05), (q - .039, t + .024, c + .10)), ((p + .039, t + .001, d - .10), (q - .039, t + .024, d - .05))): slab('as', lo, hi, fr, .002, g)
            slab('ag', (p + .03, t + .009, c + .08), (q - .03, t + .015, d - .08), gl, 0, g)
        self.add(name, g, (0, 1.2, 0)); return g

    def strip(self, a, b, to, e, name='spot'):
        """A hidden light strip from a to b, shining towards `to`."""
        a, b = Vector(a), Vector(b); c = (a + b) / 2; q = self.lamp(tuple(c), to, 0, .05); d = b - a; q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = max(.03, abs(d.x)), max(.03, abs(d.y), abs(d.z)); self.lit.append((q, e))
        lo = [min(a[j], b[j]) - .004 for j in range(3)]; hi = [max(a[j], b[j]) + .004 for j in range(3)]; self.add(name, slab('ls', lo, hi, self.em, 0)); return q

    # ---- moments ------------------------------------------------------------------------------
    def add(self, name, o, off=(0, 0, 0)):
        o['off'] = off; self.grp.setdefault(name, []).append(o); return o

    def fly(self, name, p, sp=.3):
        items = self.grp.get(name, []); n = len(items)
        for i, o in enumerate(items):
            t = (p * (1 + sp) - i / n) / sp; show(tree(o), t > 0); d = o.get('off')
            if d is None: continue
            at = o.get('at') or tuple(o.location); o['at'] = at; o.location = Vector(at) + Vector(d) * (1 - ease(min(1, max(0, t))))

    def put(self, junk=0, dots=0, belts=0, plas=0, paint=0, tile=0, on=0, night=0, **g):
        show(self.junk, junk > 0); seq(self.dots, dots if plas < 1 else 0); seq(self.belts, belts if plas < 1 else 0)
        for n, v in (('plas', plas), ('paint', paint)): self.k[n].default_value = v; show(self.sk[n], v > 0)
        for n in self.grp: self.fly(n, 0 if n == 'pipes' and plas >= 1 else g.get(n, 0))
        if hasattr(self, 'tl'):
            n = len(self.tl)
            for i, q in enumerate(self.tl):
                t = tile * 1.12 - i / n; q[1].hide_render = tile <= 0 or tile * 1.12 - (i - 4) / n <= 0; q[0].hide_render = t <= 0; at = q[0].get('at') or tuple(q[0].location); q[0]['at'] = at; k = 1 - ease(min(1, max(0, t / .10))); q[0].location = Vector(at) + Vector((0, -.2 * k, .45 * k)); q[0].rotation_euler.x = -.3 * k
            self.grout.hide_render = tile < 1
        self.emk.default_value = .3 + 9 * on
        for q, e in self.lit: q.data.energy = e * on * (g.get('spot', 0) > 0)
        self.night(night); self.fill.data.energy = 60 * self.dayw * (1 - night) + 4 * night; self.port.data.energy = 60 * (1 - night) + 1 * night
        self.extra(on, night, g)

    def build(self): pass
    def extra(self, on, night, g): pass

    def pan(self, u, n, c0, c1, a0, a1, lens, focus=None, f=7):
        k = inout(u / n); self.look(mixv(c0, c1, k) + self.hand(u, .006), mixv(a0, a1, k), lens, focus or a1, f)


def phases(s, p, base, steps):
    """A time-lapse: at p (in steps) the finished steps are full and the current one is under way. steps: [(name(s), length)]"""
    k = dict(base); t = 0
    for names, d in steps:
        q = min(1, max(0, (p - t) / d)); t += d
        for m in names.split('+'): k[m] = q
    s.put(**k)
