"""«المطبخ»: from pipes in a brick wall to the first cup of coffee. Usage: see games.py"""
from interior import *

W, Y1, D, PL, TOP = 1.9, 2.6, .60, .10, .90
SINK = (-.16, .36)                               # under the window


class Kitchen(Inside):
    def __init__(self): super().__init__(W, -2.8, Y1, 2.9, (-.55, .75, 1.18, 2.25), paint=('#e9dfce', '#e3d8c5', '#efe7d9'))

    def build(self):
        self.green, self.cream = mat('front', '#4d6357', .42, coat=.12), mat('frontc', '#ece4d5', .42, coat=.1); self.oak = pbr('oak', 'oak_veneer_01', 1.0, rough=.45, value=1.2); self.carc = mat('carc', '#e9e6e0', .5)
        self.brass, self.inox = mat('brass', '#c39a4c', .24, 1), mat('inox', '#b9bcbe', .26, 1); self.st = marble('quartz', '#ece7dd', '#b7a78e', .2, 1.1); self.dk = mat('dk', '#17191b', .35); self.gl = mat('blackg', '#0b0c0e', .08, coat=1)
        red, blue, grey = mat('ppr', '#c8402f', .4), mat('ppb', '#2f6fc0', .4), mat('pvc', '#8d9296', .5)
        self.line([self.side(-1, -2.4, .28), self.side(-1, 2.58, .28)], .016, blue); self.line([self.back(-W + .03, .28), self.back(.02, .28), self.back(.02, .55)], .016, blue); self.line([self.side(-1, -2.4, .40), self.side(-1, 2.58, .40)], .016, red); self.line([self.back(-W + .03, .40), self.back(.18, .40), self.back(.18, .55)], .016, red); self.line([self.back(.10, .48), self.back(.10, .02)], .026, grey)
        self.drop_(0, -.95, 1.15); self.drop_(0, 1.05, 1.15); self.drop_(1, 1.3, 1.15); self.drop_(1, .3, 1.15); self.drop_(-1, 1.9, 1.5)
        self.tiles(marble('porc', '#cfc6b6', '#b9ad9a', .2, 1.7), .6); self.window(2); self.lid(2.70, ((-1.0, .9), (.2, .9), (1.2, .9), (-1.0, -.6), (.6, -.6)), 13)
        self.splash(); self.runs(); self.island(); self.kit()

    def splash(self):
        t = mat('zell', '#e9e3d4', .14, coat=.7); gt = mat('sg', '#b9ad9b', .9); r = random.Random(5); q = .098; y = Y1 - .0245; x = W - .0245
        self.gr = [slab('gr', (a, y - .003, c), (b, y, e), gt, 0) for a, b, c, e in tiles_of(-1.15, W, F + TOP, 1.543, [self.WIN])] + [slab('gr', (x - .003, .1, F + TOP), (x, Y1, 1.543), gt, 0)]
        for j in range(6):
            z = F + TOP + .004 + j * .1
            for i in range(30):
                a = 1.87 - .1 - i * .1
                if a < -1.16 or a + q > self.WIN[0] - .02 and a < self.WIN[1] + .02 and z + q > self.WIN[2] - .01: continue
                o = slab('zt', (0, 0, 0), (q, .009, q), t, .002); o.location, o.rotation_euler = (a, y - .010, z), (r.gauss(0, .006), 0, r.gauss(0, .006)); self.add('splash', o, (0, -.35, 0))
            for i in range(24): o = slab('zt', (0, 0, 0), (.009, q, q), t, .002); o.location, o.rotation_euler = (x - .010, Y1 - .14 - i * .1, z), (0, r.gauss(0, .006), r.gauss(0, .006)); self.add('splash', o, (-.35, 0, 0))

    def pull(self, a, b, g):
        """A slim brass bar from a to b (x, z) on a front."""
        slab('bar', (min(a[0], b[0]) - .005, -.052, min(a[1], b[1]) - .005), (max(a[0], b[0]) + .005, -.042, max(a[1], b[1]) + .005), self.brass, .002, g)
        for t in (.1, .9): x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; slab('leg', (x - .004, -.044, z - .004), (x + .004, -.018, z + .004), self.brass, 0, g)

    def box(self, P, x0, x1, z0, z1, d, m, n=1, kind='door', name='base', off=(0, -.8, 0), kick=True):
        """A carcass (group `name`) and its fronts (group `door`), in the run's own axes: front at y=0."""
        g = empty('cab', P); self.add(name, g, off)
        for lo, hi in (((x0, 0, z0), (x0 + .016, d, z1)), ((x1 - .016, 0, z0), (x1, d, z1)), ((x0, 0, z0), (x1, d, z0 + .016)), ((x0, d - .01, z0), (x1, d, z1)), ((x0, 0, z1 - .016), (x1, d if kind != 'sink' else .06, z1))): slab('cc', lo, hi, self.carc, .001, g)
        if kick: slab('ki', (x0, .05, F), (x1, .065, z0), self.dk, 0, g)
        else: slab('sh', (x0 + .016, .02, (z0 + z1) / 2), (x1 - .016, d, (z0 + z1) / 2 + .016), self.carc, 0, g)
        for i in range(n):
            h = empty('fr', P)
            if kind == 'drawer':
                a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; slab('fr', (x0 + .0015, -.02, a + .0015), (x1 - .0015, 0, b - .0015), m, .002, h); c = (x0 + x1) / 2; L = min(.16, (x1 - x0) * .3); self.pull((c - L, b - .05), (c + L, b - .05), h)
            else:
                a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n; slab('fr', (a + .0015, -.02, z0 + .0015), (b - .0015, 0, z1 - .0015), m, .002, h); e = b - .045 if (n == 1 or i % 2 == 0) else a + .045
                self.pull((e, z1 - .30), (e, z1 - .08), h) if kick else self.pull((e, z0 + .06), (e, z0 + .22), h)
            self.add('door', h, (0, -.5, 0))

    def runs(self):
        b, r = self.B, self.R = empty('back', None, (0, Y1 - .025 - D, 0)), empty('right', None, (W - .025 - D, Y1 - .025 - D, 0)); r.rotation_euler = (0, 0, -math.pi / 2); z0, z1 = F + PL, F + TOP - .03; X = W - .025 - D
        self.box(b, -1.14, -.60, z0, z1, D, self.green, 3, 'drawer'); self.box(b, -.60, .72, z0, z1, D, self.green, 2, 'sink'); self.box(b, .72, X - .05, z0, z1, D, self.green, 3, 'drawer')
        fl = empty('fil', b); slab('f1', (X - .05, -.018, z0), (X + .02, .03, z1), self.green, 0, fl); self.add('base', fl, (0, -.8, 0))
        self.box(r, .05, .50, z0, z1, D, self.green, 3, 'drawer'); self.box(r, 1.12, 1.72, z0, z1, D, self.green, 1, 'door')
        o = empty('ovb', r); self.add('base', o, (0, -.8, 0)); slab('oc', (.50, .02, z0), (1.12, D, z1), self.dk, 0, o); slab('ok', (.50, .05, F), (1.12, .065, z0), self.dk, 0, o)
        en = empty('end', r); slab('ep', (1.72, -.02, F), (1.738, D, z1), self.green, .001, en); self.add('base', en, (0, -.8, 0))
        t = self.st; a0, a1 = SINK; tp = empty('t1', b); y0, y1 = .10, .48
        for lo, hi in (((-1.14, -.03, z1), (a0, D, z1 + .03)), ((a1, -.03, z1), (W - .026, D, z1 + .03)), ((a0, -.03, z1), (a1, y0, z1 + .03)), ((a0, y1, z1), (a1, D, z1 + .03))): slab('wt', lo, hi, t, .0006, tp)
        self.add('top', tp, (0, -.9, .25)); t2 = empty('t2', r); slab('wt', (-.0005 + .0305, -.03, z1), (1.745, D, z1 + .03), t, .0006, t2); self.add('top', t2, (0, -.9, .25))
        s = empty('sk', b); self.add('top', s, (0, 0, .5)); zz = z1 + .012
        for lo, hi in (((a0, y0, zz - .19), (a1, y1, zz - .18)), ((a0 - .005, y0 - .005, zz - .19), (a0, y1 + .005, zz)), ((a1, y0 - .005, zz - .19), (a1 + .005, y1 + .005, zz)), ((a0, y0 - .005, zz - .19), (a1, y0, zz)), ((a0, y1, zz - .19), (a1, y1 + .005, zz))): slab('sb', lo, hi, self.inox, .001, s)
        p = empty('tap', b); T = z1 + .03; lathe('tb', [(.001, T), (.024, T), (.024, T + .01), (.013, T + .014), (.013, T + .2), (.001, T + .2)], self.brass, p, 30).location = (.10, .54, 0); sweep('tn', arc([(.10, .54, T + .18), (.10, .54, T + .36), (.10, .33, T + .40), (.10, .33, T + .27)], .07, 8), .010, self.brass, sides=14, parent=p); self.add('top', p, (0, 0, .4))
        u0, u1 = 1.56, 2.36; self.box(b, -1.14, -.62, u0, u1, .34, self.cream, 1, 'door', 'up', (0, -.7, 0), False); q = self.R2 = empty('ru', None, (W - .025 - .34, Y1 - .025, 0)); q.rotation_euler = r.rotation_euler; b.location  # uppers stand against the wall, so they are moved back
        for o in self.grp['up'] + self.grp['door'][-1:]: o.location.y = D - .34
        self.box(b, .82, W - .37, u0, u1, .34, self.cream, 1, 'door', 'up', (0, -.7, 0), False)
        for o in self.grp['up'][-1:] + self.grp['door'][-1:]: o.location.y = D - .34
        self.box(q, .36, 1.08, u0, u1, .34, self.cream, 2, 'door', 'up', (0, -.7, 0), False); self.box(q, 1.74, 2.34, u0, u1, .34, self.cream, 1, 'door', 'up', (0, -.7, 0), False)
        self.strip((-1.1, Y1 - .20, u0 - .008), (-.66, Y1 - .20, u0 - .008), (-.9, Y1 - .15, 0), 4); self.strip((.86, Y1 - .20, u0 - .008), (1.5, Y1 - .20, u0 - .008), (1.2, Y1 - .15, 0), 5); self.strip((W - .22, 2.2, u0 - .008), (W - .22, 1.55, u0 - .008), (W - .18, 1.9, 0), 5)

    def island(self):
        x0, x1, y0, y1, z1 = -1.05, .45, .05, .72, F + TOP - .03; g = empty('isl'); self.add('base', g, (0, -1.6, 0)); wd = pbr('slat', 'walnut_veneer', 1.2, value=1.2, sat=1.1, rough=.5)
        slab('ib', (x0 + .04, y0 + .22, F + .06), (x1 - .04, y1 - .02, z1), self.green, .001, g); slab('ik', (x0 + .06, y0 + .26, F), (x1 - .06, y1 - .07, F + .06), self.dk, 0, g)
        for i in range(34): x = x0 + .042 + i * .0422; h = slab('is', (x, y0 + .195, F + .06), (x + .024, y0 + .22, z1), wd, .002); self.add('door', h, (0, -.7, 0))
        t = empty('it'); slab('wt', (x0, y0, z1), (x1, y1, z1 + .03), self.st, .0008, t); slab('wt', (x0, y0, F), (x0 + .03, y1, z1), self.st, .0008, t); slab('wt', (x1 - .03, y0, F), (x1, y1, z1), self.st, .0008, t); self.add('top', t, (0, 0, .9))
        for x in (-.68, .08):
            s = empty('stool', None, (x, y0 - .16, 0)); R.cushion((.40, .38, .06), (0, 0, F + .68), pbr('tan', 'poly_wool_herringbone', .4, '#e0b98a', value=1.4), s, .01, .03); slab('sr', (-.17, -.17, F + .625), (.17, .17, F + .65), self.dk, .01, s)
            for a in (-1, 1):
                for b in (-1, 1): sweep('sl', [(a * .15, b * .15, F + .63), (a * .19, b * .19, F)], .010, self.dk, sides=10, parent=s)
                sweep('sf', [(-.18, a * .18, F + .24), (.18, a * .18, F + .24)], .007, self.brass, sides=8, parent=s)
            self.add('kit', s, (0, 0, .8)); q = empty('pend', None, (x, y0 + .34, 0)); sweep('pc', [(0, 0, 2.70), (0, 0, 1.98)], .004, self.dk, sides=6, parent=q); lathe('ps', [(.02, 1.99), (.05, 1.97), (.135, 1.80), (.130, 1.80), (.046, 1.96), (.001, 1.975)], self.brass, q, 40); lathe('pl', [(.001, 1.815), (.10, 1.815)], self.em, q, 30); self.add('kit', q, (0, 0, .9)); self.lit.append((self.lamp((x, y0 + .34, 1.79), (x, y0 + .34, 0), 0, .2), 11))

    def kit(self):
        b, r, a = self.B, self.R, lambda o, d: self.add('kit', o, d); z1 = F + TOP; g = empty('fridge')
        slab('fb', (-1.86, Y1 - .66, F), (-1.16, Y1 - .03, 1.98), self.dk, .006, g)
        for z, h in ((F + .03, .72), (.77, 1.975)): slab('fd', (-1.858, Y1 - .725, z), (-1.162, Y1 - .662, h), self.inox, .010, g)
        for z, h in ((.45, .68), (.85, 1.45)): slab('fh', (-1.225, Y1 - .775, z), (-1.205, Y1 - .755, h), self.inox, .005, g); [slab('fl', (-1.222, Y1 - .76, w), (-1.208, Y1 - .72, w + .02), self.inox, 0, g) for w in (z + .02, h - .04)]
        a(g, (0, -1.3, 0)); o = empty('oven', r); slab('of', (.503, -.022, F + PL + .16), (1.117, .02, z1 - .035), self.gl, .004, o); slab('oh', (.57, -.062, z1 - .175), (1.05, -.048, z1 - .160), self.brass, .003, o); [slab('ol', (x - .006, -.05, z1 - .173), (x + .006, -.02, z1 - .162), self.brass, 0, o) for x in (.60, 1.02)]; slab('od', (.503, -.02, F + PL + .002), (1.117, 0, F + PL + .157), self.green, .002, o)
        for i in range(5): k = lathe('kn', [(.001, 0), (.015, 0), (.015, .016), (.001, .019)], self.brass, o, 20); k.location, k.rotation_euler = (.63 + i * .09, -.022, z1 - .085), (math.pi / 2, 0, 0)
        a(o, (0, -.9, 0)); h = empty('hob', r); slab('hb', (.52, .06, z1), (1.10, .52, z1 + .006), self.gl, .003, h); iron = mat('iron', '#141414', .55, .4)
        for x, y, q in ((.66, .17, .04), (.66, .41, .05), (.95, .17, .05), (.95, .41, .04)):
            lathe('bn', [(.001, z1 + .006), (q, z1 + .006), (q, z1 + .018), (.001, z1 + .024)], iron, h, 28).location = (x, y, 0)
            for i in range(4): c = slab('pg', (.02, -.004, z1 + .030), (.11, .004, z1 + .04), iron, 0, h); c.location, c.rotation_euler = (x, y, 0), (0, 0, i * math.pi / 2)
        a(h, (0, 0, .5)); q = empty('hood', r); slab('h1', (.50, .10, 1.62), (1.12, D, 1.67), self.inox, .004, q); slab('h2', (.67, .30, 1.67), (.95, D, 2.70), self.inox, .003, q); a(q, (0, 0, .7))
        l = self.lamp((W - .4, Y1 - .025 - D - .81, 1.61), (W - .4, Y1 - .025 - D - .81, 0), 0, .2); self.lit.append((l, 5))
        m = empty('cof', r); x, y = 1.42, .30; slab('m1', (x - .12, y - .02, z1), (x + .12, y + .22, z1 + .36), self.dk, .012, m); slab('m2', (x - .12, y - .20, z1 + .26), (x + .12, y, z1 + .36), self.dk, .012, m); slab('m3', (x - .12, y - .20, z1), (x + .12, y, z1 + .03), self.dk, .006, m); slab('m4', (x - .11, y - .19, z1 + .03), (x + .11, y - .02, z1 + .034), self.inox, 0, m); lathe('m5', [(.001, z1 + .205), (.022, z1 + .205), (.028, z1 + .26), (.001, z1 + .26)], self.inox, m, 24).location = (x, y - .11, 0); slab('m6', (x - .10, y - .203, z1 + .29), (x + .10, y - .199, z1 + .335), self.inox, 0, m)
        wh, cf = mat('cupw', '#f4efe6', .2, coat=.6), mat('cof', '#2a1308', .2); lathe('cu', [(.001, z1 + .035), (.022, z1 + .035), (.034, z1 + .060), (.037, z1 + .090), (.034, z1 + .090), (.030, z1 + .062), (.001, z1 + .042)], wh, m, 36).location = (x, y - .11, 0); lathe('cv', [(.001, z1 + .081), (.0335, z1 + .081)], cf, m, 30).location = (x, y - .11, 0)
        em = mat('mled', '#d8f0ff', .4, emit=6); slab('m7', (x + .06, y - .2045, z1 + .305), (x + .08, y - .2035, z1 + .320), em, 0, m); a(m, (0, 0, .5))
        v = asset('ceramic_vase_03', (.98, Y1 - .25, z1), .3, .7); a(v, (0, 0, .5)); t = plant(1.2); big(t, .34); t.location = (-.42, Y1 - .16, z1 + .10); p = empty('pp'); lathe('po', [(.001, z1), (.05, z1), (.062, z1 + .11), (.055, z1 + .11), (.001, z1 + .10)], mat('potc', '#b9643c', .7), p, 32).location = (-.42, Y1 - .16, 0); t.parent = p; a(p, (0, 0, .5))
        w = empty('brd'); slab('cb', (-.98, Y1 - .075, z1), (-.70, Y1 - .055, z1 + .40), self.oak, .006, w); a(w, (0, 0, .5)); s = empty('bowl'); lathe('bw', [(.001, z1 + .004), (.05, z1 + .002), (.12, z1 + .06), (.115, z1 + .062), (.05, z1 + .012), (.001, z1 + .012)], self.oak, s, 40).location = (-.82, Y1 - .34, 0)
        for i, (x, y) in enumerate(((0, 0), (.055, .01), (-.045, .035), (.01, -.05), (.0, .02))): ball('or', .036, (-.82 + x, Y1 - .34 + y, z1 + .05 + (.045 if i == 4 else 0)), bumpy(mat('orng', '#e8821e', .45), 200, .3, .001), s, (1, 1, .95), 20)
        a(s, (0, 0, .5))
        rg = R.cushion((1.9, .7, .012), (.05, 1.38, F + .006), pbr('rug', 'poly_wool_herringbone', .7, '#e9c9a0', value=1.5), None, 0, .005); a(rg, (0, 0, .4))

    def extra(self, on, night, g): show(self.gr, g.get('splash', 0) >= 1)


