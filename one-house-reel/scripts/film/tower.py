"""«كل شباك وراه حكاية»: five floors rise from a bare plot, then the front opens like a doll's house and every window has its story. Usage: see games.py
There is a stair and no lift, on purpose: the lift is what the film asks for."""
from interior import *
from garden import leafy
TEX = lambda n: False
WHO = (0, 5, 2, 1, 6, 7, 4, 3, 9, 8)              # who lives where: the camera meets dinner, a birthday, a pupil, the newcomers

HX, D, FH, N = 4.6, 5.2, 3.1, 5                   # half width, depth, floor height, floors
SX = 1.15                                          # the stair bay's half width
G0 = .35
TOP_ = G0 + N * FH
ROOMS = [(-HX + .12, -SX - .08), (SX + .08, HX - .12)]


class Tower(Plot):
    def __init__(self):
        super().__init__(yard=False); r = self.r = random.Random(5); far = bpy.data.objects['far']; far.data.materials.clear(); far.data.materials.append(self.soilm); x, y = self.gx, self.gy; self.rim = np.clip((-4.2 - y) / .85, 0, 1) ** 2; self.tn = rough_(x, y, 1.6, 5) * .06
        e = np.minimum(np.minimum(HX + .5 - np.abs(x), y + .5), D + .5 - y); self.pt = smooth(e / .5 + .3); self.em = {}; self.lt = []; self.frame(); self.stairs(); self.brick(); self.front(); self.rooms(); self.street_(); self.fillL = light('sf', 'AREA', (-7, -13, 7), (0, 0, 6), 260, 7, '#ffeeda')

    def z(self, k): return G0 + k * FH

    def frame(self):
        c = self.conc; self.lv = []; self.foot = [slab('ft', (x - .7, y - .7, -1.35), (x + .7, y + .7, -.85), c, .02) for x in (-HX + .2, -SX, SX, HX - .2) for y in (.2, D - .2)] + [slab('fs', (x - .16, y - .16, -.86), (x + .16, y + .16, .1), c, .006) for x in (-HX + .2, -SX, SX, HX - .2) for y in (.2, D - .2)] + [slab('tb', (-HX, y - .13, -.55), (HX, y + .13, -.1), c, .006) for y in (.2, D - .2)] + [slab('tb', (x - .13, .2, -.55), (x + .13, D - .2, -.1), c, .006) for x in (-HX + .2, -SX, SX, HX - .2)]
        self.base = [slab('bs', (-HX - .05, -.05, -.1), (HX + .05, D, G0), c, .01)]
        for k in range(N):
            z0 = self.z(k); g = empty('lv', None, (0, 0, z0)); [slab('c', (x - .16, y - .16, 0), (x + .16, y + .16, FH - .20), c, .006, g) for x in (-HX + .2, -SX, SX, HX - .2) for y in (.2, D - .2)]
            for a, b in ((-HX, -SX + .05), (SX - .05, HX)): slab('s', (a, .02, FH - .20), (b, D, FH), c, .006, g)
            slab('s', (-SX, .02, FH - .20), (SX, 1.05, FH), c, .006, g); slab('s', (-SX, D - 1.2, FH - .20), (SX, D, FH), c, .006, g); k == N - 1 and slab('s', (-SX, 1.05, FH - .20), (SX, D - 1.2, FH), c, .006, g); self.lv.append(g)
        self.stf = []
        for k in range(N - 1):
            for x in np.arange(-HX + .5, HX, .85): self.stf.append((k, self.propped(x, .35, FH - .22, self.z(k))))

    def stairs(self):
        """Two flights a floor, seen through the open bay."""
        c = self.conc; m = marble('stm', '#d8cfbf', '#a29682', .25, 1.3); b = self.black; self.st = []; n = 9; rs = FH / (2 * n); g_ = .27
        for k in range(N - 1):
            g = empty('sr', None, (0, 0, self.z(k)))
            for f, (xa, xb, d) in enumerate(((-SX + .1, -.06, 1), (.06, SX - .1, -1))):
                for i in range(n):
                    z = rs * (i + 1) + f * FH / 2; y = 1.10 + i * g_ if f == 0 else 1.10 + n * g_ - (i + 1) * g_; slab('t', (xa, y, z - rs), (xb, y + g_ + .01, z), m, .004, g)
                y0, y1 = (1.10, 1.10 + n * g_); z0, z1 = f * FH / 2, (f + 1) * FH / 2; a, e = ((y0, z0), (y1, z1)) if f == 0 else ((y1, z0), (y0, z1)); mesh('u', [(x, y, z + dz) for x in (xa, xb) for (y, z) in (a, e) for dz in (-.16, 0.0)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 4, 6, 2), (1, 3, 7, 5)], c, g, False)
                xr = -.03 if f == 0 else .03; sweep('hr', [(xr, a[0], a[1] + .95), (xr, e[0], e[1] + .95)], .022, self.wood_(), sides=12, parent=g); [sweep('hb', [(xr, a[0] + (e[0] - a[0]) * t, a[1] + (e[1] - a[1]) * t), (xr, a[0] + (e[0] - a[0]) * t, a[1] + (e[1] - a[1]) * t + .95)], .009, b, sides=6, parent=g) for t in np.linspace(.03, .97, 9)]
            slab('ld', (-SX + .1, 1.10 + n * g_, FH / 2 - .16), (SX - .1, 1.10 + n * g_ + .9, FH / 2), m, .004, g); self.st.append(g)

    def wood_(self): return pbr('oakv', 'oak_veneer_01', .8, value=1.1, rough=.5)

    def brick(self):
        """Side, back and front walls in brick; the front pieces go when the house opens."""
        b = boxmap('bw', 'red_brick_03', 1.25, 1.05); self.bk, self.bf = [], []; self.holes = []
        for a0, a1 in ROOMS: m = (a0 + a1) / 2; self.holes += [(m - 1.05, m + 1.05, .55, 2.45)]
        for k in range(N):
            z = self.z(k); g = empty('bk'); [slab('w', (sorted((s * HX, s * (HX - .12)))[0], .36, z), (sorted((s * HX, s * (HX - .12)))[1], D - .3, z + FH - .2), b, 0, g) for s in (-1, 1)]; slab('w', (-HX + .3, D - .14, z), (HX - .3, D - .02, z + FH - .2), b, 0, g); [slab('w', (s * SX - .05, .36, z), (s * SX + .05, D - .3, z + FH - .2), b, 0, g) for s in (-1, 1)]; self.bk.append(g)
            h = [(a, b_, z + c, z + d) for a, b_, c, d in self.holes] + ([(-.95, .95, z + .5, z + 2.5)] if k else [(-.8, .8, z, z + 2.4)]); f = empty('bf'); self.bf.append(f)
            for a, b_, c, d in tiles_of(-HX + .02, HX - .02, z, z + FH - .2, h): slab('w', (a, .05, c), (b_, .17, d), b, 0, f)

    def front(self):
        """The finished front: plaster, bands, windows, balconies, the glazed stair."""
        pl = bumpy(speckled('fp', '#e6dac5', '#ddd0b9', '#eee4d2', 2, .85, 0, .5, .002), 160, .5, .0015); q, self.pk = coating('fpk', 2, TOP_ + 1.6, -.4, pl, None, .8, wet=4); st = boxmap('hst', 'stone_brick_wall_001', 1.5, 1.35); al, gl = mat('alk', '#1a1c1e', .35, .5), pane(); self.sk, self.win = [], []; wd = pbr('slt', 'walnut_veneer', 1, value=1.3, rough=.5)
        for s in (-1, 1): x0, x1 = sorted((s * HX, s * (HX + .03))); self.sk.append(slab('sd', (x0, 0, G0), (x1, D, TOP_ + .9), q, 0))
        self.sf = []
        for k in range(N):
            z = self.z(k); h = [(a, b_, z + c, z + d) for a, b_, c, d in self.holes] + ([(-.95, .95, z + .5, z + 2.5)] if k else [(-.8, .8, z, z + 2.4)])
            for a, b_, c, d in tiles_of(-HX - .03, HX + .03, z - (.0 if k else .35), z + FH, h): self.sf.append(slab('fr', (a, .015, c), (b_, .05, d), q if k else st, 0))
            for i, (a, b_, c, d) in enumerate(h):
                g = empty('wn'); y = .06; e = d
                for lo, hi in (((a, y, c), (a + .05, y + .07, e)), ((b_ - .05, y, c), (b_, y + .07, e)), ((a + .05, y + .001, c), (b_ - .05, y + .069, c + .05)), ((a + .05, y + .001, e - .05), (b_ - .05, y + .069, e)), (((a + b_) / 2 - .025, y + .001, c + .05), ((a + b_) / 2 + .025, y + .069, e - .05))): slab('wf', lo, hi, al, .002, g)
                slab('wg', (a + .04, y + .03, c + .04), (b_ - .04, y + .036, e - .04), gl, 0, g)
                if i < 2 and k: slab('bc', (a - .25, -.85, c - .24), (b_ + .25, .02, c - .10), self.conc if False else pl, .01, g); sweep('br', arc([(a - .2, .0, c + .72), (a - .2, -.8, c + .72), (b_ + .2, -.8, c + .72), (b_ + .2, .0, c + .72)], .04), .018, wd, sides=12, parent=g); slab('bg', (a - .19, -.81, c - .06), (b_ + .19, -.80, c + .68), gl, 0, g); [slab('bs', (s_ * .0 + x - .004, -.80, c - .06), (x + .004, .0, c + .68), gl, 0, g) for x in (a - .2, b_ + .2) for s_ in (0,)]
                if i < 2: [slab('sl', ((a - .30 - j * .09) if i == 0 else (b_ + .25 + j * .09), -.02, c - .10), ((a - .25 - j * .09) if i == 0 else (b_ + .30 + j * .09), .02, e + .10), wd, .003, g) for j in range(5)]
                self.win.append(g)
        for lo, hi in (((-HX - .1, -.08, TOP_), (HX + .1, .06, TOP_ + .9)), ((-HX - .1, .06, TOP_), (-HX + .06, D, TOP_ + .9)), ((HX - .06, .06, TOP_), (HX + .1, D, TOP_ + .9))): self.sk.append(slab('pp', lo, hi, q, .01))
        g = empty('en'); slab('cn', (-1.5, -1.25, G0 + 2.55), (1.5, .02, G0 + 2.72), mat('cnp', '#2a2c2e', .5), .008, g); [slab('sp', (-1.5 - i * .12, -.9 - i * .30, -.05), (1.5 + i * .12, .02, G0 - .015 - i * .115), marble('stm', '#d8cfbf', '#a29682', .25, 1.3), .005, g) for i in range(3)]; self.win.append(g)

    # ---- ten small lives ----------------------------------------------------------------------
    def glow(self, i):
        m = mat(f'gw{i}', '#ffe2b8', .5); q = m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .60, .27, 1); self.em[i] = q.inputs['Emission Strength']; return m

    def rooms(self):
        r = self.r; cols = ('#d9b98c', '#8fb0a4', '#e8d9c0', '#c98f78', '#93a9bd', '#e2c98f', '#b9c4a2', '#d8c3b4', '#a9b7c9', '#e5d3ae'); wd, wn = self.wood_(), pbr('wal', 'walnut_veneer', .8, value=1.3, rough=.45); self.rm = []; wh, bk = mat('wh', '#f3efe7', .4), self.black; F_ = lambda c, n='fb': bumpy(mat(n + c, c, .95), 90, .6, .003)
        for i in range(2 * N):
            who = WHO[i]; k, s = i // 2, i % 2; a, b = ROOMS[s]; z = self.z(k) + .012; w = b - a; g = empty('rm', None, (a, 0, z)); self.rm.append(g); c = mat(f'wl{i}', cols[i], .9); y1 = 3.4
            slab('fl', (0, .2, -.01), (w, y1, .02), wd if i % 3 else marble('stm', '#d8cfbf', '#a29682', .25, 1.3), 0, g); slab('bw', (0, y1, 0), (w, y1 + .04, FH - .21), c, 0, g); [slab('sw', (x, .2, 0), (x + .02, y1, FH - .21), c, 0, g) for x in (.0, w - .02)]; slab('cl', (0, .2, FH - .24), (w, y1, FH - .215), wh, 0, g); slab('sk', (.02, y1 - .012, .02), (w - .02, y1, .11), wh, 0, g)
            e = self.glow(i); sweep('lw', [(w / 2, 1.7, FH - .24), (w / 2, 1.7, 2.15)], .006, bk, sides=6, parent=g); lathe('ls', [(.03, 2.16), (.20, 1.98), (.196, 1.98), (.026, 2.14)], mat('lsh', '#efe2c8', .8), g, 34).location = (w / 2, 1.7, 0); q = ball('lb', .07, (w / 2, 1.7, 2.03), e, g, (1, 1, 1), 16); l = light('rl', 'POINT', (a + w / 2, 1.5, z + 1.95), (0, 0, 0), 0, .12, '#ffb870'); self.lt.append(l)
            S = lambda n, lo, hi, m, bv=.01: slab(n, lo, hi, m, bv, g)
            sofa = lambda x, y, m: (S('so', (x, y, .10), (x + 1.7, y + .75, .42), m, .05), S('so', (x, y + .55, .30), (x + 1.7, y + .80, .85), m, .06), S('so', (x - .12, y, .10), (x + .06, y + .78, .62), m, .05), S('so', (x + 1.64, y, .10), (x + 1.82, y + .78, .62), m, .05))
            pers = lambda x, y, z_, h, m, sk='#b98a66': (sweep('pb', [(x, y, z_), (x, y, z_ + h * .52)], h * .115, m, sides=14, parent=g), ball('ps', h * .115, (x, y, z_ + h * .52), m, g, (1, 1, .9), 16), ball('ph', h * .085, (x, y, z_ + h * .72), mat('skn' + sk, sk, .7), g, (1, 1, 1.15), 18), ball('pr', h * .092, (x, y + .012, z_ + h * .745), mat('hair', '#2a1d16', .8), g, (1, 1, .95), 16))
            if who == 0: sofa(.35, 2.4, F_('#3f5f74')); S('rg', (.3, 1.2, .02), (2.3, 2.3, .032), F_('#d8c4a0'), .002); S('tv', (.06, 1.2, .9), (.10, 2.2, 1.5), bk); pers(.85, 2.62, .40, 1.2, F_('#b5523f')); pers(1.45, 2.62, .40, 1.1, F_('#7a5a86')); S('tb', (.8, 1.55, .28), (1.6, 2.0, .33), wn)
            if who == 1:       # dinner
                S('tb', (.7, 1.5, .70), (2.5, 2.4, .75), wn); [S('tl', (x, y, .02), (x + .06, y + .06, .70), wn, .003) for x in (.75, 2.39) for y in (1.55, 2.29)]; [pers(x, y, .42, 1.15, F_(q_)) for x, y, q_ in ((1.05, 2.62, '#4d7a5c'), (1.65, 2.62, '#c98b3a'), (2.2, 2.62, '#a3473a'), (.45, 1.95, '#39506b'))]; [lathe('pl', [(.001, 0), (.11, .0), (.13, .016), (.001, .006)], wh, g, 24).__setattr__('location', (x, y, .75)) for x, y in ((1.05, 2.2), (1.65, 2.2), (2.2, 2.2), (1.0, 1.75))]; ball('bw', .12, (1.6, 1.9, .80), F_('#c7785a'), g, (1, 1, .6), 18)
            if who == 2: S('bd', (.35, 1.9, .02), (2.3, 3.3, .42), wd); S('bm', (.40, 1.95, .42), (2.25, 3.25, .60), wh, .06); S('bq', (.36, 1.9, .55), (2.3, 2.85, .67), F_('#5d93b5'), .05); [S('bp', (x, 2.92, .60), (x + .7, 3.24, .74), wh, .06) for x in (.5, 1.4)]; S('hd', (.3, 3.32, .3), (2.35, 3.39, 1.25), wd); S('cb', (2.6, 2.7, .02), (3.15, 3.38, 2.2), wn)
            if who == 3:       # a child's room
                S('bd', (.2, 2.2, .02), (1.9, 3.1, .35), wd); S('bq', (.22, 2.2, .35), (1.88, 3.08, .50), F_('#e0a43a'), .05); S('ds', (2.2, 2.7, .66), (3.2, 3.3, .70), wd); S('dl', (2.24, 2.75, .02), (2.30, 3.25, .66), wh); S('dr', (3.1, 2.75, .02), (3.16, 3.25, .66), wh); pers(2.65, 2.45, .36, .95, F_('#cf5b45')); [S('bk', (.7 + j * .16, 1.4 + (j % 2) * .2, .03), (.82 + j * .16, 1.52 + (j % 2) * .2, .15), F_(c_), .008) for j, c_ in enumerate(('#cf5b45', '#3f7fa8', '#e6b13c', '#5f8f6b'))]; [ball('st', .05, (.5 + j * .42, 3.36, 1.7 + .2 * (j % 2)), F_('#f4e3a4'), g, (1, .2, 1), 10) for j in range(6)]
            if who == 4:       # a library and its reader
                r2 = random.Random(8); S('sh', (.15, 3.05, .02), (3.0, 3.38, .06), wn); [S('sh', (.15, 3.05, h), (3.0, 3.38, h + .03), wn, .002) for h in (.5, .95, 1.4, 1.85, 2.3)]; [S('sv', (x, 3.05, .02), (x + .03, 3.38, 2.33), wn, .002) for x in (.15, 1.1, 2.05, 2.97)]
                for h in (.06, .53, .98, 1.43, 1.88):
                    x = .2
                    while x < 2.9: q_ = r2.uniform(.03, .07); S('b', (x, 3.12, h), (x + q_ - .004, 3.34, h + r2.uniform(.24, .37)), F_(('#b5523f', '#2f5d78', '#d8a13a', '#5f8f6b', '#e9dfc9', '#7a4a63')[r2.randrange(6)]), .002); x += q_ + (.10 if r2.random() < .06 else 0)
                S('ar', (1.2, 1.7, .10), (2.0, 2.4, .45), F_('#8a5a3c'), .07); S('ar', (1.2, 2.25, .3), (2.0, 2.5, 1.0), F_('#8a5a3c'), .07); pers(1.6, 2.05, .42, 1.15, F_('#e2d6be'), '#c99c78')
            if who == 5: S('kc', (.1, 2.75, .02), (3.1, 3.38, .86), F_('#4e6b5e'), .006); S('kt', (.08, 2.70, .86), (3.12, 3.38, .90), wh, .004); S('ku', (.1, 3.02, 1.45), (2.0, 3.38, 2.15), F_('#4e6b5e'), .006); S('fr', (2.55, 2.7, .02), (3.15, 3.38, 1.9), mat('frg', '#cfd3d5', .3, .8)); pers(1.2, 2.45, .02, 1.62, F_('#d08a5b')); lathe('pt', [(.001, 0), (.12, 0), (.12, .14), (.11, .14), (.001, .01)], mat('pot', '#b0412e', .3), g, 26).location = (1.15, 3.0, .90)
            if who == 6:       # a party: balloons and a cake
                S('tb', (1.0, 1.7, .70), (2.2, 2.4, .75), wh); S('tc', (.98, 1.68, .40), (2.22, 2.42, .74), F_('#e9c1b4'), .01); lathe('ck', [(.001, 0), (.18, 0), (.18, .13), (.12, .13), (.12, .24), (.001, .24)], F_('#fbeee0'), g, 34).location = (1.6, 2.05, .75); [ball('bl', .15, (.35 + j * .36, 2.95 - .1 * (j % 2), 2.0 + .22 * ((j * 7) % 3) / 2), mat('blm' + c_, c_, .2, coat=.8), g, (1, 1, 1.2), 22) for j, c_ in enumerate(('#d8405a', '#f2b632', '#3f7fa8', '#8a5bb0', '#5f9f6b', '#e07a3a', '#d8405a', '#f2b632'))]; [pers(x, 2.75, .02, h, F_(c_)) for x, h, c_ in ((.9, 1.5, '#39506b'), (1.6, 1.0, '#e6b13c'), (2.35, 1.55, '#8a3f4a'))]
            if who == 7:       # someone plays the piano
                S('pn', (.5, 2.75, .02), (2.1, 3.30, 1.15), bk, .01); S('pk', (.52, 2.50, .62), (2.08, 2.80, .72), bk, .008); S('ky', (.58, 2.505, .72), (2.02, 2.66, .735), wh, .001); S('sl', (.95, 2.0, .38), (1.65, 2.3, .46), wn, .01); pers(1.3, 2.15, .44, 1.15, F_('#c4b8a4'), '#9a6e4e'); S('pc', (2.4, 3.36, 1.2), (3.0, 3.39, 2.0), F_('#3f5f74'))
            if who == 8:       # plants everywhere
                [ (lathe('po', [(.001, 0), (.12, 0), (.16, .26), (.14, .26), (.001, .2)], F_('#b5714a'), g, 24).__setattr__('location', (x, y, .02 + h)), [sweep('lf', arc([(x, y, .25 + h), (x + .16 * math.cos(q_), y + .16 * math.sin(q_), .62 + h), (x + .36 * math.cos(q_), y + .36 * math.sin(q_), .52 + h + .2 * (j % 3))], .1), .020, mat(f'lf{j % 3}', ('#3f7a3a', '#5a9a48', '#2f6235')[j % 3], .6), sides=8, parent=g) for j, q_ in enumerate(np.linspace(0, 6, 11))]) for x, y, h in ((.4, 2.9, 0), (1.0, 3.0, .45), (2.7, 2.9, 0), (2.1, 3.0, .7), (.45, 1.2, 0))]; S('sa', (.8, 2.85, .30), (2.4, 3.2, .45), wd); S('sb', (1.9, 2.85, .45), (2.35, 3.2, .72), wd); pers(1.5, 2.3, .02, 1.6, F_('#6d86a0'))
            if who == 9:       # two people packing boxes: they have just moved in
                [S('bx', (x, y, h), (x + s_, y + s_ * .8, h + s_ * .8), F_('#b98d5f'), .004) for x, y, h, s_ in ((.3, 2.6, .02, .6), (.38, 2.65, .50, .5), (1.0, 2.8, .02, .55), (2.4, 2.4, .02, .65), (2.5, 2.5, .54, .45), (1.6, 1.6, .02, .5))]; pers(1.75, 2.6, .02, 1.65, F_('#a3473a')); pers(2.15, 2.6, .02, 1.55, F_('#3f6a5a'), '#c99c78')
        # the stair's own lamps, one a floor
        self.sl = [light('sl', 'POINT', (0, .62, self.z(k) + 2.25), (0, 0, 0), 0, .1, '#ffcf98') for k in range(N)]

    def street_(self):
        self.pv = slab('pv', (-9, -4.4, -.14), (9, -.6, .02), boxmap('pvs', 'concrete_pavement', 1.6, 1.1), .01); self.gd = [plant(i * 1.7) for i in range(6)]
        for i, t in enumerate(self.gd): big(t, (1.0, .8, 1.2)[i % 3]); t.location = ((-4.2, -3.2, -2.3, 2.3, 3.2, 4.2)[i], -.75, 0)
        road = boxmap('rd', 'asphalt_02', 2.2, .9) if TEX('asphalt_02') else bumpy(speckled('rd', '#3a3b3d', '#303133', '#48494c', 30, .9, .1, .9, .002), 90, .6, .003); wh = mat('lin', '#e9e6dc', .7); self.rd = [slab('rd', (-40, -12.2, -.2), (40, -4.55, -.10), road, 0), slab('kb', (-40, -4.56, -.2), (40, -4.38, .03), self.conc, .01), slab('pw', (-40, -4.39, -.16), (-8.99, -.6, .015), self.pv.data.materials[0], 0), slab('pw', (8.99, -4.39, -.16), (40, -.6, .015), self.pv.data.materials[0], 0)] + [slab('ln', (x, -8.45, -.10), (x + 1.8, -8.30, -.095), wh, 0) for x in np.arange(-30, 30, 3.6)]
        self.gl3 = []
        for x in (-6.6, 6.6):
            g = empty('stl', None, (x, -3.9, 0)); sweep('p', arc([(0, 0, 0), (0, 0, 6.2), (-.9 if x > 0 else .9, -.2, 6.5)], .5), .055, self.black, sides=16, parent=g); hx = -.95 if x > 0 else .95; slab('h', (hx - .3, -.32, 6.44), (hx + .3, -.08, 6.52), self.black, .02, g); m = mat('slb', '#fff0d8', .4); q = m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .72, .42, 1); self.gk = q.inputs['Emission Strength']; slab('hb', (hx - .26, -.30, 6.425), (hx + .26, -.10, 6.44), m, 0, g); self.gl3.append(self.lamp((x + hx, -4.1, 6.38), (x + hx * 1.5, -4.3, 0), 0, .4)); self.rd += tree(g)
        for i, (x, y) in enumerate(((-7.6, -2.2), (7.8, -2.0))): 
            if i == 0: t0 = t = asset('jacaranda_tree', (0, 0, 0), 0, 1); big(t, 5.4); leafy(t)
            else:
                bpy.context.view_layer.update(); t = empty('t2'); t.scale = t0.scale * 1.12; t.rotation_euler.z = 2.1; inv = t0.matrix_world.inverted()
                for o in tree(t0):
                    if o.type == 'MESH': q = bpy.data.objects.new('t2', o.data); bpy.context.scene.collection.objects.link(q); q.parent = t; q.matrix_local = inv @ o.matrix_world
                [setattr(o, 'location', (-7.6, -2.2, 0)) for o in (t0,)]
            self.rd += tree(t) if i else []; t.location = (x, y, 0)
        self.rd += tree(t0)
        self.scf = []; g = self.galv
        for x in np.arange(-HX - .2, HX + .5, 1.85): self.scf += [sweep('sc', [(x, y, 0), (x, y, TOP_ + .6)], .024, g, sides=10) for y in (-1.25, -.35)]
        for k in range(N + 1): z = min(TOP_ + .3, self.z(k) + .9); self.scf += [sweep('sc', [(-HX - .3, y, z), (HX + .3, y, z)], .022, g, sides=10) for y in (-1.25, -.35)] + [slab('sd', (-HX - .2, -1.2, z + .02), (HX + .2, -.4, z + .06), self.timber, .004)]

    def put(self, dig=0, rise=0, brick=0, scaf=0, skin=0, win=0, op=0, lamps=None, night=0, u=0, props=True):
        """rise in floors; op opens the front; lamps: ten values."""
        d = dig * (rise <= 0); lift(self.soil, self.gx, self.gy, (self.tn * .7 - .03) * (1 - self.rim) - .102 * self.rim - 1.35 * self.pt * d * (1 - self.rim)); n = len(self.foot); [setattr(o, 'hide_render', not dig * 2 - 1 > i / n) for i, o in enumerate(self.foot)]; show(self.base, rise > 0)
        for k, g in enumerate(self.lv): t = min(1, max(0, rise - k)); show(tree(g), t > 0); g.location.z = self.z(k) + 1.3 * (1 - ease(t))
        for k, g in enumerate(self.st): show(tree(g), rise >= k + 1.6)
        for k, g in self.stf: show(tree(g), props and rise > k + .2 and brick <= k * .2)
        for k in range(N): t = min(1, max(0, brick * N - k)); show(tree(self.bk[k]), t > 0); show(tree(self.bf[k]), t > .3 and op < 1 and (op <= 0)); self.bf[k].location = (0, 0, 0)
        show(self.scf, scaf > 0 and op <= 0); self.pk.default_value = skin; show(self.sk + self.sf, skin > 0); m = len(self.win)
        for i, g in enumerate(self.win): show(tree(g), win * m > i)
        k = inout(op)
        for o in self.sf + [q for g in self.win for q in tree(g) if q.type != 'EMPTY']: 
            if op > 0: o.hide_render = k > .02 and True
        for g in self.rm: show(tree(g), win > 0)
        L = lamps or [0] * (2 * N)
        for i, v in enumerate(L): self.em[i].default_value = .2 + 14 * v; self.lt[i].data.energy = 34 * v
        s = max(L); 
        for l in self.sl: l.data.energy = 60 * s * (rise >= N)
        show([self.pv] + self.rd + [o for t in self.gd for o in tree(t)], win >= 1); self.gk.default_value = 20 * (night > .3); [setattr(l.data, 'energy', 160 * (night > .3)) for l in self.gl3]; self.night(night); self.fillL.data.energy = 260 * (1 - night) + 2.5 * night

    def shoot(self, u, n, c0, c1, a0, a1, lens, focus=None, f=9): k = inout(u / n); self.look(mixv(c0, c1, k) + self.hand(u, .02), mixv(a0, a1, k), lens, focus or a1, f)


