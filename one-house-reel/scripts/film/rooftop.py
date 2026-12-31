"""«سطح فاضي بقى قعدة»: a bare roof becomes a terrace. Usage: see games.py"""
from plot import *
from facade import tiles_of
from mistakes import thin

W, Y0, Y1, PH_ = 3.6, -5.0, 6.0, 1.05          # half width, front and back parapets, parapet height
RX, RY, RH = -W + 2.3, Y1 - 2.0, 2.5           # the stair room in the back left corner
Z = dict(mem=.006, foam=.056, scr=.105, tile=.128)
P = (-.35, 3.15, 1.5, 5.3, 2.55)               # the pergola: x0, x1, y0, y1, height


class Roof(Plot):
    def __init__(self):
        super().__init__(ground=False, yard=False); r = random.Random(4); self.k = {}
        c = self.conc; slab('rf', (-W - .25, Y0 - .25, -.25), (W + .25, Y1 + .25, 0), bumpy(boxmap('old', 'concrete_floor_worn_001', 2.2, 2.0, .8, tint='#e2d2b4'), 40, .7, .008), 0)
        self.wall('y', Y0, Y1, -W - BD / 2, 0, PH_, (), 4); self.wall('y', Y0, Y1, W + BD / 2, 0, PH_, (), 5); self.wall('x', -W - BD, W + BD, Y1 + BD / 2, 0, PH_, (), 6); self.wall('x', -W - BD, W + BD, Y0 - BD / 2, 0, PH_, (), 7)
        self.wall('x', -W, RX, RY + BD / 2, 0, RH, [(-W + .75, -W + 1.65, .12, 2.12)], 8); self.wall('y', RY + BD, Y1, RX - BD / 2, 0, RH, (), 9); slab('rr', (-W - .3, RY - .12, RH), (RX + .12, Y1 + .3, RH + .14), c, .006)
        d = self.door = slab('dr', (-W + .77, RY + .03, .13), (-W + 1.63, RY + .07, 2.10), mat('door', '#2c4a3f', .45, .2), .003); slab('dk', (-W + 1.52, RY + .005, 1.05), (-W + 1.56, RY + .03, 1.2), self.galv, .003)
        self.junk = []
        for i in range(34): self.junk.append(copy(r.choice(self.proto), (r.uniform(-2.8, 3.2), r.uniform(-2.2, 5.2) if i % 2 else r.uniform(1, 3), .035), (r.choice((0, math.pi / 2)), 0, r.random() * 6)))
        for n, at, t, s in (('Barrel_01', (3.0, 5.2, 0), .4, .9), ('wooden_crate_01', (2.0, 4.9, 0), .5, 1), ('plastic_crate_01', (-1.9, 1.2, 0), 1.1, 1), ('wooden_bucket_01', (.9, 1.0, 0), .2, 1), ('cement_bag', (-2.8, .2, 0), .3, 1), ('cement_bag', (-2.75, .25, .13), .9, 1)): self.junk += tree(asset(n, at, t, s))
        for i in range(5): self.junk.append(slab('pk', (-.1, -1.2, 0), (.1, 1.2, .03), pbr('plk', 'wood_planks_dirt', .8), .003)); self.junk[-1].location = (2.6 + r.gauss(0, .1), 1.6, .003 + i * .032); self.junk[-1].rotation_euler.z = r.gauss(.1, .12)
        self.members(); self.coats(); self.floor(); self.water(); self.pergola(); self.furnish(); self.lights()
        self.fill = light('fill', 'AREA', (0, Y0 - 1, 5), (0, 3, .5), 0, 5, '#fff4e4')

    def street(self):
        a = set(bpy.data.objects); super().street()          # the neighbours stand on the street, two floors below
        for o in set(bpy.data.objects) - a:
            if o.parent is None: o.location.z -= 5.2

    def members(self):
        """The bitumen sheet, roll beside roll, and its turn-up on the parapet; the foam boards above it."""
        bt = bumpy(speckled('bitu', '#111113', '#0b0b0c', '#26262a', 60, .95, .0, .6, .001), 160, .6, .0015); self.bt = bt; self.mem, self.roll = [], []; n = 8; w = 2 * W / n; m = 22; L = Y1 - Y0
        for i in range(n):
            x = -W + i * w; strip = []; zz = .0025 * (i % 2)
            for j in range(m):
                a, b = Y1 - L * j / m, Y1 - L * (j + 1) / m
                strip.append(slab('bm', (x - (.05 if i else 0), b, .0005), (x + w + (.05 if i < n - 1 else 0), a, Z['mem'] + zz), bt, 0))
            self.mem.append(strip)
        q = self.rl = empty('roll'); o = sweep('br', [(-w / 2, 0, .10), (w / 2, 0, .10)], .095, bt, sides=30, parent=q)
        t = self.torch = empty('torch'); sweep('th', [(0, 0, 0), (0, -.35, .22), (0, -1.0, .75)], .011, self.galv, sides=10, parent=t); lathe('tc', [(.018, -.05), (.034, .02), (.034, .06), (.02, .06)], self.galv, t, 20).rotation_euler = (math.radians(122), 0, 0)
        fl = mat('flame', '#ff8a2a', .5); b = fl.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .33, .05, 1); b.inputs['Emission Strength'].default_value = 14
        self.fl = lathe('fl', [(.0005, 0), (.022, .03), (.03, .09), (.015, .18), (.0005, .26)], fl, t, 16); self.fl.rotation_euler = (math.radians(122), 0, 0); self.fll = light('fll', 'POINT', (0, 0, 0), (0, 1, 0), 0, .05, '#ff8a3a')
        self.up = []
        for lo, hi in (((-W, Y0, 0), (-W + .006, Y1, .28)), ((W - .006, Y0, 0), (W, Y1, .28)), ((-W, Y1 - .006, 0), (W, Y1, .28)), ((-W, RY - .006, 0), (RX + .006, RY, .28)), ((RX, RY, 0), (RX + .006, Y1, .28))): self.up.append(slab('up', lo, hi, bt, 0))
        fm = bumpy(mat('xps', '#7fb4cf', .85), 260, .4, .0008); self.foam = []; r = random.Random(3); k = 0
        for j in range(9):
            y1 = Y1 - .01 - j * 1.25; off = .3 if j % 2 else 0
            for i in range(-1, 12):
                a, b = max(-W + .01, -W + i * .6 + off), min(W - .01, -W + (i + 1) * .6 + off); y0 = max(Y0, y1 - 1.25)
                if b - a > .05 and y1 - y0 > .05: self.foam.append(slab('xp', (a + .002, y0 + .002, .009), (b - .002, y1 - .002, Z['foam']), fm, .002))

    def coats(self):
        pl, pa = self.plas, bumpy(speckled('wp', '#efe9dc', '#e9e2d3', '#f6f1e6', 2, .8, 0, .5, .002), 200, .4, .001)
        self.soilm = bumpy(boxmap('soil', 'brown_mud_dry', 1.9, 1.35, .75), 9, .5, .03); self.sk = {}; dk = mat('hole2', '#14161a', .4); slab('dd', (-W + .75, RY + .075, .12), (-W + 1.65, RY + .09, 2.12), dk, 0)
        for name, m, d in (('plas', pl, .02), ('paint', pa, .0215)):
            q, k = coating(name, 2, RH + .1, -.1, m, None, 2., wet=4 if name == 'paint' else None); self.k[name] = k
            ob = [slab(name, (-W, Y0, 0), (-W + d, Y1, PH_ + .01), q, .002), slab(name, (W - d, Y0, 0), (W, Y1, PH_ + .01), q, .002), slab(name, (-W, Y1 - d, 0), (W, Y1, PH_ + .01), q, .002), slab(name, (-W, Y0, 0), (W, Y0 + d, PH_ + .01), q, .002)]
            ob += [slab(name, (a, RY - d, c), (b, RY + .001, e), q, 0) for a, b, c, e in tiles_of(-W, RX + d, 0, RH, [(-W + .75, -W + 1.65, .12, 2.12)])] + [slab(name, (RX - .001, RY - d, 0), (RX + d, Y1, RH), q, 0)]
            self.sk[name] = ob
        st = boxmap('cop', 'marble_01', 1.4, 1.1, .5, rough=.35); e = BD + .03
        self.cop = [slab('cp', lo, hi, st, .006) for lo, hi in (((-W - e, Y0 - e, PH_ + .01), (-W + .05, Y1 + e, PH_ + .045)), ((W - .05, Y0 - e, PH_ + .01), (W + e, Y1 + e, PH_ + .045)), ((-W, Y1 - .05, PH_ + .0101), (W, Y1 + e, PH_ + .0449)))]

    def floor(self):
        s = .6; r = random.Random(7); m = [bumpy(speckled(f'ter{i}', a, b, c, 5, .55, .05, .5, .001), 60, .3, .0008) for i, (a, b, c) in enumerate((('#cdbb9c', '#c3b08f', '#dacbb0'), ('#d2c1a4', '#c8b697', '#dfd1b8'), ('#c6b393', '#bba785', '#d3c2a5')))]
        self.tl = []; ny = math.ceil((Y1 - Y0) / s); nx = 12
        for j in range(ny):
            for i in range(nx):
                y1 = Y1 - .02 - j * s; self.tl.append(slab('ti', (-W + i * s + .002, max(Y0, y1 - s) + .002, Z['scr'] - .004), (-W + (i + 1) * s - .002, y1 - .002, Z['tile'] + r.gauss(0, .0004)), r.choice(m), .0012))
        self.grout = slab('gt', (-W, Y0, Z['scr']), (W, Y1, Z['tile'] - .002), mat('gj', '#9c8f79', .95), 0)
        self.scr = field('scr', (120, 180), -W, W, Y0, Y1, bumpy(speckled('scrd', '#8f8a80', '#7e796f', '#a19c91', 26, .95, .05, .9, .004), 60, .8, .004)); x, y = self.scr[1], self.scr[2]; self.sn = (rough_(x, y, 2.2, 3), rough_(x, y, 9, 5))

    def water(self):
        w = mat('poolw', '#6d9aa0', .04); w.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .5; self.wat = field('wat', (130, 190), -W, W, Y0, Y1, w)
        self.hose = sweep('ho', arc([(3.55, 3.2, 1.10), (3.3, 3.2, 1.16), (3.05, 3.2, 1.0), (3.0, 3.2, .75)], .1), .013, mat('hose', '#3f8f3a', .5), sides=12); self.jet = sweep('jt', [(3.0, 3.2, .76), (2.99, 3.2, .4), (2.98, 3.2, .02)], .010, w, sides=12)
        g = self.rule = empty('rule', None, (.35, -.6, .008)); slab('ru', (-.018, -.004, 0), (.018, .004, .24), mat('rul', '#f3c21b', .5), .001, g)
        for i in range(24): slab('rt', (-.018, -.0046, .01 * i), (-.018 + (.022 if i % 5 == 0 else .012), -.0041, .01 * i + .0014), self.black, 0, g)

    def pergola(self):
        wd = own(pbr('perg', 'oak_veneer_01', 1.1, value=.85, sat=1.15, rough=.55)); x0, x1, y0, y1, h = P; z = Z['tile']; self.pg = []; a = lambda o, d: self.pg.append((o, Vector(d)))
        for x in (x0, x1):
            for y in (y0, y1): g = empty('post'); slab('ps', (x - .06, y - .06, z + .01), (x + .06, y + .06, h), wd, .004, g); slab('pb', (x - .10, y - .10, z), (x + .10, y + .10, z + .012), self.black, .002, g); a(g, (0, 0, 1.6))
        for y in (y0, y1): a(slab('bm1', (x0 - .3, y - .045, h), (x1 + .3, y + .045, h + .16), wd, .004), (0, 0, 1.0))
        n = 15
        for i in range(n): x = x0 - .15 + (x1 - x0 + .3) * i / (n - 1); a(slab('sl', (x - .022, y0 - .4, h + .16), (x + .022, y1 + .4, h + .27), wd, .003), (0, 0, .7))

    def furnish(self):
        z = Z['tile']; self.fu = []; a = lambda o, d=1.0: self.fu.append((o, Vector((0, 0, d)))); wd = pbr('teak', 'red_oak_veneer', .9, value=.9, rough=.55); cr = pbr('cream', 'poly_wool_herringbone', .4, '#fff1dd', value=1.7); ru = pbr('rust', 'poly_wool_herringbone', .35, '#ff7a3a', value=1.1); gr = pbr('olive', 'poly_wool_herringbone', .35, '#8a9a5a', value=1.1)
        a(R.cushion((2.7, 2.6, .018), (1.25, 3.1, z + .009), pbr('rug', 'poly_wool_herringbone', 1.2, '#f2d9b5', value=1.5), None, 0, .008), .4)
        def sofa(n, at, turn):
            g = empty('os'); L = .82 * n; slab('b', (-L / 2 - .05, -.44, .10), (L / 2 + .05, .44, .24), wd, .006, g)
            for x in (-L / 2 + .1, L / 2 - .1):
                for y in (-.34, .34): slab('lg', (x - .035, y - .035, 0), (x + .035, y + .035, .10), self.black, .003, g)
            slab('bk', (-L / 2 - .05, .38, .24), (L / 2 + .05, .44, .72), wd, .006, g)
            for i in range(n): x = -L / 2 + .41 + i * .82; R.cushion((.80, .78, .17), (x, -.03, .325), cr, g, .022, .05); R.cushion((.78, .20, .44), (x, .27, .60), cr, g, .03, .07, (-.2, 0, 0))
            for i, m in ((0, ru), (n - 1, gr)): R.cushion((.42, .14, .40), (-L / 2 + .36 + i * .82 + (.08 if i else -.05), .09, .60), m, g, .05, .06, (-.35, 0, .15 if i else -.2))
            g.location, g.rotation_euler = (*at, z + .018), (0, 0, turn); return g
        a(sofa(3, (1.35, 4.65), 0)); a(sofa(2, (2.65, 3.05), -math.pi / 2)); a(asset('coffee_table_round_01', (1.15, 3.2, z + .02), .3, .75), .8)
        a(asset('mid_century_lounge_chair', (-.05, 2.35, z + .02), 2.4, .92), 1); v = asset('ceramic_vase_03', (1.22, 3.25, z + .36), .3, .7); a(v, .6); self.vase = v
        so, wh = self.soilm, mat('pl', '#d9d2c4', .7)
        for i, (lo, hi) in enumerate((((-W + .05, -1.8), (-W + .40, .3)), ((-W + .05, .7), (-W + .40, 2.9)), ((RX + .15, Y1 - .42), (W - .10, Y1 - .06)), ((W - .40, -1.4), (W - .05, 1.2)))):
            g = empty('pn'); slab('p', (*lo, z), (*hi, z + .42), wh, .008, g); slab('s', (lo[0] + .03, lo[1] + .03, z + .40), (hi[0] - .03, hi[1] - .03, z + .425), so, .002, g); L = max(hi[0] - lo[0], hi[1] - lo[1]); n = round(L / .42); al = hi[0] - lo[0] > 1
            for j in range(n): t = plant(i * 2.1 + j * 1.7); big(t, (.62, .78, .55)[(i + j) % 3]); c = (j + .5) / n; t.location = ((lo[0] + hi[0]) / 2 if not al else lo[0] + L * c, (lo[1] + hi[1]) / 2 if al else lo[1] + L * c, z + .41); t.parent = g
            a(g, .8)
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.5); t.location = (-1.0, 5.45, z + .36); g = empty('pt'); slab('p', (-1.2, 5.25, z), (-.8, 5.65, z + .42), self.black, .02, g); t.parent = g; a(g, 1)

    def lights(self):
        em = mat('emw', '#ffd9a0', .5); b = em.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .60, .25, 1); self.emk = b.inputs['Emission Strength']; x0, x1, y0, y1, h = P; self.st, self.lit = [], []; z = Z['tile']
        def line(p, q, sag, n):
            p, q = Vector(p), Vector(q); pt = lambda t: p.lerp(q, t) - Vector((0, 0, sag * 4 * t * (1 - t))); self.st.append(sweep('sw', [pt(i / 24) for i in range(25)], .004, self.black, sides=6))
            for i in range(n): c = pt((i + .5) / n); self.st.append(ball('bu', .030, (c.x, c.y, c.z - .05), em, None, (1, 1, 1.15), 14)); self.st.append(sweep('sk', [c, c - Vector((0, 0, .025))], .010, self.black, sides=8))
        line((RX, RY + .1, RH - .1), (x0, y0, h + .1), .25, 9); line((x0, y0 - .4, h + .12), (x1, y0 - .4, h + .12), .22, 11); line((x0, y0 - .4, h + .12), (x1, y1, h + .10), .3, 14); line((x0, y1, h + .10), (x1, y0 - .4, h + .12), .3, 14); line((-W + .1, .2, 2.3), (x0, y0, h + .1), .3, 9)
        self.pole = slab('po', (-W + .05, .15, PH_), (-W + .10, .20, 2.35), self.black, .002); self.st.append(self.pole)
        for x, y, e in ((.5, 2.2, 14), (2.4, 2.2, 14), (.6, 4.4, 14), (2.4, 4.4, 14), (-1.8, 2.6, 9)): q = light('sb', 'AREA', (x, y, h - .15), (x, y, 0), 0, 1.2, '#ffbd78'); self.lit.append((q, e))
        for y in (-1.2, 1.7): q = self.lamp((-W + .43, y, z + .03), (-W + .1, y, 1.2), 0, .05); q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = .03, 1.8; self.lit.append((q, 9))
        q = self.lamp((1.1, Y1 - .5, z + .03), (1.1, Y1, 1.0), 0, .05); q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = 4, .03; self.lit.append((q, 16))
        self.st += [slab('wl', (-W + 1.95, RY - .11, 1.75), (-W + 2.05, RY - .022, 2.0), self.black, .004), slab('we', (-W + 1.965, RY - .095, 1.745), (-W + 2.035, RY - .035, 1.749), em, 0)]; q = self.lamp((-W + 2.0, RY - .08, 1.70), (-W + 2.0, RY - .04, 0), 0, .05); self.lit.append((q, 9))
        g = empty('ln'); 
        for x, y in ((-.55, 1.15), (3.0, 1.3)):
            slab('l0', (x - .08, y - .08, z), (x + .08, y + .08, z + .015), self.black, .002, g); slab('l1', (x - .08, y - .08, z + .30), (x + .08, y + .08, z + .32), self.black, .002, g)
            for a in (-1, 1):
                for b in (-1, 1): slab('l2', (x + a * .075 - .005, y + b * .075 - .005, z), (x + a * .075 + .005, y + b * .075 + .005, z + .31), self.black, 0, g)
            sweep('lc', [(x, y, z + .015), (x, y, z + .13)], .03, em, sides=16, parent=g); q = light('lp', 'POINT', (x, y, z + .2), (x, y, 0), 0, .04, '#ffb066'); self.lit.append((q, 5))
        self.st += tree(g)

    def state(self, junk=0, plas=0, paint=0, mem=0, test=None, foam=0, scr=0, tile=0, perg=0, furn=0, line=0, on=0, night=0, u=0):
        show(self.junk, junk > 0)
        for n, v in (('plas', plas), ('paint', paint)): self.k[n].default_value = v; show(self.sk[n], v > 0)
        show(self.cop, paint >= 1); n = len(self.mem); q = mem * n; hid = scr >= 1
        for i, st in enumerate(self.mem): [setattr(o, 'hide_render', hid or not q - i > j / len(st)) for j, o in enumerate(st)]
        show(self.up, mem >= 1 and scr < 1); roll = 0 < mem < 1; show(tree(self.rl), roll); show(tree(self.torch), roll); w = 2 * W / n
        i = min(n - 1, int(q)); y = Y1 - (Y1 - Y0) * (q - i); self.rl.location = (-W + (i + .5) * w, y, 0); self.torch.location = (-W + (i + .5) * w + .22 * math.sin(u * 5), y - .30, .10); self.fl.scale = (1, 1, 1 + .25 * math.sin(u * 40)); self.fll.location = (-W + (i + .5) * w, y - .15, .08); self.fll.data.energy = 14 * roll * (1 + .3 * math.sin(u * 33))
        wet = test is not None; show([self.wat[0], self.hose, self.jet] + tree(self.rule), wet)
        if wet: g, x, y = self.wat; d = np.hypot(x - 2.98, y - 3.2); lift(g, x, y, .012 + .10 * test + .004 * np.sin(d * 9 - u * 9) * np.exp(-d * .5) + .0012 * np.sin(x * 7 + u * 3) * np.sin(y * 6 - u * 2.4)); self.jet.scale = (1, 1, 1)
        n = len(self.foam)
        for i, o in enumerate(self.foam): self.fall(o, (foam * 1.1 - i / n) / .1, .5); o.hide_render |= scr >= 1
        g, x, y = self.scr; g.hide_render = not 0 < scr or tile >= 1
        if 0 < scr: t = (Y1 - y) / (Y1 - Y0) + self.sn[0] * .05; p = scr * 1.25 - .1; h = smooth((p - t) / .06); ruff = np.exp(-((p - .03 - t) / .05) ** 2) * (scr < 1); lift(g, x, y, -.03 + (Z['scr'] + .03) * h + self.sn[0] * .05 * ruff + self.sn[1] * .010 * (.12 + ruff))
        n = len(self.tl)
        for i, o in enumerate(self.tl): self.fall(o, (tile * 1.08 - i / n) / .08, .45)
        self.grout.hide_render = tile < 1
        for items, p, sp in ((self.pg, perg, .3), (self.fu, furn, .35)):
            n = len(items)
            for i, (o, d) in enumerate(items): t = (p * (1 + sp) - i / n) / sp; show(tree(o), t > 0); at = o.get('at') or tuple(o.location); o['at'] = at; o.location = Vector(at) + d * (1 - ease(min(1, max(0, t))))
        show(self.st, line > 0); self.emk.default_value = .4 + 16 * on
        for q, e in self.lit: q.data.energy = e * 1.7 * on * (line > 0)
        self.night(night); self.fill.data.energy = 160 * (1 - night) + 3 * night

    def fall(self, o, t, h):
        o.hide_render = t <= 0; at = o.get('at') or tuple(o.location); o['at'] = at; o.location = Vector(at) + Vector((0, 0, h * (1 - ease(min(1, max(0, t))))))