STEPS = [('pipes', 1), ('plas', .8), ('tile+splash', 1), ('paint+alu+lid+spot', .8), ('base', .7), ('top+up', .6), ('door', .7), ('kit', .8)]
def upto(n): return {m: 1 for names, _ in STEPS[:n] for m in names.split('+')}
DONE = upto(8)


def s_hook(s, u, n):
    p = u / n * 7.9; T = 6.4
    if p < T: phases(s, p, dict(junk=p < .6), STEPS)
    else: q = inout((p - 6.6) / .8); s.put(**DONE, on=q, night=q)
    s.pan(u, n, (-.95, -2.6, 1.75), (-.75, -2.4, 1.7), (.2, 1.5, 1.05), (.2, 1.5, 1.03), 22)

def s_pipes(s, u, n): s.put(junk=1, pipes=min(1, .05 + u / (n - .5))); s.pan(u, n, (.9, -.7, 1.35), (.6, -1.3, 1.45), (-1.3, 1.9, .75), (-.4, 2.3, .95), 21)
def s_plas(s, u, n): s.put(pipes=1, dots=u / .7, belts=(u - .5) / .8, plas=min(1, max(0, (u - 1.2) / (n - 1.6)))); s.pan(u, n, (-.5, -1.4, 1.3), (-.8, -1.9, 1.45), (1.0, 1.9, 1.2), (.5, 2, 1.25), 21)
def s_tile(s, u, n): s.put(pipes=1, plas=1, tile=min(1, .1 + u / (n * .55)), splash=min(1, max(0, (u - n * .42) / (n * .48)))); s.pan(u, n, (-1.2, -1.9, 1.5), (-.7, -.4, 1.45), (.3, 1.7, .2), (.9, 2.4, 1.1), 22)
def s_base(s, u, n): s.put(**upto(4), base=min(1, .05 + u / (n - .5))); s.pan(u, n, (-.9, -1.3, 1.5), (-.6, -1.7, 1.45), (.6, 2, .55), (.35, 2, .75), 22)
def s_top(s, u, n): s.put(**upto(5), top=min(1, .05 + u / (n * .72)), up=min(1, max(0, (u - n * .5) / (n * .42)))); s.pan(u, n, (-.35, -.35, 1.65), (-.6, -1.3, 1.6), (.35, 2.1, .9), (.4, 2.1, 1.25), 22)
def s_door(s, u, n): s.put(**upto(6), door=min(1, .04 + u / (n - .5))); s.pan(u, n, (-1.3, -.5, 1.15), (-.8, -1.6, 1.35), (.8, 2, .85), (.4, 2, 1.1), 22)
def s_kit(s, u, n): s.put(**upto(7), kit=min(1, .04 + u / (n - .5))); s.pan(u, n, (.2, -1.5, 1.45), (-.75, -1.5, 1.45), (-.2, 2.1, 1.05), (.5, 1.9, 1.1), 22)
def s_end(s, u, n):
    s.put(**DONE, on=inout((u - .6) / .8), night=inout((u - .1) / 1.4)); s.pan(u, n, (.35, .15, 1.32), (-.7, -2.65, 1.5), (1.55, 1.05, 1.0), (.25, 2, 1.18), 22)


SHOTS = {'hook': (3.6, '', s_hook), 'pipes': (3.8, '', s_pipes), 'plas': (3.6, '', s_plas), 'tile': (4.4, '', s_tile), 'base': (4.0, '', s_base), 'top': (4.0, '', s_top), 'door': (4.0, '', s_door), 'kit': (4.0, '', s_kit), 'end': (5.2, '', s_end)}

if __name__ == '__main__': main('kitchen_build', SHOTS, lambda k: Kitchen())
