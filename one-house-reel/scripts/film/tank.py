"""«خزان المية تحت الأرض»: an underground water tank from the dig to the lid. Usage: see games.py"""
from plot import *
from mistakes import thin
from plot import swap

CX, CY = 0, 1.2                      # centre of the tank
A, B_, T = 1.3, 1.2, .20             # half its length and width outside, wall thickness
BB, BT, WT, RT = -2.05, -1.85, -.34, -.18   # base bottom, base top, wall top, roof top
IA, IB = A - T, B_ - T
HOLE = (-.80, -.20, .55, 1.15)       # the manhole: x0, x1, y0, y1
PV = .055                            # paving above the ground


class Tank(Plot):
    def __init__(self):
        super().__init__()
        for o in [*self.stuff.children]:
            if abs(o.location.x) < 2.6 and -4.6 < o.location.y < -1.2: o.location.z = -50
        x, y = self.gx, self.gy
        dx, dy = np.maximum(np.abs(x - CX) - A - .42, 0), np.maximum(np.abs(y - CY) - B_ - .42, 0)
        d = np.hypot(dx, dy) + rough_(x, y, 1.6, 5) * .10
        self.pit = (BB - .10) * smooth(1 - d / .55) + rough_(x, y, 2.2, 21) * .05 + rough_(x, y, 5, 9) * .025; self.dist = d
        for o in self.lime + self.pegs: o.hide_render = True
        # the ground can open under the manhole
        no = bpy.data.materials.new('no'); no.use_nodes = True; q = no.node_tree.nodes; q.clear(); a, b = q.new('ShaderNodeBsdfTransparent'), q.new('ShaderNodeOutputMaterial'); no.node_tree.links.new(a.outputs[0], b.inputs[0]); self.soil.data.materials.append(no)
        c = np.empty(len(self.soil.data.polygons) * 3); self.soil.data.polygons.foreach_get('center', c); c = c.reshape(-1, 3); h = HOLE
        self.hatchmask = ((c[:, 0] > h[0] - .03) & (c[:, 0] < h[1] + .03) & (c[:, 1] > h[2] - .03) & (c[:, 1] < h[3] + .03)).astype(np.int32)
        self.steelwork(); self.concrete(); self.shutters(); self.coats(); self.waterwork(); self.top(); self.yard2()
        self.fillin = light('fill', 'AREA', (-2.2, -1.6, 3.2), (0, 1.2, -1.2), 90, 2, '#fff1de')
        self.inside_ = light('ins', 'AREA', (.7, .6, WT - .1), (-.6, 1.6, -1.4), 0, .4, '#eaf4ff')

    def steelwork(self):
        s, r = self.steel, random.Random(3); wire = tie(self.wire); wire.location = (0, 0, -50)
        self.base, self.cage = [], []
        L, W = A - .04, B_ - .04; z = BB + .05
        bx = sweep('bx', arc([(-L, 0, .20), (-L, 0, 0), (L, 0, 0), (L, 0, .20)], .04), .0066, s, True, 10); by = sweep('by', arc([(0, -W, .20), (0, -W, 0), (0, W, 0), (0, W, .20)], .04), .0066, s, True, 10)
        bx.location = by.location = (0, 0, -50)
        n = 14
        for i in range(n): self.base.append(copy(bx, (CX, CY - W + .03 + i * (2 * W - .06) / (n - 1) + r.gauss(0, .003), z), (0, 0, r.gauss(0, .003))))
        for i in range(n + 1):
            x = -L + .03 + i * (2 * L - .06) / n; q = copy(by, (CX + x + r.gauss(0, .003), CY, z + .014), (0, 0, r.gauss(0, .003))); self.base.append(q)
            for j in range(i % 2, n, 2): copy(wire, (0, -W + .03 + j * (2 * W - .06) / (n - 1), 0), (r.gauss(0, .2), r.gauss(0, .2), r.random() * 6), q)
        # wall cage: uprights in two faces, rings climbing
        up = sweep('up', arc([(.18, 0, 0), (0, 0, 0), (0, 0, WT + .10 - BB - .06)], .04), .0060, s, True, 10); up.location = (0, 0, -50)
        for face in (.045, T - .045):
            a, b = A - face, B_ - face
            for i in range(13):
                t = -1 + 2 * i / 12
                for x, y, rot in ((t * a, -b, math.pi / 2), (t * a, b, -math.pi / 2), (-a, t * b, 0), (a, t * b, math.pi)):
                    if abs(t) > .98 and abs(y) != b: continue
                    self.cage.append((copy(up, (CX + x + r.gauss(0, .002), CY + y + r.gauss(0, .002), BB + .06), (0, 0, rot)), i / 13 * .45, None))
            ring = sweep('ring', arc([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, 0)], .03), .0055, s, True, 8); ring.location = (0, 0, -50)
            for k in range(9):
                zz = BT + .08 + k * .165; q = copy(ring, (CX, CY, zz)); self.cage.append((q, .45 + k / 9 * .5, zz))
                for i in range(0, 13, 2):
                    t = -1 + 2 * i / 12
                    for x, y in ((t * a, -b), (t * a, b), (-a, t * b), (a, t * b)): copy(wire, (x, y, 0), (1.3, r.random(), r.random() * 6), q)
        pvc = mat('pvc', '#1f4f8f', .42); m = T / 2; self.stop = []
        for lo, hi in (((-A + m, -B_ + m), (A - m, -B_ + m)), ((-A + m, B_ - m), (A - m, B_ - m)), ((-A + m, -B_ + m), (-A + m, B_ - m)), ((A - m, -B_ + m), (A - m, B_ - m))):
            e = .004
            self.stop.append(slab('ws', (CX + lo[0] - e, CY + lo[1] - e, BT - .10), (CX + hi[0] + e, CY + hi[1] + e, BT + .10), pvc, .001))
            for zz in (-.09, 0, .092): self.stop.append(sweep('wb', [(CX + lo[0], CY + lo[1], BT + zz), (CX + hi[0], CY + hi[1], BT + zz)], .011, pvc, sides=10))
        lean = bumpy(boxmap('lean', 'concrete_floor_02', 1.2, 1.5, .2), 50, .6, .008)
        self.blind_ = slab('blinding', (CX - A - .18, CY - B_ - .18, BB - .10), (CX + A + .18, CY + B_ + .18, BB), lean, .015)

    def concrete(self):
        c = self.conc
        self.baseform = [slab('bf', lo, hi, self.timber, .003) for lo, hi in (((-A - .03, CY - B_ - .03, BB), (A + .03, CY - B_, BT + .03)), ((-A - .03, CY + B_, BB), (A + .03, CY + B_ + .03, BT + .03)), ((-A - .03, CY - B_, BB), (-A, CY + B_, BT + .03)), ((A, CY - B_, BB), (A + .03, CY + B_, BT + .03)))]
        self.basec = slab('base', (-A, CY - B_, BB), (A, CY + B_, BT), c, .006)
        self.lake, self.lx, self.ly = field('lake', (170, 160), -A + .002, A - .002, CY - B_ + .002, CY + B_ - .002, self.wetc)
        self.ln, self.ln2 = rough_(self.lx, self.ly, 6, 2, 6), rough_(self.lx, self.ly, 24, 7, 4)
        self.wallc, self.wallw = [], []
        for lo, hi in (((-A, -B_), (A, -B_ + T)), ((-A, B_ - T), (A, B_)), ((-A, -B_ + T), (-A + T, B_ - T)), ((A - T, -B_ + T), (A, B_ - T))):
            self.wallc.append(slab('wall', (lo[0], CY + lo[1], BT - .002), (hi[0], CY + hi[1], WT), c, .005))
            nx, ny = max(6, int((hi[0] - lo[0]) / .02)), max(6, int((hi[1] - lo[1]) / .02))
            o, x, y = field('ww', (nx, ny), lo[0] + .001, hi[0] - .001, CY + lo[1] + .001, CY + hi[1] - .001, self.wetc); self.wallw.append((o, x, y, rough_(x, y, 8, 5, 5)))

    def shutters(self):
        """Ply on both faces of each wall, with uprights and walers outside; every panel is its own group so it can travel."""
        self.panels = []
        def panel(axis, at, lo, hi, side, z1, out):
            g = empty('panel'); th = .018; a, b = (at, at + side * th) if side > 0 else (at + side * th, at)
            def put(l0, l1, d0, d1, z0, z2, m, bev=.002):
                d0, d1 = sorted((at + side * d0, at + side * d1))
                slab('p', *(((l0, d0, z0), (l1, d1, z2)) if axis == 'x' else ((d0, l0, z0), (d1, l1, z2))), m, bev, g)
            n = 3; L = hi - lo
            for i in range(n): put(lo + L * i / n + .001, lo + L * (i + 1) / n - .001, 0, th, BT + .002, z1, self.ply, .001)
            for i in range(7): x = lo + .05 + i * (L - .10) / 6; put(x - .025, x + .025, th, th + .05, BT + .01, z1 + .05, self.timber)
            for z in (BT + .25, BT + .75, BT + 1.25): put(lo - (.08 if out else 0), hi + (.08 if out else 0), th + .05, th + .10, z, z + .09, self.timber)
            for z in (BT + .295, BT + .795, BT + 1.295):
                for i in (1, 3, 5):
                    x = lo + .05 + (i - .5) * (L - .10) / 6; q = (x, at + side * (th + .115), z) if axis == 'x' else (at + side * (th + .115), x, z)
                    slab('nut', tuple(v - .035 for v in q), tuple(v + .035 for v in q), self.galv, .010, g)
            self.panels.append((g, Vector((0, side, 0)) if axis == 'x' else Vector((side, 0, 0)), out))
        panel('x', CY - B_, -A, A, -1, WT + .02, True); panel('x', CY + B_, -A, A, 1, WT + .02, True); panel('y', -A, CY - B_, CY + B_, -1, WT + .02, True); panel('y', A, CY - B_, CY + B_, 1, WT + .02, True)
        panel('x', CY - IB, -IA, IA, 1, WT + .02, False); panel('x', CY + IB, -IA, IA, -1, WT + .02, False); panel('y', -IA, CY - IB, CY + IB, 1, WT + .02, False); panel('y', IA, CY - IB, CY + IB, -1, WT + .02, False)
        self.braces = [sweep('br', [(-IA + .13, CY + y, z), (IA - .13, CY + y, z)], .024, self.prop, sides=12) for y in (-.45, .45) for z in (BT + .3, BT + 1.3)]

    def coats(self):
        gr, wh = bumpy(speckled('slurry1', '#a9adad', '#9a9f9f', '#b8bcbb', 6, .7, 0, .5, .002), 90, .5, .0015), bumpy(speckled('slurry2', '#dfe3e2', '#d3d8d7', '#ebeeec', 5, .55, 0, .4, .002), 80, .5, .0015)
        self.ck, self.csk = [], []; self.slur = (gr, wh)
        for j, (m, d) in enumerate(((gr, .0015), (wh, .003))):
            q, k = coating(f'coat{j}', 2, BT, WT, m, None, 5, wet=4); self.ck.append(k); fl, k2 = coating(f'coatf{j}', 1, CY + IB, CY - IB, m, None, 4, wet=4); self.ck.append(k2)
            e = [slab('cw', lo, hi, q, .0004) for lo, hi in (((-IA, CY - IB, BT), (IA, CY - IB + d, WT)), ((-IA, CY + IB - d, BT), (IA, CY + IB, WT)), ((-IA, CY - IB, BT), (-IA + d, CY + IB, WT)), ((IA - d, CY - IB, BT), (IA, CY + IB, WT)))]
            self.csk.append(e + [slab('cf', (-IA, CY - IB, BT), (IA, CY + IB, BT + d), fl, .0004)])
        tar = bumpy(mat('tar', '#0e0e10', .28), 45, .7, .006); self.tar_ = [slab('to', lo, hi, tar, .004) for lo, hi in (((-A - .004, CY - B_ - .004, BB), (A + .004, CY - B_ + .001, WT)), ((-A - .004, CY - B_, BB), (-A + .001, CY + B_ + .004, WT)), ((A - .001, CY - B_, BB), (A + .004, CY + B_ + .004, WT)), ((-A, CY + B_ - .001, BB), (A, CY + B_ + .004, WT)))]
        self.cove = []; c = .055
        for p, q, nx, ny in (((-IA, CY - IB), (IA, CY - IB), 0, 1), ((-IA, CY + IB), (IA, CY + IB), 0, -1), ((-IA, CY - IB), (-IA, CY + IB), 1, 0), ((IA, CY - IB), (IA, CY + IB), -1, 0)):
            v = [(a[0] + nx * o, a[1] + ny * o, BT + z) for a in (p, q) for o, z in ((0, 0), (c, 0), (c * .35, c * .35), (0, c))]
            self.cove.append(mesh('cove', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], self.mortar, None, True))
        g = self.brush = empty('brush'); wood = mat('bw', '#c98f4e', .5); hair = bumpy(mat('hair', '#e8dcc0', .9), 300, 1, .004)
        slab('bh', (-.085, -.02, -.02), (.085, .02, .03), wood, .008, g); slab('bh', (-.080, -.018, -.085), (.080, .018, -.02), hair, .004, g); sweep('bs', [(0, 0, .02), (0, -.25, .55), (0, -.6, 1.25)], .013, wood, sides=12, parent=g)

    def waterwork(self):
        self.wat = thin('water', '#a9d8e6', .05); next(q for q in self.wat.node_tree.nodes if q.type == 'LAYER_WEIGHT').inputs[0].default_value = .20
        self.pool, self.px, self.py = field('pool', (180, 160), -IA + .004, IA - .004, CY - IB + .004, CY + IB - .004, self.wat)
        self.nz_, self.na_ = 50, 18
        self.jetw = mesh('jw', [(0, 0, 0)] * (50 * 18), [(i * 18 + j, i * 18 + (j + 1) % 18, (i + 1) * 18 + (j + 1) % 18, (i + 1) * 18 + j) for i in range(49) for j in range(18)], thin('jetw', '#d6ebf2', .14))
        red = mat('mark', RED, .5); self.mark = [slab('mk', (IA - .30, CY + IB - .006, -.80), (IA - .06, CY + IB - .0035, -.79), red, .0005), slab('mk', (IA - .19, CY + IB - .006, -.86), (IA - .17, CY + IB - .0035, -.73), red, .0005)]
        self.tap = sweep('gh', arc([(-1.9, .2, .10), (-1.45, .55, .25), (-1.0, .85, .02), (-.95, .9, -.30)], .22, 9), .021, mat('hoseg', '#2d7a4f', .4), sides=16)
        # float valve
        br = bumpy(mat('brass', '#c79a45', .25, 1), 60, .1); g = self.valve = empty('valve', None, (-IA + .003, CY + .25, -.62)); pp = mat('ppr', '#e9ebe6', .35)
        lathe_ = lambda pr, x: setattr(lathe('v', pr, br, g, 28), 'rotation_euler', (0, math.pi / 2, 0))
        o = lathe('v', [(.001, 0), (.034, 0), (.034, .012), (.020, .014), (.020, .05), (.026, .052), (.026, .10), (.018, .104), (.001, .104)], br, g, 28); o.rotation_euler = (0, math.pi / 2, 0)
        sweep('vo', arc([(.075, 0, 0), (.075, 0, -.075)], .01), .015, br, sides=18, parent=g); slab('vp', (.070, -.006, .015), (.090, .006, .050), br, .003, g)
        self.arm = empty('arm', g, (.080, 0, .040)); sweep('ar', [(0, 0, 0), (.30, 0, 0)], .0042, br, sides=10, parent=self.arm); ball('fl', .075, (.36, 0, 0), mat('floatm', '#e8641f', .28, coat=.5), self.arm, (1, 1, .82), 40)
        self.pump = [sweep('suc', arc([(IA - .28, CY + .45, WT + .3), (IA - .28, CY + .45, BT + .22)], .05), .020, pp, sides=18), lathe('foot', [(.001, 0), (.032, 0), (.034, .05), (.026, .07), (.026, .10), (.001, .10)], br, None, 24)]; self.pump[1].location = (IA - .28, CY + .45, BT + .13)
        self.pump += [ball('cu', .034, (IA - .28, CY + .45, z), pp, None, (1, 1, .8), 18) for z in (-.9,)]

    def top(self):
        h, c = HOLE, self.conc; z0, z1 = WT, RT
        ring = lambda n, lo, hi, m, bev=.004: [slab(n, a, b, m, bev) for a, b in (((-A, CY - B_, lo), (h[0], CY + B_, hi)), ((h[1], CY - B_, lo), (A, CY + B_, hi)), ((h[0], CY - B_, lo), (h[1], h[2], hi)), ((h[0], h[3], lo), (h[1], CY + B_, hi)))]
        self.deck_ = [slab('dk', (-IA + i * IA / 2, y0, WT - .02), (-IA + (i + 1) * IA / 2 - .003, y1, WT), self.ply, .001) for i in range(4) for y0, y1 in ((CY - IB, CY), (CY + .003, CY + IB)) if not (i in (0, 1) and False)]
        self.rf, r = [], random.Random(8)
        for i in range(15): y = CY - B_ + .05 + i * (2 * B_ - .1) / 14; self.rf += [sweep('rx', [(a, y, WT + .035), (b, y, WT + .035)], .0058, self.steel, True, 8) for a, b in (((-A + .03, h[0] - .04), (h[1] + .04, A - .03)) if h[2] - .03 < y < h[3] + .03 else ((-A + .03, A - .03),))]
        for i in range(16): x = -A + .05 + i * (2 * A - .1) / 15; self.rf += [sweep('ry', [(x, a, WT + .048), (x, b, WT + .048)], .0058, self.steel, True, 8) for a, b in (((CY - B_ + .03, h[2] - .04), (h[3] + .04, CY + B_ - .03)) if h[0] - .03 < x < h[1] + .03 else ((CY - B_ + .03, CY + B_ - .03),))]
        box_ = ((h[0] - .02, h[2] - .02), (h[1] + .02, h[2])), ((h[0] - .02, h[3]), (h[1] + .02, h[3] + .02)), ((h[0] - .02, h[2]), (h[0], h[3])), ((h[1], h[2]), (h[1] + .02, h[3]))
        self.hatchform = [slab('hf', (*a, WT), (*b, RT + .06), self.ply, .001) for a, b in box_]
        self.redge = [slab('re', a, b, self.timber, .003) for a, b in (((-A - .03, CY - B_ - .03, WT - .05), (A + .03, CY - B_, RT + .03)), ((-A - .03, CY + B_, WT - .05), (A + .03, CY + B_ + .03, RT + .03)), ((-A - .03, CY - B_, WT - .05), (-A, CY + B_, RT + .03)), ((A, CY - B_, WT - .05), (A + .03, CY + B_, RT + .03)))]
        self.roofc = ring('rc', z0, z1, c); self.roofw = []
        for a, b in (((-A, CY - B_), (h[0] - .02, CY + B_)), ((h[1] + .02, CY - B_), (A, CY + B_)), ((h[0] - .02, CY - B_), (h[1] + .02, h[2] - .02)), ((h[0] - .02, h[3] + .02), (h[1] + .02, CY + B_))):
            nx, ny = int((b[0] - a[0]) / .018), int((b[1] - a[1]) / .018); o, x, y = field('rw', (nx, ny), a[0], b[0], a[1], b[1], self.wetc); self.roofw.append((o, x, y, rough_(x, y, 6, 31, 6), rough_(x, y, 24, 37, 4)))
        self.neck = [slab('nk', (*a, RT - .001), (*b, PV - .012), c, .003) for a, b in (((h[0] - .10, h[2] - .10), (h[1] + .10, h[2])), ((h[0] - .10, h[3]), (h[1] + .10, h[3] + .10)), ((h[0] - .10, h[2]), (h[0], h[3])), ((h[1], h[2]), (h[1] + .10, h[3])))]
        iron = bumpy(mat('castiron', '#2b2d30', .45, .75), 40, .4, .002); self.frame = [slab('fr', (*a, PV - .03), (*b, PV + .004), iron, .003) for a, b in (((h[0] - .035, h[2] - .035), (h[1] + .035, h[2] + .012)), ((h[0] - .035, h[3] - .012), (h[1] + .035, h[3] + .035)), ((h[0] - .035, h[2]), (h[0] + .012, h[3])), ((h[1] - .012, h[2]), (h[1] + .035, h[3])))]
        self.lid = empty('lid', None, (h[0] + .010, 0, PV + .004)); w = h[1] - h[0] - .022; l0, l1 = h[2] + .011, h[3] - .011
        slab('ld', (0, l0, -.014), (w, l1, .002), iron, .003, self.lid)
        for i in range(9):
            for j in range(9): q = slab('kn', (.045 + i * .061 - .018, l0 + .045 + j * .061 - .005, .001), (.045 + i * .061 + .018, l0 + .045 + j * .061 + .005, .005), iron, .0015, self.lid); q.rotation_euler.z = math.pi / 4 * (1 if (i + j) % 2 else -1)
        sweep('hd', arc([(w - .10, (l0 + l1) / 2 - .06, .002), (w - .10, (l0 + l1) / 2 - .06, .020), (w - .10, (l0 + l1) / 2 + .06, .020), (w - .10, (l0 + l1) / 2 + .06, .002)], .012), .006, self.galv, sides=10, parent=self.lid)

    def yard2(self):
        g = self.done_ = empty('done2'); r = random.Random(5); s, h = .60, HOLE; m = pbr('pav2', 'concrete_pavement', 2.4, value=1.35, sat=.5); self.tiles_ = []
        x0, y0 = h[0] - s * 4 - .035, h[2] - s * 5 - .035
        def tile(a, b, c, d): self.tiles_.append(slab('pv', (a + .002, b + .002, .004), (c - .002, d - .002, PV + r.gauss(0, .0006)), m, .004))
        xs = [h[0] - .035 - s * k for k in range(5, 0, -1)] + [h[0] - .035, h[1] + .035] + [h[1] + .035 + s * k for k in range(1, 6)]; ys = [h[2] - .035 - s * k for k in range(5, 0, -1)] + [h[2] - .035, h[3] + .035] + [h[3] + .035 + s * k for k in range(1, 5)]
        for j, (b, d) in enumerate(zip(ys, ys[1:])):
            for i, (a, c) in enumerate(zip(xs, xs[1:])):
                if (i, j) != (5, 5): tile(a, b, c, d)
        top = ys[-1]; wl = bumpy(mat('gw', '#e9dcc6', .75), 260, .2, .0008)
        slab('gwall', (xs[0] - .2, top, -.1), (xs[-1] + .2, top + .2, 2.4), wl, .01, g); slab('cop', (xs[0] - .25, top - .04, 2.4), (xs[-1] + .25, top + .24, 2.47), pbr('copm', 'marble_01', .9), .006, g)
        slab('bed', (xs[0], top - .55, 0), (xs[-1], top - .50, .34), pbr('plinthm', 'stone_brick_wall_001', 1.1, value=1.35, sat=.7), .004, g); slab('earth', (xs[0], top - .50, 0), (xs[-1], top, .28), self.soilm, .01, g)
        for i in range(6): t = plant(i * 1.7); big(t, (.9, 1.15, .8)[i % 3]); t.location = (-2.6 + i * 1.05, top - .27, .27); t.parent = g
        self.wlamps = []
        for x in (-1.6, 1.4): slab('wl', (x - .05, top - .06, 1.70), (x + .05, top, 1.95), self.black, .006, g); self.wlamps.append(self.lamp((x, top - .12, 1.68), (x, top - .10, 0), 0, .08))
        q = asset('painted_wooden_bench', (0, 0, 0), 0, 1); big(q, 1.4, 0); q.location = (1.45, top - .95, PV); q.parent = g

    def state(self, pit=1, blind=1, mesh_=0, cage=0, stop=0, base=0, shut=0, wall=0, bare=0, cove=0, coat=0, water=None, tar=0, roof=0, rmesh=0, slab_=0, fill=0, pave=0, lid=None, valve=0, done=0, frame=0):
        self.land(pit, fill); show([self.blind_], blind > 0); n = len(self.base)
        for i, o in enumerate(self.base): show(tree(o), mesh_ > i / n and base < 1)
        for o, k, z in self.cage:
            show(tree(o), cage > k and wall < 1)
            if z is not None: o.location.z = z
        show(self.stop, stop > 0 and wall < 1); show(self.baseform, 0 < mesh_ and wall <= 0 and shut <= 0 and not bare); show([self.basec], base >= 1); self.lake.hide_render = True
        if 0 < base < 1:
            self.lake.hide_render = False; t = (self.lx + A) / (2 * A) + self.ln * .12; h = smooth((base * 1.5 - .15 - t) / .22); ruff = np.exp(-((base * 1.5 - .26 - t) / .14) ** 2)
            lift(self.lake, self.lx, self.ly, np.minimum(BB + .004 + (BT - BB - .004) * h + self.ln * .045 * ruff + self.ln2 * .010 * (.2 + ruff), BT + .05))
        for g, d, out in self.panels: show(tree(g), shut > 0); a = 1 - inout(shut * 1.35 - (.35 if out else 0)); g.location = d * (a * (.55 if out else .45)) + Vector((0, 0, a * (.9 if not out else .5)))
        show(self.braces, shut >= 1); show(self.wallc, wall >= 1)
        for i, (o, x, y, nn) in enumerate(self.wallw): o.hide_render = not 0 < wall < 1; (0 < wall < 1) and lift(o, x, y, BT + (WT - BT) * wall + nn * .035 + .012 * np.sin(x * 5 + y * 4))
        show(self.cove, cove > 0); m = self.mortar if coat < .06 else self.slur[0] if coat < .56 else self.slur[1]
        for o in self.cove: o.data.materials[0] = m
        c = [min(1, max(0, coat * 2 - j)) for j in (0, 1)]
        for j in (0, 1): self.ck[2 * j].default_value = min(1, max(0, c[j] * 1.6 - .6)); self.ck[2 * j + 1].default_value = min(1, c[j] * 1.6); show(self.csk[j], c[j] > 0)
        show(self.tar_, tar > 0); show(tree(self.brush), False); self.jetw.hide_render = True; show([self.tap], False)
        self.pool.hide_render = water is None
        if water is not None: self.level = water
        show(self.mark, False); show(self.deck_ + self.hatchform + self.redge, 0 < roof and slab_ < 1); seq(self.rf, rmesh if slab_ < 1 else 0); show(self.roofc, slab_ >= 1)
        for i, (o, x, y, a, b) in enumerate(self.roofw):
            o.hide_render = not 0 < slab_ < 1
            if 0 < slab_ < 1: t = (x + A) / (2 * A) + a * .10; h = smooth((slab_ * 1.35 - .1 - t) / .10); f = np.exp(-((slab_ * 1.35 - .16 - t) / .09) ** 2); lift(o, x, y, RT - .155 + .155 * h + a * .04 * f + b * .010 * (.25 + f))
        self.soil.data.polygons.foreach_set('material_index', self.hatchmask * int(frame > 0)); self.soil.data.update()
        show(self.neck + self.frame, frame > 0); show(tree(self.lid), lid is not None)
        if lid is not None: self.lid.rotation_euler.y = -math.radians(105) * (1 - lid)
        k = len(self.tiles_); order_ = sorted(self.tiles_, key=lambda o: (o.location.y, o.location.x)) if not hasattr(self, 'ord') else self.ord; self.ord = order_
        for i, o in enumerate(order_): t = pave * k * 1.05 - i; o.hide_render = t <= 0; o.location.z = o.get('z0', o.location.z); o['z0'] = o.location.z; o.location.z += .12 * (1 - ease(min(1, max(0, t / 4))))
        show(tree(self.valve) + self.pump, valve > 0); show(tree(self.done_), done > 0); show(tree(self.stuff), done <= 0)
        for o, i in self.stones: o.hide_render = done > 0 and abs(o.location.x) < 4 and -3.5 < o.location.y < 4.4
        self.inside_.data.energy = 0; self.fillin.data.energy = 90
        for l in self.wlamps: l.data.energy = 0
        for q in self.clods: q[0].location = (0, 0, -40)
        self.night(0)
        for o in (getattr(self, 'jet', None), getattr(self, 'hose', None), *getattr(self, 'bits', [])):
            if o: o.hide_render = True

    def waves(self, u, at=None, a=.004):
        x, y = self.px, self.py; z = a * .5 * (np.sin(x * 7 + u * 2.1) * np.sin(y * 6 - u * 1.7) + .6 * np.sin(x * 15 - y * 11 + u * 3.3))
        if at: d = np.hypot(x - at[0], y - at[1]); z = z + a * 2.4 * np.sin(d * 42 - u * 15) * np.exp(-d * 3.4) + a * 5 * np.exp(-(d / .05) ** 2)
        lift(self.pool, x, y, self.level + z)

    def run(self, p, v, z1, r, u):
        """Water leaving p with speed v (m/s) and falling to z1."""
        self.jetw.hide_render = r <= 0; co = []; tm = (v.z + math.sqrt(max(0, v.z ** 2 + 19.6 * max(.01, p.z - z1)))) / 9.8
        for i in range(50):
            t = tm * i / 49; c = p + v * t + Vector((0, 0, -4.9 * t * t)); w = r * (1 - .25 * i / 49)
            for j in range(18): a = j / 18 * 2 * math.pi; n = 1 + (.12 + .35 * i / 49) * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, i * .22 - u * 16))); co += [c.x + math.cos(a) * w * n, c.y + math.sin(a) * w * n, c.z]
        self.jetw.data.vertices.foreach_set('co', co); self.jetw.data.update()