B1 = dict(plas=1); B2 = dict(**B1, mem=1); B3 = dict(**B2, foam=1, scr=1); B4 = dict(**B3, tile=1, paint=1); B5 = dict(**B4, perg=1); DONE = dict(**B5, furn=1, line=1)


def s_hook(s, u, n):
    p = u / n * 7.6
    if p < 1: s.state(junk=p < .55, plas=max(0, (p - .45) / .55))
    elif p < 2: s.state(**B1, mem=p - 1, u=u)
    elif p < 3: s.state(**B2, foam=min(1, (p - 2) * 2), scr=max(0, (p - 2.5) * 2))
    elif p < 4: s.state(**{**B3, 'tile': p - 3, 'paint': p - 3})
    elif p < 4.8: s.state(**B4, perg=(p - 4) / .8)
    elif p < 5.7: s.state(**B5, furn=(p - 4.8) / .9)
    else: q = inout((p - 6.0) / .9); s.state(**DONE, on=q, night=.94 * q)
    k = u / n; s.look(mixv((-1.35, -4.3, 2.35), (-1.1, -4.0, 2.25), k) + s.hand(u, .008), mixv((.45, 3, .75), (.5, 3, .8), k), 21, (.8, 3, .6), 9)

def s_plas(s, u, n):
    s.state(junk=u < 1.0, plas=max(0, min(1, (u - 1.1) / (n - 1.6)))); k = inout(u / n); s.look(mixv((1.6, -2.6, 1.75), (1.1, -3.4, 2.0), k) + s.hand(u, .007), mixv((-1.6, 3.6, .75), (-.4, 3.8, .75), k), 22, (-1.5, 3.5, .6), 7)

