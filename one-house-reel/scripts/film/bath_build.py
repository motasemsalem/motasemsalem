"""«الحمّام كله»: from bare brick to a lit bathroom with its bordium unit. Usage: see games.py"""
from interior import *
import bath as B
from order import ring, loft

W, Y0, Y1, H, ZC = 1.35, -2.6, 1.9, 2.75, 2.52
WALL = Y1 - .034                               # the face of the finished tiles
UX, WCX, SX = -.86, -.02, .42                  # unit, toilet, start of the shower


class Bathroom(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, None, paint=('#ece4d6', '#e6ddcd', '#f1eadd'), rubble=14)

    def build(self):
        ch, wh = mat('chrome', '#d8dde2', .10, 1), mat('cer', '#fbfbf9', .07, coat=1); self.gold = mat('gold2', '#c9a04a', .22, 1); self.blk = mat('blkm', '#17181a', .4, .3)
        red, blue, grey = mat('ppr', '#d23a22', .4), mat('ppb', '#2f6fc0', .4), mat('pvc', '#8d9296', .5)
        self.line([self.side(-1, -2.4, .34), self.side(-1, Y1 - .02, .34)], .016, blue); self.line([self.back(-W + .03, .34), self.back(SX + .55, .34), self.back(SX + .55, 1.10)], .016, blue); self.line([self.back(UX + .06, .34), self.back(UX + .06, .60)], .014, blue)
        self.line([self.side(-1, -2.4, .48), self.side(-1, Y1 - .02, .48)], .016, red); self.line([self.back(-W + .03, .48), self.back(SX + .41, .48), self.back(SX + .41, 1.10)], .016, red); self.line([self.back(UX - .06, .48), self.back(UX - .06, .60)], .014, red)
        self.line([self.back(SX + .48, 1.14), self.back(SX + .48, 2.12)], .014, red); self.line([self.back(UX, .52), self.back(UX, .02)], .026, grey); self.line([self.back(WCX, .24), self.back(WCX, .02)], .05, grey); self.drop_(0, UX - .30, 1.35)
        self.frame(); self.seal(); self.stone(); self.lid(ZC, ((UX, .9), (WCX, .9), (.9, 1.0), (-.6, -.8), (.6, -.8)), 9)
        self.shower(ch); self.toilet(wh, ch); self.unit(ch); self.dress()

    def frame(self):                           # the hidden cistern, bricked in later
        g = empty('fr'); gm = mat('frm', '#2f62a8', .4, .3)
        for x in (-.24, .24): slab('f', (WCX + x - .02, Y1 - .05, 0), (WCX + x + .02, Y1 - .012, 1.12), gm, .003, g)
        for z in (.36, 1.08): slab('f', (WCX - .24, Y1 - .05, z), (WCX + .24, Y1 - .012, z + .04), gm, .003, g)
        slab('c', (WCX - .20, Y1 - .10, .50), (WCX + .20, Y1 - .012, 1.0), mat('cis', '#e9e7e0', .5), .02, g); self.add('pipes', g, (0, -.7, 0))

    def seal(self):
        """The waterproof coat: floor, a turn-up all round, and the whole shower."""
        m = bumpy(speckled('seal', '#2d6f96', '#27648a', '#3b82ab', 9, .45, .0, .5, .001), 70, .5, .0015); d = .024; self.sl = []
        q, k = coating('seal', 2, H, -.1, m, None, 3., wet=3); self.sq = k
        self.sl += [slab('sl', (SX, WALL + .034 - d - .002, 0), (W, Y1, 2.1), q, 0), slab('sl', (W - d - .002, .75, 0), (W, Y1, 2.1), q, 0)]
        self.low = [slab('sl', (-W, Y1 - d - .002, 0), (SX, Y1, .34), m, 0), slab('sl', (-W, Y0, 0), (-W + d + .002, Y1, .34), m, 0), slab('sl', (W - d - .002, Y0, 0), (W, .75, .34), m, 0)]
        self.sf = field('sf', (90, 150), -W, W, Y0, Y1, m); self.sn = rough_(self.sf[1], self.sf[2], 3.2, 2)
        r = self.brush = empty('brush'); slab('bh', (-.07, -.015, 0), (.07, .015, .05), mat('bris', '#d8c08a', .9), .004, r); slab('bf', (-.072, -.017, .05), (.072, .017, .085), self.galv, .002, r); sweep('bs', [(0, 0, .08), (0, -.05, .22), (0, -.35, .75)], .014, mat('pole', '#c98f4e', .5), sides=12, parent=r)

    def stone(self):
        """Big wall tiles: warm travertine, and a dark band of marble behind the unit."""
        a, b = marble('trav', '#d8cbb6', '#b9a88e', .22, 1.3), marble('dark', '#262220', '#cdbb9e', .18, .9); j = mat('jw', '#a79c8a', .9); y = Y1 - .024; n = 0; h = .62
        self.jw = [slab('jw', (-W + .024, y - .004, F), (W - .024, y, ZC), j, 0), slab('jw', (-W + .024, Y0, F), (-W + .028, Y1, ZC), j, 0), slab('jw', (W - .028, Y0, F), (W - .024, Y1, ZC), j, 0)]
        for k in range(4):
            z0, z1 = F + k * h, min(ZC, F + (k + 1) * h)
            for x0, x1, m in ((-W + .024, UX - .40, a), (UX - .40, UX + .40, b), (UX + .40, SX, a), (SX, W - .024, a)): self.add('wall', slab('wt', (x0 + .001, WALL, z0 + .001), (x1 - .001, y - .003, z1 - .001), m, .0006), (0, -.7, .15))
            for i in range(4):
                q1 = Y1 - .034 - i * 1.2; q0 = max(Y0, q1 - 1.2)
                if q1 - q0 < .05: continue
                for s in (1, -1): p, q = sorted((s * (W - .034), s * (W - .027))); self.add('wall', slab('wt', (p, q0 + .001, z0 + .001), (q, q1 - .001, z1 - .001), a, .0006), (-s * .7, 0, .15))
        self.tiles(marble('porc', '#c9bda9', '#a99a84', .2, 1.5), .6, joint='#a79c8a')

    def shower(self, ch):
        g = self.gold; a = lambda o, d: self.add('sani', o, d); q = empty('niche'); x0, x1, z0, z1 = SX + .02, SX + .32, 1.05, 1.42; dk = marble('nd', '#262220', '#cdbb9e', .18, 1.4)
        slab('n', (x0, WALL - .002, z0), (x1, WALL - .0005, z1), dk, 0, q); [slab('ne', lo, hi, g, 0, q) for lo, hi in (((x0 - .008, WALL - .006, z0 - .008), (x1 + .008, WALL, z0)), ((x0 - .008, WALL - .006, z1), (x1 + .008, WALL, z1 + .008)), ((x0 - .008, WALL - .006, z0), (x0, WALL, z1)), ((x1, WALL - .006, z0), (x1 + .008, WALL, z1)))]; a(q, (0, -.4, 0))
        q = empty('rain'); x = .98; slab('mx', (x - .15, WALL - .035, 1.06), (x + .15, WALL, 1.16), g, .008, q); [lathe('kn', [(.001, 0), (.024, 0), (.024, .045), (.001, .048)], g, q, 28).__setattr__('rotation_euler', (math.pi / 2, 0, 0)) for _ in ()]
        for s in (-.09, .09): k = lathe('kn', [(.001, 0), (.022, 0), (.022, .04), (.001, .043)], g, q, 28); k.location, k.rotation_euler = (x + s, WALL - .034, 1.11), (math.pi / 2, 0, 0)
        sweep('rp', arc([(x, WALL - .03, 1.15), (x, WALL - .03, 2.16), (x, WALL - .42, 2.16), (x, WALL - .42, 2.08)], .08, 8), .010, g, sides=14, parent=q); lathe('rh', [(.001, 2.06), (.12, 2.06), (.125, 2.068), (.05, 2.08), (.001, 2.09)], g, q, 48).location = (x, WALL - .42, 0); a(q, (0, -.6, 0))
        q = empty('glass'); slab('gl', (SX - .004, .62, F + .02), (SX + .004, WALL, 2.12), pane(), 0, q); [slab('ge', lo, hi, g, 0, q) for lo, hi in (((SX - .009, .612, F), (SX + .009, .622, 2.13)), ((SX - .009, .612, F), (SX + .009, WALL, F + .02)), ((SX - .009, .612, 2.12), (SX + .009, WALL, 2.135)))]; a(q, (0, -1.4, 0))
        q = empty('drn'); slab('dg', (SX + .15, WALL - .16, F), (W - .10, WALL - .09, F + .003), g, 0, q); a(q, (0, 0, .4)); self.strip((SX + .05, WALL - .03, ZC - .03), (W - .06, WALL - .03, ZC - .03), (.9, WALL - .06, 0), 12)

    def toilet(self, wh, ch):
        g = empty('wc', None, (WCX, WALL, 0)); k = 1.42
        def put_(o): o.location, o.scale = (0, 0, F), (1.02, 1.42, 1.02)
        put_(loft('bowl', [(ring(.12, .17), .13), (ring(.135, .23), .17), (ring(.155, .29), .23), (ring(.172, .325), .31), (ring(.178, .335), .37), (ring(.178, .335), .385)], wh, g)); put_(loft('seat', [(ring(.180, .338, -.035), .388), (ring(.182, .340, -.035), .398), (ring(.180, .337, -.035), .404)], wh, g)); put_(loft('lid', [(ring(.179, .336, -.03), .407), (ring(.180, .337, -.03), .418), (ring(.170, .325, -.035), .424)], wh, g))
        self.add('sani', g, (0, -1.1, 0)); p = empty('plate'); slab('pl', (WCX - .12, WALL - .010, 1.0), (WCX + .12, WALL, 1.16), self.gold, .003, p); slab('p1', (WCX - .105, WALL - .014, 1.015), (WCX + .025, WALL - .008, 1.145), self.gold, .003, p); slab('p2', (WCX + .035, WALL - .014, 1.015), (WCX + .105, WALL - .008, 1.145), self.gold, .003, p); self.add('sani', p, (0, -.4, 0))

    def unit(self, ch):
        """The factory's unit, as it is in bath.py, hung here and assembled by group `unit`."""
        R.MOVES.clear(); q = B.Bath.__new__(B.Bath); q.unit(); self.U = empty('unit', None, (UX, WALL, F + .02)); self.moves = list(R.MOVES); R.MOVES.clear(); self.q = q
        t = empty('tap', None, (0, -.085, B.Z + B.HH + .035)); lathe('tb', [(.001, 0), (.026, 0), (.026, .006), (.020, .010), (.020, .125), (.018, .132), (.001, .134)], self.gold, t, 40); sweep('ts', arc([(0, -.01, .08), (0, -.05, .108), (0, -.125, .108), (0, -.125, .086)], .02), .0095, self.gold, sides=14, parent=t); self.moves.append((t, t.location.copy(), 0, 3.2, .5, Vector((0, 0, .7)), 0))
        g = empty('mir', None, (0, -.012, 1.62)); slab('mg', (-.335, -.012, -.435), (.335, 0, .435), self.em, .003, g); slab('mm', (-.315, -.020, -.415), (.315, -.010, .415), mat('mirror', '#e8eef2', .015, 1), .002, g); self.moves.append((g, g.location.copy(), 0, 3.6, .6, Vector((0, -.8, .3)), 0))
        b = empty('soap', None, (.235, -.10, B.Z + B.HH + .035)); lathe('sb', [(.001, 0), (.028, 0), (.030, .004), (.030, .085), (.012, .100), (.012, .118), (.001, .118)], mat('amber', '#5a2c0e', .12, coat=1), b, 40); lathe('sp', [(.001, .118), (.014, .118), (.014, .130), (.004, .132), (.004, .150), (.001, .150)], self.blk, b, 24); self.moves.append((b, b.location.copy(), 0, 3.9, .5, Vector((0, 0, .6)), 0))
        for m in self.moves: m[0].parent = self.U
        l = self.lamp((UX, WALL - .22, F + B.Z), (UX, WALL - .22, 0), 0, .4); self.lit.append((l, 3)); l = self.lamp((UX, WALL - .05, 1.68), (UX, -1, 1.5), 0, .5); self.lit.append((l, 4))

    def pose(self, p):
        """p 0..1: the unit comes together, piece by piece (its own clock runs .9 to 4.4)."""
        t = .85 + 3.6 * p
        for ob, rest, rz, st, du, off, spin in self.moves:
            k = ease((t - st) / du); ob.location, ob.rotation_euler.z = rest + off * (1 - k), rz + spin * (1 - k); show(tree(ob), p > 0 and t >= st)

    def dress(self):
        a = lambda o, d=.8: self.add('dress', o, (0, 0, d)); tw = pbr('tow', 'poly_wool_herringbone', .3, '#fff6ea', value=1.7); g = empty('tr')
        sweep('tb', [(-W + .10, .15, 1.25), (-W + .10, .85, 1.25)], .009, self.gold, sides=12, parent=g); [sweep('tb', [(-W + .034, y, 1.25), (-W + .10, y, 1.25)], .008, self.gold, sides=10, parent=g) for y in (.18, .82)]; R.cushion((.035, .46, .62), (-W + .10, .48, .97), tw, g, .004, .015); a(g, .5)
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, .95); t.location = (-1.02, .55, F + .30); g = empty('pt'); lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#e9e6e0', .5), g, 48).location = (-1.02, .55, F); t.parent = g; a(g)
        a(R.cushion((.75, .48, .018), (UX + .02, 1.05, F + .010), tw, None, .002, .008), .4)
        for i in range(3): a(R.cushion((.30, .22, .06), (1.12, 1.62 - .02 * i, 0), tw, None, .01, .025), .5) if i < 0 else None

    def extra(self, on, night, g):
        v = g.get('seal', 0); tl = g.get('tile', 0); full = g.get('wall', 0) >= 1; self.sq.default_value = min(1, v * 1.4); show(self.sl, v > 0); show(self.low, v > .3); show(self.jw, full); show(tree(self.brush), 0 < v < 1); self.pose(g.get('unit', 0))
        f, x, y = self.sf; f.hide_render = v <= .25
        if v > .25: p = (v - .25) / .75 * 1.2 - .05; t = (Y1 - y) / (Y1 - Y0) + self.sn * .10; h = smooth((p - t) / .03); lift(f, x, y, -.012 + .034 * h); yy = Y1 - (Y1 - Y0) * min(.95, p - .02); self.brush.location = (.45 * math.sin(v * 30), yy, .012)