def s_hook(s, u, n):
    p = u / n * 9.4
    if p < 1: s.state(pit=inout(p), blind=0); .05 < p < .95 and s.flying(p, 1)
    elif p < 2: s.state(mesh_=p - 1, cage=(p - 1) * 1.0, stop=1)
    elif p < 3: s.state(mesh_=1, cage=1, stop=1, base=min(.99, p - 2))
    elif p < 4: s.state(mesh_=1, cage=1, base=1, shut=min(1, (p - 3) * 1.4), wall=max(0, min(.99, (p - 3.6) * 2.4)))
    elif p < 5: s.state(base=1, wall=1, cove=1, coat=p - 4, tar=1)
    elif p < 6: s.state(base=1, wall=1, cove=1, coat=1, tar=1, water=BT + (p - 5) * 1.1); s.waves(u)
    elif p < 7: s.state(base=1, wall=1, tar=1, coat=1, roof=1, rmesh=min(1, (p - 6) * 2), slab_=min(.99, max(0, (p - 6.45) * 1.9)))
    elif p < 8: s.state(base=1, wall=1, slab_=1, frame=1, fill=min(1, (p - 7) * 1.2))
    else: s.state(base=1, wall=1, slab_=1, frame=1, fill=1, pave=min(1, (p - 8) * 1.25), lid=1, done=1)
    k = u / n; s.look(mixv((-2.9, -2.7, 3.1), (-2.5, -3.1, 3.0), k) + s.hand(u, .012), mixv((-.15, .85, -.75), (-.15, 1.2, -.25), inout(k)), 25, (0, .8, -.6), 11)

