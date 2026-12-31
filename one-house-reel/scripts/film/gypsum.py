"""«سقف ونوره مستخبي»: a concrete ceiling becomes an oval of gypsum with hidden light. Usage: see games.py"""
from interior import *

W, Y0, Y1, H = 2.05, -2.7, 3.1, 3.05
LO, UP = 2.62, 2.80                            # the lower and the upper ceiling
CY, RX, RY, LIP = .75, 1.18, 1.62, .15         # the oval opening; the light hides behind its lip


def oval(a, e=0): return ((RX + e) * math.cos(a), CY + (RY + e) * math.sin(a))


class Ceiling(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, (-1.0, 1.0, .55, 2.30), (.2,), rubble=0)

    def build(self):
        self.bd = bumpy(speckled('board', '#d8d3c8', '#d2ccc0', '#dfdad0', 5, .9, 0, .4, .001), 200, .2, .0004); self.wh = bumpy(mat('gyp', '#f4f0e9', .75), 220, .2, .0005); self.gold = mat('gold2', '#c9a04a', .22, 1)
        self.laser(); self.frame(); self.boards(); self.joints(); self.lamps(); self.tiles(marble('flr', '#e2dacb', '#b6a88f', .2, 1.4), .8); self.window(3); self.dining()
        self.up_ = light('up', 'AREA', (0, -1.2, .5), (0, .6, 3), 0, 1.6, '#eef2ff')       # daylight thrown back up by the floor

    def laser(self):
        """A cross-line level on its tripod; its green line runs round the four walls."""
        g = empty('lz'); gl = mat('lzr', '#2bff6a', .5); b = gl.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.05, 1, .18, 1); b.inputs['Emission Strength'].default_value = 7; z = LO; d = .024; e = .0035
        self.zl = [slab('l', (-W + d, Y1 - d - .002, z - e), (W - d, Y1 - d, z + e), gl, 0), slab('l', (-W + d, Y0, z - e), (-W + d + .002, Y1 - d, z + e), gl, 0), slab('l', (W - d - .002, Y0, z - e), (W - d, Y1 - d, z + e), gl, 0)]
        for i in range(3): a = i * 2.1 + .4; sweep('t', [(0, 0, 1.15), (.38 * math.cos(a), .38 * math.sin(a), 0)], .014, self.galv, sides=12, parent=g)
        slab('b', (-.05, -.06, 1.16), (.05, .06, 1.32), mat('lzb', '#e0a21a', .4), .012, g); slab('b', (-.055, -.045, 1.20), (.055, .045, 1.28), self.black, .006, g); g.location = (.55, .4, 0); self.tri = g

    def frame(self):
        g = self.galv; a = self.add
        for lo, hi in (((-W, Y1 - .05, LO), (W, Y1 - .024, LO + .03)), ((-W + .024, Y0, LO), (-W + .05, Y1, LO + .03)), ((W - .05, Y0, LO), (W - .024, Y1, LO + .03))): a('rail', slab('ch', lo, hi, g, .002), (0, 0, -.5))
        def hang(x, y, z): q = empty('h'); sweep('r', [(x, y, z), (x, y, H)], .004, g, sides=8, parent=q); slab('p', (x - .02, y - .02, H - .006), (x + .02, y + .02, H), g, .001, q); slab('k', (x - .025, y - .012, z - .02), (x + .025, y + .012, z + .05), g, .002, q); a('hang', q)
        for x in (-1.75, -.9, 0, .9, 1.75):
            for y in np.arange(Y0 + .3, Y1, .85):
                if abs(y - .2) < .2: y += .3
                hang(x, float(y), (UP if ((x / (RX + LIP)) ** 2 + ((y - CY) / (RY + LIP)) ** 2) < 1 else LO) + .06)
        for y in np.arange(Y0 + .15, Y1, .42):     # cross channels, cut where the oval runs
            y = float(y); t = (y - CY) / (RY + LIP); k = (RX + LIP) * math.sqrt(1 - t * t) if abs(t) < 1 else 0
            for p, q, z in ([(-W + .03, -k, LO), (-k, k, UP), (k, W - .03, LO)] if k > .1 else [(-W + .03, W - .03, LO)]): a('omega', slab('om', (p, y - .03, z + .015), (q, y + .03, z + .042), g, .002), (0, 0, -.6))
        for x in (-1.75, 1.75): a('omega', slab('mr', (x - .02, Y0, LO + .045), (x + .02, Y1 - .05, LO + .075), g, .002), (0, 0, -.6))
        for x in (-.9, 0, .9): t = math.sqrt(1 - (x / (RX + LIP)) ** 2) * (RY + LIP); a('omega', slab('mr', (x - .02, CY - t, UP + .045), (x + .02, CY + t, UP + .075), g, .002), (0, 0, -.6))
        n = 72
        for z in (LO + .016, UP - .03):
            for i in range(n): p, q = oval(2 * math.pi * i / n, LIP), oval(2 * math.pi * (i + 1.04) / n, LIP); a('curve', self.bar(p, q, z, z + .03, .025, g))
        for i in range(36): p = oval(2 * math.pi * i / 36, LIP); o = slab('sd', (-.02, -.012, LO + .02), (.02, .012, UP), g, .002); o.location = (*p, (LO + .02 + UP) / 2); o.rotation_euler.z = 2 * math.pi * i / 36 + math.pi / 2; a('curve', o)
        cb = mat('cond', '#d9701c', .45)
        for pts in ([(-1.75, Y0, H - .03), (-1.75, 2.6, H - .03)], [(0, Y0, H - .03), (0, CY, H - .03)], [(1.6, -1.8, H - .03), (-1.75, -1.8, H - .03)]): a('wire', sweep('w', pts, .012, cb, sides=10))
        a('wire', sweep('w', [(0, CY, H - .03), (0, CY, UP - .12)], .005, self.black, sides=8))

    def bar(self, p, q, z0, z1, w, m):
        p, q = Vector((*p, 0)), Vector((*q, 0)); d = q - p; o = slab('c', (-d.length / 2, -w / 2, z0), (d.length / 2, w / 2, z1), m, 0); o.location = (*((p + q) / 2).xy, (z0 + z1) / 2); o.rotation_euler.z = math.atan2(d.y, d.x); return o

    def plate(self, name, pts, z0, z1, m):
        n = len(pts); return mesh(name, [(*p, z) for z in (z0, z1) for p in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, None, False)

    def boards(self):
        """Sheets of .6 m across the room; those that meet the oval are cut along it."""
        self.lower, self.paint_ = [], []; q, self.pk = coating('cpaint', 1, Y1, Y0, self.wh, None, 3, wet=4); ys = [Y1 - .024]
        while ys[-1] > Y0 + .05: ys.append(max(Y0, ys[-1] - .6))
        edge = lambda y: RX * math.sqrt(max(0, 1 - ((y - CY) / RY) ** 2)); g = .0015
        for y1, y0 in zip(ys, ys[1:]):
            lst = sorted([y0 + g, y1 - g] + [q for q in (CY + RY * math.sin(math.pi * (i / 90 - .5)) for i in range(91)) if y0 + g < q < y1 - g]); ins = [edge(y) > .001 for y in lst]
            if not any(ins): P = [[(-W + .024, y0 + g), (W - .024, y0 + g), (W - .024, y1 - g), (-W + .024, y1 - g)]]
            else: P = [[(s * .001 if edge(y) < .001 else s * edge(y), y) for y in lst] + [(s * (W - .024), y1 - g), (s * (W - .024), y0 + g)] for s in (-1, 1)]
            for p in P: self.lower.append(self.add('low', self.plate('gb', p, LO, LO + .0125, self.bd), (0, -.2, -.8))); self.paint_.append(self.plate('gp', p, LO - .0012, LO - .0008, q))
        self.lowy = ys
        for i in range(6):
            a, b = CY + RY + .22 - i * .66, CY + RY + .22 - (i + 1) * .66
            self.add('upb', slab('gu', (-RX - .22, max(b, CY - RY - .22) + g, UP), (RX + .22, a - g, UP + .0125), self.bd, 0), (0, 0, -.8)); self.paint_.append(slab('gp', (-RX - .22, b, UP - .0012), (RX + .22, a, UP - .0008), q, 0))
        n = 96
        for i in range(n):
            p, w = oval(2 * math.pi * i / n, LIP - .02), oval(2 * math.pi * (i + 1.03) / n, LIP - .02); self.add('fas', self.bar(p, w, LO + .012, UP, .012, self.bd)); self.paint_.append(self.bar(oval(2 * math.pi * i / n, LIP - .028), oval(2 * math.pi * (i + 1.03) / n, LIP - .028), LO + .012, UP, .001, q))
            p, w = oval(2 * math.pi * i / n), oval(2 * math.pi * (i + 1.03) / n); self.add('fas', self.bar(p, w, LO, LO + .045, .012, self.bd)); self.paint_.append(self.bar(p, w, LO - .001, LO + .046, .0145, q))

    def joints(self):
        """Tape and compound: a wide soft band on every joint, a dab on every screw."""
        j = bumpy(speckled('jnt', '#f7f5ef', '#efece4', '#fbfaf6', 9, .9, 0, .5, .001), 60, .5, .0008); edge = lambda y, e=0: (RX + e) * math.sqrt(max(0, 1 - ((y - CY) / (RY + e)) ** 2)); z = LO - .0006; sc = mat('scr', '#8d8a84', .5, .8)
        for y in self.lowy[1:-1]:
            k = max(edge(y - .05), edge(y + .05), edge(y)); k += .008 * (k > 0); n = 12
            for s in (-1, 1):
                a = k if k > 0 else 0
                for i in range(n): p, q = a + (W - .024 - a) * i / n, a + (W - .024 - a) * (i + 1) / n; self.add('tape', slab('jt', (min(s * p, s * q), y - .05, z), (max(s * p, s * q), y + .05, LO + .001), j, 0))
        r = random.Random(2)
        for y in np.arange(Y0 + .15, Y1 - .1, .21):
            for x in np.arange(-W + .1, W - .05, .30):
                x, y = float(x), float(y)
                if abs(x) > edge(y) + .05: o = slab('sc', (x - .005, y - .005, LO - .0008), (x + .005, y + .005, LO + .001), sc, 0); self.add('screw', o); w = .022; self.add('dab', slab('db', (x - w, y - w, LO - .0010), (x + w, y + w, LO + .001), j, 0))
        for y in np.arange(CY - RY, CY + RY + .1, .66): k = edge(float(y), .05); k > .1 and self.add('tape', slab('jt', (-k, float(y) - .05, UP - .0006), (k, float(y) + .05, UP + .001), j, 0))
        t = self.trow = empty('trow'); slab('b', (-.13, -.05, -.004), (.13, .05, -.001), self.galv, .001, t); slab('h', (-.07, -.014, -.05), (.07, .014, -.02), mat('hnd', '#d8232f', .4), .008, t); slab('n', (-.01, -.008, -.03), (.01, .008, -.003), self.galv, .002, t)

    def lamps(self):
        n = 90; e = LIP - .055
        for i in range(n): self.add('led', self.bar(oval(2 * math.pi * i / n, e), oval(2 * math.pi * (i + 1.02) / n, e), LO + .014, LO + .020, .010, self.em))
        for i in range(20): a = 2 * math.pi * (i + .5) / 20; p, t = oval(a, e - .01), oval(a, -.75); q = self.lamp((*p, LO + .035), (*t, UP + .06), 0, .3); q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = .46, .03; self.lit.append((q, 5.5))
        for x, y in ((-1.62, -1.9), (0, -1.75), (1.62, -1.9), (-1.65, -.4), (1.65, -.4), (-1.65, 1.0), (1.65, 1.0), (-1.62, 2.5), (1.62, 2.5)):
            o = lathe('sp', [(.030, LO - .006), (.048, LO - .006), (.048, LO + .004), (.030, LO + .004)], self.gold, None, 28); o.location = (x, y, 0); q = lathe('se', [(.001, LO - .003), (.030, LO - .003)], self.em, None, 24); q.location = (x, y, 0); self.add('spot', o); self.add('spot', q); l = self.lamp((x, y, LO - .012), (x, y, 0), 0, .05); l.data.spread = math.radians(80); self.lit.append((l, 8))
        g = empty('chd', None, (0, CY, 0)); m = 72
        for R_, z, ph in ((.46, 1.92, 0), (.31, 2.12, .8), (.18, 2.30, 1.7)):
            q = empty('rg', g, (0, 0, z)); q.rotation_euler = (.10 * math.cos(ph), .10 * math.sin(ph), 0); c = [(R_ * math.cos(2 * math.pi * i / m), R_ * math.sin(2 * math.pi * i / m), 0) for i in range(m)]; sweep('r', c, .013, self.gold, sides=12, closed=True, parent=q); sweep('r', [(x * .985, y * .985, -.007) for x, y, _ in c], .009, self.em, sides=8, closed=True, parent=q)
            for i in range(3): a = ph + i * 2.094; sweep('w', [(R_ * math.cos(a), R_ * math.sin(a), 0), (0, 0, UP - .03 - z)], .0014, self.black, sides=5, parent=q)
        lathe('cn', [(.001, UP - .035), (.07, UP - .035), (.07, UP), (.001, UP)], self.gold, g, 36); self.add('chand', g, (0, 0, -.5)); l = self.lamp((0, CY, 1.86), (0, CY, 0), 0, .7); self.lit.append((l, 16)); l = self.lamp((0, CY, 2.05), (0, CY, 3), 0, .5); self.lit.append((l, 3))

    def dining(self):
        a = lambda o, d=.9: self.add('furn', o, (0, 0, d)); cr = pbr('cream', 'poly_wool_herringbone', .4, '#fff1dd', value=1.7); gr = pbr('sage', 'poly_wool_herringbone', .35, '#7d8f78', value=1.25); wd = pbr('wal', 'walnut_veneer', .9, value=1.15, rough=.45); mb = marble('tbl', '#f1eee8', '#b9a98c', .1, 1.5)
        a(R.cushion((2.5, 3.1, .016), (0, CY, F + .008), pbr('rug', 'poly_wool_herringbone', 1.2, '#f1dcbb', value=1.5), None, 0, .007), .3); n = 72; g = empty('tb')
        top = self.plate('tt', [(.56 * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), 1.02 * math.copysign(abs(math.sin(t)) ** .8, math.sin(t))) for t in (2 * math.pi * i / n for i in range(n))], .735, .760, mb); top.parent = g
        for y in (-.45, .45): lathe('pd', [(.001, 0), (.24, 0), (.24, .012), (.10, .05), (.085, .4), (.13, .72), (.13, .735), (.001, .735)], self.gold, g, 48).location = (0, y, 0)
        g.location = (0, CY, F); a(g)
        def chair(x, y, t):
            c = empty('ch'); R.cushion((.46, .46, .10), (0, 0, .45), gr, c, .014, .04); b = R.cushion((.46, .09, .44), (0, .20, .72), gr, c, .016, .04); b.rotation_euler.x = -.12
            for i in (-1, 1):
                for j in (-1, 1): sweep('l', [(i * .18, j * .18, .41), (i * .21, j * .21, 0)], .012, wd, sides=10, parent=c)
            c.location, c.rotation_euler.z = (x, y, F), t; a(c, .7)
        for y in (-.62, 0, .62): chair(-.80, CY + y, math.pi / 2); chair(.80, CY + y, -math.pi / 2)
        v = asset('ceramic_vase_03', (0, CY, F + .762), .3, .75); a(v, .5); cu = mat('cur', '#efe6d6', .95)
        for s in (-1, 1): p, q = sorted((s * .92, s * 1.50)); a(sweep_sheet(p, q, F + .01, LO - .01, Y1 - .13, cu), 0)
        s = empty('sb'); slab('b', (-.24, -.8, .18), (.18, .8, .80), wd, .006, s); [slab('l', (-.02 + x, y, 0), (.02 + x, y + .04, .18), self.gold, .002, s) for x in (-.18, .12) for y in (-.72, .68)]; [slab('d', (.18, -.79 + i * .4, .20), (.186, -.41 + i * .4, .78), wd, .001, s) for i in range(4)]; s.location = (-W + .28, 1.1, F); a(s)
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.2); t.location = (1.68, 2.62, F + .30); g = empty('pt'); lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#e9e6e0', .5), g, 48).location = (1.68, 2.62, F); t.parent = g; a(g)

    def extra(self, on, night, g):
        l = g.get('laser', 0); show(self.zl + tree(self.tri), 0 < l < 1); w = min(1, l * 2)
        for o in self.zl: o.scale = (max(.01, w),) * 2 + (1,) if o is self.zl[0] else (1, max(.01, w), 1)
        c = g.get('cpaint', 0); self.pk.default_value = c; show(self.paint_, c > 0); self.up_.data.energy = 26 * (1 - night)
        t = g.get('tape', 0); show(tree(self.trow), 0 < t < 1)
        if 0 < t < 1: q = self.grp['tape']; o = q[min(len(q) - 1, int(t * len(q)))]; self.trow.location = (o.location.x, o.location.y, o.location.z - .004); self.trow.rotation_euler.z = .5


