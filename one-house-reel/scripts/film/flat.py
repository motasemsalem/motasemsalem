"""«شقة على الطوب»: a bare brick shell becomes a living room. Usage: see games.py"""
from plot import *
from bath import marble
from villa import pane
from facade import tiles_of, sweep_sheet

W, Y0, Y1, H = 2.5, -2.6, 5.4, 3.0            # half width, the open end behind the camera, back wall, slab soffit
WIN = (-1.7, 1.7, .10, 2.45); ZC = 2.72        # sliding door; the finished ceiling


class Flat(Plot):
    def __init__(self):
        super().__init__(yard=False); r = random.Random(3); self.k = {}
        c = self.conc; rough = bumpy(boxmap('screed', 'concrete_floor_02', 1.6, 1.45, .3), 45, .6, .006)
        slab('fl', (-W - .3, Y0, -.2), (W + .3, Y1 + 1.6, 0), rough, 0); slab('so', (-W - .3, Y0, H), (W + .3, Y1 + .3, H + .2), c, 0)
        for y in (.9, 3.4): slab('bm', (-W, y - .13, H - .16), (W, y + .13, H + .01), c, .006)
        slab('pp', (-W - .3, Y1 + 1.5, 0), (W + .3, Y1 + 1.62, 1.0), self.plas, .006)
        self.wall('y', Y0, Y1, -W - BD / 2, 0, H, (), 4); self.wall('y', Y0, Y1, W + BD / 2, 0, H, (), 5); self.wall('x', -W, W, Y1 + BD / 2, 0, H, [WIN], 6)
        for x in (-W, W - .28): slab('col', (x, Y1 - .10, 0), (x + .28, Y1 + .12, H), c, .006)
        slab('li', (WIN[0] - .2, Y1 - .004, WIN[3]), (WIN[1] + .2, Y1 + .125, WIN[3] + .14), c, .005)
        self.rubble = []
        for i in range(26): self.rubble.append(copy(r.choice(self.proto), (r.uniform(-1.9, 1.9), r.uniform(1.2, 4.9), .035), (r.choice((0, math.pi / 2)), 0, r.random() * 6)))
        for i, (x, y, z) in enumerate(((1.75, 3.9, 0), (1.72, 3.95, .13), (1.78, 3.88, .26))): self.rubble += tree(asset('cement_bag', (x, y, z), i * .2 + .4, 1))
        g = asset('ladder_sectioned_01', (-1.6, 4.5, 0), .5, 1); self.rubble += tree(g)
        self.pipes(); self.coats(); self.ceiling(); self.floor(); self.window(); self.tv(); self.furnish()
        self.fill = light('fill', 'AREA', (0, Y0 + .2, 1.9), (0, 3, 1.3), 0, 2.6, '#f4f2ff'); self.port = light('port', 'AREA', (0, Y1 + .5, 1.4), (0, 0, 1.0), 0, 2.8, '#dbe7ff')

    def pipes(self):
        o, b = bumpy(mat('cond', '#d9701c', .45), 40, .1), mat('box', '#1f5fa8', .5); gr = self.mortar; cu, wh = mat('cop', '#b8673a', .3, .9), mat('foam', '#e9e7e0', .8); self.pp = []
        def run(pts, rad, m, groove=True):
            P = [Vector(p) for p in pts]
            for a, z in zip(P, P[1:]):
                n = max(1, int((z - a).length / .22))
                for i in range(n):
                    p, q = a.lerp(z, i / n), a.lerp(z, (i + 1) / n + .004); g = empty('run')
                    if groove:
                        lo = [min(p[j], q[j]) - (.055 if abs(p[j] - q[j]) < .05 else 0) for j in range(3)]; hi = [max(p[j], q[j]) + (.055 if abs(p[j] - q[j]) < .05 else 0) for j in range(3)]; s = -1 if p.x < 0 else 1; lo[0], hi[0] = sorted((s * (W - .006), s * (W + .001))); slab('gr', lo, hi, gr, 0, g)
                    sweep('pi', [p, q], rad, m, sides=12, parent=g); self.pp.append(g)
        def bx(s, y, z):
            g = empty('bx'); x = s * W; slab('b', (min(x, x - s * .012), y - .045, z - .045), (max(x, x - s * .012), y + .045, z + .045), b, .004, g); slab('bi', (min(x - s * .012, x - s * .013), y - .036, z - .036), (max(x - s * .012, x - s * .013), y + .036, z + .036), mat('in', '#0c2747', .7), 0, g); self.pp.append(g)
        x = -W + .008
        for y, z in ((.7, 1.25), (1.7, .35), (2.8, 1.05), (2.95, .35), (4.3, 1.25)): run([(x, y, H - .02), (x, y, z + .04)], .016, o); bx(-1, y, z)
        run([(x, 1.7, .35), (x, 2.90, .35)], .016, o); x = W - .008
        for y, z in ((.9, .35), (2.4, 1.25), (4.2, .35)): run([(x, y, H - .02), (x, y, z + .04)], .016, o); bx(1, y, z)
        run([(x, 3.2, H - .02), (x, 3.2, 2.35), (x, 4.9, 2.30)], .02, wh)

    def coats(self):
        self.dots, self.belts, self.sk = [], [], {}; pl = self.plas
        for s in (-1, 1):
            for y in (-.6, .35, 1.3, 2.25, 3.2, 4.1, 5.0):
                for z in (.3, 1.1, 1.9, 2.75): self.dots.append(ball('d', .05, (s * W, y, z), pl, None, (.40, 1, 1), 18))
                a, b = sorted((s * (W + .001), s * (W - .021))); self.belts.append(slab('be', (a, y - .05, .05), (b, y + .05, H - .02), pl, .004))
        for x in (-2.1, 2.1):
            for z in (.3, 1.4, 2.6): self.dots.append(ball('d', .05, (x, Y1, z), pl, None, (1, .4, 1), 18))
            self.belts.append(slab('be', (x - .05, Y1 - .021, .05), (x + .05, Y1 + .001, H - .02), pl, .004))
        self.dots.sort(key=lambda o: o.location.y); self.belts.sort(key=lambda o: o.location.y)
        pa = bumpy(speckled('wp', '#ece5d8', '#e8e0d2', '#f0eade', 2, .8, 0, .5, .002), 240, .3, .0008)
        for name, m, d, sc in (('plas', pl, .023, 2.), ('paint', pa, .0245, 4)):
            q, k = coating(name, 2, H + .3, -.1, m, None, sc, wet=4); self.k[name] = k
            ob = [slab(name, (-W - .001, Y0, 0), (-W + d, Y1, H), q, 0), slab(name, (W - d, Y0, 0), (W + .001, Y1, H), q, 0)] + [slab(name, (a, Y1 - d, c), (b, Y1 + .001, e), q, 0) for a, b, c, e in tiles_of(-W, W, 0, H, [WIN])]
            ob += [slab(name, (x0, Y1 - .12 - d, 0), (x1, Y1, H), q, 0) for x0, x1 in ((-W, -W + .28 + d), (W - .28 - d, W))]
            for lo, hi in (((WIN[0], Y1 - d, WIN[2]), (WIN[0] + .014, Y1 + .13, WIN[3])), ((WIN[1] - .014, Y1 - d, WIN[2]), (WIN[1], Y1 + .13, WIN[3])), ((WIN[0], Y1 - d, WIN[3] - .014), (WIN[1], Y1 + .13, WIN[3]))): ob.append(slab(name, lo, hi, q, 0))
            self.sk[name] = ob
        rl = self.roller = empty('roller'); sweep('rc', [(0, -.12, 0), (0, .12, 0)], .034, bumpy(mat('fleece', '#f0eadf', .95), 220, 1, .003), sides=26, parent=rl)
        sweep('rh', arc([(0, -.135, 0), (0, -.165, 0), (.06, -.165, -.10), (.10, 0, -.16), (.14, 0, -.34)], .02), .005, self.galv, sides=10, parent=rl); sweep('rg', [(.14, 0, -.34), (.55, 0, -1.6)], .014, mat('pole', '#c98f4e', .5), sides=12, parent=rl)

    def ceiling(self):
        z, g, wh = ZC, self.galv, bumpy(mat('gyp', '#f3efe8', .75), 200, .2, .0006); self.grid, self.board = [], []; b = .62
        for x in (-1.3, 0, 1.3):
            for y in np.arange(Y0 + .4, Y1, .9): self.grid.append(sweep('hg', [(x, y, z + .10), (x, y, H)], .003, g, sides=6))
            self.grid.append(slab('mn', (x - .019, Y0, z + .06), (x + .019, Y1 - .02, z + .10), g, .001))
        for s in (-1, 1): a, c = sorted((s * W, s * (W - .03))); self.grid.append(slab('ed', (a, Y0, z + .01), (c, Y1, z + .05), g, .001))
        for y in np.arange(Y0 + .2, Y1 - .1, .45): self.grid.append(slab('fu', (-W + .02, y - .03, z + .02), (W - .02, y + .03, z + .06), g, .001))
        e = b - .31                              # the raised middle runs on over the hidden light
        for i in range(4):
            for j in range(6):
                x, y = -W + e + i * (2 * W - 2 * e) / 4, Y0 + j * (Y1 - e - Y0) / 6; self.board.append(slab('gb', (x + .001, y + .001, z), (x + (2 * W - 2 * e) / 4 - .001, y + (Y1 - e - Y0) / 6 - .001, z + .0125), wh, 0))
        self.skim = slab('sm', (-W + e, Y0, z - .0012), (W - e, Y1 - e, z - .0002), wh, 0)      # joints filled and painted over
        lo = z - .11                             # the lower frame round it, with a lip that hides the light
        for a, c in (((-W, Y0, lo), (-W + b - .1, Y1, lo + .0125)), ((W - b + .1, Y0, lo), (W, Y1, lo + .0125)), ((-W + b - .1, Y1 - b + .1, lo), (W - b + .1, Y1, lo + .0125)), ((-W + b - .112, Y0, lo), (-W + b - .1, Y1 - b + .1, lo + .05)), ((W - b + .1, Y0, lo), (W - b + .112, Y1 - b + .1, lo + .05)), ((-W + b - .1, Y1 - b + .1, lo), (W - b + .1, Y1 - b + .112, lo + .05)), ((-W + b - .3, Y0, lo + .012), (-W + b - .29, Y1, z)), ((W - b + .29, Y0, lo + .012), (W - b + .3, Y1, z)), ((-W + b, Y1 - b + .29, lo + .012), (W - b, Y1 - b + .3, z))): self.board.append(slab('gb', a, c, wh, .001))
        em = mat('led', '#ffe2b8', .5); q = em.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .60, .27, 1); self.ledk = q.inputs['Emission Strength']
        self.led = [slab('ls', a, c, em, 0) for a, c in (((-W + b - .2, Y0, lo + .014), (-W + b - .16, Y1 - b + .15, lo + .022)), ((W - b + .16, Y0, lo + .014), (W - b + .2, Y1 - b + .15, lo + .022)), ((-W + b - .1, Y1 - b + .16, lo + .014), (W - b + .1, Y1 - b + .2, lo + .022)))]
        self.cove = [self.lamp((s * (W - b + .18), 1.4, lo + .03), (s * (W - b - .4), 1.4, z + .1), 0, .05) for s in (-1, 1)] + [self.lamp((0, Y1 - b + .18, lo + .03), (0, Y1 - b - .4, z + .1), 0, .05)]
        for q, l in zip(self.cove, (7.4, 7.4, 3.6)): q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = (.05, l) if l > 4 else (l, .05)
        self.spots = []
        for x, y in ((-W + .26, .6), (-W + .26, 2.0), (-W + .26, 3.6), (W - .26, .6), (W - .26, 2.0), (W - .26, 3.6), (-.9, Y1 - .26), (.9, Y1 - .26)):
            o = lathe('sp', [(.028, lo - .003), (.045, lo - .003), (.045, lo + .004), (.028, lo + .004)], self.black, None, 24); o.location = (x, y, 0); e = lathe('se', [(.001, lo - .001), (.028, lo - .001)], em, None, 24); e.location = (x, y, 0)
            q = self.lamp((x, y, lo - .01), (x, y, 0), 0, .05); q.data.spread = math.radians(80); self.spots.append((q, o, e))

    def floor(self):
        m = marble('porc', '#d9d2c5', '#c6bbaa', .16, 1.9); self.tl, self.clip, s = [], [], .8; r = random.Random(2); j = mat('gj', '#b9b1a3', .9); mo = bumpy(speckled('bedm', '#85817a', '#74706a', '#97938b', 20, .95, .05, .8, .005), 30, 1, .01); cl = mat('clip', '#f2b51c', .4)
        nx, ny = 7, 10; x0 = -W; ox = (nx * s - 2 * W) / 2
        for k in range(ny):
            for i in range(nx):
                a, b = max(-W, -W - ox + i * s), min(W, -W - ox + (i + 1) * s); y1 = Y1 - k * s; y = max(Y0, y1 - s)
                self.tl.append([slab('ti', (a + .001, y + .001, .030), (b - .001, y1 - .001, .040), m, .0008), slab('mb', (a, y, 0), (b, y1, .0295), mo, 0)])
                if i: self.clip.append((copy_clip(self, cl, a, (y + y1) / 2), k * nx + i))
        self.grout = slab('gt', (-W, Y0, .0296), (W, Y1, .0392), j, 0)
        wh = mat('skir', '#f1ebe0', .5); self.sk2 = [slab('sk', (-W + .024, Y0, .04), (-W + .038, Y1 - .15, .13), wh, .002), slab('sk', (W - .038, Y0, .04), (W - .024, Y1 - .15, .13), wh, .002)]

    def window(self):
        fr, gl = mat('aluf', '#1d2023', .35, .5), pane(); g = self.win = empty('win'); a, b, c, d = WIN[0] + .015, WIN[1] - .015, WIN[2] - .06, WIN[3] - .015; y = Y1 + .03
        for lo, hi in (((a, y, c), (a + .05, y + .08, d)), ((b - .05, y, c), (b, y + .08, d)), ((a, y, c), (b, y + .08, c + .05)), ((a, y, d - .05), (b, y + .08, d))): slab('al', lo, hi, fr, .003, g)
        for i in range(3):
            p, q = a + .05 + (b - a - .1) * i / 3, a + .05 + (b - a - .1) * (i + 1) / 3; t = y + (.015 if i % 2 else .045)
            for lo, hi in (((p, t, c + .05), (p + .04, t + .025, d - .05)), ((q - .04, t, c + .05), (q, t + .025, d - .05)), ((p, t, c + .05), (q, t + .025, c + .10)), ((p, t, d - .10), (q, t + .025, d - .05))): slab('as', lo, hi, fr, .002, g)
            slab('ag', (p + .03, t + .009, c + .08), (q - .03, t + .015, d - .08), gl, 0, g)
        cu, sh = bumpy(mat('cur', '#cdbfa8', .95), 300, .3, .001), mat('sheer', '#f7f2e8', .9)
        self.cur = [sweep_sheet(a, b, .06, ZC - .115, Y1 - .20, cu) for a, b in ((-2.18, -1.45), (1.45, 2.18))]

    def tv(self):
        """The feature wall: dark marble between walnut slats, the screen, a long cabinet."""
        self.feat = []; st = marble('mar', '#2a2725', '#c9b79c', .27, 1.0); wd = pbr('slat', 'walnut_veneer', 1.2, value=1.25, sat=1.1, rough=.5); x = -W + .024; a = lambda o, d: self.feat.append((o, Vector(d)))
        for i in range(3): a(slab('mp', (x, 1.25 + i * .75, .04), (x + .02, 1.998 + i * .75, ZC - .10), st, .001), (.0, 0, -2.8))
        for y0, y1 in ((.45, 1.24), (3.51, 4.30)):
            n = 13
            for i in range(n): y = y0 + (y1 - y0) * i / n; a(slab('sl', (x, y, .04), (x + .035, y + .034, ZC - .10), wd, .003), (0, 0, 2.8))
        bk = mat('scr', '#07080a', .08); g = empty('tv'); slab('t', (x + .05, 1.72, 1.05), (x + .075, 3.03, 1.79), bk, .004, g); slab('tb', (x + .02, 2.1, 1.25), (x + .05, 2.65, 1.6), self.black, 0, g); a(g, (.9, 0, 0))
        em = mat('ledt', '#ffe2b8', .5); q = em.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .60, .27, 1); self.tvk = q.inputs['Emission Strength']; a(slab('tl', (x + .021, 1.78, 1.10), (x + .028, 2.97, 1.74), em, 0), (0, 0, .001)); self.tvl = self.lamp((x + .045, 2.375, 1.42), (x - 1, 2.375, 1.42), 0, 1.3)
        g = empty('cab'); wh = mat('cabw', '#ebe4d7', .35); slab('c', (x + .02, 1.05, .26), (x + .42, 3.72, .60), wh, .004, g)
        for i in range(1, 4): y = 1.05 + i * .6675; slab('cg', (x + .4195, y - .002, .27), (x + .4205, y + .002, .59), self.black, 0, g)
        slab('ct', (x + .02, 1.04, .60), (x + .43, 3.73, .615), wd, .002, g); a(g, (1.2, 0, 0)); v = asset('ceramic_vase_03', (x + .22, 3.4, .615), .3, .8); a(v, (0, 0, .8))

    def furnish(self):
        self.fu = []; a = lambda o, h=1.0: self.fu.append((o, Vector((0, 0, h))))
        rug = R.cushion((2.5, 3.1, .02), (.15, 2.3, .052), pbr('rug', 'poly_wool_herringbone', .9, '#fff4e4', value=2.0), None, 0, .009); a(rug, .5)
        so = R.sofa(); so.location, so.rotation_euler = (W - .56, 2.35, .045), (0, 0, -math.pi / 2); a(so, 1.4)
        a(asset('coffee_table_round_01', (.30, 2.3, .06), .4, .75), 1.2); a(asset('mid_century_lounge_chair', (.55, 4.45, .045), .35, .95), 1.2)
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.35); t.location = (-1.95, 4.75, .34); a(t, 1.2); a(slab('pt', (-2.12, 4.58, .045), (-1.78, 4.92, .40), mat('potw', '#e8e2d6', .6), .02), 1.2)
        self.pend = []; 
        for i, (x, y, z) in enumerate(((.18, 2.2, 1.78), (.46, 2.42, 2.0))): a(asset('modern_ceiling_lamp_01', (x, y, z), 0, .85), .8); self.pend.append(light('bulb', 'POINT', (x, y, z + .13), (x, y, 0), 0, .06, '#ffbd7a'))
        g = empty('art', None, (W - .026, 2.35, 1.62)); 
        for i, (w, c) in enumerate(((-.62, '#8b6a4a'), (.62, '#31465c'))): slab('af', (-.03, w - .42, -.52), (0, w + .42, .52), self.black, .003, g); slab('ap', (-.034, w - .40, -.50), (-.03, w + .40, .50), mat('pap', '#efe7d8', .8), 0, g); slab('as', (-.0355, w - .25, -.34), (-.034, w + .25 - i * .12, .02 + i * .14), mat(f'as{i}', c, .8), 0, g); slab('as2', (-.036, w - .08, -.10), (-.0345, w + .30, .30 - i * .1), mat(f'at{i}', '#c89a5b' if i else '#d9c3a0', .8), 0, g)
        a(g, .9)

    def state(self, rub=0, pipes=0, dots=0, belts=0, plas=0, grid=0, board=0, tile=0, clip=0, paint=0, alu=0, feat=0, furn=0, cur=0, spot=0, on=0, night=0):
        show(self.rubble, rub > 0); seq(self.pp, pipes); seq(self.dots, dots if plas < 1 else 0); seq(self.belts, belts if plas < 1 else 0)
        if plas >= 1: show([o for g in self.pp for o in tree(g)], False)
        for n, v in (('plas', plas), ('paint', paint)): self.k[n].default_value = v; show(self.sk[n], v > 0)
        seq(self.grid, grid); n = len(self.board)
        for i, o in enumerate(self.board):
            t = board * 1.25 - i / n; o.hide_render = t <= 0; at = o.get('at') or tuple(o.location); o['at'] = at; o.location = Vector(at) - Vector((0, 0, .9 * (1 - ease(min(1, max(0, t / .25))))))
        n = len(self.tl)
        for i, q in enumerate(self.tl):
            t = tile * 1.12 - i / n
            q[1].hide_render = tile <= 0 or tile * 1.12 - (i - 5) / n <= 0; q[0].hide_render = t <= 0; at = q[0].get('at') or tuple(q[0].location); q[0]['at'] = at; k = 1 - ease(min(1, max(0, t / .10))); q[0].location = Vector(at) + Vector((0, -.25 * k, .5 * k)); q[0].rotation_euler.x = -.35 * k
        for g, i in self.clip: show(tree(g), clip > 0 and tile * 1.12 - i / n > .10)
        self.grout.hide_render = not (tile >= 1 and clip <= 0); show(self.sk2, paint >= 1); show(tree(self.win), alu > 0); self.win.location = (0, 1.2 * (1 - ease(alu)), 0); show(self.cur, cur > 0)
        for o in self.cur: o.scale = (1, 1, 1)
        for items, p, sp in ((self.feat, feat, .3), (self.fu, furn, .35)):
            n = len(items)
            for i, (o, d) in enumerate(items):
                t = (p * (1 + sp) - i / n) / sp; show(tree(o), t > 0); at = o.get('at') or tuple(o.location); o['at'] = at; o.location = Vector(at) + d * (1 - ease(min(1, max(0, t))))
        for q, o, e in self.spots: show([o, e], spot > 0); q.data.energy = 14 * on
        self.skim.hide_render = paint < 1; show(self.led, board >= 1); self.ledk.default_value = .3 + 9 * on; self.tvk.default_value = 6 * on; self.tvl.data.energy = 14 * on * (feat >= 1)
        for q in self.cove: q.data.energy = (34 if q.data.size_y > 4 else 17) * on
        for q in self.pend: q.data.energy = 16 * on * (furn >= 1)
        show(tree(self.roller), False); self.night(night); self.fill.data.energy = 70 * (1 - night) + 5 * night; self.port.data.energy = 120 * (1 - night) + 1.5 * night


