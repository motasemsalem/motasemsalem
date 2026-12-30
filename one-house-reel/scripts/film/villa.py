"""«البيت كله»: a two-storey house from the first dig to its first night. Usage: see games.py"""
from plot import *
from facade import tiles_of, sweep_sheet

W, DP = 3.6, 5.0                       # half width, depth
F = (.12, 3.15, 6.25); PAR = 7.0       # floor levels, parapet
XS, YS, C, D = (-W + .15, 0, W - .15), (.15, DP - .15), .15, .17
FB, FT, FW = -1.42, -.98, .66          # a footing: its bottom, top, half width
FRONT = dict(door=(-2.75, -1.55, .12, 2.55), low=(.55, 3.0, .12, 2.55), balc=(-3.0, -.55, 3.17, 5.60), up=(.75, 2.75, 4.05, 5.60))
SIDE = dict(s1=(1.2, 2.9, 1.0, 2.55), s2=(1.5, 3.4, 4.05, 5.60))
HF, HS = list(FRONT.values()), list(SIDE.values()); BX = (-W, -.22)


def pane():
    """Window glass that stays see-through from the side: a facing-based sheen on the outer face only."""
    m = bpy.data.materials.new('pane'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    t, g, x, w, r, geo, o = (n.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfGlossy', 'MixShader', 'LayerWeight', 'MapRange', 'NewGeometry', 'OutputMaterial'))
    t.inputs[0].default_value, g.inputs['Roughness'].default_value, w.inputs[0].default_value = (.80, .87, .88, 1), .02, .35
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .07, .42; q = n.new('ShaderNodeMath'); q.operation = 'SUBTRACT'; q.inputs[0].default_value = 1; e = n.new('ShaderNodeMath'); e.operation = 'MULTIPLY'
    l.new(w.outputs['Facing'], r.inputs[0]); l.new(geo.outputs['Backfacing'], q.inputs[1]); l.new(r.outputs[0], e.inputs[0]); l.new(q.outputs[0], e.inputs[1]); l.new(e.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    return m


class Villa(Plot):
    def __init__(self):
        super().__init__(); r = random.Random(3)
        for o in [*self.stuff.children]:
            if o.location.length < .01 or o.location.y > -2 or abs(o.location.x) > 3.4: o.location.z = -50
            else: o.location.x += 3.6; o.location.y -= .5
        x, y = self.gx, self.gy
        d = np.hypot(np.maximum(np.maximum(-W - .75 - x, x - W - .75), 0), np.maximum(np.maximum(-.75 - y, y - DP - .75), 0)) + rough_(x, y, 1.6, 5) * .14
        self.dist = d; self.pit = -1.58 * smooth(1 - d / .62) + rough_(x, y, 2.2, 21) * .05
        self.pile = (.95 * np.exp(-(((x - 5.9) / .7) ** 2 + ((y - 4.6) / 1.6) ** 2)) + .8 * np.exp(-(((x + 5.9) / .6) ** 2 + ((y - 7.3) / 1.0) ** 2))) * (1 + rough_(x, y, 2.0, 40) * .35)
        far = bpy.data.objects['far']; far.data.materials.clear(); far.data.materials.append(self.soilm); self.rim = np.clip((-4.2 - y) / .85, 0, 1) ** 2
        self.front = np.where((np.abs(x) < 5.4) & (y < 6.4), -.06, self.flat)
        self.base(); self.frame(); self.walls(); self.skin(); self.clad(); self.alu(); self.garden(); self.lamps()

    # ---------- under the ground ----------
    def base(self):
        lean = bumpy(boxmap('lean', 'concrete_floor_02', 1.2, 1.5, .2), 50, .6, .008); tarm = bumpy(mat('tar', '#0e0e10', .28), 45, .7, .006); L = FW - .05
        self.blind, self.fmesh, self.fside, self.fwet, self.foot, self.stub, self.tar = [], [], [], [], [], [], []
        bar = sweep('fb', arc([(-L, 0, .28), (-L, 0, 0), (L, 0, 0), (L, 0, .28)], .05), .009, self.steel, True, 8); bar.location = (0, 0, -50)
        tq, self.tk = coating('tark', 2, FB, FT + .5, tarm, noise_scale=4)
        for cx in XS:
            for cy in YS:
                self.blind.append(slab('bl', (cx - FW - .12, cy - FW - .12, FB - .1), (cx + FW + .12, cy + FW + .12, FB), lean, .015))
                for k in range(9):
                    t = -L + .03 + k * (2 * L - .06) / 8; self.fmesh += [(copy(bar, (cx, cy + t, FB + .06)), k / 18), (copy(bar, (cx + t, cy, FB + .078), (0, 0, math.pi / 2)), .5 + k / 18)]
                for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = FW + .003
                    for j in range(3):
                        z = FB + j * .16; self.fside.append(slab('fs', (min(sx * q, sx * (q + .025)) + cx, cy - q - .06, z) if sx else (cx - q - .03, min(sy * q, sy * (q + .025)) + cy, z), (max(sx * q, sx * (q + .025)) + cx, cy + q + .06, z + .156) if sx else (cx + q + .03, max(sy * q, sy * (q + .025)) + cy, z + .156), self.timber, .003))
                g = field('fw', (50, 50), cx - FW, cx + FW, cy - FW, cy + FW, self.wetc); self.fwet.append((*g, rough_(g[1], g[2], 9, 2, 5), rough_(g[1], g[2], 26, 7, 3)))
                self.foot.append(slab('ft', (cx - FW, cy - FW, FB), (cx + FW, cy + FW, FT), self.conc, .012)); self.stub.append(slab('stb', (cx - C, cy - C, FT), (cx + C, cy + C, .1), self.conc, .006))
                self.tar += [slab('tr', (cx - FW - .004, cy - FW - .004, FB), (cx + FW + .004, cy + FW + .004, FT + .004), tq, .012), slab('tr', (cx - C - .004, cy - C - .004, FT), (cx + C + .004, cy + C + .004, FT + .5), tq, .006)]
        c = self.conc; self.gb = [slab('gb', (-W, y - .13, -.36), (W, y + .13, .02), c, .008) for y in YS] + [slab('gb', (x - .13, .1, -.36), (x + .13, DP - .1, .02), c, .008) for x in XS]
        self.gslab = [slab('gs', (-W, 0, -.05), (W, DP, F[0]), c, .008)]

    # ---------- the frame ----------
    def cage(self, h):
        K = C - .035; hoop = sweep('hoop', arc([(K, -K, 0), (K, K, 0), (-K, K, 0), (-K, -K, 0), (K, -K, 0), (K, K, .008)], .018), .0045, self.wire, sides=6); bar = sweep('cb', [(0, 0, 0), (0, 0, h)], .009, self.steel, True, 8); hoop.location = bar.location = (0, 0, -50)
        return [(bar, (a, b, 0)) for a in (-K, 0, K) for b in (-K, 0, K) if a or b], [(hoop, (0, 0, .08 + i * .15)) for i in range(int((h - .1) / .15))]

    def frame(self):
        c, r = self.conc, random.Random(8); self.st = []
        bars0, hoops0 = self.cage(1.9)
        self.starter = [copy(o, (cx + a, cy + b, FB + .1 + z)) for cx in XS for cy in YS for o, (a, b, z) in bars0 + hoops0]
        for s in (0, 1):
            z0, z1 = F[s], F[s + 1]; q = dict(cage=[], form=[], col=[], prop=[], deck=[], edge=[], mesh=[], slab=[]); self.st.append(q); bars, hoops = self.cage(z1 - z0 + .55); lo = z1 - .48
            for cx in XS:
                for cy in YS:
                    q['cage'] += [(copy(o, (cx + a, cy + b, z0 + z)), z / 3.6) for o, (a, b, z) in bars + hoops]
                    q['col'].append(slab('col', (cx - C, cy - C, z0 - .02), (cx + C, cy + C, lo + .02), c, .007))
                    for sx, sy in ((0, -1), (-1, 0), (1, 0), (0, 1)):
                        g = empty('face'); t = C + .018; f = lambda a0, a1, n0, n1, a, b, m, bv=.002: slab('f', (cx + a0, cy + min(sy * n0, sy * n1), a) if sy else (cx + min(sx * n0, sx * n1), cy + a0, a), (cx + a1, cy + max(sy * n0, sy * n1), b) if sy else (cx + max(sx * n0, sx * n1), cy + a1, b), m, bv, g)
                        w = t if sy else C; f(-w, w, C, t, z0, lo, self.ply)
                        for a in (-.11, 0, .11): f(a - .022, a + .022, t, t + .045, z0 + .02, lo - .03, self.timber)
                        for i in range(5): z = z0 + .22 + i * .5 + (0 if sy else .05); f(-.33, .33, t + .045, t + .054, z, z + .045, self.galv); f(-.24, -.216, t + .05, t + .075, z - .03, z + .08, self.prop); f(.216, .24, t + .05, t + .075, z - .03, z + .08, self.prop)
                        q['form'].append((g, (sx, sy)))
            u = z1 - D - .018
            for x in (-2.7, -1.75, -.85, .85, 1.75, 2.7):
                for y in (.75, 1.95, 3.15, 4.3): q['prop'].append(self.propped(x, y, u - .20 - z0, z0))
            for x in (-2.6, -1.4, -.5, .5, 1.4, 2.6): q['prop'].append(self.propped(x, .12, lo - .02 - z0, z0))
            for y in (1.0, 2.1, 3.2, 4.2): q['prop'].append(self.propped(-W + .15, y, lo - .02 - z0, z0))
            for y in (.75, 1.95, 3.15, 4.3): q['deck'].append(slab('mn', (-W + .3, y - .04, u - .20), (W - .3, y + .04, u - .10), self.timber, .004))
            for i in range(17): x = -W + .34 + i * .4075; q['deck'].append(slab('jo', (x - .03, .3, u - .10), (x + .03, DP - .3, u), self.dirty, .004))
            for i in range(6):
                for j in range(2): x = -W + .3 + i * 1.1; q['deck'].append(slab('sh', (x + .002, .3 + j * 2.2, u), (x + 1.098, .298 + (j + 1) * 2.2, u + .018), self.ply, .001))
            T = z1 + .03; E = q['edge']
            for a, b in (((-W - .02, -.02, lo - .02), (W + .02, 0, T)), ((-W - .02, 0, lo - .02), (-W, DP, T)), ((W, 0, lo - .02), (W + .02, DP, T)), ((-W, DP, lo - .02), (W, DP + .02, T)), ((-W, 0, lo - .02), (W, .3, lo)), ((-W, .3, lo - .02), (-W + .3, DP, lo)), ((W - .3, .3, lo - .02), (W, DP, lo)), ((-W + .3, .3, lo), (W - .3, .318, u))): E.append(slab('ed', a, b, self.ply, .001))
            for i in range(17): x = -W + .1 + i * .4375; E.append(slab('wl', (x - .025, -.07, lo - .08), (x + .025, -.02, T + .02), self.timber, .003))
            for i in range(12): y = .1 + i * .435; E.append(slab('wl', (-W - .07, y - .025, lo - .08), (-W - .02, y + .025, T + .02), self.timber, .003))
            E += [slab('lg', (-W - .1, -.11, lo - .08), (W + .1, -.07, lo - .01), self.dirty, .004), slab('lg', (-W - .11, -.1, lo - .15), (-W - .07, DP, lo - .08), self.dirty, .004)]
            bx = sweep('sx', [(-W + .04, 0, 0), (W - .04, 0, 0)], .007, self.steel, sides=6); by = sweep('sy', [(0, .04, 0), (0, DP - .04, 0)], .007, self.steel, sides=6); bx.location = by.location = (0, 0, -50)
            q['mesh'] = [(copy(bx, (r.gauss(0, .01), .06 + i * (DP - .12) / 27, z1 - D + .035)), .5 * i / 28) for i in range(28)] + [(copy(by, (-W + .06 + i * (2 * W - .12) / 39, r.gauss(0, .01), z1 - D + .049)), .5 + .45 * i / 40) for i in range(40)]
            for y in YS:
                for a in (-.1, .1):
                    for z in (lo + .04, z1 - .06): q['mesh'].append((copy(bx, (0, y + a, z)), .05))
            q['slab'] = [slab('sl', (-W, 0, z1 - D), (W, DP, z1), c, .008), slab('bm', (-W, 0, lo), (W, .3, z1 - D + .001), c, .006), slab('bm', (-W, DP - .3, lo), (W, DP, z1 - D + .001), c, .006)] + [slab('bm', (x - .15, .3, lo), (x + .15, DP - .3, z1 - D + .001), c, .006) for x in XS]
            g = field('wet', (220, 150), -W + .002, W - .002, .002, DP - .002, self.wetc); q['wet'] = g; q['wn'] = (rough_(g[1], g[2], 5, 31, 6), rough_(g[1], g[2], 22, 37, 4)); q['top'] = z1
        self.balc = [slab('ba', (BX[0], -1.15, F[1] - .16), (BX[1], .1, F[1]), c, .006)]
        bars, hoops = self.cage(.75); self.tops = [copy(o, (cx + a, cy + b, F[2] - .05 + z)) for cx in XS for cy in YS for o, (a, b, z) in bars + hoops]

    # ---------- brickwork ----------
    def walls(self):
        self.rows = []
        for s in (0, 1):
            z0, z1 = F[s], F[s + 1] - .48; a = self.wall('x', -W + .3, W - .3, BD / 2, z0, z1, HF, 3 + s); b = self.wall('y', .3, DP - .3, -W + BD / 2, z0, z1, HS, 8 + s)
            for (z, p), (_, q) in zip(a, b): self.rows.append((s, p[:], q[:]))
        a = self.wall('x', -W, W, BD / 2, F[2], PAR, (), 12); b = self.wall('y', .12, DP, -W + BD / 2, F[2], PAR, (), 14); e = self.wall('y', .12, DP, W - BD / 2, F[2], PAR, (), 15)
        for (z, p), (_, q), (_, w) in zip(a, b, e): self.rows.append((2, p[:], q + w))
        rb = boxmap('rbrick', 'red_brick_03', 1.35, 1.9, 1.0); self.rest = [slab('bk', (W - .12, .3, F[s]), (W, DP - .3, F[s + 1] - .47), rb, 0) for s in (0, 1)] + [slab('bk', (-W + .3, DP - .12, F[s]), (W - .3, DP, F[s + 1] - .47), rb, 0) for s in (0, 1)] + [slab('bk', (-W, DP - .12, F[2]), (W, DP, PAR), rb, 0)]
        self.lint = [slab('li', (h[0] - .18, -.003, h[3]), (h[1] + .18, .13, h[3] + .12), self.conc, .005) for h in HF] + [slab('li', (-W - .003, h[0] - .18, h[3]), (-W + .13, h[1] + .18, h[3] + .12), self.conc, .005) for h in HS]

    def coat(self, name, m, d, z0, z1, lo, hi, scale, wet):
        """A coat over the front, the left side and the balcony, reveals included."""
        q, k = coating(name, 2, lo, hi, m, None, scale, wet=wet); obs = [slab(name, (a, -d, c), (b, -.001, e), q, 0) for a, b, c, e in tiles_of(-W - d, W + d, z0, z1, HF)] + [slab(name, (-W - d, a, c), (-W - .001, b, e), q, 0) for a, b, c, e in tiles_of(0, DP + d, z0, z1, HS)]
        obs += [slab(name, (W + .001, 0, z0), (W + d, DP, z1), q, 0), slab(name, (-W, .12, F[2]), (W, .12 + d, z1), q, 0), slab(name, (-W + .12, .12, F[2]), (-W + .12 + d, DP, z1), q, 0), slab(name, (-W - d, -d, z1), (W + d, .12 + d, z1 + .012), q, 0), slab(name, (-W - d, .1, z1), (-W + .12 + d, DP, z1 + .012), q, 0)]
        for h in HF: obs += [slab(name, a, b, q, 0) for a, b in (((h[0], -d, h[2]), (h[0] + .014, .13, h[3])), ((h[1] - .014, -d, h[2]), (h[1], .13, h[3])), ((h[0], -d, h[3] - .014), (h[1], .13, h[3])), ((h[0], -d, h[2]), (h[1], .13, h[2] + .010)))]
        for h in HS: obs += [slab(name, a, b, q, 0) for a, b in (((-W - d, h[0], h[2]), (-W + .13, h[0] + .014, h[3])), ((-W - d, h[1] - .014, h[2]), (-W + .13, h[1], h[3])), ((-W - d, h[0], h[3] - .014), (-W + .13, h[1], h[3])), ((-W - d, h[0], h[2]), (-W + .13, h[1], h[2] + .014)))]
        obs.append(slab(name, (BX[0] - d, -1.15 - d, F[1] - .16 - d), (BX[1] + d, 0, F[1] + d), q, .003)); return obs, k

    def skin(self):
        paint = bumpy(speckled('paintw', '#f1ece2', '#ede7db', '#f5f1e8', 2, .8, 0, .5, .002), 240, .35, .0009)
        self.plo, self.pk = self.coat('plas', self.plas, .022, 0, PAR, PAR + .4, -.1, 2.0, 4); self.pao, self.ck = self.coat('paint', paint, .0235, 0, PAR, PAR + .4, -.1, 4, 4); self.white = mat('white', '#efeae0', .6)
        self.inner = [self.lamp((x, 2.4, z), (x, 2.5, z - 2), 0, .9, '#ffc58a') for x, z in ((-1.8, 2.6), (1.8, 2.6), (-1.8, 5.7), (1.8, 5.7))]; self.inner += [self.lamp((x, 2.6, z), (x, 2.2, z + 2), 0, .7, '#ffc58a') for x, z in ((-1.8, 1.2), (1.8, 1.2), (-1.8, 4.3), (1.8, 4.3))]
        li = mat('lining', '#e6dac6', .9); fl = pbr('par', 'wood_floor_worn', 1.6, value=1.2); self.lining = []
        for s in (0, 1):
            a, b = F[s] + .005, F[s + 1] - D - .004
            self.lining += [slab('ln', p, q, m, 0) for p, q, m in (((-W + .125, .14, a), (-W + .14, SIDE[f's{s + 1}'][0], b), li), ((-W + .125, SIDE[f's{s + 1}'][1], a), (-W + .14, DP - .13, b), li), ((W - .14, .14, a), (W - .125, DP - .13, b), li), ((-W + .14, DP - .14, a), (W - .14, DP - .125, b), li), ((-W + .13, .14, b - .3), (W - .13, DP - .13, b - .29), li), ((-W + .13, .14, a), (W - .13, DP - .13, a + .012), fl), ((-.06, .14, a), (.06, DP - .13, b), li))]
        self.cur = []; cu = mat('cur', '#efe5d3', .95); b = cu.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .50, .20, 1); self.curk = b.inputs['Emission Strength']     # lamplight through the cloth
        for n in ('low', 'balc', 'up'):
            h = FRONT[n]
            for a, b in ((h[0] - .1, h[0] + .42), (h[1] - .42, h[1] + .1)): self.cur.append(sweep_sheet(a, b, h[2] + .02, h[3] + .12, .42, cu))

    def clad(self):
        """Dark stone round the door, walnut boards round the balcony."""
        self.cl = []; r = random.Random(4); st = own(bumpy(speckled('basalt', '#4a4743', '#3b3936', '#5a5650', 6, .8, .04, .8, .003), 26, 1, .008), 31); wd = pbr('slat', 'walnut_veneer', 1.2, value=1.5, sat=1.1, rough=.55)
        z = .0
        while z < F[1] - .18:
            x = -W - .02 - r.random() * .3; h = .235
            while x < .28:
                L = r.uniform(.4, .8); lo, hi = max(x, -W - .04), min(x + L, .28); x += L
                if hi - lo < .06: continue
                for a, b, c, d in tiles_of(lo + .002, hi - .002, z + .002, min(z + h, F[1] - .185) - .002, [FRONT['door']]):
                    if b - a > .02 and d - c > .02: self.cl.append((slab('bs', (a, -.05 - r.random() * .008, c), (b, -.022, d), st, .003), Vector((0, -.8, .1))))
            z += h
        n = 40
        for i in range(n):
            x = -W - .02 + i * 3.46 / n
            for a, b, c, d in tiles_of(x, x + .062, F[1] + .03, F[2] + .05, [FRONT['balc']]):
                if b - a > .02: self.cl.append((slab('sl', (a, -.056, c), (b, -.022, d), wd, .003), Vector((0, -.8, .4))))
        self.cl.append((slab('cap', (-W - .06, -.07, PAR + .01), (W + .06, .2, PAR + .06), mat('cap', '#2a2c2e', .5, .4), .004), Vector((0, 0, .8)))); self.cl.append((slab('cap', (-W - .06, .2, PAR + .01), (-W + .2, DP, PAR + .06), mat('cap', '#2a2c2e', .5, .4), .004), Vector((0, 0, .8))))

    def alu(self):
        fr, gl = mat('aluf', '#1d2023', .35, .5), pane(); self.win = []
        def window(h, k, side=False):
            g = empty('win'); a, b, c, d = h[0] + .012, h[1] - .012, h[2] + .012, h[3] - .012
            s = lambda lo, hi, m, bv: slab('al', lo if not side else (-W + lo[1], lo[0], lo[2]), hi if not side else (-W + hi[1], hi[0], hi[2]), m, bv, g)
            for lo, hi in (((a, .03, c), (a + .05, .10, d)), ((b - .05, .03, c), (b, .10, d)), ((a, .03, c), (b, .10, c + .05)), ((a, .03, d - .05), (b, .10, d))): s(lo, hi, fr, .003)
            for i in range(k):
                p, q = a + .05 + (b - a - .1) * i / k, a + .05 + (b - a - .1) * (i + 1) / k; y = .045 if i % 2 else .07
                for lo, hi in (((p, y, c + .05), (p + .035, y + .022, d - .05)), ((q - .035, y, c + .05), (q, y + .022, d - .05)), ((p, y, c + .05), (q, y + .022, c + .09)), ((p, y, d - .09), (q, y + .022, d - .05))): s(lo, hi, fr, .002)
                s((p + .03, y + .008, c + .08), (q - .03, y + .014, d - .08), gl, 0)
            self.win.append((g, Vector((-1.4, 0, 0) if side else (0, -1.4, 0))))
        for n, k in (('low', 3), ('up', 2), ('balc', 3)): window(FRONT[n], k)
        for n in SIDE: window(SIDE[n], 2, True)
        wd = pbr('doorw', 'oak_veneer_01', 1.1, '#a06a3c', .6, .4); g = empty('win'); h = FRONT['door']; a, b, c, d = h[0] + .012, h[1] - .012, h[2], h[3] - .012
        slab('dl', (a, .03, c), (b, .08, d), wd, .004, g)
        for i in range(5): slab('dg', (a + .12 + i * .23, .026, c + .1), (a + .127 + i * .23, .031, d - .1), fr, .0005, g)
        sweep('dh', arc([(b - .12, .03, c + .55), (b - .12, -.03, c + .55), (b - .12, -.03, c + 1.85), (b - .12, .03, c + 1.85)], .02), .012, self.galv, sides=16, parent=g); self.win.append((g, Vector((0, -1.4, 0))))
        g = empty('rail'); x0, x1, y0, z0, z1 = BX[0] + .03, BX[1] - .03, -1.12, F[1] + .02, F[1] + 1.05
        for q in ([(x0, 0, z1), (x0, y0, z1), (x1, y0, z1), (x1, 0, z1)],): sweep('ra', arc(q, .02), .018, fr, sides=12, parent=g)
        for i in range(3): a = x0 + .02 + i * (x1 - x0) / 3; slab('gp', (a, y0 - .006, z0 + .04), (a + (x1 - x0) / 3 - .04, y0 + .006, z1 - .03), gl, .001, g)
        for x in (x0, x1): slab('gp', (x - .006, y0 + .03, z0 + .04), (x + .006, -.06, z1 - .03), gl, .001, g)
        for i in range(4): a = x0 + i * (x1 - x0) / 3; slab('po', (a - .015, y0 - .015, z0), (a + .015, y0 + .015, z1), fr, .002, g)
        self.win.append((g, Vector((0, -.9, .5))))

    def garden(self):
        self.gd = []; r = random.Random(5); m = pbr('pav3', 'concrete_pavement', 2.4, value=1.3, sat=.5); s = .8
        def add(o, k, h=.5): self.gd.append((o, o.location.copy(), k, h)); return o
        for i in range(-7, 7):
            for j in range(6):
                x, y = i * s, -.95 - (j + 1) * s
                if x < -4.4 and j < 5 or .3 < x and 0 < j < 4: continue
                add(slab('pv', (x + .003, y + .003, -.04), (x + s - .003, y + s - .003, .03 + r.gauss(0, .0008)), m, .005), (j * .1 + abs(i) * .03) / 1.1 * .5, .3)
        lawn = bumpy(boxmap('lawn', 'leafy_grass', 1.4, 1.5, 1, tint='#7fae45'), 40, 1, .03); add(slab('lw', (.8, -4.15, -.05), (5.4, -1.75, .032), lawn, .01), .30, .2); add(slab('lw', (-6.4, -5.0, -.05), (-3.99, 6.2, .032), lawn, .01), .32, .2)
        blade = [mat(f'bl{i}', c, .8) for i, c in enumerate(('#5e8a34', '#4c7429', '#76a045'))]; tuft = []
        for k in range(4):
            v, f = [], []
            for i in range(26):
                a, q, h, w = r.random() * 6.28, r.random() * .06, r.uniform(.05, .10), .003; x, y = math.cos(a) * q, math.sin(a) * q; n = len(v); v += [(x - w, y, 0), (x + w, y, 0), (x + math.cos(a) * h * .5, y + math.sin(a) * h * .5, h)]; f.append((n, n + 1, n + 2))
            t = mesh('tuft', v, f, blade[k % 3], None, False); t.location = (0, 0, -50); tuft.append(t)
        self.blades = [copy(r.choice(tuft), (*p, .031), (0, 0, r.random() * 6)) for p in [(r.uniform(.85, 5.35), r.uniform(-4.1, -1.8)) for _ in range(2600)] + [(r.uniform(-6.3, -4.05), r.uniform(-4.9, 2.5)) for _ in range(2000)]]
        for a, b in ((-.9, 5.4),):
            add(slab('kb', (a, -.97, -.05), (b, -.90, .16), self.white, .006), .35); add(slab('ea', (a, -.90, -.05), (b, -.02, .10), self.soilm, .01), .35)
            for i in range(9): t = plant(i * 1.9 + a); big(t, r.choice((.62, .78, .5))); t.location = (a + .4 + i * .66, -.50 + r.gauss(0, .07), .09); add(t, .45 + i * .03, .6)
        for i in range(8): t = plant(i * 2.3); big(t, r.choice((.8, .95, .7))); t.location = (-4.35 + r.gauss(0, .05), .3 + i * .72, .03); add(t, .45 + i * .03, .6)
        for x, nm in ((-3.25, '_a'), (-1.05, '_a.001')):
            t = asset('pachira_aquatica_01', (0, 0, 0), x, 1, nm, 2); big(t, 1.2); t.location = (x, -.46, .33); p = slab('pt', (x - .17, -.60, .03), (x + .17, -.26, .38), self.black, .012); add(p, .6); add(t, .62, .8)
        t = asset('jacaranda_tree', (0, 0, 0), .6, 1); big(t, 5.2); t.location = (4.9, -2.2, 0); add(t, .66, 1.2)
        add(slab('stp', (-2.95, -.60, -.04), (-1.35, -.02, .10), self.white, .006), .3)

    def lamps(self):
        self.fix, self.lit = [], []; em = mat('emw', '#ffd9a0', .5); b = em.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .62, .28, 1); self.emk = b.inputs['Emission Strength']
        for x, z, y in ((-3.2, 1.9, -.058), (-1.1, 1.9, -.058), (.28 + .13, 1.9, -.025), (3.32, 1.9, -.025), (3.2, 4.9, -.025), (.3, 4.9, -.025)):
            self.fix.append(slab('wl', (x - .045, y - .09, z - .12), (x + .045, y, z + .12), self.black, .005))
            for s in (-1, 1): self.fix.append(slab('we', (x - .03, y - .075, z + s * .121 - .001), (x + .03, y - .015, z + s * .121 + .001), em, 0)); q = self.lamp((x, y - .06, z + s * .14), (x, y - .035, z + s * 2), 0, .05); q.data.spread = math.radians(75); self.lit.append((q, 9))
        for x in (-2.9, -1.9, -.9): q = self.lamp((x, -.6, F[1] - .2), (x, -.45, 0), 0, .12); self.lit.append((q, 13)); self.fix.append(slab('dl', (x - .05, -.65, F[1] - .19), (x + .05, -.55, F[1] - .184), em, 0))
        q = self.lamp((-1.9, -.32, F[2] + .02), (-1.9, -.04, F[1] + .4), 0, 1); q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = 3.2, .03; self.lit.append((q, 30))
        for x, y in ((.2, -4.4), (.2, -2.9), (-4.15, -4.2), (-4.15, -2.2), (3.0, -4.35)):
            self.fix += [slab('bo', (x - .04, y - .04, 0), (x + .04, y + .04, .42), self.black, .004), slab('be', (x - .032, y - .032, .36), (x + .032, y + .032, .40), em, 0)]; q = self.lamp((x, y, .60), (x, y, 0), 0, .3); q.data.spread = math.radians(150); self.lit.append((q, 5))
        q = self.lamp((4.4, -2.9, .1), (4.9, -2.2, 3.2), 0, .1); self.lit.append((q, 40))

    # ---------- the state of the job ----------
    def fly(self, items, p, span=.3):
        """Items arrive one after another: [(object, offset)]."""
        n = len(items)
        for i, (o, d) in enumerate(items):
            t = (p * (1 + span) - i / n * 1.0) / span; show(tree(o), t > 0); base = o.get('at')
            if base is None: o['at'] = tuple(o.location); base = o['at']
            o.location = Vector(base) + Vector(d) * (1 - ease(min(1, max(0, t))))

    def state(self, pit=0, fill=0, blind=0, mesh_=0, side=0, pour=0, foot=0, tar=0, gf=0, s0=0, s1=0, rows=0, plas=0, paint=0, clad=0, alu=0, garden=0, led=0, night=0, room=0):
        """s0, s1: a storey, 0..1 cage, 1..2 formwork closes, 2..3 it comes off a column, 3..4 props and deck, 4..5 steel, 5..6 the pour, 7 bare."""
        h = self.front if garden else self.land(pit, fill, 0) + self.pile * (0 if garden else 1); lift(self.soil, self.gx, self.gy, h * (1 - self.rim) - .102 * self.rim)
        for o, i in self.stones:
            o.location.z = h[i] + .004; o.hide_render = bool(garden > 0 and o.location.y < 6.5 or self.dist[i] < 1.0 and (pit > 0 or gf > 0))
        for q in self.clods: q[0].location = (0, 0, -40)
        show(self.blind, blind > 0); show([o for o, _ in self.fmesh], False)
        for o, k in self.fmesh: o.hide_render = not mesh_ > k or foot > 0
        show(self.starter, mesh_ >= 1 and s0 < 2); show(self.fside, side > 0); show(self.foot, foot > 0); show(self.stub, tar > 0 and gf < 1); show(self.tar, tar > 0); self.tk.default_value = tar
        for g, x, y, a, b in self.fwet:
            g.hide_render = not 0 < pour < 1
            if 0 < pour < 1: lift(g, x, y, FB + .03 + (FT - FB - .03) * pour + a * .05 * (1 - pour * .6) + b * .012)
        show(self.gb, gf > 0); show(self.gslab, gf >= 1)
        for q, s in zip(self.st, (s0, s1)):
            for o, k in q['cage']: o.hide_render = not min(1, s) > k + .001 or s >= 6 
            shut = s - 1 if s < 2 else 3 - s if s < 3 else 0
            for i, (g, (a, b)) in enumerate(q['form']):
                t = min(1, max(0, shut * 1.8 - (i % 4) * .2)); show(tree(g), t > .02); e = 1 - inout(t); g.location = (a * e * 1.2, b * e * 1.2, 0)
            show(q['col'], s >= 2); d = min(1, max(0, s - 3)); on = 3 < s < 6
            for i, g in enumerate(q['prop']): show(tree(g), on and d > i / len(q['prop']) * .4)
            for i, o in enumerate(q['deck']): o.hide_render = not (on and d > .35 + .35 * i / len(q['deck']))
            for i, o in enumerate(q['edge']): o.hide_render = not (on and d > .68 + .3 * i / len(q['edge']))
            for o, k in q['mesh']: o.hide_render = not (s < 6 and s - 4 > k)
            show(q['slab'], s >= 6); g, x, y = q['wet']; g.hide_render = not 5 < s < 6
            if 5 < s < 6:
                p = s - 5; t = (x + W) / (2 * W) + q['wn'][0] * .10; h_ = smooth((p * 1.35 - .1 - t) / .10); ruff = np.exp(-((p * 1.35 - .16 - t) / .09) ** 2)
                lift(g, x, y, q['top'] - D - .005 + D * h_ + q['wn'][0] * .05 * ruff + q['wn'][1] * .012 * (.25 + ruff))
        show(self.balc, s0 >= 6); show(self.tops, s1 >= 4 and rows <= 0)
        n = len(self.rows); show(self.rest, rows > .02); show(self.lint, rows > .4)
        for i, (s, a, b) in enumerate(self.rows):
            t = rows * n - i
            for q in (a, b): m = len(q); [setattr(o, 'hide_render', not t > j / m) for j, o in enumerate(q)]
        self.pk.default_value = plas; show(self.plo, plas > 0); self.ck.default_value = paint; show(self.pao, paint > 0)
        self.fly(self.cl, clad, .18); self.fly(self.win, alu, .5); show(self.cur, alu >= 1); show(self.lining, alu > 0)
        for o, at, k, h_ in self.gd: t = min(1, max(0, (garden - k) / .16)); show(tree(o), t > 0 and garden > 0); o.location = at + Vector((0, 0, -h_ * (1 - ease(t))))
        show(self.blades, garden > .5); show(tree(self.stuff), garden <= 0); show(self.fix, garden > .7)
        for q, e in self.lit: q.data.energy = 1.35 * e * led
        self.emk.default_value = 14 * led
        for q in self.inner: q.data.energy = 95 * room
        self.curk.default_value = .42 * room; self.night(night)

    def dirt(self, u, total):
        for q, a, x, y, h, side, b in self.clods:
            t = (u / total * 3.2 + a * 3.2) % 1; dp = -1.45 * min(1, u / total)
            q.location = (x * 1.5 + side * t * 2.4, 1.5 + y * 1.1 - t * .6 * b, dp + h * 4 * t * (1 - t) * .62 - dp * t); q.rotation_euler = (t * 7 + a * 9, t * 5, a * 6)


UNDER = dict(pit=1, fill=1, gf=1)
BARE = dict(**UNDER, s0=7, s1=7)
DONE = dict(**BARE, rows=1, plas=1, paint=1, clad=1, alu=1)


def s_hook(s, u, n):
    p = u / n * 8.4
    if p < 1: s.state(pit=inout(p * 1.1)); s.dirt(p, 1) if .05 < p < .9 else None
    elif p < 1.7: s.state(pit=1, blind=1, mesh_=1, foot=1, tar=(p - 1) / .7)
    elif p < 2.3: s.state(pit=1, fill=(p - 1.7) / .6, foot=1, tar=1, mesh_=1)
    elif p < 3.4: s.state(**UNDER, s0=min(5.99, (p - 2.3) / 1.1 * 6))
    elif p < 4.4: s.state(**UNDER, s0=7, s1=min(5.99, (p - 3.4) * 6))
    elif p < 5.3: s.state(**BARE, rows=(p - 4.4) / .9)
    elif p < 6: s.state(**BARE, rows=1, plas=(p - 5.3) / .7)
    elif p < 6.6: s.state(**{**DONE, 'paint': (p - 6) / .6, 'clad': (p - 6) / .6, 'alu': (p - 6) / .6})
    else: q = inout((p - 6.9) / .9); s.state(**DONE, garden=min(1, (p - 6.6) / .5), night=q, led=q, room=q)
    k = u / n; s.look(mixv((-6.6, -9.4, 2.7), (-6.0, -9.9, 2.3), k) + s.hand(u, .012), mixv((-.25, 0, 2.5), (-.25, 0, 2.75), k), 23, (-1, 0, 2), 11)

def s_dig(s, u, n):
    q = inout(u / (n - .7)); s.state(pit=q); k = inout(u / n)
    if u < n - .7: s.dirt(u + .3, n - .4)
    s.look(mixv((-5.4, -5.0, 2.6), (-6.2, -5.8, 5.4), k) + s.hand(u, .010), mixv((-1.6, 1.2, -.5), (-.5, 1.9, -1.2), k), 23, (-2.5, 0, -.5), 9)

def s_found(s, u, n):
    m = min(1, u / 1.7); p = (u - 1.9) / 1.9; s.state(pit=1, blind=1, side=1, mesh_=m if m < 1 else 1, pour=min(.995, max(0, p)))
    for o, k in s.fmesh:
        z = o.get('z')
        if z is None: o['z'] = z = o.location.z
        o.location.z = z + .5 * (1 - ease(min(1, max(0, (m - k) * 6))))
    k = inout(u / n); s.look(mixv((-4.45, -1.25, .45), (-4.95, -2.15, 1.35), k) + s.hand(u, .007), mixv((-3.35, .2, -1.35), (-2.4, 1.1, -1.25), k), 25, (-3.45, .1, -1.2), 5)

def s_fill(s, u, n):
    s.state(pit=1, foot=1, mesh_=1, tar=min(1, u / 1.0), fill=max(0, inout((u - .9) / 1.6)), gf=0 if u < 2.3 else min(1, .5 + (u - 2.3) * 1.2))
    k = inout(u / n); s.look(mixv((-5.4, -3.6, 1.9), (-5.7, -4.3, 2.4), k) + s.hand(u, .009), mixv((-1.6, 1.0, -1.0), (-1.0, 1.5, -.1), k), 25, (-3, 0, -.6), 8)

def s_cols(s, u, n):
    v = u / n; s.state(**UNDER, s0=min(.999, v / .36) if v < .36 else 1 + min(.999, (v - .36) / .24) if v < .64 else 2 + min(.99, (v - .66) / .22) if v > .66 else 1.999)
    k = inout(u / n); s.look(mixv((-5.6, -3.0, 1.0), (-6.3, -4.0, 1.7), k) + s.hand(u, .008), mixv((-2.4, .8, 1.3), (-1.4, 1.2, 1.55), k), 24, (-3.4, .1, 1.4), 7)

def s_slab(s, u, n):
    a = 2.1
    if u < a: s.state(**UNDER, s0=3.02 + min(.98, u / 1.7)); s.look(mixv((-5.4, -3.9, .9), (-5.0, -3.6, 1.3), u / a) + s.hand(u, .008), (-1.0, 1.2, 2.2), 23, (-2, 0, 2), 8)
    else:
        q = inout((u - a) / (n - a)); s.state(**UNDER, s0=4 + min(1, .25 + (u - a) / 1.0) if u < a + .8 else 5 + min(.985, (u - a - .8) / (n - a - .9)))
        s.look(mixv((-4.7, -2.0, 4.6), (-4.4, -2.4, 5.0), q) + s.hand(u, .007), mixv((-1.9, 1.3, 3.0), (-1.0, 1.7, 3.0), q), 26, (-2.5, .8, 3.1), 6)

def s_up(s, u, n):
    s.state(**UNDER, s0=7, s1=min(5.99, .05 + u / (n - .7) * 6) if u < n - .7 else 7); k = inout(u / n)
    s.look(mixv((-6.0, -5.4, 1.4), (-6.9, -7.6, 3.6), k) + s.hand(u, .010), mixv((-1.0, .8, 3.9), (-.4, .8, 3.7), k), 23, (-1.5, .3, 4), 9)

def s_brick(s, u, n):
    s.state(**BARE, rows=min(1, .06 + u / (n - .3))); k = inout(u / n)
    s.look(mixv((-4.9, -3.4, 1.3), (-6.4, -7.4, 3.1), k) + s.hand(u, .009), mixv((-1.9, 0, 1.2), (-.5, 0, 3.9), k), 24, (-2.2, 0, 1.6 + 2 * k), 8)

def s_plas(s, u, n):
    s.state(**BARE, rows=1, plas=min(1, .08 + u / (n - .4))); k = inout(u / n)
    s.look(mixv((-5.4, -5.6, 3.9), (-6.4, -7.0, 2.6), k) + s.hand(u, .009), mixv((-.9, 0, 4.9), (-.5, 0, 3.1), k), 24, (-2, 0, 4 - k), 8)

def s_fin(s, u, n):
    s.state(**BARE, rows=1, plas=1, paint=min(1, .1 + u / 1.7), clad=min(1, max(0, (u - 1.1) / 1.9)), alu=min(1, max(0, (u - 2.5) / 1.7))); k = inout(u / n)
    s.look(mixv((-5.4, -5.6, 1.7), (-3.2, -7.4, 2.2), k) + s.hand(u, .008), mixv((-1.6, 0, 3.3), (-.7, 0, 3.2), k), 23, (-1.5, 0, 3), 8)

def s_yard(s, u, n):
    s.state(**DONE, garden=min(1, .10 + u / (n - 1.0))); k = inout(u / n)
    s.look(mixv((-1.6, -8.2, 1.4), (1.6, -8.9, 1.7), k) + s.hand(u, .008), mixv((-.6, 0, 1.7), (.2, 0, 2.6), k), 23, (0, -1, 1.6), 9)

def s_end(s, u, n):
    q = inout((u - .1) / 1.6); l = inout((u - 1.0) / .7); s.state(**DONE, garden=1, night=q, led=l, room=inout((u - 1.5) / .6)); k = inout(u / n)
    s.look(mixv((-4.6, -7.6, 1.3), (-6.3, -9.6, 2.2), k) + s.hand(u, .008), mixv((-.4, 0, 2.7), (-.25, 0, 2.85), k), 23, (-1, -.3, 2.4), 9)


SHOTS = {'hook': (3.6, '', s_hook), 'dig': (4.0, '', s_dig), 'found': (4.4, '', s_found), 'fill': (3.4, '', s_fill), 'cols': (4.4, '', s_cols), 'slab': (5.0, '', s_slab), 'up': (4.6, '', s_up), 'brick': (4.6, '', s_brick), 'plas': (3.6, '', s_plas), 'fin': (4.8, '', s_fin), 'yard': (3.8, '', s_yard), 'end': (5.0, '', s_end)}

if __name__ == '__main__': main('villa', SHOTS, lambda k: Villa())