STEPS = [('laser', .7), ('rail+hang', .5), ('omega+curve+wire', .9), ('upb+low+fas+screw', 1.0), ('tape+dab', .7), ('cpaint+paint', .7), ('tile+alu', .6), ('led+spot', .4), ('chand+furn', .6)]
def upto(n): return {m: 1 for names, _ in STEPS[:n] for m in names.split('+')}
DONE = upto(9)


def s_hook(s, u, n):
    p = u / n * 7.4; T = sum(d for _, d in STEPS)
    if p < T:
        k, t = dict(plas=1), 0
        for names, d in STEPS:
            for m in names.split('+'): k[m] = min(1, max(0, (p - t) / d))
            t += d
        s.put(**k)
    else: q = inout((p - T - .1) / .6); s.put(plas=1, **DONE, on=q, night=.92 * q)
    s.pan(u, n, (.25, -2.55, 1.15), (.12, -2.45, 1.20), (0, 1.6, 1.98), (0, 1.6, 1.94), 19)

def s_laser(s, u, n): s.put(plas=1, laser=min(.99, .02 + u / (n * 1.1))); s.pan(u, n, (-.9, -1.7, 1.25), (-.5, -2.0, 1.3), (.7, 2.2, 1.75), (.5, 2.2, 1.85), 20)
def s_frame(s, u, n): v = u / (n - .4); s.put(plas=1, laser=1, rail=min(1, .1 + v / .25), hang=min(1, max(0, (v - .15) / .35)), omega=min(1, max(0, (v - .4) / .55)), wire=min(1, max(0, (v - .7) / .3))); s.pan(u, n, (1.0, -2.0, 1.25), (.4, -2.3, 1.2), (-.4, 1.8, 2.45), (-.2, 1.7, 2.35), 19)
def s_curve(s, u, n): s.put(plas=1, **upto(2), omega=1, wire=1, curve=min(1, .03 + u / (n - .5))); s.pan(u, n, (-1.0, -1.5, 1.35), (-.3, -1.8, 1.3), (.3, 1.2, 2.7), (.1, 1.2, 2.6), 19)
def s_board(s, u, n): v = u / (n - .4); s.put(plas=1, **upto(3), upb=min(1, .05 + v / .3), low=min(1, max(0, (v - .15) / .55)), fas=min(1, max(0, (v - .6) / .22)), screw=min(1, max(0, (v - .5) / .48))); s.pan(u, n, (.9, -2.2, 1.2), (.3, -2.5, 1.15), (-.3, 1.6, 2.4), (-.1, 1.6, 2.2), 19)
def s_tape(s, u, n): s.put(plas=1, **upto(4), tape=min(1, .04 + u / (n - .4)), dab=min(1, u / (n - .4))); s.pan(u, n, (-1.1, -1.5, 1.5), (-.7, -1.9, 1.4), (.5, 1.4, 2.62), (.3, 1.4, 2.5), 19)
def s_paint(s, u, n): v = u / (n - .3); s.put(plas=1, **upto(5), cpaint=min(1, .08 + v / .75), paint=min(1, max(0, (v - .25) / .7))); s.pan(u, n, (.6, -2.3, 1.2), (.2, -2.5, 1.15), (-.1, 1.6, 2.2), (0, 1.6, 2.05), 19)
def s_led(s, u, n): v = u / n; q = inout((v - .55) / .25); s.put(plas=1, **upto(7), led=min(1, .02 + v / .45), spot=1 if v > .5 else 0, on=q, night=.85 * q); s.pan(u, n, (-.55, -.9, 1.55), (-.2, -1.7, 1.35), (.35, 1.1, 2.74), (.1, 1.3, 2.45), 20)
def s_end(s, u, n): v = u / n; s.put(plas=1, **{**DONE, 'chand': min(1, .1 + v / .22), 'furn': min(1, .05 + v / .28)}, on=1 if v > 0 else 0, night=.92); s.pan(u, n, (.10, -1.3, 1.25), (-.05, -2.5, 1.22), (0, 1.5, 2.2), (0, 1.6, 1.80), 19)


SHOTS = {'hook': (3.84, '', s_hook), 'laser': (3.42, '', s_laser), 'frame': (4.17, '', s_frame), 'curve': (3, '', s_curve), 'board': (3.67, '', s_board), 'tape': (4.34, '', s_tape), 'paint': (2.59, '', s_paint), 'led': (5.25, '', s_led), 'end': (4.59, '', s_end)}

if __name__ == '__main__': main('gypsum', SHOTS, lambda k: Ceiling())
