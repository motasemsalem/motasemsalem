"""«فتحة في الحيطة بقت شباك»: measured, framed, foamed, plastered, glazed, sealed. Usage: see games.py"""
from interior import *

W, Y0, Y1, H = 1.65, -2.6, 1.7, 2.85
X0, X1, Z0, Z1 = -.95, .95, .78, 2.26          # the opening
FY0, FY1, G, P = Y1 + .035, Y1 + .105, .017, .052   # the frame's depth in the wall, the gap round it, its width


class Window(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, (X0, X1, Z0, Z1), (), paint=('#e6ddce', '#dfd5c4', '#ece4d7'), rubble=10)

    def build(self):
        self.al = mat('aluf', '#1d2023', .35, .5); self.gold = mat('gold2', '#c9a04a', .22, 1); self.yel = mat('yel', '#f3b81b', .4)
        slab('wo', (-W - .3, Y1 + BD, -.2), (X0, Y1 + BD + .01, H), self.plas, 0); slab('wo', (X1, Y1 + BD, -.2), (W + .3, Y1 + BD + .01, H), self.plas, 0)
        self.outside(); self.measure(); self.frame(); self.foam(); self.sill(); self.sash(); self.seal(); self.lid(H - .13, ((-.9, .9), (.9, .9), (0, -.7)), 7); self.tiles(marble('flr', '#ddd3c2', '#b0a28a', .2, 1.4), .8); self.room_()

    def outside(self):
        t = asset('jacaranda_tree', (0, 0, 0), .8, 1); big(t, 4.6); t.location = (2.3, 7.4, 0); r = random.Random(2); lawn = bumpy(boxmap('lawn', 'leafy_grass', 1.4, 1.5, 1, tint='#7fae45'), 40, 1, .03); slab('lw', (-9, 3.2, -.12), (9, 13, -.05), lawn, 0)
        for i in range(16): q = plant(i * 1.7); big(q, r.uniform(.7, 1.2)); q.location = (-4.6 + i * .62, 4.6 + r.uniform(-.5, .6), -.06)

    def measure(self):
        """A tape across the top, the middle and the bottom: a hole in a wall is never quite square."""
        self.tp = []; c = mat('tcase', '#e4572e', .35)
        for i, z in enumerate((Z1 - .10, (Z0 + Z1) / 2, Z0 + .10)): self.tp.append((slab('t', (X0, Y1 + .02, z - .011), (X1, Y1 + .021, z + .011), self.yel, 0), X0, X1)); [slab('tk', (X0 + .05 * k, Y1 + .0193, z - .011), (X0 + .05 * k + .002, Y1 + .0199, z - (.001 if k % 2 else -.006)), self.black, 0, self.tp[-1][0]) for k in range(1, 38)]
        for o, a, b in self.tp:
            for q in o.children: q.location -= o.location
        g = self.case = empty('case'); slab('c', (-.045, -.02, -.035), (.045, .02, .045), c, .012, g); lathe('cl', [(.001, 0), (.028, 0), (.028, .004), (.001, .004)], self.black, g, 30).rotation_euler.x = math.pi / 2; g.children[-1].location.y = -.02

    def frame(self):
        a, b, c, d = X0 + G, X1 - G, Z0 + G, Z1 - G; self.fr = (a, b, c, d); al = self.al
        def bar(lo, hi, off):
            g = empty('fb'); slab('f', lo, hi, al, .003, g); i = 0 if hi[0] - lo[0] > hi[2] - lo[2] else 2
            for k in (.018, .042): lo2, hi2 = list(lo), list(hi); j = 2 - i; m = (lo[j] + hi[j]) / 2; s = 1 if m < (c + d) / 2 and j == 2 or m < 0 and j == 0 else -1; e = hi[j] if s > 0 else lo[j]; lo2[j], hi2[j] = sorted((e, e + s * .012)); lo2[1], hi2[1] = FY0 + k - .003, FY0 + k + .003; slab('t', lo2, hi2, al, .001, g)
            return self.add('frame', g, off)
        bar((a, FY0, c), (b, FY1, c + P), (0, -.5, 0)); bar((a, FY0, c), (a + P, FY1, d), (-.3, -.5, 0)); bar((b - P, FY0, c), (b, FY1, d), (.3, -.5, 0)); bar((a, FY0, d - P), (b, FY1, d), (0, -.5, .3))
        sc = mat('scr', '#c9ccd0', .3, 1)
        for x, z in ((a + P + .0015, c + .3), (a + P + .0015, d - .3), (b - P - .0015, c + .3), (b - P - .0015, d - .3)): o = lathe('sw', [(.001, 0), (.008, 0), (.007, .004), (.001, .004)], sc, None, 16); o.rotation_euler.y = math.pi / 2 * (1 if x < 0 else -1); o.location = (x, FY0 + .03, z); self.add('screw', o, (.15 if x < 0 else -.15, 0, 0))
        for x in (-.4, .4): o = lathe('sw', [(.001, 0), (.008, 0), (.007, .004), (.001, .004)], sc, None, 16); o.location = (x, FY0 + .03, c + P + .0015); self.add('screw', o, (0, 0, .15))
        g = self.lev = empty('lev'); slab('l', (-.40, -.012, 0), (.40, .012, .055), self.yel, .003, g); em = mat('vial', '#b9f04a', .15)
        for x in (-.28, 0, .28): slab('v', (x - .035, -.0135, .016), (x + .035, .0135, .040), em, .004, g); slab('vb', (x - .010, -.0142, .024), (x + .010, .0142, .036), mat('bub', '#f7ffe0', .2), .004, g)
        q = self.dr = empty('dr'); bd = mat('drl', '#2f7fa8', .4); sweep('b', [(0, 0, 0), (0, 0, .17)], .034, bd, sides=24, parent=q); sweep('c', [(0, 0, -.05), (0, 0, 0)], .020, self.black, sides=20, parent=q); sweep('bt', [(0, 0, -.13), (0, 0, -.05)], .0035, sc, sides=10, parent=q); sweep('h', [(0, 0, .13), (0, -.13, .15)], .020, self.black, sides=16, parent=q); slab('ba', (-.035, -.19, .10), (.035, -.125, .20), self.black, .01, q)

    def foam(self):
        fm = bumpy(speckled('foam', '#e6c981', '#dcbc70', '#efd799', 30, .85, 0, .6, .003), 60, .9, .004); r = random.Random(4); a, b, c, d = self.fr; pr = []; self.fm = []
        for i in range(5):
            o = ball('fo', .017, (0, 0, -50), fm, None, (1, 1, 1), 12)
            for v in o.data.vertices: v.co *= 1 + .5 * noise.noise(v.co * 60 + Vector((i * 5, 0, 0)))
            pr.append(o)
        pts = [(x, Z1 - G / 2) for x in np.arange(X0 + .01, X1, .016)] + [(X1 - G / 2, z) for z in np.arange(Z1 - .01, Z0, -.016)] + [(x, Z0 + G / 2) for x in np.arange(X1 - .01, X0, -.016)] + [(X0 + G / 2, z) for z in np.arange(Z0 + .01, Z1, .016)]
        for x, z in pts: o = copy(r.choice(pr), (float(x), FY0 + r.uniform(-.012, .002), float(z)), (r.random() * 6,) * 3); self.fm.append((o, r.uniform(.85, 1.35)))
        self.rv = [slab('rv', lo, hi, self.plas, 0) for lo, hi in (((X0 - .002, Y1 - .020, Z0), (X0 + G + .006, FY0 + .004, Z1)), ((X1 - G - .006, Y1 - .020, Z0), (X1 + .002, FY0 + .004, Z1)), ((X0, Y1 - .020, Z1 - G - .006), (X1, FY0 + .004, Z1 + .002)))]
        self.rvp = mat('rvp', '#e6ddce', .8)
        self.fp = pts; g = self.gun = empty('gun'); lathe('can', [(.001, 0), (.032, 0), (.032, .20), (.015, .225), (.001, .225)], mat('can', '#e8641f', .3, .3), g, 36); sweep('nz', [(0, 0, -.02), (0, 0, -.16)], .004, self.yel, sides=10, parent=g); slab('gr', (-.014, -.09, -.045), (.014, .02, -.005), self.black, .006, g); g.rotation_euler = (1.15, 0, 0)

    def sill(self):
        m = marble('sillm', '#efece6', '#a8997f', .12, 1.6); o = slab('sl', (X0 - .05, Y1 - .055, Z0 - .004), (X1 + .05, FY0 + .004, Z0 + .024), m, .005); self.add('sill', o, (0, -.45, .12)); o = slab('so', (X0 - .02, FY1 - .01, Z0 - .02), (X1 + .02, Y1 + BD + .07, Z0 + .012), m, .004); o.rotation_euler.x = -.05; self.add('sill', o, (0, .4, .1))

    def sash(self):
        a, b, c, d = self.fr; gl = pane(); al = self.al; w = (b - a - 2 * P) / 2 + .035; self.ss = []; rb = mat('rub', '#0d0d0e', .6)
        for s, y in ((-1, FY0 + .024), (1, FY0 + .049)):
            g = empty('ss'); x0 = a + P - .012 if s < 0 else b - P + .012 - w; x1 = x0 + w; z0, z1 = c + P - .010, d - P + .010; t = .045; e = .009
            for lo, hi in (((x0, y - e, z0), (x0 + t, y + e, z1)), ((x1 - t, y - e, z0), (x1, y + e, z1)), ((x0, y - e, z0), (x1, y + e, z0 + t + .012)), ((x0, y - e, z1 - t), (x1, y + e, z1))): slab('s', lo, hi, al, .003, g)
            for q in (-.006, .006): slab('g', (x0 + t - .004, y + q - .0012, z0 + t + .006), (x1 - t + .004, y + q + .0012, z1 - t + .004), gl, 0, g)
            for lo, hi in (((x0 + t, y - e - .001, z0 + t + .012), (x0 + t + .005, y + e, z1 - t)), ((x1 - t - .005, y - e - .001, z0 + t + .012), (x1 - t, y + e, z1 - t)), ((x0 + t, y - e - .001, z0 + t + .012), (x1 - t, y + e, z0 + t + .017)), ((x0 + t, y - e - .001, z1 - t - .005), (x1 - t, y + e, z1 - t))): slab('r', lo, hi, rb, 0, g)
            hx = x0 + .022 if s < 0 else x1 - .022; slab('h', (hx - .009, y - e - .016, 1.42), (hx + .009, y - e, 1.60), self.galv, .004, g); self.ss.append((g, s, w))
        n = self.net = empty('net'); y = FY1 - .006; x0, x1 = a + P - .012, a + P - .012 + w; mt = mat('net', '#2a2c2e', .7)
        for lo, hi in (((x0, y - .006, c + P), (x0 + .025, y + .006, d - P)), ((x1 - .025, y - .006, c + P), (x1, y + .006, d - P)), ((x0, y - .006, c + P), (x1, y + .006, c + P + .025)), ((x0, y - .006, d - P - .025), (x1, y + .006, d - P))): slab('n', lo, hi, al, .002, n)
        q = mat('mesh', '#1c1e20', .8); q.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .30; slab('nm', (x0 + .02, y - .0004, c + P + .02), (x1 - .02, y + .0004, d - P - .02), q, 0, n); self.nw = w

    def seal(self):
        """A bead of silicone where frame meets wall and sill."""
        si = mat('sili', '#f3f2ee', .22, coat=.4); a, b, c, d = self.fr; y = FY0 - .002; t = .0255; self.sb = []; P_ = [(X1 - t, Z0 + .026), (X1 - t, Z1 - t), (X0 + t, Z1 - t), (X0 + t, Z0 + .026), (X1 - t, Z0 + .026)]
        for p, q in zip(P_, P_[1:]):
            n = 24
            for i in range(n): u, v = i / n, (i + 1.02) / n; self.sb.append(sweep('sb', [(p[0] + (q[0] - p[0]) * u, y, p[1] + (q[1] - p[1]) * u), (p[0] + (q[0] - p[0]) * v, y, p[1] + (q[1] - p[1]) * v)], (.0065), si, sides=10))
        g = self.sg = empty('sg'); sweep('t', [(0, 0, .05), (0, 0, .27)], .024, mat('tube', '#f1efe9', .4), sides=24, parent=g); lathe('tn', [(.003, 0), (.012, .05), (.024, .052)], self.yel, g, 20); sweep('rd', [(0, 0, .27), (0, 0, .42)], .004, self.galv, sides=8, parent=g); slab('gh', (-.012, -.10, .26), (.012, .03, .29), mat('drl', '#2f7fa8', .4), .005, g); g.rotation_euler = (1.0, .25, 0)

    def room_(self):
        a = lambda o, d=.9: self.add('furn', o, (0, 0, d)); cr = pbr('cream', 'poly_wool_herringbone', .4, '#fff1dd', value=1.7); ru = pbr('rust', 'poly_wool_herringbone', .3, '#b5653f', value=1.25); wd = pbr('wal', 'walnut_veneer', .9, value=1.15, rough=.45); cu = mat('cur', '#efe6d6', .95)
        self.add('furn', sweep('rod', [(-1.45, Y1 - .10, 2.52), (1.45, Y1 - .10, 2.52)], .012, self.gold, sides=16), (0, 0, .4))
        for s in (-1, 1): p, q = sorted((s * .93, s * 1.42)); a(sweep_sheet(p, q, F + .01, 2.52, Y1 - .10, cu), .5)
        g = empty('wb'); slab('b', (-.93, Y1 - .50, .0), (.93, Y1 - .03, .40), wd, .008, g); [slab('bd', (-.92 + i * .62, Y1 - .505, .03), (-.32 + i * .62, Y1 - .50, .36), wd, .002, g) for i in range(3)]; R.cushion((1.84, .46, .10), (0, Y1 - .265, .45), cr, g, .012, .035); R.cushion((.44, .16, .40), (-.66, Y1 - .16, .67), ru, g, .05, .07, (-.25, 0, .15)); R.cushion((.40, .15, .36), (-.30, Y1 - .15, .65), pbr('sage', 'poly_wool_herringbone', .35, '#8a9a86', value=1.3), g, .05, .07, (-.25, 0, -.1)); g.location.z = F; a(g)
        g = empty('tea', None, (.42, Y1 - .27, F + .505)); lathe('ty', [(.001, 0), (.15, 0), (.16, .012), (.15, .010), (.001, .006)], wd, g, 48); gt = mat('teag', '#7a2408', .05, coat=1); lathe('tg', [(.001, .012), (.026, .012), (.030, .075), (.001, .075)], gt, g, 30); lathe('tr', [(.0265, .010), (.031, .092), (.0325, .092), (.0285, .010)], pane(), g, 30); lathe('sc', [(.001, .008), (.05, .008), (.055, .014), (.001, .012)], mat('cer', '#fbfbf9', .1, coat=1), g, 40); a(g, .4)
        self.steam = []; a(R.cushion((1.9, 1.3, .018), (0, .1, F + .009), pbr('rug', 'poly_wool_herringbone', 1.0, '#e9d3b4', value=1.5), None, 0, .008), .3); t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.1); t.location = (1.33, .95, F + .30); g = empty('pt'); lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#e9e6e0', .5), g, 48).location = (1.33, .95, F); t.parent = g; a(g)

    def extra(self, on, night, g):
        m = g.get('tape', 0); show([q for o, _, _ in self.tp for q in tree(o)], False); show(tree(self.case), 0 < m < 1)
        if 0 < m < 1:
            i = min(2, int(m * 3)); v = m * 3 - i; k = ease(min(1, v / .62)); o, a, b = self.tp[i]; show(tree(o), True); o.scale.x = max(.01, k); o.location.x = a + (b - a) * k / 2; self.case.location = (a + (b - a) * k - .045 * (1 if k > .5 else -1), Y1 - .005, o.location.z)
        l = g.get('level_', 0); show(tree(self.lev), 0 < l < 1); self.lev.location = (0, FY0 + .035, self.fr[2] + P + .001 + .25 * (1 - ease(l * 5)) if l < .5 else self.fr[2] + P + .001 + .25 * ease((l - .85) / .15)); s = g.get('screw', 0); show(tree(self.dr), 0 < s < 1)
        if 0 < s < 1:
            q = self.grp['screw']; i = min(len(q) - 1, int(s * len(q))); o = q[i]; at = Vector(o['at'] if 'at' in o else o.location); d = Vector((1 if at.x < -.5 else -1 if at.x > .5 else 0, 0, 0 if abs(at.x) > .5 else 1)); self.dr.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); self.dr.location = at + d * (.135 + .1 * abs(math.sin(s * len(q) * math.pi)) ** 4)
        f = g.get('foam', 0); n = len(self.fm)
        for i, (o, r) in enumerate(self.fm): t = min(1, max(0, (f * 1.15 * n - i) / (.15 * n))); o.hide_render = t <= 0 or g.get('sash', 0) > 0; k = r * (.45 + .75 * ease(t)) * (1 if g.get('plas', 0) < 1 else 1); o.scale = (k, k * (1 if g.get('trim', 0) <= 0 else .5), k)
        show(self.rv, self.k['plas'].default_value >= 1); m = self.rvp if self.k['paint'].default_value >= 1 else self.plas; [o.data.materials.__setitem__(0, m) for o in self.rv]
        show(tree(self.gun), 0 < f < .87)
        if 0 < f < .87: x, z = self.fp[min(n - 1, int(f * 1.15 * n))]; self.gun.location = (float(x), FY0 - .155, float(z) + .075)
        h = g.get('sash', 0)
        for i, (q, s, w) in enumerate(self.ss): t = min(1, max(0, h * 2 - i)); show(tree(q), t > 0); e = ease(min(1, t / .55)); v = inout((t - .55) / .45); q.location = (-s * w * .82 * (1 - v), -.55 * (1 - e), .02 * (1 - e)); q.rotation_euler.x = 0
        op = g.get('open_', 0)
        if op: self.ss[0][0].location.x = self.nw * .86 * op
        c = g.get('seal', 0); n = len(self.sb); [setattr(o, 'hide_render', not c * n > i) for i, o in enumerate(self.sb)]; show(tree(self.sg), 0 < c < 1)
        if 0 < c < 1: o = self.sb[min(n - 1, int(c * n))]; v = o.data.vertices[0].co; self.sg.location = (o.location.x + v.x, FY0 - .008, o.location.z + v.z)
        e = g.get('net', 0); show(tree(self.net), e > 0); self.net.location = (0, .5 * (1 - ease(e)), 0)