def s_dig(s, u, n):
    q = inout((u - .5) / (n - 1.2)); s.state(pit=q, blind=0); .55 < u < n - .7 and s.flying(u - .5, n - 1.1); k = inout(u / n)
    s.look(mixv((-3.0, -2.3, 1.3), (-2.7, -2.2, 2.7), k) + s.hand(u, .012), mixv((-.9, .4, -.2), (-.25, 1.1, -1.2), k), 25, (-1, .2, -.6), 7)

def s_steel(s, u, n):
    a = u / (n - .5); s.state(mesh_=min(1, a * 2.6), cage=min(1, max(.0, a * 1.55 - .5)), stop=a > .42)
    for o, k, z in s.cage:
        if z is not None: t = (min(1, max(0, a * 1.55 - .5)) - k) * 9; o.location.z = z + (1 - ease(t)) * .8
    k = inout(u / n); s.look(mixv((-1.55, -.55, .25), (-1.95, -1.05, 1.05), k) + s.hand(u, .008), mixv((-.35, .95, -1.95), (-.20, 1.15, -1.40), k), 26, mixv((-.7, .5, -2), (-.7, .4, -1.5), k), 5)

def s_base(s, u, n):
    p = min(.99, .06 + .92 * u / (n - .3)); s.state(mesh_=1, cage=1, stop=1, base=p); k = u / n; x = -A + 2 * A * min(.92, p * .98)
    s.stream(x - .05, CY + .55 * math.sin(u * 1.3), BT + .04, u, 1 - inout((u - n + .4) / .35), -.9); s.hose.location.z = -.92
    s.look(mixv((-1.95, -.95, .35), (-1.55, -1.05, .30), k) + s.hand(u, .008), mixv((-.55, 1.0, -1.85), (-.05, 1.15, -1.80), k), 27, (x * .6 - .2, .8, BT), 5)