def s_memb(s, u, n):
    q = (2.35 + 2.3 * u / n) / 8; s.state(**B1, mem=q, u=u); k = inout(u / n); s.look(mixv((2.5, -4.2, 2.3), (2.9, -4.6, 2.5), k) + s.hand(u, .007), mixv((-1.1, .9, .1), (0, .9, .1), k), 22, (-.6, .6, .1), 5)

def s_test(s, u, n):
    s.state(**B2, test=min(1, .12 + u / (n - .3)), u=u); k = inout(u / n); s.look(mixv((-.55, -2.5, 1.35), (-.25, -2.1, 1.0), k) + s.hand(u, .005), mixv((1.0, .9, .05), (.75, .5, .08), k), 24, (.35, -.6, .10), 3.2)

def s_foam(s, u, n):
    h = n * .5; s.state(**B2, foam=min(1, .15 + u / (h - .15) * .85), scr=max(0, min(.97, (u - h) / (n - h) * .92))); k = inout(u / n); s.look(mixv((-1.8, -2.7, 1.7), (-.7, -4.0, 2.2), k) + s.hand(u, .007), mixv((.6, 2.4, .1), (.4, 1.9, .2), k), 22, (.3, 1.5, .1), 6)

def s_tile(s, u, n):
    s.state(**{**B3, 'tile': min(.99, .25 + .75 * u / (n - .3)), 'paint': min(1, .05 + u / (n - .8))}); k = inout(u / n); s.look(mixv((1.9, -.9, 1.35), (1.0, -3.9, 2.1), k) + s.hand(u, .007), mixv((-.8, 3.2, .3), (-.1, 2.8, .4), k), 22, (0, 1.8, .1), 6)