BASE = dict(pipes=0)
STEPS = [('tape', .7), ('frame', .6), ('screw', .4), ('foam', .7), ('plas', .7), ('sill', .4), ('sash', .8), ('seal+net', .5), ('paint+lid', .6), ('tile2', .3), ('furn', .6)]
def upto(n): return {('tile' if m == 'tile2' else m): 1 for names, _ in STEPS[:n] for m in names.split('+')}
DONE = dict(**upto(11), spot=1)


def s_hook(s, u, n):
    p = u / n * 7.6; k, t = dict(junk=1), 0
    for names, d in STEPS:
        for m in names.split('+'): k['tile' if m == 'tile2' else m] = min(1, max(0, (p - t) / d))
        t += d
    k['junk'] = k['paint'] < .2; q = inout((p - t - .1) / .6); s.put(**{**k, 'spot': 1 if k['lid'] >= 1 else 0}, on=q, night=.55 * q); s.pan(u, n, (.35, -2.2, 1.45), (.10, -2.1, 1.40), (0, 1.7, 1.38), (0, 1.7, 1.32), 22)

def s_tape(s, u, n): s.put(junk=1, tape=min(.99, .03 + u / n)); s.pan(u, n, (-.5, -.9, 1.5), (-.3, -1.05, 1.5), (.15, 1.7, 1.5), (.05, 1.7, 1.5), 24, (0, Y1, 1.5), 6)
def s_frame(s, u, n): v = u / n; s.put(junk=1, tape=1, frame=min(1, .05 + v / .38), level_=min(1, max(0, (v - .38) / .60)), screw=min(1, max(0, (v - .5) / .48))); s.pan(u, n, (.8, -.8, 1.55), (.5, -.9, 1.45), (-.1, 1.7, 1.48), (-.15, 1.7, 1.42), 24, (0, Y1, 1.4), 6)
def s_foam(s, u, n): s.put(junk=1, tape=1, frame=1, screw=1, foam=min(1, .10 + u / (n * 1.05))); s.pan(u, n, (-.1, .35, 1.75), (.30, .45, 1.55), (.15, 1.75, 2.0), (.75, 1.75, 1.75), 28, (.5, Y1, 1.9), 5)
def s_plas(s, u, n): v = u / n; s.put(tape=1, frame=1, screw=1, foam=1, trim=1, plas=min(1, .05 + v / .52), sill=min(1, max(0, (v - .56) / .30))); s.pan(u, n, (-.9, -.7, 1.6), (-.55, -.25, 1.42), (.2, 1.7, 1.5), (.1, 1.7, 1.0), 24, (0, Y1, 1.1), 6)
def s_sash(s, u, n): s.put(**upto(6), trim=1, sash=min(1, .03 + u / (n - .5))); s.pan(u, n, (.8, -.75, 1.5), (.4, -.85, 1.48), (-.1, 1.7, 1.48), (0, 1.7, 1.48), 24, (0, Y1, 1.4), 6)
def s_seal(s, u, n): v = u / n; s.put(**upto(7), seal=min(1, .02 + v / .66), net=min(1, max(0, (v - .62) / .28)), open_=inout((v - .5) / .15)); s.pan(u, n, (.45, -.05, 1.42), (-.30, -.60, 1.48), (.45, 1.75, 1.50), (-.05, 1.75, 1.50), 23, (0, Y1, 1.3), 5)
def s_end(s, u, n): q = inout((u - 1.3) / 1.2); s.put(**{**DONE, 'furn': min(1, .05 + u / 1.4)}, on=q, night=.55 * q, open_=.75 * inout((u - .8) / 1.2)); s.pan(u, n, (.55, -.7, 1.30), (.10, -2.0, 1.38), (.15, 1.7, 1.2), (0, 1.7, 1.30), 23)


SHOTS = {'hook': (3.59, '', s_hook), 'tape': (5.84, '', s_tape), 'frame': (3.92, '', s_frame), 'foam': (3.09, '', s_foam), 'plas': (3.67, '', s_plas), 'sash': (3, '', s_sash), 'seal': (3.84, '', s_seal), 'end': (4.42, '', s_end)}

if __name__ == '__main__': main('window', SHOTS, lambda k: Window())