def copy_clip(s, m, x, y):
    """A levelling clip astride a joint."""
    if not hasattr(s, 'cp'):
        s.cp = [slab('cw', (-.004, -.03, 0), (.045, .03, .022), m, .003), slab('cs', (-.0012, -.012, 0), (.0012, .012, .038), mat('clw', '#f4f2ec', .5), .001)]
        for o in s.cp: o['off'] = tuple(o.location); o.location = (0, 0, -50)
    g = empty('cl', None, (x, y, .040))
    for o in s.cp: copy(o, o['off'], (0, 0, 0), g)
    return g


P1 = dict(pipes=1); P2 = dict(pipes=1, plas=1); P3 = dict(**P2, grid=1, board=1); P4 = dict(**P3, tile=1); P5 = dict(**P4, paint=1, alu=1); P6 = dict(**P5, feat=1, spot=1); DONE = dict(**P6, furn=1, cur=1)


def s_hook(s, u, n):
    p = u / n * 8.2
    if p < 1: s.state(rub=p < .6, pipes=p)
    elif p < 2: s.state(pipes=1, belts=1, plas=p - 1)
    elif p < 3: s.state(**P2, grid=min(1, (p - 2) * 2), board=max(0, (p - 2.4) / .6))
    elif p < 4: s.state(**P3, tile=p - 3)
    elif p < 4.8: s.state(**{**P4, 'paint': (p - 4) / .8, 'alu': (p - 4) / .8})
    elif p < 5.6: s.state(**P5, spot=1, feat=(p - 4.8) / .8)
    elif p < 6.4: s.state(**P6, furn=(p - 5.6) / .8, cur=1)
    else: q = inout((p - 6.6) / .9); s.state(**DONE, on=q, night=q)
    k = u / n; s.look(mixv((.75, -2.35, 1.45), (.55, -2.15, 1.42), k) + s.hand(u, .008), mixv((-.25, 3, 1.38), (-.25, 3, 1.36), k), 19, (0, 2.5, 1.3), 10)