ALL = dict(rise=5, brick=1, skin=1, win=1, props=False)
ORDER = (3, 6, 1, 8, 5, 0, 7, 2, 9, 4)


def lit(t, gap=.22): return [min(1, max(0, (t - ORDER.index(i) * gap) / .12)) for i in range(2 * N)]


def s_hook(s, u, n): s.put(**ALL, night=.90, lamps=lit(u - .15, .26), u=u); s.shoot(u, n, (-3.2, -17.5, 1.9), (-1.6, -16.0, 2.4), (0, 0, 8.6), (0, 0, 8.3), 21)
def s_found(s, u, n): v = u / n; s.put(dig=min(1, .2 + v / .75), u=u); s.shoot(u, n, (-6.0, -6.6, 4.2), (-4.6, -5.4, 4.6), (.1, 2.2, -.9), (0, 2.5, -1.2), 23)
def s_rise(s, u, n): v = u / n; s.put(rise=5 * min(1, .06 + v / .9), u=u); s.shoot(u, n, (-5.8, -11.5, 1.7), (-7.0, -16.8, 2.6), (.2, 1, 3.0), (0, 1, 8.2), 21)
def s_brick(s, u, n): v = u / n; s.put(rise=5, brick=min(1, .04 + v / .85), u=u); s.shoot(u, n, (6.6, -13.6, 2.0), (5.0, -14.8, 4.6), (-.2, 0, 6.6), (0, 0, 7.8), 21)
def s_skin(s, u, n): v = u / n; s.put(rise=5, brick=1, props=False, scaf=v < .60, skin=min(1, .05 + v / .52), win=min(1, max(0, (v - .60) / .34)), u=u); s.shoot(u, n, (-5.4, -14.6, 3.2), (-3.6, -15.6, 2.3), (0, 0, 8.0), (0, 0, 8.0), 21)
def s_open(s, u, n): v = u / n; s.put(**ALL, op=1 if v > .16 else 0, night=.55, lamps=[1] * 10, u=u); s.shoot(u, n, (0, -16.4, 7.4), (0, -13.4, 8.4), (0, 0, 8.1), (0, 0, 8.4), 21)
def s_lives(s, u, n):
    s.put(**ALL, op=1, night=.6, lamps=[1] * 10, u=u); v = min(3.0, max(0, u / n * 4.1 - .45)); i = min(2, int(v)); k = i + inout(min(1, max(0, (v - i - .1) / .72))); X, Z = (2.75, -2.75, 2.75, -2.75), (4.95, 8.05, 11.15, 14.25); q = lambda A: A[int(k)] + (A[min(3, int(k) + 1)] - A[int(k)]) * (k - int(k)); x, z = q(X), q(Z)
    s.look(Vector((x * .86, -5.2, z + .15)) + s.hand(u, .02), (x, 2, z - .05), 21, (x, 2, z), 9)
def s_end(s, u, n): s.put(**ALL, night=.92, lamps=[1] * 10, u=u); s.shoot(u, n, (2.2, -13.5, 2.2), (.8, -18.2, 2.2), (0, 0, 7.4), (0, 0, 8.6), 21)


SHOTS = {'hook': (4.17, '', s_hook), 'found': (3.59, '', s_found), 'rise': (3.5, '', s_rise), 'brick': (3.17, '', s_brick), 'skin': (3.67, '', s_skin), 'open': (3.59, '', s_open), 'lives': (5.34, '', s_lives), 'end': (4.92, '', s_end)}

if __name__ == '__main__': main('tower', SHOTS, lambda k: Tower())