STEPS = [('pipes', 1), ('plas', .7), ('seal', .8), ('wall', .9), ('tile2+paint+lid+spot', .7), ('sani', .8), ('unit', 1.0), ('dress', .4)]
def P(**k):
    """put(), with the floor tiles under a name of their own so that extra() can see them."""
    k['tile'] = k.pop('tile2', 0); return k
def upto(n): return P(**{m: 1 for names, _ in STEPS[:n] for m in names.split('+')})
DONE = upto(8)


def s_hook(s, u, n):
    p = u / n * 8.2; T = 6.3; k = dict(junk=p < .6); t = 0
    if p < T:
        for names, d in STEPS:
            for m in names.split('+'): k[m] = min(1, max(0, (p - t) / d))
            t += d
        s.put(**P(**k))
    else: q = inout((p - 6.6) / .8); s.put(**DONE, on=q, night=.9 * q)
    s.pan(u, n, (.10, -2.2, 1.62), (.04, -1.95, 1.55), (-.10, 1.5, 1.02), (-.10, 1.5, 1.0), 23.5)

def s_pipes(s, u, n): s.put(junk=1, pipes=min(1, .05 + u / (n - .5))); s.pan(u, n, (.75, -.7, 1.25), (.4, -1.3, 1.35), (-.6, 1.8, .7), (-.1, 1.8, .85), 22)
def s_plas(s, u, n): s.put(pipes=1, dots=u / .7, belts=(u - .5) / .8, plas=min(1, max(0, (u - 1.1) / (n - 1.5)))); s.pan(u, n, (-.7, -1.2, 1.3), (-.4, -1.7, 1.4), (.6, 1.8, 1.15), (.2, 1.8, 1.15), 22)
def s_seal(s, u, n): s.put(pipes=1, plas=1, seal=min(.995, .06 + u / (n - .3))); s.pan(u, n, (-.8, -1.5, 1.7), (-.6, -2.1, 1.75), (.4, 1.5, .55), (.2, 1.2, .5), 22)
def s_tile(s, u, n): s.put(pipes=1, plas=1, seal=1, wall=min(1, .05 + u / (n * .62)), tile=max(0, min(1, (u - n * .5) / (n * .42)))); s.pan(u, n, (.7, -1.5, 1.5), (.3, -2.2, 1.6), (-.3, 1.8, 1.3), (-.1, 1.6, .85), 22)
def s_sani(s, u, n): s.put(**upto(5), sani=min(1, .05 + u / (n - .5))); s.pan(u, n, (-.75, -.9, 1.45), (-.45, -1.4, 1.45), (.55, 1.8, 1.05), (.35, 1.8, 1.05), 22)
def s_unit(s, u, n): s.put(**upto(6), unit=min(1, .02 + u / (n - .6))); s.pan(u, n, (-.25, -.05, 1.35), (-.55, -.35, 1.4), (UX, 1.7, .85), (UX + .02, 1.7, 1.12), 25, (UX, WALL - .4, .8), 5)
def s_end(s, u, n): s.put(**DONE, on=inout((u - .5) / .8), night=.9 * inout((u - .1) / 1.3)); s.pan(u, n, (-.35, -.15, 1.35), (.05, -2.35, 1.55), (UX + .05, 1.7, 1.0), (-.08, 1.5, 1.12), 22)


SHOTS = {'hook': (3.6, '', s_hook), 'pipes': (3.8, '', s_pipes), 'plas': (3.4, '', s_plas), 'seal': (4.0, '', s_seal), 'tile': (4.4, '', s_tile), 'sani': (4.0, '', s_sani), 'unit': (7.0, '', s_unit), 'end': (5.0, '', s_end)}

if __name__ == '__main__': main('bath_build', SHOTS, lambda k: Bathroom())