def s_walls(s, u, n):
    a = u / 1.7; w = min(.985, max(0, (u - 1.9) / (n - 2.1))); s.state(base=1, cage=1, stop=1, shut=min(1, .02 + a), wall=max(.0, w) if u > 1.9 else 0); k = inout(u / n)
    if u > 1.9: s.stream(-.55 + .5 * (w), CY - B_ + T / 2, BT + (WT - BT) * w + .05, u, 1 - inout((u - n + .3) / .25), .22); s.hose.location.z = .20
    s.look(mixv((-2.45, -1.9, 1.35), (-1.75, -1.45, .95), k) + s.hand(u, .010), mixv((-.15, .9, -1.1), (-.25, .35, -.72), k), 26, mixv((-.6, 0, -.6), (-.5, .1, -.4), k), 6)

def s_coat(s, u, n):
    q = min(1, .06 + u / (n - .3)); s.state(base=1, wall=1, cove=1, coat=q, tar=1); k = inout(u / n); j = 0 if q < .5 else 1; f = q * 2 - j; show(tree(s.brush), True)
    w = min(1, max(0, f * 1.6 - .6)); fl = min(1, f * 1.6)
    if w > 0: s.brush.location = (-.35 + .6 * math.sin(u * 5.0), CY + IB - .085, BT + (1.4 * w - .2) * (WT - BT) + .02); s.brush.rotation_euler = (-1.15, 0, .2 * math.cos(u * 5))
    else: s.brush.location = (-.30 + .6 * math.sin(u * 5.0), CY + IB - (1.4 * fl - .2) * 2 * IB, BT + .09); s.brush.rotation_euler = (.15, 0, .2 * math.cos(u * 5))
    s.look(mixv((-.85, -.55, 1.15), (-.60, -.30, .65), k) + s.hand(u, .006), mixv((-.12, 1.25, -1.60), (-.12, 1.80, -1.20), k), 25, mixv((-.2, 1.3, -1.8), (-.2, 2.1, -1.2), k), 5)