def s_perg(s, u, n):
    s.state(**B4, perg=min(1, .04 + u / (n - .5))); k = inout(u / n); s.look(mixv((-2.4, -2.1, 1.35), (-1.6, -3.0, 1.55), k) + s.hand(u, .007), mixv((1.3, 3.2, 1.5), (1.2, 3.2, 1.35), k), 22, (1.3, 2.6, 1.6), 7)

def s_furn(s, u, n):
    s.state(**B5, furn=min(1, .04 + u / (n - .6))); k = inout(u / n); s.look(mixv((-1.7, -1.3, 1.7), (-2.0, -2.2, 1.75), k) + s.hand(u, .007), mixv((1.3, 3.4, .6), (.9, 3.3, .8), k), 23, (1.2, 3.2, .5), 6)

def s_end(s, u, n):
    s.state(**DONE, on=inout((u - .7) / .8), night=.94 * inout((u - .1) / 1.5)); k = inout(u / n); s.look(mixv((-1.6, -1.9, 1.55), (-1.6, -3.6, 2.1), k) + s.hand(u, .007), mixv((1.0, 3.2, 1.0), (.6, 3, .95), k), 22, (1.1, 3.0, .8), 6)


SHOTS = {'hook': (3.6, '', s_hook), 'plas': (3.8, '', s_plas), 'memb': (4.6, '', s_memb), 'test': (3.8, '', s_test), 'foam': (4.6, '', s_foam), 'tile': (4.2, '', s_tile), 'perg': (4.0, '', s_perg), 'furn': (4.0, '', s_furn), 'end': (5.0, '', s_end)}

if __name__ == '__main__': main('rooftop', SHOTS, lambda k: Roof())