def s_pipes(s, u, n):
    s.state(rub=1, pipes=min(1, .04 + u / (n - .5))); k = inout(u / n); s.look(mixv((-.35, -.5, 1.55), (.1, -1.1, 1.5), k) + s.hand(u, .007), mixv((-2.4, 1.9, 1.35), (-1.7, 3.0, 1.35), k), 23, (-2.4, 1.9, 1.4), 6)

def s_plas(s, u, n):
    s.state(pipes=1, dots=u / .9, belts=(u - .7) / 1.1, plas=min(1, max(0, (u - 1.7) / (n - 2.1)))); k = inout(u / n); s.look(mixv((.35, -.9, 1.3), (1.0, -1.7, 1.45), k) + s.hand(u, .007), mixv((-2.2, 2.0, 1.3), (-1.3, 3.0, 1.4), k), 22, (-2.3, 1.9, 1.3), 7)

def s_ceil(s, u, n):
    s.state(**P2, grid=min(1, .05 + u / (n * .45)), board=max(0, min(1, (u - n * .42) / (n * .48)))); k = inout(u / n); s.look(mixv((1.5, -1.9, 1.0), (.6, -2.2, 1.2), k) + s.hand(u, .007), mixv((-.5, 2.2, 2.6), (-.3, 2.8, 2.15), k), 20, (-.3, 1.5, 2.7), 8)