def s_test(s, u, n):
    z = BT + .05 + (1.0) * min(1, u / (n - .6)); s.state(base=1, wall=1, cove=1, coat=1, tar=1, water=z); show([s.tap] + s.mark, True); on = u < n - .7
    s.waves(u, (-.88, .90) if on else None, .005 if on else .003); on and s.run(Vector((-.945, .905, -.31)), Vector((.12, .02, -.6)), z, .018, u); k = inout(u / n)
    s.look(mixv((-.55, -.75, 1.25), (-.10, -.30, .55), k) + s.hand(u, .008), mixv((-.25, 1.15, -1.25), (.30, 1.80, -.92), k), 25, mixv((-.4, 1, -1.5), (.6, 2.0, -.85), k), 5)

def s_roof(s, u, n):
    a = min(1, .05 + u / 1.5); p = 0 if u < 1.7 else min(.99, (u - 1.7) / (n - 2.0) + .02); s.state(base=1, wall=1, coat=1, tar=1, roof=1, rmesh=a, slab_=p); k = inout(u / n)
    s.look(mixv((-2.1, -1.15, .95), (-1.95, -.95, 1.15), k) + s.hand(u, .008), mixv((-.25, .95, -.35), (-.05, 1.05, -.30), k), 26, (-.7, .5, -.2), 6)

