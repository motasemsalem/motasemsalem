"""«حمّام سباحة»: a corner of the garden of villa.py becomes a swimming pool. Usage: see games.py"""
from villa import *
import room as R
from mistakes import thin
from fence import KEEP

X0, X1, Q0, Q1 = 1.55, 5.45, -6.45, -2.65      # the water: 3.9 x 3.8 m
T, FL, WL, TP = .20, -1.35, -.12, -.03         # wall thickness, floor, water level, top of the concrete
A0, A1, B0, B1 = .80, 7.55, -8.2, -1.75        # the ground that is opened, and the deck


def mosaic(name, u, v, s=.05):
    """Glass mosaic on the plane of the world axes u, v; 'c' drives the moving light that water throws on it, 't' its time."""
    m = mat(name, '#2a8fb0', .12, coat=.6); n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']
    def op(kind, a, b=0., c=None):
        q = n.new('ShaderNodeMath'); q.operation = kind
        for i, w in enumerate((a, b) if c is None else (a, b, c)):
            if isinstance(w, (int, float)): q.inputs[i].default_value = w
            else: l.new(w, q.inputs[i])
        return q.outputs[0]
    g, sp = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'], sp.inputs[0]); a, b = (op('DIVIDE', sp.outputs[i], s) for i in (u, v))
    cb, wn, rp = n.new('ShaderNodeCombineXYZ'), n.new('ShaderNodeTexWhiteNoise'), n.new('ShaderNodeValToRGB'); l.new(op('FLOOR', a), cb.inputs[0]); l.new(op('FLOOR', b), cb.inputs[1]); l.new(cb.outputs[0], wn.inputs[0]); l.new(wn.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements; e[0].color, e[1].color = srgb('#1d7fa6'), srgb('#7fd0dd'); rp.color_ramp.interpolation = 'CONSTANT'
    for k, c in ((.3, '#2f9fbe'), (.6, '#4bb6cd'), (.85, '#a9e2e6')): e.new(k).color = srgb(c)
    e[-1].position = .95
    ed = op('MAXIMUM', op('ABSOLUTE', op('SUBTRACT', op('FRACT', a), .5)), op('ABSOLUTE', op('SUBTRACT', op('FRACT', b), .5))); gr = op('GREATER_THAN', ed, .455)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; l.new(gr, mx.inputs[0]); l.new(rp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = srgb('#d5e6e6')
    vo, no, ad = n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeVectorMath'); vo.voronoi_dimensions = '4D'; vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 3.0; no.inputs['Scale'].default_value = 2.2; ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (.35, .35, .35)
    l.new(g.outputs['Position'], no.inputs['Vector']); l.new(no.outputs['Color'], ad.inputs[0]); l.new(g.outputs['Position'], ad.inputs[2]); l.new(ad.outputs[0], vo.inputs['Vector']); tm, k = n.new('ShaderNodeValue'), n.new('ShaderNodeValue'); l.new(tm.outputs[0], vo.inputs['W']); k.outputs[0].default_value = 0
    ln = op('POWER', op('MAXIMUM', op('SUBTRACT', 1, op('DIVIDE', vo.outputs[0], .16)), 0), 2.2); f = op('ADD', op('SUBTRACT', 1, op('MULTIPLY', k.outputs[0], .18)), op('MULTIPLY', op('MULTIPLY', ln, k.outputs[0]), 1.6))
    vm = n.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; l.new(mx.outputs[2], vm.inputs[0]); l.new(f, vm.inputs['Scale']); l.new(vm.outputs[0], p.inputs['Base Color'])
    return m, tm.outputs[0], k.outputs[0]


class Pool(Villa):
    def __init__(self):
        super().__init__(); self.k = {}; self.fd = []; gone = []
        for q in self.gd[:]:
            o, at, _, _ = q; bb = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type == 'MESH' else [o.location]; cx, cy = sum(b.x for b in bb) / len(bb), sum(b.y for b in bb) / len(bb)
            if cx > .78 and cy < -1.76 and o.name.startswith(('pv', 'lw')): self.gd.remove(q); gone += tree(o) if o.name.startswith('pv') else []; self.lawn = o if o.name.startswith('lw') else getattr(self, 'lawn', None)
            elif o.name.startswith('jacaranda'): o.location.x = q[1].x = 7.9; o.location.y = q[1].y = -.6
        for o in gone: bpy.data.objects.remove(o)
        bpy.context.view_layer.update()
        for o in self.fix[:]:
            if o.location.x > 1.5 and o.location.y < -2: self.fix.remove(o); show([o], False)
        for q in self.lit[:]:
            if q[0].location.x > 1.5 and q[0].location.y < -2: self.lit.remove(q)
        bpy.data.objects.remove(bpy.data.objects['far']); G = -.10; m = self.soilm; pl = lambda a, b, c, d, z=G: mesh('gl', [(a, c, z), (b, c, z), (b, d, z), (a, d, z)], [(0, 1, 2, 3)], m)
        for r in ((-60, 60, 8.7, 60), (-60, 60, -60, B0 + .02), (-60, -6.9, B0, 8.75), (A1 - .02, 60, B0, 8.75), (6.9, A1, B1 - .02, 8.75), (-6.95, A0 + .02, B0, -5.1)): pl(*r)
        o, x, y = self.pf = field('pf', (300, 280), A0, A1, B0, B1, m); e = np.clip(np.minimum(np.minimum(x - A0, A1 - x), np.minimum(y - B0, B1 - y)) / .25, 0, 1); base = -.05 - .05 * np.clip((B1 - y) / 5, 0, 1); self.base0 = base + (rough_(x, y, .7, 3) * .03 + rough_(x, y, 5, 8) * .014) * e
        d = np.hypot(np.maximum(np.maximum(X0 - T - x, x - X1 - T), 0), np.maximum(np.maximum(Q0 - T - y, y - Q1 - T), 0)); self.pd = d + rough_(x, y, 1.8, 5) * .08; self.pn = rough_(x, y, 2.4, 21) * .05 + rough_(x, y, 6, 9) * .02; self.pin = d <= 0
        sx, sy = self.gx, self.gy; self.hole = (sx > A0 + .06) & (sy < B1 - .06)
        self.steelwork(); self.shell(); self.linings(); self.deck(); self.water(); self.stuff_()

    def steelwork(self):
        r = random.Random(5); self.lean2 = slab('ln', (X0 - T - .12, Q0 - T - .12, FL - .30), (X1 + T + .12, Q1 + T + .12, FL - .22), self.conc, .01); s = self.rb = []; L, M = X1 - X0 + 2 * T - .1, Q1 - Q0 + 2 * T - .1; cx, cy = (X0 + X1) / 2, (Q0 + Q1) / 2; z0 = FL - .16
        for lay in (0, 1):
            up = TP + .12 - z0; k = .06 * (1 if lay else -1) - .05 + .05; zz = z0 + lay * .10; a, b = L / 2 - .04 - lay * .10, M / 2 - .04 - lay * .10
            bx = sweep('bx', arc([(-a, 0, up - lay * .1), (-a, 0, 0), (a, 0, 0), (a, 0, up - lay * .1)], .05), .0075, self.steel, True, 7); by = sweep('by', arc([(0, -b, up - lay * .1), (0, -b, 0), (0, b, 0), (0, b, up - lay * .1)], .05), .0075, self.steel, True, 7); bx.location = by.location = (0, 0, -50)
            n = 20
            for i in range(n): s += [(copy(bx, (cx, cy - b + 2 * b * i / (n - 1), zz)), (lay * .5 + i / n * .25)), (copy(by, (cx - a + 2 * a * i / (n - 1), cy, zz + .015)), lay * .5 + .22 + i / n * .25)]
            for j in range(6): z = zz + .2 + j * .2; s.append((sweep('hp', [(cx - a, cy - b, z), (cx + a, cy - b, z), (cx + a, cy + b, z), (cx - a, cy + b, z), (cx - a, cy - b, z)], .0075, self.steel, sides=7), lay * .5 + .40 + j * .015))
        pv = mat('pvc', '#eef0ee', .35); jn = mat('pvj', '#d9dcda', .4); p = self.pp = []; add = lambda o, k: p.append((o, k)); xp, yp = 7.0, -2.15; W1 = X1 + T
        add(sweep('dr', arc([(3.2, -4.5, FL - .11), (4.0, -4.5, FL - .11), (W1 + .20, -4.5, FL - .11), (W1 + .20, yp + .05, FL - .11), (W1 + .20, yp + .05, -.45), (xp - .3, yp + .05, -.45), (xp - .3, yp + .05, .12)], .08), .032, pv, sides=18), .1)
        for i, y in enumerate((-5.6, -4.3, -3.1)): add(sweep('rt', arc([(X1 - .02, y, -.50), (W1 + .30, y, -.50), (W1 + .30, y + .3, -.50)], .06), .025, pv, sides=16), .35 + i * .1)
        add(sweep('rm', arc([(W1 + .30, -5.75, -.50), (W1 + .30, yp + .28, -.50), (xp, yp + .28, -.50), (xp, yp + .28, .12)], .07), .025, pv, sides=16), .6)
        for x, y, z in ((W1 + .20, -4.5, FL - .11), (W1 + .30, -5.6, -.5), (W1 + .30, -4.3, -.5), (W1 + .30, -3.1, -.5)): add(ball('jn', .045, (x, y, z), jn, None, (1, 1, 1), 18), .7)
        g = lathe('dn', [(.001, FL - .13), (.09, FL - .13), (.09, FL - .005), (.001, FL - .005)], jn, None, 30); g.location = (3.2, -4.5, 0); add(g, .05)
        self.pump = empty('pump'); q = lathe('ft', [(.001, 0), (.17, 0), (.24, .10), (.26, .28), (.22, .46), (.10, .55), (.09, .62), (.001, .63)], mat('filt', '#2a5f8a', .3), self.pump, 44); q.location = (xp + .05, yp + .02, .05); o = lathe('pm', [(.001, 0), (.075, 0), (.08, .05), (.08, .30), (.06, .33), (.001, .33)], self.black, self.pump, 30); o.rotation_euler = (0, math.pi / 2, 0); o.location = (xp - .62, yp + .02, .16)

    def shell(self):
        c = self.conc; o, x, y = field('pw', (170, 170), X0 - T, X1 + T, Q0 - T, Q1 + T, self.wetc); self.pw = (o, x, y, rough_(x, y, 5, 31, 6), rough_(x, y, 18, 37, 4)); self.floor2 = [slab('pfl', (X0 - T, Q0 - T, FL - .22), (X1 + T, Q1 + T, FL), c, .006)]; h = TP - FL
        self.walls2 = [slab('pwl', lo, hi, c, .004) for lo, hi in (((X0 - T, Q0 - T, FL), (X1 + T, Q0, TP)), ((X0 - T, Q1, FL), (X1 + T, Q1 + T, TP)), ((X0 - T, Q0, FL), (X0, Q1, TP)), ((X1, Q0, FL), (X1 + T, Q1, TP)))]; self.fm = []; r = random.Random(3)
        for ax, at, a, b, s in ((1, Q0, X0, X1, 1), (1, Q1, X0, X1, -1), (0, X0, Q0, Q1, 1), (0, X1, Q0, Q1, -1), (1, Q0 - T, X0 - T, X1 + T, -1), (1, Q1 + T, X0 - T, X1 + T, 1), (0, X0 - T, Q0 - T, Q1 + T, -1), (0, X1 + T, Q0 - T, Q1 + T, 1)):
            g = empty('fm')
            def put(l0, l1, d0, d1, z0, z1, m, bv=.002): d0, d1 = sorted((at + s * d0, at + s * d1)); slab('f', (l0, d0, z0) if ax else (d0, l0, z0), (l1, d1, z1) if ax else (d1, l1, z1), m, bv, g)
            n = 3
            for i in range(n): put(a + (b - a) * i / n + .002, a + (b - a) * (i + 1) / n - .002, .001, .019, FL + .002, TP + .05, self.ply, .001)
            for i in range(9): q = a + .08 + (b - a - .16) * i / 8; put(q - .024, q + .024, .019, .065, FL + .01, TP + .08, self.timber, .003)
            for z in (FL + .25, FL + .75, FL + 1.15): put(a + .02, b - .02, .065, .11, z, z + .08, self.dirty, .003)
            self.fm.append((g, Vector((0, s, 0)) if ax else Vector((s, 0, 0))))

    def linings(self):
        """The waterproof coat, then the mosaic; each spreads up the walls and across the floor."""
        gr = bumpy(speckled('wproof', '#8f9a9c', '#828d90', '#a3adae', 6, .6, 0, .5, .002), 90, .5, .0015); self.sk = {}; self.tm, self.ca = [], []
        ms = [mosaic('mo' + 'xyz'[i], *uv) for i, uv in enumerate(((1, 2), (0, 2), (0, 1)))]; self.tm, self.ca = [q[1] for q in ms], [q[2] for q in ms]
        for name, d, mm in (('coat', .003, (gr, gr, gr)), ('tile', .009, [q[0] for q in ms])):
            wx, k1 = coating(name + 'x', 2, FL, TP, mm[0], None, 5, wet=4 if name == 'coat' else None); wy, k2 = coating(name + 'y', 2, FL, TP, mm[1], None, 5, wet=4 if name == 'coat' else None); fl, k3 = coating(name + 'f', 1, Q1, Q0, mm[2], None, 4, wet=4 if name == 'coat' else None); self.k[name] = ((k1, k2), k3)
            for q in (wx, wy, fl):                 # the copies carry their own clocks
                v = [w for w in q.node_tree.nodes if w.type == 'VALUE']
                if name == 'tile': t = next(w for w in v if any(z.to_socket.name == 'W' for z in w.outputs[0].links)); c = next(w for w in v if w is not t and w.outputs[0] not in (k1, k2, k3)); self.tm.append(t.outputs[0]); self.ca.append(c.outputs[0])
            self.sk[name] = [slab('l' + name, lo, hi, q, 0) for lo, hi, q in (((X0, Q0, FL), (X1, Q0 + d, TP), wy), ((X0, Q1 - d, FL), (X1, Q1, TP), wy), ((X0, Q0, FL), (X0 + d, Q1, TP), wx), ((X1 - d, Q0, FL), (X1, Q1, TP), wx), ((X0, Q0, FL), (X1, Q1, FL + d), fl))]
        ch = self.ch = mat('chr', '#d8dde2', .10, 1); self.trim = []
        for y in (-5.6, -4.3, -3.1): o = lathe('nz', [(.001, 0), (.05, 0), (.048, .012), (.02, .016), (.001, .008)], ch, None, 30); o.rotation_euler = (0, -math.pi / 2, 0); o.location = (X1 - .009, y, -.50); self.trim.append(o)
        o = lathe('dg', [(.001, 0), (.10, 0), (.098, .008), (.001, .010)], ch, None, 36); o.location = (3.2, -4.5, FL + .009); self.trim.append(o)
        self.lamps2 = []; em = self.pem = mat('pem', '#eafcff', .4); b = em.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.55, .93, 1, 1); self.pek = b.inputs['Emission Strength']
        for x, y, rx, ry in ((X0 + .009, -3.6, 0, math.pi / 2), (X0 + .009, -5.5, 0, math.pi / 2), (2.6, Q1 - .009, math.pi / 2, 0), (4.4, Q1 - .009, math.pi / 2, 0)):
            o = lathe('ul', [(.001, 0), (.085, 0), (.080, .010), (.001, .014)], em, None, 40); o.location, o.rotation_euler = (x, y, -.62), (rx, ry, 0); o2 = lathe('ur', [(.085, 0), (.105, 0), (.100, .014), (.082, .012)], ch, None, 40); o2.location, o2.rotation_euler = o.location, o.rotation_euler; self.trim += [o, o2]; d = Vector((1, 0, 0)) if ry else Vector((0, -1, 0)); self.lamps2.append((self.lamp(tuple(Vector((x, y, -.62)) + d * .05), tuple(Vector((x, y, -.75)) + d * 2), 0, .14, '#8fe6ff'), 34))

    def deck(self):
        r = random.Random(8); m = [bumpy(speckled(f'dk{i}', a, b, c, 7, .8, .06, .6, .001), 160, .7, .0012) for i, (a, b, c) in enumerate((('#cfc0a6', '#c4b498', '#dccfb8'), ('#d5c7ae', '#c9baa0', '#e1d5bf')))]; s = .6; self.dk = []; cp = boxmap('cop', 'marble_01', 1.4, 1.15, .5, rough=.4); w = .32; o = .03
        for lo, hi in (((X0 - w, Q0 - w), (X1 + w, Q0 + o)), ((X0 - w, Q1 - o), (X1 + w, Q1 + w)), ((X0 - w, Q0 + o), (X0 + o, Q1 - o)), ((X1 - o, Q0 + o), (X1 + w, Q1 - o))):
            lng = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1; n = 7
            for i in range(n): a = lo[lng] + (hi[lng] - lo[lng]) * i / n; b = lo[lng] + (hi[lng] - lo[lng]) * (i + 1) / n; self.dk.append((slab('co', (a + .002, lo[1], TP + .002) if not lng else (lo[0], a + .002, TP + .002), (b - .002, hi[1], .045) if not lng else (hi[0], b - .002, .045), cp, .012), Vector((0, 0, .4))))
        pts = []
        for i in range(math.ceil((A1 - A0) / s)):
            for j in range(math.ceil((B1 - B0) / s)):
                x, y = A0 + i * s, B1 - j * s; a, b, c, d = x, min(A1, x + s), max(B0, y - s), y
                for (p, q, u, v) in ([(a, b, c, d)] if b <= X0 - w or a >= X1 + w or d <= Q0 - w or c >= Q1 + w else [(a, min(b, X0 - w), c, d), (max(a, X1 + w), b, c, d), (max(a, X0 - w), min(b, X1 + w), max(c, Q1 + w), d), (max(a, X0 - w), min(b, X1 + w), c, min(d, Q0 - w))]):
                    if q - p > .03 and v - u > .03: pts.append((math.hypot((p + q) / 2 - 3.5, (u + v) / 2 + 4.5), p, q, u, v))
        for _, p, q, u, v in sorted(pts): self.dk.append((slab('dt', (p + .002, u + .002, -.06), (q - .002, v - .002, .03 + r.gauss(0, .0006)), r.choice(m), .004), Vector((0, 0, .35))))

    def water(self):
        self.wat = thin('water', '#b9e6ee', .05); next(q for q in self.wat.node_tree.nodes if q.type == 'LAYER_WEIGHT').inputs[0].default_value = .22; self.pool = field('wp', (240, 236), X0 + .01, X1 - .01, Q0 + .01, Q1 - .01, self.wat); self.jets = [sweep('jt', [(X1 - .01, y, -.50), (X1 - .22, y, -.53), (X1 - .42, y, -.66), (X1 - .52, y, -.9), (X1 - .55, y, -1.34)], .02, thin('jetw', '#d6f0f6', .16), sides=14) for y in (-5.6, -4.3, -3.1)]

    def level(self, z, u, stir=1.0, at=None, t0=0):
        o, x, y = self.pool; o.hide_render = z is None
        if z is None: return
        h = .006 * stir * (np.sin(x * 3.1 + u * 2.1) * np.sin(y * 2.7 - u * 1.7) + .6 * np.sin(x * 6.4 - y * 5.2 + u * 2.9) + .35 * np.sin(x * 13 + y * 9 - u * 4))
        if at and u > t0: d = np.hypot(x - at[0], y - at[1]); v = u - t0; h = h + .07 * np.sin(d * 13 - v * 12) * np.exp(-((d - v * .95) / .42) ** 2) * math.exp(-v * .9)
        lift(o, x, y, z + h)

    def stuff_(self):
        """What makes it a place to spend an evening: loungers, a parasol, a ladder, a ring on the water, green."""
        self.fu = []; a = lambda o, d=.8: self.fu.append((o, Vector((0, 0, d)))); wd = pbr('teak', 'red_oak_veneer', .9, value=.9, rough=.55); cr = pbr('cream', 'poly_wool_herringbone', .4, '#fff1dd', value=1.8); z = .03; wh = mat('plw', '#e9e6e0', .5)
        for i, (x, y) in enumerate(((6.72, -5.9), (6.72, -4.4))):
            g = empty('lg')
            for s in (-1, 1): slab('r', (-.86, s * .32 - .03, .24), (.92, s * .32 + .03, .31), wd, .008, g)
            for p in (-.72, .75):
                for s in (-1, 1): slab('l', (p - .03, s * .30 - .025, 0), (p + .03, s * .30 + .025, .25), wd, .005, g)
            for k in range(12): slab('s', (-.84 + k * .1, -.31, .305), (-.77 + k * .1, .31, .325), wd, .003, g)
            R.cushion((1.18, .60, .09), (-.24, 0, .37), cr, g, .012, .035); b = empty('bk', g, (.36, 0, .33)); slab('bs', (0, -.31, -.02), (.72, .31, .0), wd, .004, b); R.cushion((.72, .60, .09), (.36, 0, .05), cr, b, .012, .035); R.cushion((.16, .44, .10), (.62, 0, .13), self.blu if hasattr(self, 'blu') else pbr('blu', 'poly_wool_herringbone', .3, '#4fa3b8', value=1.2), b, .02, .045); b.rotation_euler.y = -.72; g.location = (x - .1, y, z); a(g)
        g = empty('um', None, (7.05, -5.15, z)); sweep('po', [(0, 0, 0), (0, 0, 2.45)], .022, wd, sides=14, parent=g); lathe('bs', [(.001, 0), (.24, 0), (.24, .05), (.05, .08), (.04, .3), (.001, .3)], self.black, g, 40); n = 8; v = [(0, 0, 2.55)] + [(1.25 * math.cos(2 * math.pi * i / n), 1.25 * math.sin(2 * math.pi * i / n), 2.10) for i in range(n)] + [(1.25 * math.cos(2 * math.pi * i / n), 1.25 * math.sin(2 * math.pi * i / n), 1.98) for i in range(n)]
        mesh('ca', v, [(0, i + 1, (i + 1) % n + 1) for i in range(n)] + [(i + 1, i + 1 + n, (i + 1) % n + 1 + n, (i + 1) % n + 1) for i in range(n)], cr, g, False); a(g, 1.4)
        g = empty('ld'); ch = self.ch
        for s in (-1, 1): sweep('la', arc([(4.3 + s * .24, Q0 - .28, .045), (4.3 + s * .24, Q0 - .28, .78), (4.3 + s * .24, Q0 + .10, .78), (4.3 + s * .24, Q0 + .10, -.95)], .19, 9), .020, ch, sides=18, parent=g)
        for k in range(3): slab('st', (4.06, Q0 + .07, -.35 - k * .27), (4.54, Q0 + .15, -.325 - k * .27), ch, .006, g)
        a(g, .9)
        for i in range(11): t = plant(i * 1.9 + .4); big(t, (.7, .9, .6)[i % 3]); t.location = (A1 - .02 + .28, B0 + .5 + i * .58, -.08); a(t, -.7)
        g = self.ring = empty('ring'); rd, w2 = mat('rrd', '#d8232f', .3, coat=.6), mat('rwh', '#f6f4ef', .3, coat=.6); n, m = 64, 20; R0, r0 = .34, .13
        v = [((R0 + r0 * math.cos(2 * math.pi * j / m)) * math.cos(2 * math.pi * i / n), (R0 + r0 * math.cos(2 * math.pi * j / m)) * math.sin(2 * math.pi * i / n), r0 * math.sin(2 * math.pi * j / m)) for i in range(n) for j in range(m)]; o = mesh('ri', v, [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)], w2, g, True); o.data.materials.append(rd)
        for p in o.data.polygons: p.material_index = 1 if (p.index // m) // 8 % 2 else 0
        q = self.lamp((6.7, -5.1, 1.9), (6.7, -5.1, 0), 0, .3); self.lit.append((q, 7)); q = self.lamp((3.3, -9.6, 3.2), (3.3, -5, .2), 0, 1.6); self.lit.append((q, 13))

    def go(self, u=0, dig=0, steel=0, pipes=0, base=0, shut=0, wall=0, strip=0, back=0, coat=0, tile=0, deck=0, water=None, stir=1, fur=0, ring=None, at=None, t0=0, pump=0, led=0, night=0):
        self.state(**KEEP, night=night, led=led, room=led); show(tree(self.stuff) + [o for o, _ in self.stones], False); show([self.lawn] + self.blades[:2600], dig <= 0)
        h = self.front * (1 - self.rim) - .102 * self.rim; lift(self.soil, self.gx, self.gy, np.where(self.hole, -3.5, h))
        o, x, y = self.pf; g = self.base0 + (FL - .28 - self.base0) * dig * smooth(1 - self.pd / .5) + self.pn * dig * (self.pd < .6)
        if back > 0: g = np.where(self.pin, g, np.maximum(g, np.minimum(FL + (TP - FL) * back + self.pn - .04, self.base0)))
        lift(o, x, y, g); show([self.lean2], dig >= 1 and base <= 0); [setattr(q, 'hide_render', not (steel > k and wall < 1 and (base < 1 or q.name.startswith(('b', 'hp'))))) for q, k in self.rb]; [setattr(q, 'hide_render', not (pipes > k and deck < 1)) for q, k in self.pp]; show(tree(self.pump), pump > 0)
        o, x, y, a, b = self.pw; o.hide_render = not 0 < base < 1; show(self.floor2, base >= 1)
        if 0 < base < 1: t = (Q1 + T - y) / (Q1 - Q0 + 2 * T) + a * .08; f = smooth((base * 1.35 - .1 - t) / .10); lift(o, x, y, FL - .24 + .235 * f + a * .03 * np.exp(-((base * 1.35 - .16 - t) / .09) ** 2) + b * .008 * f)
        for i, (q, d) in enumerate(self.fm): t = min(1, max(0, shut * 2 - i * .12)) * (1 - min(1, max(0, strip * 1.8 - i * .1))); show(tree(q), t > .02); q.location = d * .9 * (1 - ease(t)) * (1 if strip <= 0 else .5) + Vector((0, 0, .5 * (1 - ease(t)) if strip > 0 else 0))
        show(self.walls2, wall > 0)
        for q in self.walls2: q.scale.z = max(.01, wall); q.location.z = FL + (TP - FL) * wall / 2
        for n_, v in (('coat', coat), ('tile', tile)):
            (k1, k2), k3 = self.k[n_]; k1.default_value = k2.default_value = min(1, v * 1.7); k3.default_value = min(1, max(0, v * 1.9 - .9)); show(self.sk[n_], v > 0 and not (n_ == 'coat' and tile >= 1))
        show(self.trim, tile >= 1); self.fly(self.dk, deck, .2); self.level(water, u, stir, at, t0); show(self.jets, water is not None and water < -.62)
        w = 0 if water is None else min(1, (water - FL) / .6); [setattr(q, 'default_value', w * (1 - .65 * night)) for q in self.ca]; [setattr(q, 'default_value', u * .55) for q in self.tm]
        self.fly(self.fu, fur, .4); show(tree(self.ring), ring is not None)
        if ring is not None: self.ring.location = (*ring[:2], ring[2]); self.ring.rotation_euler = (.05 * math.sin(u * 2.3), .05 * math.sin(u * 1.9 + 1), u * .35)
        self.pek.default_value = 16 * led
        for q, e in self.lamps2: q.data.energy = e * led

    def spray(self, p, total=1):
        for q, a, x, y, h, side, b in self.clods: t = (p / total * 3.2 + a * 3.2) % 1; dp = -1.3 * min(1, p / total); q.location = (3.5 + x * .75 + side * t * 1.9, -4.5 + (y - 1.4) * .75 - t * .5 * b, dp + h * 4 * t * (1 - t) * .5 - dp * t); q.rotation_euler = (t * 7 + a * 9, t * 5, a * 6)

    def shoot(self, u, n, c0, c1, a0, a1, lens, focus=None, f=9): k = inout(u / n); self.look(mixv(c0, c1, k) + self.hand(u, .008), mixv(a0, a1, k), lens, focus or a1, f)


STEPS = [('dig', .9), ('steel', .7), ('pipes', .3), ('base', .5), ('shut', .5), ('wall', .4), ('strip', .4), ('back', .4), ('coat', .6), ('tile', .9), ('deck', .7)]
def upto(name): i = [a for a, _ in STEPS].index(name); return {a: 1 for a, _ in STEPS[:i + 1]}
DRY = upto('deck'); RING = (2.7, -4.2)
def fall(u, t):
    """The ring drops on to the water at t."""
    return (*RING, WL + .07 + (4.9 * (t - u) ** 2 if u < t else .05 * math.sin((u - t) * 9) * math.exp(-(u - t) * 2.5)))


def s_hook(s, u, n):
    p = u / n * 9.8; k, t = {}, .25
    for a, d in STEPS: k[a] = min(1, max(0, (p - t) / d)); t += d
    q = inout((p - 8.6) / .7); w = (p - t) / 1.3; s.go(u, **k, water=None if w <= 0 else FL + .02 + (WL - FL - .02) * min(1, w), pump=k['deck'], fur=min(1, max(0, (p - 7.6) / .8)), ring=fall(p, 8.5) if p > 7.9 else None, at=RING, t0=u if p < 8.5 else (8.5 / 9.8 * n), led=q, night=q)
    if 0 < k['dig'] < 1: s.spray(k['dig'])
    s.shoot(u, n, (6.4, -11.3, 3.7), (5.7, -11.0, 3.3), (3.0, -3.2, 1.0), (3.0, -3.0, 1.2), 23)

def s_dig(s, u, n):
    q = inout(u / (n - .4)); s.go(u, dig=q); u < n - .5 and s.spray(q * .98 + .01); s.shoot(u, n, (6.5, -10.4, 2.6), (6.0, -9.6, 3.0), (2.4, -3.4, .5), (3.2, -4.0, -.5), 23)

def s_steel(s, u, n): v = u / (n - .3); s.go(u, dig=1, steel=min(1, .05 + v / .7), pipes=min(1, max(0, (v - .5) / .42))); s.shoot(u, n, (5.9, -8.3, 1.9), (5.2, -8.0, 1.6), (2.9, -4.3, -1.0), (3.6, -4.2, -.9), 23, (3.5, -5, -1), 7)
def s_shell(s, u, n): v = u / (n - .2); s.go(u, dig=1, steel=1, pipes=1, base=min(1, .02 + v / .34), shut=min(1, max(0, (v - .32) / .22)), wall=min(1, max(0, (v - .52) / .20)), strip=min(1, max(0, (v - .76) / .22))); s.shoot(u, n, (6.6, -8.9, 2.3), (6.1, -9.5, 2.9), (3.1, -4.2, -.6), (2.9, -4.0, -.4), 23, (3.5, -5, -.8), 7)
def s_coat(s, u, n): s.go(u, **upto('back'), coat=min(1, .06 + u / (n - .4))); s.shoot(u, n, (5.6, -7.7, 1.2), (5.0, -7.5, 1.0), (2.7, -4.2, -.8), (2.5, -4.0, -.7), 23, (3, -4.5, -1), 7)
def s_tile(s, u, n): s.go(u, **upto('coat'), tile=min(1, .06 + u / (n - .5))); s.shoot(u, n, (4.9, -7.4, .75), (5.3, -7.7, 1.2), (2.4, -3.9, -.9), (2.6, -3.8, -.6), 23, (2.4, -4, -1), 6)
def s_deck(s, u, n): s.go(u, **upto('tile'), deck=min(1, .06 + u / (n - .5)), pump=1); s.shoot(u, n, (6.8, -9.9, 2.0), (6.4, -10.6, 2.6), (2.7, -4, .1), (2.4, -3.4, .4), 23, (3.5, -5, 0), 8)
def s_fill(s, u, n): v = min(1, u / (n - .3)); s.go(u, **DRY, pump=1, water=FL + .03 + (WL - FL - .03) * inout(v), stir=1.6, fur=min(1, max(0, (u - 1.0) / 2))); s.shoot(u, n, (5.2, -7.2, .75), (5.9, -8.4, 1.4), (3.0, -4.0, -.65), (2.6, -3.6, .1), 23, (3.4, -4.5, -.6), 6)
def s_end(s, u, n):
    q = inout((u - .1) / 1.4); l = inout((u - .7) / .8); t = 2.3; s.go(u, **DRY, pump=1, fur=1, water=WL, ring=fall(u, t) if u > t - .7 else None, at=RING, t0=t, led=l, night=q); s.shoot(u, n, (5.0, -8.8, 1.4), (5.7, -11.2, 2.8), (2.7, -3.6, .75), (3.0, -3.0, 1.25), 23)


SHOTS = {'hook': (4.0, '', s_hook), 'dig': (3.6, '', s_dig), 'steel': (4.6, '', s_steel), 'shell': (5.0, '', s_shell), 'coat': (3.4, '', s_coat), 'tile': (3.8, '', s_tile), 'deck': (3.8, '', s_deck), 'fill': (4.0, '', s_fill), 'end': (5.0, '', s_end)}

if __name__ == '__main__': main('pool', SHOTS, lambda k: Pool())