def s_tile(s, u, n):
    s.state(**P3, tile=min(.995, .22 + .8 * u / (n - .3)), clip=1); k = inout(u / n); s.look(mixv((1.3, .4, 1.25), (.7, -1.9, 1.55), k) + s.hand(u, .007), mixv((-.7, 3.6, .0), (-.2, 2.4, .35), k), 22, (-.2, 2.8, 0), 6)

def s_paint(s, u, n):
    q = min(1, .08 + u / (n - 1.1)); s.state(**{**P4, 'paint': q, 'alu': min(1, max(0, (u - n + 1.6) / 1.0))}); show(tree(s.roller), q < .95); z = H + .3 - (1.4 * q - .2) * (H + .4)
    s.roller.location = (-W + .062, 1.9 + .8 * math.sin(u * 1.5), min(H - .45, z + .14 + .13 * math.sin(u * 7))); k = inout(u / n); s.look(mixv((.2, -.5, 1.5), (.7, -1.9, 1.45), k) + s.hand(u, .007), mixv((-2.2, 2.3, 1.55), (-.5, 4.0, 1.35), k), 21, (-2.0, 2.4, 1.5), 7)

def s_feat(s, u, n):
    s.state(**P5, spot=1, feat=min(1, .03 + u / (n - .5))); k = inout(u / n); s.look(mixv((1.6, .7, 1.45), (1.7, .1, 1.35), k) + s.hand(u, .007), mixv((-2.4, 2.35, 1.45), (-2.4, 2.45, 1.32), k), 21, (-2.4, 2.4, 1.4), 7)