def s_float(s, u, n):
    q = inout(u / (n - .9)); z = -1.02 + .40 * q; s.state(base=1, wall=1, cove=1, coat=1, tar=1, slab_=1, fill=1, frame=1, valve=1, water=z); s.fillin.data.energy = 0; s.inside_.data.energy = 26
    dz = (z + .012) - (-.62 + .040); ang = math.asin(max(-.95, min(.3, dz / .36))); s.arm.rotation_euler.y = -ang; on = 1 - inout((q - .80) / .19)
    s.waves(u, (-IA + .082, CY + .25) if on > .05 else None, .0035); on > .03 and s.run(Vector((-IA + .078, CY + .25, -.695)), Vector((0, 0, -.5)), z, .013 * on, u); k = inout(u / n)
    s.look(mixv((-.28, .62, -.42), (-.36, .72, -.44), k) + s.hand(u, .003), mixv((-.90, 1.47, -.78), (-.86, 1.47, -.66), k), 27, (-.85, 1.45, -.70), 5)

def s_end(s, u, n):
    c = inout((u - 1.7) / 1.0); s.state(base=1, wall=1, cove=1, coat=1, slab_=1, fill=1, frame=1, pave=1, lid=c, done=1, water=-.66); s.waves(u); s.inside_.data.energy = 30; s.night(.55 * inout((u - 1.6) / 1.6))
    s.fillin.data.energy = 60 * (1 - inout((u - 1.6) / 1.6)); k = inout((u - .3) / (n - .5))
    for l in s.wlamps: l.data.energy = 26 * inout((u - 2.4) / .7)
    s.look(mixv((-.95, -.35, 1.05), (-1.55, -3.1, 1.75), k) + s.hand(u, .008), mixv((-.48, .92, -.35), (-.25, 1.6, .55), k), 25, mixv((-.5, .85, -.3), (-.4, 1.2, .1), k), 6)

SHOTS = {'hook': (3.6, '', s_hook), 'dig': (3.6, '', s_dig), 'steel': (4.2, '', s_steel), 'base': (3.8, '', s_base), 'walls': (4.6, '', s_walls), 'coat': (4.2, '', s_coat), 'test': (4.4, '', s_test), 'roof': (4.0, '', s_roof), 'float': (4.2, '', s_float), 'end': (5.0, '', s_end)}

if __name__ == '__main__': main('tank', SHOTS, lambda k: Tank())
