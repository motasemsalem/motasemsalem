"""«النور يستنّاك لحد الباب»: ten steps from the gate to the door, from bare dirt to the lamps that light one by one. Usage: see games.py
No conduit is laid under the paving, on purpose: it is the step the film asks for."""
from interior import *

HW, PY0, PY1 = .88, -5.0, 4.05                   # half the path's width, its two ends
HY = 4.30                                         # the house front
LAMPS = [(s * 1.22, y) for i, y in enumerate((-4.2, -2.7, -1.2, .3, 1.8, 3.3)) for s in ((-1,) if i % 2 else (1,))]
DOOR = (-.58, .58, .17, 2.52)


class Way(Plot):
    def __init__(self):
        super().__init__(yard=False); r = self.r = random.Random(6); far = bpy.data.objects['far']; far.data.materials.clear(); far.data.materials.append(self.soilm); x, y = self.gx, self.gy; self.rim = np.clip((-4.2 - y) / .85, 0, 1) ** 2; self.tn = rough_(x, y, 1.6, 5) * .05
        e = np.minimum(HW + .16 - np.abs(x), HY - y); self.tr = smooth(e / .14 + .5); self.house(); self.kerb(); self.beds_(); self.stones_(); self.lawn_(); self.lights_(); self.tools(); self.fillL = light('sf', 'AREA', (-3.5, -7, 4), (0, 0, 0), 60, 4, '#ffeeda')

    def house(self):
        """The front of a house: warm plaster, a stone bay, a canopy, a timber door."""
        pl = bumpy(speckled('fp', '#dccbb0', '#d2bf a2'.replace(' ', ''), '#e6d7be', 2, .85, 0, .5, .002), 160, .5, .0015); y = HY; ho = [DOOR, (1.75, 3.35, 1.0, 2.5), (-3.5, -2.0, 1.0, 2.5)]
        for a, b, c, d in tiles_of(-5.6, 5.6, -.1, 4.3, ho): slab('hw', (a, y, c), (b, y + .25, d), pl, 0)
        st = boxmap('hst', 'stone_brick_wall_001', 1.3, 1.25); [slab('hs', lo, hi, st, .004) for lo, hi in (((-1.25, y - .05, -.1), (-.62, y + .01, 3.05)), ((.62, y - .05, -.1), (1.25, y + .01, 3.05)), ((-.62, y - .05, 2.56), (.62, y + .01, 3.05)))]; slab('cn', (-1.45, y - 1.05, 3.05), (1.45, y + .02, 3.20), mat('cnp', '#2a2c2e', .5), .008); wd = pbr('soff', 'oak_veneer_01', .8, value=1.0, rough=.5); slab('cs', (-1.42, y - 1.02, 3.035), (1.42, y, 3.05), wd, 0)
        m = marble('stm', '#cfc6b6', '#9c8f78', .2, 1.4); slab('st', (-.95, y - .42, -.05), (.95, y + .02, .165), m, .008); slab('inf', (-5.6, y + .2, -.05), (5.6, y + 3.2, .15), m, 0); slab('ib', (-3, y + 3.0, 0), (3, y + 3.1, 4.2), mat('ibw', '#eadcc6', .9), 0); [slab('is', (x, y + .25, 0), (x + .1, y + 3.1, 4.2), mat('ibw', '#eadcc6', .9), 0) for x in (-1.7, 1.6)]; slab('ic', (-3, y + .25, 2.95), (3, y + 3.1, 3.05), mat('ibw', '#eadcc6', .9), 0)
        wn = pbr('dw', 'walnut_veneer', 1.0, '#9a6a45', value=.95, sat=1.2, rough=.45); g = self.door = empty('dr', None, (DOOR[0], y + .10, 0)); w = DOOR[1] - DOOR[0]; [slab('dp', (i * w / 6 + .001, -.03, DOOR[2]), ((i + 1) * w / 6 - .002, .02, DOOR[3] - .02), wn, .003, g) for i in range(6)]; sweep('dh', [(w - .12, -.075, .85), (w - .12, -.075, 1.75)], .014, mat('brs', '#c39a50', .25, 1), sides=14, parent=g); [sweep('db', [(w - .12, -.075, z), (w - .12, -.02, z)], .008, mat('brs', '#c39a50', .25, 1), sides=10, parent=g) for z in (.95, 1.65)]
        fr = mat('alk', '#1a1c1e', .35, .5)
        for a, b, c, d in ho[1:]:
            for lo, hi in (((a, y + .1, c), (a + .05, y + .16, d)), ((b - .05, y + .1, c), (b, y + .16, d)), ((a, y + .1, c), (b, y + .16, c + .05)), ((a, y + .1, d - .05), (b, y + .16, d)), (((a + b) / 2 - .025, y + .1, c), ((a + b) / 2 + .025, y + .16, d))): slab('wf', lo, hi, fr, .002)
            slab('wg', (a, y + .125, c), (b, y + .131, d), pane(), 0); slab('wc', (a - .2, y + .7, c - .3), (b + .2, y + .71, d + .2), mat('wcu', '#e8dcc4', .95), 0)
        self.warm = [self.lamp((0, y + 1.6, 2.7), (0, y + 1.0, 0), 0, .8), self.lamp((2.55, y + .45, 2.6), (2.55, y + .6, 1), 0, .7), self.lamp((-2.75, y + .45, 2.6), (-2.75, y + .6, 1), 0, .7), self.lamp((0, y - .5, 3.02), (0, y - .5, 0), 0, .25)]
        g = empty('ins'); lathe('v', [(.001, 0), (.09, 0), (.13, .16), (.07, .34), (.06, .34), (.001, .33)], mat('vas', '#7d9a92', .2, coat=.7), g, 44); g.location = (.0, y + 2.6, .93); slab('ct', (-.55, y + 2.4, .88), (.55, y + 2.8, .93), wn, .004); [slab('cl', (s * .5 - .02, y + 2.42, .15), (s * .5 + .02, y + 2.78, .88), fr, .002) for s in (-1, 1)]; slab('art', (-.42, y + 2.96, 1.45), (.42, y + 2.99, 2.3), mat('artm', '#c77b50', .8), .003)

    def kerb(self):
        c = bumpy(speckled('kb', '#b9b3a8', '#a8a297', '#c9c4ba', 20, .9, .06, .8, .003), 60, .6, .003); r = self.r; self.kb = []; n = 18; L = (PY1 - PY0) / n
        for i in range(n):
            for s in (-1, 1): o = slab('kb', (-.05, -L / 2 + .003, -.16), (.05, L / 2 - .003, .075), c, .010); o.location = (s * (HW + .06), PY0 + L * (i + .5), 0); o.rotation_euler = (r.gauss(0, .003), 0, r.gauss(0, .003)); self.kb.append((o, Vector((0, 0, .6))))
        st = mat('string', '#e8e33a', .6); pg = self.timber; self.ln = [sweep('sr', [(s * (HW + .115), PY0 - .1, .13), (s * (HW + .115), PY1 - .05, .13)], .0025, st, sides=6) for s in (-1, 1)] + [slab('pg', (s * (HW + .115) - .018, y - .018, -.2), (s * (HW + .115) + .018, y + .018, .30), pg, .003) for s in (-1, 1) for y in (PY0 - .12, PY1 - .04)]

    def beds_(self):
        gm = bumpy(boxmap('grv', 'sandy_gravel_02', .9, 1.15, .6), 60, 1, .010); self.gr = field('gr', (90, 420), -HW - .01, HW + .01, PY0, PY1, gm); self.gn = rough_(self.gr[1], self.gr[2], 14, 2, 4); st = []
        for i in range(4):
            o = ball('pb', .022, (0, 0, -50), speckled(f'pbm{i}', *(('#8d877d', '#7b756c', '#a09a90'), ('#a7957d', '#96846d', '#b8a78f'), ('#6f6d6a', '#5f5d5a', '#83807c'), ('#b8b1a5', '#a49d91', '#c8c2b7'))[i], 30, .9, .1, .5, .001), None, (1, .8, .62), 12)
            for v in o.data.vertices: v.co *= 1 + .5 * noise.noise(v.co * 40 + Vector((i * 7, 0, 0)))
            st.append(o)
        r = self.r; self.peb = sorted([(copy(r.choice(st), (r.uniform(-HW + .03, HW - .03), y, -.150), (r.random() * 6,) * 3, None, (k := r.uniform(.5, 1.25),) * 3), (PY1 - y) / (PY1 - PY0)) for y in [r.uniform(PY0, PY1) for _ in range(2600)]], key=lambda q: q[1])
        sm = bumpy(boxmap('snd', 'coast_sand_01', 1.1, 1.25, .5), 90, .5, .003); self.sd = field('sd', (90, 420), -HW - .01, HW + .01, PY0, PY1, sm); self.sn = rough_(self.sd[1], self.sd[2], 3.0, 9, 5)

    def stones_(self):
        r = self.r; ms = [bumpy(speckled(f'bs{i}', a, b, c, 26, .75, .08, .9, .002), 70, .8, .002) for i, (a, b, c) in enumerate((('#77736d', '#68645f', '#8a867f'), ('#8a8175', '#7a7166', '#9b9286'), ('#666663', '#585855', '#787874'), ('#9a8f80', '#897e70', '#aba091')))]; L, D, G = .220, .108, .006; pr = []
        for m in ms:
            for k in range(2):
                o = slab('bs', (-L / 2, -D / 2, -.06), (L / 2, D / 2, 0), m, .008); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
                for v in me.vertices: v.co += Vector((noise.noise(v.co * 16 + Vector((k * 9, 0, 0))), noise.noise(v.co * 16 + Vector((0, k * 9, 3))), noise.noise(v.co * 14 + Vector((5, 0, k * 9))))) * .0035
                o.modifiers.clear(); o.data = me; o.location = (0, 0, -50); pr.append(o)
        self.bs = []; rows = int((PY1 - PY0) / (D + G)); Z = .030
        for j in range(rows):
            y = PY1 - (D + G) * (j + .5); a = -HW - (L + G) * (.5 if j % 2 else 0); i = 0
            while a < HW - .02:
                p, q = max(a + G / 2, -HW + .004), min(a + L + G / 2, HW - .004); a += L + G
                if q - p > .03: o = copy(r.choice(pr), ((p + q) / 2, y, Z + r.gauss(0, .0012)), (r.gauss(0, .006), r.gauss(0, .006), r.gauss(0, .008))); o.scale.x = (q - p) / L; self.bs.append((o, o.location.copy()))
        self.jt = slab('jt', (-HW, PY0, -.02), (HW, PY1, Z - .010), bumpy(speckled('jtm', '#b7a78c', '#a5957b', '#c9ba a0'.replace(' ', ''), 60, .95, .05, .9, .001), 200, .8, .002), 0)
        self.walk = [slab('sw', (-9, -8.8, -.3), (9, PY0 - .002, .030), boxmap('pvs', 'concrete_pavement', 1.6, 1.1), .008), slab('sk', (-9, PY0 - .10, -.3), (9, PY0 + .004, .034), self.kb[0][0].data.materials[0], .008)]
        g = self.mal = empty('ml'); lathe('h', [(.001, -.06), (.036, -.06), (.040, -.05), (.040, .05), (.036, .06), (.001, .06)], mat('rubm', '#1b1b1c', .7), g, 30); sweep('s', [(0, 0, 0), (0, -.34, .08)], .013, self.timber, sides=14, parent=g)

    def lawn_(self):
        r = self.r; lw = bumpy(boxmap('lawn', 'leafy_grass', 1.4, 1.5, 1, tint='#7fae45'), 40, 1, .03); self.lw = [slab('lw', (min(s * (HW + .11), s * 5.6), y0, -.05), (max(s * (HW + .11), s * 5.6), y0 + (HY - PY0) / 8, .028), lw, 0) for y0 in [PY0 + i * (HY - PY0) / 8 for i in range(8)] for s in (-1, 1)]; bl = [mat(f'bl{i}', c, .7) for i, c in enumerate(('#5e8a34', '#4c7a2c', '#74a044'))]; tf = []
        for k in range(5):
            v, f = [], []
            for i in range(26): a, q, h, w = r.random() * 6.28, r.random() * .06, r.uniform(.04, .085), .003; x, y = math.cos(a) * q, math.sin(a) * q; n = len(v); v += [(x - w, y, 0), (x + w, y, 0), (x + math.cos(a) * h * .5, y + math.sin(a) * h * .5, h)]; f.append((n, n + 1, n + 2))
            t = mesh('tuft', v, f, bl[k % 3], None, False); t.location = (0, 0, -50); tf.append(t)
        self.tf = []
        for _ in range(5200): d = abs(r.gauss(0, 1.5)); s = r.choice((-1, 1)); y = r.uniform(PY0, HY - .05); self.tf.append((copy(r.choice(tf), (s * min(5.4, HW + .14 + d), y, .024), (0, 0, r.random() * 6)), (HY - y) / (HY - PY0)))
        self.sh = []; a = lambda o, d: self.sh.append((o, Vector((0, 0, d)))); st, fl = mat('lvs', '#6f8f5a', .8), mat('lvf', '#7d64b8', .7); base = []
        for k in range(3):
            g = empty('lv')
            for i in range(26): q = r.random() * 6.28; t = r.uniform(.04, .17); h = r.uniform(.24, .40); p = (t * math.cos(q), t * math.sin(q), h); sweep('s', [(p[0] * .25, p[1] * .25, 0), p], .0022, st, sides=5, parent=g); ball('f', .009, (p[0], p[1], h + .02), fl, g, (1, 1, 3.6), 8)
            for i in range(18): q = r.random() * 6.28; t = r.uniform(.08, .2); sweep('l', [(0, 0, 0), (t * math.cos(q), t * math.sin(q), r.uniform(.08, .16))], .0035, st, sides=5, parent=g)
            bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); ms = [o for o in g.children]; [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.convert(target='MESH'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join(); o = bpy.context.object; o.parent = None; o.location = (0, 0, -50); base.append(o)
        lit = [(x, y) for x, y in LAMPS]
        for i in range(46):
            s = -1 if i % 2 else 1; y = PY0 + .25 + (i // 2) * .39; x = s * (1.20 + .10 * (i // 2 % 2))
            if min(math.hypot(x - p, y - q) for p, q in lit) < .24: continue
            a(copy(base[i % 3], (x, y, .02), (0, 0, r.random() * 6), None, (k := r.uniform(.8, 1.15),) * 3), -.45)
        for i, (x, y, h) in enumerate(((-1.75, 3.75, 1.0), (1.75, 3.75, .95), (-2.6, 3.85, .7), (2.6, 3.8, .75), (-3.6, 2.6, 1.1), (3.7, 2.2, 1.2), (-4.2, -.6, 1.0), (4.1, -1.2, .9))): t = plant(i * 1.7); big(t, h); t.location = (x, y, .0); a(t, -1.1)

    def lights_(self):
        self.lp = []; em = []
        for i, (x, y) in enumerate(LAMPS):
            m = mat(f'lm{i}', '#ffdca8', .4); q = m.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .58, .24, 1); g = empty('bo', None, (x, y, 0)); b = self.black; slab('b', (-.05, -.05, 0), (.05, .05, .50), b, .003, g); slab('t', (-.05, -.05, .60), (.05, .05, .64), b, .003, g); slab('e', (-.036, -.036, .50), (.036, .036, .60), m, .002, g); [slab('r', (sx * .045 - .004, sy * .045 - .004, .50), (sx * .045 + .004, sy * .045 + .004, .60), b, 0, g) for sx in (-1, 1) for sy in (-1, 1)]; l = light('pl', 'POINT', (x, y, .62), (x, y, 0), 0, .05, '#ffb468'); l2 = self.lamp((x * .93, y, .58), (x * .3, y, 0), 0, .08); l2.data.spread = math.radians(150); self.lp.append((g, q.inputs['Emission Strength'], l, l2))

    def tools(self):
        """The plate compactor and the levelling board."""
        g = self.pc = empty('pc'); y = mat('pcy', '#e2a41c', .35, .2, coat=.4); k = self.black; slab('p', (-.22, -.30, 0), (.22, .30, .03), self.galv, .008, g); slab('p2', (-.22, -.36, .02), (.22, -.30, .07), self.galv, .008, g); slab('p3', (-.22, .30, .02), (.22, .36, .07), self.galv, .008, g); slab('m', (-.15, -.12, .10), (.15, .18, .16), y, .01, g); slab('e', (-.12, -.10, .16), (.12, .14, .36), y, .03, g); lathe('c', [(.001, .36), (.07, .36), (.07, .40), (.001, .41)], k, g, 30); slab('x', (.12, -.04, .20), (.18, .08, .30), k, .01, g); [slab('r', (s * .13 - .02, dy, .03), (s * .13 + .02, dy + .04, .10), k, .01, g) for s in (-1, 1) for dy in (-.08, .10)]; sweep('h', arc([(-.15, -.10, .14), (-.17, -.62, .92), (.17, -.62, .92), (.15, -.10, .14)], .05), .014, k, sides=14, parent=g)
        g = self.bd = empty('bd'); slab('b', (-HW - .02, -.018, 0), (HW + .02, .018, .10), self.timber, .003, g); sweep('hb', arc([(-.25, 0, .10), (-.25, 0, .16), (.25, 0, .16), (.25, 0, .10)], .03), .012, self.galv, sides=12, parent=g)

    def put(self, dig=0, kerb=0, gravel=0, tamp=0, sand=0, level=0, pave=0, lawn=0, plant=0, led=0, night=0, door=0, inside=None, u=0):
        d = ease(dig); lift(self.soil, self.gx, self.gy, (self.tn * .7 - .03) * (1 - self.rim) - .102 * self.rim - .27 * self.tr * d * (1 - self.rim) - np.where((np.abs(self.gx) < 5.6) & (lawn > .0), .03, 0)); show(self.ln, 0 < kerb and pave <= 0); L = PY1 - PY0
        for items, p, sp in ((self.kb, kerb, .25), (self.sh, plant, .4)):
            n = len(items)
            for i, (o, dd) in enumerate(items): t = min(1, max(0, (p * (1 + sp) - i / n) / sp)); show(tree(o), t > 0); at = o.get('at') or tuple(o.location); o['at'] = at; o.location = Vector(at) + dd * (1 - ease(t))
        o, x, y = self.gr; o.hide_render = gravel <= 0; f = smooth((gravel * 1.2 - (PY1 - y) / L + self.gn * .05) / .12); tm = smooth((tamp * 1.15 - (PY1 - y) / L) / .05) if tamp else 0; lift(o, x, y, -.29 + .135 * f + self.gn * .022 * f * (1 - .75 * tm)); [setattr(p, 'hide_render', not (gravel * 1.12 > v + .03) or sand * 1.1 > v) for p, v in self.peb]
        show(tree(self.pc), 0 < tamp < 1); self.pc.location = (.42 * math.sin(tamp * 9), PY1 - .5 - (L - 1.2) * tamp, -.145 + .006 * math.sin(u * 60)); self.pc.rotation_euler = (.012 * math.sin(u * 47), .01 * math.sin(u * 53), .16 * math.cos(tamp * 9))
        o, x, y = self.sd; o.hide_render = sand <= 0; f = smooth((sand * 1.2 - (PY1 - y) / L + self.sn * .05) / .10); lv = smooth((level * 1.0 - (PY1 - y) / L) / .008) if level else np.zeros(len(y)); front = np.exp(-(((PY1 - y) / L - level - .018) / .014) ** 2) * (0 < level < 1); lift(o, x, y, -.16 + .115 * f + self.sn * .040 * f * (1 - lv) + .018 * (1 - lv) * f + .045 * front * f)
        show(tree(self.bd), 0 < level < 1); self.bd.location = (.05 * math.sin(u * 5), PY1 - L * level, -.042); n = len(self.bs)
        for i, (o, at) in enumerate(self.bs): t = (pave * 1.05 - i / n) / .05; o.hide_render = t <= 0; k = 1 - ease(min(1, max(0, t))); o.location = at + Vector((0, -.10 * k, .42 * k)); 
        self.jt.hide_render = pave < 1; show(self.walk, pave >= 1); hit = 0 < pave < 1; show(tree(self.mal), hit)
        if hit: i = max(0, min(n - 1, int((pave * 1.05 - .05) * n))); a = self.bs[i][1]; q = abs(math.sin(u * 7)); self.mal.location = a + Vector((0, .02, .045 + .16 * q)); self.mal.rotation_euler = (-.5 * q, 0, .3)
        m = len(self.lw) // 2
        for i, o in enumerate(self.lw): o.hide_render = lawn * m <= (m - 1 - i // 2)
        for o, v in self.tf: o.hide_render = not lawn * 1.02 > v
        N = len(self.lp)
        for i, (g, e, l, l2) in enumerate(self.lp): t = min(1, max(0, plant * 1.6 - .6 * i / N)); show(tree(g), t > 0); g.location.z = -.7 * (1 - ease(t)); q = min(1, max(0, led * (N + .5) - i)); q = q if q in (0, 1) else q * (1 if math.sin(q * 26) > -.3 else .4); e.default_value = 14 * q; l.data.energy = 7 * q; l2.data.energy = 11 * q
        w = night if inside is None else inside; self.door.rotation_euler.z = 1.25 * inout(door); self.warm[0].data.energy = 70 * w; self.warm[1].data.energy = self.warm[2].data.energy = 24 * w; self.warm[3].data.energy = 9 * w; self.night(night); self.fillL.data.energy = 60 * (1 - night) + .6 * night

    def shoot(self, u, n, c0, c1, a0, a1, lens, focus=None, f=9): k = inout(u / n); self.look(mixv(c0, c1, k) + self.hand(u, .010), mixv(a0, a1, k), lens, focus or a1, f)


DONE = dict(dig=1, kerb=1, gravel=1, sand=1, level=1, pave=1, lawn=1, plant=1)


def s_hook(s, u, n):
    v = u / n; s.put(**DONE, night=.93, led=min(1, v / .72), door=(v - .70) / .2, inside=1, u=u); y = -6.6 + 4.4 * inout(v * .95); s.shoot(u, n, (0, y, 1.55), (0, y, 1.55), (.0, 2.5, .75), (0, HY, 1.25), 22, (0, 0, .4), 9)
def s_dig(s, u, n): v = u / n; s.put(dig=min(1, v / .38), kerb=min(1, max(0, (v - .36) / .56)), u=u); s.shoot(u, n, (-2.0, -6.6, 1.75), (-1.35, -6.4, 1.55), (.2, -1.6, .1), (.1, -1.4, .15), 23)
def s_gravel(s, u, n): v = u / n; s.put(dig=1, kerb=1, gravel=min(1, .1 + v / .36), tamp=min(.999, max(0, (v - .40) * .62)), u=u); s.shoot(u, n, (1.55, .2, 1.45), (1.35, -.2, 1.15), (-.05, 3.4, -.1), (0, 2.6, .0), 23, None, 7)
def s_sand(s, u, n): v = u / n; s.put(dig=1, kerb=1, gravel=1, sand=min(1, .35 + v / .4), level=.02 + .52 * max(0, (v - .12) / .88), u=u); s.shoot(u, n, (-1.45, -1.7, 1.35), (-1.2, -2.5, 1.2), (.1, 2.2, -.05), (.1, .6, .0), 23, None, 7)
def s_pave(s, u, n): v = u / n; s.put(dig=1, kerb=1, gravel=1, sand=1, level=1, pave=min(.999, .15 + .84 * inout(v * .93)), u=u); s.shoot(u, n, (.75, .8, 1.35), (.35, -5.6, 1.35), (-.1, 3.3, .0), (-.02, -.6, .1), 23, None, 7)
def s_plant(s, u, n): v = u / n; s.put(**{**DONE, 'lawn': min(1, .08 + v / .5), 'plant': min(1, max(0, (v - .3) / .55))}, u=u); s.shoot(u, n, (-.5, -6.5, 1.25), (-.2, -5.9, 1.05), (.35, -1.0, .35), (.3, -.6, .45), 22, None, 8)
def s_end(s, u, n): v = u / n; q = inout(v / .4); s.put(**DONE, night=.35 + .58 * q, led=min(1, max(0, (v - .18) / .42)), door=0, inside=q, u=u); s.shoot(u, n, (-1.9, -6.6, 1.0), (-.6, -6.9, 1.45), (.2, .5, .8), (0, 2.0, 1.2), 22, (0, -1, .4), 9)


SHOTS = {'hook': (4.59, '', s_hook), 'dig': (3.67, '', s_dig), 'gravel': (3.17, '', s_gravel), 'sand': (3.25, '', s_sand), 'pave': (4.17, '', s_pave), 'plant': (4, '', s_plant), 'end': (5, '', s_end)}

if __name__ == '__main__': main('path', SHOTS, lambda k: Way())