def s_furn(s, u, n):
    s.state(**P6, furn=min(1, .04 + u / (n - .6)), cur=1); k = inout(u / n); s.look(mixv((-1.6, -2.1, 1.5), (-1.2, -1.9, 1.4), k) + s.hand(u, .007), mixv((.6, 2.8, .85), (.5, 3.0, 1.05), k), 20, (.6, 2.4, .7), 7)

def s_end(s, u, n):
    s.state(**DONE, on=inout((u - .7) / .8), night=inout((u - .1) / 1.5)); k = inout(u / n); s.look(mixv((.95, -1.4, 1.35), (.55, -2.2, 1.42), k) + s.hand(u, .007), mixv((-.45, 3, 1.25), (-.25, 3, 1.34), k), 19, (-.2, 2.4, 1.2), 7)


SHOTS = {'hook': (3.6, '', s_hook), 'pipes': (4.0, '', s_pipes), 'plas': (4.6, '', s_plas), 'ceil': (4.8, '', s_ceil), 'tile': (4.4, '', s_tile), 'paint': (4.4, '', s_paint), 'feat': (4.4, '', s_feat), 'furn': (4.2, '', s_furn), 'end': (5.0, '', s_end)}

if __name__ == '__main__': main('flat', SHOTS, lambda k: Flat())
