"""«أوضة واحدة.. هتشوفه وهو بيكبر»: one room at one, four, nine and seventeen, and the pencil marks on its wall. Usage: see games.py
The low socket by the cot is bare, on purpose: its cover is the thing the film asks for."""
from interior import *

W, Y0, Y1, H = 1.75, -2.4, 2.3, 2.75
MX = -1.28                                      # where he stands to be measured
MARKS = ((.76, '1'), (1.12, '4'), (1.34, '9'), (1.76, '17'))
FACE = Y1 - .0275                               # the painted face of the back wall
MARK_Y = FACE - .001


def cloth(name, x0, x1, y0, y1, z, drop, m, parent=None, puff=.012, seed=1, n=46):
    """A cover lying over a bed and hanging down its sides."""
    v, f = [], []; W2, L = x1 - x0, y1 - y0; X = np.linspace(-drop, W2 + drop, n); Y = np.linspace(-drop, L, n)
    for b in Y:
        for a in X:
            ex, ey = max(0, -a, a - W2), max(0, -b); x, y = min(W2, max(0, a)), max(0, b); w = noise.noise(Vector((a * 5 + seed, b * 5, .3))) + .5 * noise.noise(Vector((a * 12, b * 12 + seed, .9))); d = min(ex + ey, drop); g = .018 * w * min(1, d * 8)
            v.append((x0 + x + (0 if ex == 0 else (-1 if a < 0 else 1) * (.022 + g)), y0 + y - (0 if ey == 0 else .022 + g), z + puff * (1 + w) * (1 if d == 0 else .4) - d))
    for j in range(n - 1):
        for i in range(n - 1): q = j * n + i; f.append((q, q + 1, q + n + 1, q + n))
    o = mesh(name, v, f, m, parent, False); s = o.modifiers.new('t', 'SOLIDIFY'); s.thickness = .02; u = o.modifiers.new('s', 'SUBSURF'); u.levels = u.render_levels = 1; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); return o


class Kids(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, (-.5, .62, 1.12, 2.22), (), paint=('#efe7d9', '#e9dfcf', '#f5efe4'), rubble=14)

    def build(self):
        self.oak = pbr('oakv', 'oak_veneer_01', .8, value=1.1, rough=.5); self.wht = mat('wh', '#f3efe7', .4, coat=.3); self.blu, self.yel, self.red, self.grn = mat('kb', '#3f7fa8', .45), mat('ky', '#e6b13c', .45), mat('kr', '#cf5b45', .45), mat('kg', '#5f8f6b', .45); self.fur = bumpy(speckled('fur', '#b07a4a', '#9a663a', '#c48f5e', 60, 1, 0, .95, .003), 160, 1, .004)
        self.lines(); self.lower(); self.floor(); self.lid(H - .13, ((-.9, .9), (.9, .9), (-.9, -.9), (.9, -.9)), 7); self.window(2, 'win', '#e9e5dc'); self.curtain(); self.plug(); self.rug(); self.marks(); self.baby(); self.four(); self.nine(); self.teen(); self.extras()

    def lines(self):
        self.drop_(0, -.92, .32); self.drop_(1, 1.1, 1.05); self.drop_(-1, 1.2, 1.25); o = bumpy(mat('cond', '#d9701c', .45), 40, .1); self.line([self.back(-1.6, H - .3), self.back(1.6, H - .3)], .014, o)

    def lower(self):
        m = bumpy(speckled('low', '#8fb0a4', '#86a79b', '#9abaae', 2, .8, 0, .5, .002), 240, .3, .0008); q, self.k['low'] = coating('low', 2, 1.02, -.1, m, None, 4, wet=4); w, d, z = W, .0262, 1.0
        self.low = [slab('lw', (-w - .001, Y0, 0), (-w + d, Y1, z), q, 0), slab('lw', (w - d, Y0, 0), (w + .001, Y1, z), q, 0), slab('lw', (-w, Y1 - d, 0), (w, Y1 + .001, z), q, 0)]
        for lo, hi in (((-w, Y0, z), (-w + .042, Y1, z + .05)), ((w - .042, Y0, z), (w, Y1, z + .05)), ((-w, Y1 - .042, z), (w, Y1, z + .05))): self.add('rail', slab('rl', lo, hi, self.wht, .006), (0, 0, .4))
        for lo, hi in (((-w, Y0, F), (-w + .040, Y1, F + .09)), ((w - .040, Y0, F), (w, Y1, F + .09)), ((-w, Y1 - .040, F), (w, Y1, F + .09))): self.add('rail', slab('sk', lo, hi, self.wht, .005), (0, 0, .4))

    def floor(self):
        r = random.Random(4); ms = [pbr(f'pk{i}', 'oak_veneer_01', .9, value=v, rough=.42) for i, v in enumerate((1.0, 1.12, .92, 1.2))]; self.pk = []; w, L = .175, 1.25; n = math.ceil(2 * W / w)
        slab('ud', (-W, Y0, 0), (W, Y1, .012), mat('foam', '#9fb7c4', .9), 0).hide_render = False
        for j in range(5):
            for i in range(n):
                y1 = Y1 - j * L + (i % 3) * .41; y0 = y1 - L
                if y0 < Y1 and y1 > Y0: self.pk.append(slab('pk', (-W + i * w, max(Y0, y0) + .0006, .012), (min(W, -W + (i + 1) * w - .0008), min(Y1, y1), F), r.choice(ms), .0014))
        self.pk.sort(key=lambda o: -round((o.bound_box[0][1] + o.bound_box[2][1]) / 2, 1)); self.foam = bpy.data.objects['ud'] if 'ud' in bpy.data.objects else None

    def curtain(self):
        m = bumpy(mat('cur', '#efe5d2', .95), 260, .5, .001)
        for s, a, b in ((-1, -.86, -.50), (1, .62, .98)):
            n = 60; v = [(a + (b - a) * i / n, Y1 - .10 + .028 * math.sin(i * .95) , z) for z in (.30, 2.42) for i in range(n + 1)]; o = mesh('cu', v, [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)], m, None, False); o.data.polygons.foreach_set('use_smooth', [True] * n); o.modifiers.new('t', 'SOLIDIFY').thickness = .004; self.add('soft', o, (s * .3, 0, 0))
        g = empty('rod'); sweep('r', [(-.95, Y1 - .10, 2.44), (1.07, Y1 - .10, 2.44)], .012, self.oak, sides=14, parent=g); [ball('e', .024, (x, Y1 - .10, 2.44), self.oak, g, (1, 1, 1), 20) for x in (-.95, 1.07)]; self.add('soft', g, (0, 0, .3))

    def plug(self):
        """The bare socket."""
        g = empty('plg', None, (-.92, FACE, .32)); slab('p', (-.045, -.010, -.045), (.045, .002, .045), self.wht, .006, g); q = lathe('d', [(.001, 0), (.020, 0), (.021, .010), (.023, .010), (.023, -.001), (.001, -.001)], mat('swh', '#e2ddd2', .35), g, 36); q.rotation_euler.x = math.pi / 2; q.location.y = -.0102; bk = mat('hole', '#090909', .8)
        for s in (-1, 1): h = lathe('h', [(.001, 0), (.0034, 0), (.0034, .001), (.001, .001)], bk, g, 18); h.rotation_euler.x = math.pi / 2; h.location = (s * .0095, -.0122, 0)
        self.add('rail', g, (0, -.3, 0))

    def rug(self):
        m = bumpy(mat('rg', '#e9dcc3', .97), 220, 1, .004); g = empty('rug', None, (-.25, .15, F)); lathe('r', [(.001, 0), (.86, 0), (.875, .008), (.86, .016), (.001, .016)], m, g, 90); [lathe('rr', [(a, .016), (a + .035, .016), (a + .035, .018), (a, .018)], mat('rgl', c, .9), g, 90) for a, c in ((.76, '#8fb0a4'), (.66, '#d99a72'))]; self.add('soft', g, (0, 0, .6))

    # ---- the marks ----------------------------------------------------------------------------
    def marks(self):
        gr = self.gr = bumpy(mat('pencil', '#2c2e33', .75), 300, .6, .0006); self.mk = []
        for z, t in MARKS:
            L = []; r = random.Random(int(t)); n = 14
            for i in range(n): a, b = [Vector((MX - .15 + .30 * k / n, MARK_Y, z + .0016 * math.sin(k * 1.7 + r.random()))) for k in (i, i + 1)]; L.append(sweep('m', [a, b], .0024, gr, sides=8))
            bpy.ops.object.text_add(); o = bpy.context.object; o.data.body = t; o.data.size = .115; o.data.extrude = .0012; o.data.shear = .12; o.rotation_euler = (math.pi / 2, 0, -.0); o.location = (MX + .02 if len(t) < 2 else MX - .01, MARK_Y - .0008, z + .022); o.data.materials.append(gr); L.append(o); self.mk.append(L)
        g = self.pen = empty('pen'); d = Vector((.70, -.36, .42)).normalized(); P = lambda a: tuple(d * a); c = mat('pcl', '#e0a52b', .35, coat=.5); sweep('p', [P(.030), P(.170)], .0042, c, sides=6, parent=g); sweep('p', [P(.170), P(.178)], .0045, mat('fer', '#c0c3c5', .3, 1), sides=16, parent=g); sweep('p', [P(.178), P(.190)], .0042, mat('era', '#d9808a', .8), sides=16, parent=g)
        o = lathe('tip', [(.0006, 0), (.0014, .010), (.0042, .030), (.001, .030)], mat('ptw', '#dcb98a', .7), g, 24); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); q = lathe('lead', [(.0004, -.0002), (.0018, .010), (.001, .0101)], gr, g, 18); q.rotation_mode = 'QUATERNION'; q.rotation_quaternion = o.rotation_quaternion

    def draw(self, i, p):
        L = self.mk[i]; n = len(L) - 1; seq(L[:-1], min(1, p / .7)); L[-1].hide_render = p < .85

    # ---- one ----------------------------------------------------------------------------------
    def baby(self):
        A = lambda o, d=(0, 0, .8): self.add('baby', o, d); x0, x1, y0, y1 = .55, 1.62, .85, 1.50
        g = empty('cot'); w = self.wht; [slab('p', (x - .022, y - .022, F), (x + .022, y + .022, F + (1.0 if y > 1 else .92)), self.oak, .008, g) for x in (x0, x1) for y in (y0, y1)]
        for y in (y0, y1): [slab('r', (x0, y - .014, z), (x1, y + .014, z + .045), self.oak, .008, g) for z in (F + .24, F + .84)]; [sweep('b', [(x0 + .08 + i * .076, y, F + .27), (x0 + .08 + i * .076, y, F + .85)], .0085, w, sides=12, parent=g) for i in range(13)]
        for x in (x0, x1): [slab('r', (x - .014, y0, z), (x + .014, y1, z + .045), self.oak, .008, g) for z in (F + .24, F + .84)]; [sweep('b', [(x, y0 + .08 + i * .082, F + .27), (x, y0 + .08 + i * .082, F + .85)], .0085, w, sides=12, parent=g) for i in range(7)]
        slab('mt', (x0 + .02, y0 + .02, F + .28), (x1 - .02, y1 - .02, F + .39), mat('mtr', '#f7f3ea', .85), .03, g); cloth('bl', x0 + .03, x0 + .62, y0 + .03, y1 - .03, F + .395, .02, pbr('blk', 'poly_wool_herringbone', .3, '#e7c9a4', value=1.5), g, .014, 3); slab('pl', (x1 - .36, y0 + .14, F + .39), (x1 - .08, y1 - .14, F + .45), mat('pw', '#ffffff', .9), .028, g); A(g)
        g = self.mob = empty('mob', None, ((x0 + x1) / 2, (y0 + y1) / 2, 0)); sweep('s', [(0, 0, H - .13), (0, 0, 1.92)], .002, self.black, sides=6, parent=g); q = lathe('h', [(.17, 1.915), (.178, 1.915), (.178, 1.925), (.17, 1.925)], self.oak, g, 60)
        for i, m in enumerate((self.yel, self.wht, self.blu, self.red, self.wht, self.grn)):
            a = i * math.pi / 3; x, y = .175 * math.cos(a), .175 * math.sin(a); z = 1.62 - .06 * (i % 3); sweep('t', [(x, y, 1.92), (x, y, z)], .0012, self.black, sides=6, parent=g)
            if i % 2: [ball('c', r, (x + dx, y, z + dz - .03), self.wht, g, (1, .7, 1), 20) for r, dx, dz in ((.032, 0, 0), (.024, -.032, -.006), (.024, .032, -.006))]
            else: s = mesh('st', [(x + (.045 if k % 2 == 0 else .019) * math.sin(k * math.pi / 5), y + e, z - .03 + (.045 if k % 2 == 0 else .019) * math.cos(k * math.pi / 5)) for e in (-.008, .008) for k in range(10)], [tuple(range(10)), tuple(range(19, 9, -1))] + [(k, k + 10, (k + 1) % 10 + 10, (k + 1) % 10) for k in range(10)], m, g, False)
        A(g, (0, 0, .5)); A(self.teddy((.55, .15, F + .016), .9, -.5))
        g = empty('drs'); x, y = W - .03, .28; slab('d', (x - .46, y - .55, F + .07), (x, y + .25, F + .80), self.wht, .008, g); [slab('f', (x - .475, y - .54, F + .09 + i * .235), (x - .458, y + .24, F + .31 + i * .235), mat('drf', '#d9e4dd', .45), .005, g) for i in range(3)]; [ball('k', .014, (x - .485, y + s, F + .20 + i * .235), self.oak, g, (1, 1, 1), 18) for i in range(3) for s in (-.36, .06)]; self.lampy((x - .22, y - .32, F + .80), g); A(g, (.6, 0, 0))

    def teddy(self, at, k, rz):
        g = empty('tdy', None, at); f = self.fur; cr = bumpy(mat('fcr', '#e3c49c', .95), 160, .8, .003); B = lambda r, p, m=f, s=(1, 1, 1): ball('t', r, p, m, g, s, 30)
        B(.085, (0, 0, .085), f, (1, .9, 1.05)); B(.052, (0, -.045, .085), cr, (1, .7, 1.1)); B(.066, (0, -.01, .215)); B(.030, (0, -.062, .200), cr, (1, .8, .8)); [(B(.024, (s * .050, 0, .268)), B(.034, (s * .092, -.02, .125), f, (.8, .8, 1.5)), B(.038, (s * .062, -.085, .036), f, (1, 1.5, 1)), B(.024, (s * .062, -.138, .042), cr, (1, .35, 1)), B(.0075, (s * .024, -.068, .228), self.black)) for s in (-1, 1)]; B(.010, (0, -.088, .210), self.black, (1.2, .8, .8)); g.scale = (k, k, k); g.rotation_euler.z = rz; return g

    def lampy(self, at, g):
        x, y, z = at; lathe('lb', [(.001, 0), (.06, 0), (.062, .012), (.012, .022), (.012, .17), (.001, .17)], self.oak, g, 36).location = at; q = lathe('ls', [(.10, .15), (.07, .30), (.067, .30), (.096, .15)], self.shd(), g, 48); q.location = at; l = self.lamp((x, y, z + .21), (x - .4, y, z), 0, .06); l.data.spread = math.pi; self.lit.append((l, 5))

    def shd(self):
        m = bpy.data.materials.get('shade')
        if m: return m
        m = mat('shade', '#f7e6c8', .9); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .62, .3, 1); self.shk = b.inputs['Emission Strength']; return m

    # ---- four ---------------------------------------------------------------------------------
    def bed(self, name, x0, y0, y1, h, col, tint, head):
        g = empty('bed'); slab('f', (x0, y0, F + h - .12), (W - .05, y1, F + h), self.oak, .012, g); [slab('l', (x, y, F), (x + .05, y + .05, F + h - .10), self.oak, .006, g) for x in (x0 + .02, W - .12) for y in (y0 + .02, y1 - .07)]; slab('hd', (x0, y1 - .05, F + h - .1), (W - .05, y1, F + h + head), self.oak, .02, g); slab('m', (x0 + .025, y0 + .02, F + h), (W - .075, y1 - .06, F + h + .17), mat('mtr', '#f7f3ea', .85), .04, g); [slab('pl', (x0 + .10, y1 - .42, F + h + .17), (W - .16, y1 - .10, F + h + .27), mat('pw', '#ffffff', .9), .045, g)]
        cloth('q', x0 + .02, W - .07, y0 + .015, y1 - .52, F + h + .175, .20, col, g, .016, len(name)); slab('fd', (x0 + .01, y1 - .60, F + h + .185), (W - .07, y1 - .46, F + h + .222), tint, .016, g); self.add(name, g, (0, 0, .8))

    def four(self):
        A = lambda o, d=(0, 0, .8): self.add('four', o, d); self.bed('four', .88, .72, 2.20, .20, pbr('q4', 'poly_wool_herringbone', .4, '#5d93b5', value=1.5), self.wht, .34); r = random.Random(12)
        g = empty('tnt', None, (-1.02, .62, F)); c = bumpy(mat('tn', '#f3ead7', .95), 260, .5, .001); R = .56; top = 1.40; P = [(s * R, t * R, 0) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = (0, 0, top)
        for x, y, _ in P: d = Vector((-x, -y, top)).normalized(); sweep('p', [(x, y, 0), tuple(Vector((x, y, 0)) + d * (Vector((x, y, top)).length * 1.13))], .013, self.oak, sides=12, parent=g)
        lerp = lambda a, b, t: tuple(a[i] + (b[i] - a[i]) * t for i in range(3)); [mesh('t', [P[i], P[(i + 1) % 4], T], [(0, 1, 2)], c, g, False) for i in (1, 2, 3)]; f = lerp(P[0], P[1], .5); mesh('t', [P[0], lerp(P[0], P[1], .10), lerp(f, T, .72), T], [(0, 1, 2, 3)], c, g, False); mesh('t', [P[1], lerp(P[1], P[0], .10), lerp(f, T, .72), T], [(0, 3, 2, 1)], c, g, False); slab('cu', (-.42, -.38, 0), (.42, .42, .07), pbr('cus', 'poly_wool_herringbone', .3, '#e0a184', value=1.5), .03, g); A(g)
        for i in range(12):
            a = r.random() * 6.3; d = r.uniform(.12, .52); s = r.uniform(.036, .046); m = r.choice((self.red, self.yel, self.blu, self.grn, self.oak)); o = slab('bk', (-s, -s, 0), (s, s, 2 * s), m, .006); o.location = (.02 + d * math.cos(a), -.10 + d * .8 * math.sin(a), F + .016); o.rotation_euler.z = r.random() * 3; A(o, (0, 0, r.uniform(.4, .9)))
        for i, m in enumerate((self.red, self.yel, self.blu, self.grn)): s = .044; o = slab('bk', (-s, -s, 0), (s, s, 2 * s), m, .006); o.location = (.42, -.22, F + .016 + i * .089); o.rotation_euler.z = .2 * i; A(o, (0, 0, 1))
        A(ball('bl', .10, (-.42, -.62, F + .10), self.red, None, (1, 1, 1), 40)); g = empty('car', None, (.62, -.62, F)); slab('b', (-.12, -.05, .03), (.12, .05, .075), self.oak, .012, g); slab('c', (-.05, -.045, .072), (.06, .045, .125), self.blu, .014, g); [setattr(lathe('w', [(.001, -.009), (.028, -.009), (.030, 0), (.028, .009), (.001, .009)], self.red, g, 30), 'matrix_local', Matrix.Translation((x, y, .030)) @ Matrix.Rotation(math.pi / 2, 4, 'X')) for x in (-.075, .075) for y in (-.058, .058)]; g.rotation_euler.z = .5; A(g); A(self.teddy((1.28, 1.45, F + .385), .8, -.4))
        self.shelf('four', .95, 1.32, 3)

    def shelf(self, name, y, z, seed, books=0):
        g = empty('shl'); r = random.Random(seed); slab('s', (W - .24, y - .55, z), (W - .02, y + .55, z + .028), self.oak, .004, g); p = y - .52
        while p < y + .44:
            w, h, d = r.uniform(.016, .036), r.uniform(.15, .24), r.uniform(.12, .17)
            if r.random() < .13: p += .09; continue
            slab('bk', (W - .035 - d, p, z + .028), (W - .035, p + w - .001, z + .028 + h), mat(f'bo{r.randrange(9)}', ('#b5523f', '#2f5d78', '#d8a13a', '#5f8f6b', '#e9dfc9', '#7a4a63', '#39424c', '#c7785a', '#88a7b5')[r.randrange(9)], .6), .0015, g); p += w
        self.add(name, g, (.3, 0, 0)); return g

    # ---- nine ---------------------------------------------------------------------------------
    def desk(self, name, wood, extra):
        g = empty('dsk'); x0, x1, y0, y1, z = -.72, .62, Y1 - .66, Y1 - .15, F + .72; slab('t', (x0, y0, z), (x1, y1, z + .03), wood, .006, g); [slab('l', (x, y, F), (x + .045, y + .045, z), self.wht if name == 'nine' else self.black, .005, g) for x in (x0 + .03, x1 - .075) for y in (y0 + .03, y1 - .075)]; slab('dr', (x1 - .46, y0 + .02, z - .14), (x1 - .08, y1 - .03, z), wood, .005, g); extra(g, z + .03, y0, y1); self.add(name, g, (0, 0, .7))
        g = empty('chr', None, (-.08, y0 - .22, F)); s = self.blu if name == 'nine' else mat('gry', '#4a5157', .8); slab('s', (-.20, -.20, .43), (.20, .20, .465), s, .02, g); slab('b', (-.19, -.21, .60), (.19, -.18, .86), s, .02, g); [sweep('l', [(a * .17, b * .17, .44), (a * .20, b * .21, 0)], .012, self.oak, sides=12, parent=g) for a in (-1, 1) for b in (-1, 1)]; [sweep('l', [(a * .16, -.185, .44), (a * .16, -.195, .62)], .010, self.oak, sides=12, parent=g) for a in (-1, 1)]; g.rotation_euler.z = -.35; self.add(name, g, (0, 0, .7))

    def nine(self):
        A = lambda o, d=(0, 0, .8): self.add('nine', o, d); self.bed('nine', .82, .20, 2.20, .32, pbr('q9', 'poly_wool_herringbone', .4, '#5f8f7d', value=1.4), self.yel, .40)
        def ex(g, z, y0, y1):
            q = empty('gl', g, (.42, y0 + .30, z)); lathe('b', [(.001, 0), (.07, 0), (.07, .012), (.012, .02), (.012, .05), (.001, .05)], self.oak, q, 36); s = speckled('glb', '#3a7ea6', '#6f9a5a', '#3f86b0', 5, 1.4, 0, .35, .001); ball('s', .10, (0, 0, .165), s, q, (1, 1, 1), 44); a = [(.115 * math.sin(t), 0, .165 - .115 * math.cos(t)) for t in np.linspace(.1, 3.04, 20)]; sweep('a', a, .005, mat('brs', '#c9a24a', .3, 1), sides=10, parent=q); q.rotation_euler.z = .5
            r = random.Random(7); [slab('bk', (-.62 + r.uniform(-.01, .01), y0 + .16, z + i * .032), (-.40 + r.uniform(-.02, .02), y0 + .34, z + i * .032 + .030), m, .002, g) for i, m in enumerate((self.red, self.blu, self.yel))]
            slab('nb', (-.20, y0 + .06, z), (.10, y0 + .27, z + .008), mat('ppr', '#fbf8ef', .8), .001, g); [slab('ln', (-.17, y0 + .09 + i * .024, z + .008), (.05 - .05 * (i % 3), y0 + .0925 + i * .024, z + .0085), self.blu, 0, g) for i in range(7)]; lathe('cp', [(.001, 0), (.032, 0), (.034, .09), (.030, .09), (.028, .006), (.001, .006)], self.grn, g, 30).location = (.20, y0 + .36, z); [sweep('pn', [(.20 + a * .012, y0 + .36 + b * .012, z + .01), (.20 + a * .03, y0 + .36 + b * .03, z + .17)], .0035, m, sides=6, parent=g) for a, b, m in ((1, 0, self.yel), (-1, .4, self.red), (.2, -1, self.blu), (0, 1, self.grn))]
        self.desk('nine', self.oak, ex); self.shelf('nine', 1.0, 1.42, 5); self.shelf('nine', 1.0, 1.80, 9)
        self.pic('nine', .95, 1.62, .44, .34, 1); g = empty('ft', None, (-.55, -.45, F + .11)); ball('b', .11, (0, 0, 0), mat('fbw', '#f4f2ec', .45), g, (1, 1, 1), 44); ph = (1 + 5 ** .5) / 2; [setattr(lathe('p', [(.001, 0), (.034, -.004), (.001, -.0041)], self.black, g, 5), 'matrix_local', Vector((0, 0, 1)).rotation_difference(Vector(v).normalized()).to_matrix().to_4x4() @ Matrix.Translation((0, 0, .1112))) for v in [(0, a, b * ph) for a in (-1, 1) for b in (-1, 1)] + [(a, b * ph, 0) for a in (-1, 1) for b in (-1, 1)] + [(a * ph, 0, b) for a in (-1, 1) for b in (-1, 1)]]; A(g)

    def pic(self, name, y, z, w, h, kind):
        """A picture on the left wall."""
        g = empty('pic', None, (-W + .028, y, z)); slab('f', (0, -w / 2, -h / 2), (.018, w / 2, h / 2), self.oak if kind == 1 else self.black, .003, g); slab('p', (.018, -w / 2 + .018, -h / 2 + .018), (.0185, w / 2 - .018, h / 2 - .018), mat(f'pp{kind}', ('#f7f2e4', '#1f2f45', '#e2b34d')[kind - 1], .7), 0, g)
        D = lambda a, b, r, m, k=0: setattr(lathe('d', [(.001, 0), (r, 0), (r, .0008 + k * .0004), (.001, .0008 + k * .0004)], m, g, 40), 'matrix_local', Matrix.Translation((.0185, a, b)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
        if kind == 1: slab('h', (.0185, -.11, -.10), (.0195, .05, .03), self.red, 0, g); mesh('r', [(.0196, -.13, .03), (.0196, .07, .03), (.0196, -.03, .11)], [(0, 1, 2)], self.blu, g, False); slab('d', (.0195, -.05, -.10), (.0200, -.01, -.02), self.oak, 0, g); D(.13, .09, .030, self.yel); slab('g', (.0185, -.20, -.12), (.0195, .20, -.10), self.grn, 0, g)
        if kind == 2: D(-.04, .02, .11, mat('mo', '#e9dcb8', .7)); D(.0, .05, .10, mat('pp2', '#1f2f45', .7), 1); [D(a, b, .005, self.wht) for a, b in ((.12, .16), (.15, -.08), (-.14, .18), (.05, -.17), (-.15, -.14), (.10, .03))]
        if kind == 3: [D(0, -.03, r, m, i) for i, (r, m) in enumerate(((.13, self.red), (.09, self.wht), (.05, self.blu)))]
        self.add(name, g, (.4, 0, 0))

    # ---- seventeen ----------------------------------------------------------------------------
    def teen(self):
        A = lambda o, d=(0, 0, .8): self.add('teen', o, d); wn = pbr('wal', 'walnut_veneer', .8, value=1.2, rough=.45); self.bed('teen', .72, .02, 2.20, .36, pbr('q17', 'poly_wool_herringbone', .4, '#55606b', value=1.4), mat('mst', '#c98b4a', .85), .46)
        def ex(g, z, y0, y1):
            m = mat('alu', '#b9bdc0', .3, .9); slab('lb', (-.23, y0 + .08, z), (.10, y0 + .31, z + .012), m, .004, g); slab('kb', (-.20, y0 + .17, z + .012), (.07, y0 + .29, z + .0125), self.black, 0, g); q = empty('lid', g, (0, y0 + .315, z + .012)); slab('l', (-.23, 0, 0), (.10, .008, .215), m, .004, q); sc = mat('scr', '#0f1a26', .15); slab('s', (-.222, -.0006, .008), (.092, 0, .207), sc, 0, q); [slab('c', (-.20, -.0012, .17 - i * .022), (-.20 + w, -.0006, .178 - i * .022), c, 0, q) for i, (w, c) in enumerate(((.10, self.yel), (.17, self.blu), (.13, self.grn), (.20, self.wht), (.08, self.red), (.15, self.blu)))]; q.rotation_euler.x = -.28
            r = random.Random(3); p = -.68
            while p < -.34: w = r.uniform(.018, .036); slab('bk', (p, y1 - .20, z), (p + w - .001, y1 - .04, z + r.uniform(.17, .24)), mat(f'bo{r.randrange(9)}', '#39424c', .6), .0015, g); p += w
            sweep('lm', arc([(.46, y0 + .34, z), (.46, y0 + .34, z + .40), (.24, y0 + .22, z + .46)], .02), .007, self.black, sides=12, parent=g); lathe('lb', [(.001, 0), (.07, 0), (.07, .014), (.001, .014)], self.black, g, 36).location = (.46, y0 + .34, z); lathe('lh', [(.02, .0), (.055, -.05), (.052, -.05), (.018, -.002)], self.black, g, 36).location = (.24, y0 + .22, z + .47); ball('lbb', .018, (.24, y0 + .22, z + .435), self.em, g, (1, 1, 1), 18); l = self.lamp((.24, y0 + .22, z + .41), (.0, y0 + .12, z), 0, .04); self.dl = l
        self.desk('teen', wn, ex); self.shelf('teen', 1.0, 1.48, 15); self.shelf('teen', 1.0, 1.86, 19); self.pic('teen', 1.32, 1.62, .42, .58, 2); self.pic('teen', .74, 1.62, .42, .58, 3)
        g = empty('gtr', None, (-1.42, .30, F)); o = lambda z: .5 + .5 * math.cos(z); P = []      # a guitar on its stand
        N = 48
        for i in range(N): t = 2 * math.pi * i / N; z = .24 + .235 * -math.cos(t); k = (z - .005) / .47; half = (.185 * math.sqrt(max(0, 1 - ((k - .30) / .34) ** 2)) if k < .52 else 0); half = max(half, .145 * math.sqrt(max(0, 1 - ((k - .76) / .25) ** 2)) if k > .5 else 0, .112 if .36 < k < .72 else 0); P.append(((1 if t < math.pi else -1) * half, z))
        v = [(x, y, z) for y in (-.045, .045) for x, z in P]; mesh('b', v, [tuple(range(N)), tuple(range(2 * N - 1, N - 1, -1))] + [(i, i + N, (i + 1) % N + N, (i + 1) % N) for i in range(N)], pbr('gtw', 'red_oak_veneer', .6, value=1.1, rough=.25), g, False); h = lathe('h', [(.001, 0), (.045, 0), (.045, .001), (.001, .001)], self.black, g, 40); h.rotation_euler.x = math.pi / 2; h.location = (0, -.0455, .32); slab('nk', (-.024, -.055, .36), (.024, -.035, .93), wn, .004, g); slab('hd', (-.034, -.05, .92), (.034, -.034, 1.07), wn, .006, g); slab('br', (-.05, -.056, .155), (.05, -.045, .172), self.black, .002, g); [sweep('s', [(-.017 + i * .0068, -.0575, .165), (-.015 + i * .006, -.0575, .95)], .0007, mat('strg', '#d8d8d8', .25, 1), sides=6, parent=g) for i in range(6)]; g.rotation_euler = (-.16, 0, .75); A(g)

    def extras(self):
        self.boy = None

    def extra(self, on, night, g):
        self.fill.data.energy *= g.get('bright', 1); v = g.get('low', 0); self.k['low'].default_value = v; show(self.low, v > 0); seq(self.pk, g.get('wood', 0)); self.mob.rotation_euler.z = g.get('u', 0) * .5; self.shk.default_value = .1 + 5 * on * (night > .2)
        if self.foam: self.foam.hide_render = g.get('wood', 0) <= 0
        self.dl.data.energy = 6 * on * (g.get('teen', 0) >= 1)
        ms = g.get('mk', (0, 0, 0, 0)); [self.draw(i, p) for i, p in enumerate(ms)]
        now = next((i for i, p in enumerate(ms) if 0 < p < .72), None); show(tree(self.pen), now is not None)
        if now is not None: self.pen.location = (MX - .15 + .30 * min(1, ms[now] / .7), MARK_Y - .003, MARKS[now][0])


ROOM = dict(pipes=1, plas=1, paint=1, low=1, rail=1, wood=1, lid=1, spot=1, win=1, soft=1)
C = (.12, -3.35, 1.45); L = (0, 1.6, 1.0)


def s_hook(s, u, n):
    k = u * 24; q = lambda a, d=9: min(1, max(0, (k - a) / d)); T = (0, 24, 48, 72); v = {}
    for i, name in enumerate(('baby', 'four', 'nine', 'teen')): v[name] = (1 if i == 0 else q(T[i], 12)) * (1 if i == 3 else 1 - q(T[i + 1] - 4, 7))
    s.put(**ROOM, **v, mk=tuple(1 if i == 0 else q(T[i] + 2, 9) for i in range(4)), u=u); s.pan(u, n, C, (.05, -3.1, 1.42), L, (0, 1.6, 1.02), 24, None, 9)
def s_raw(s, u, n): s.put(junk=1, pipes=min(1, .05 + u / (n - .5)), win=0, bright=2.6, u=u); s.pan(u, n, (.9, -2.0, 1.35), (.4, -2.2, 1.4), (-.3, 2.2, 1.3), (-.1, 2.2, 1.25), 23)
def s_paint(s, u, n): v = u / n; s.put(pipes=1, plas=1, paint=min(1, .08 + v / .3), low=min(1, max(0, (v - .3) / .2)), rail=min(1, max(0, (v - .5) / .12)), lid=1, win=1, wood=min(1, max(0, (v - .42) / .5)), u=u); s.pan(u, n, (.55, -2.5, 1.55), (.2, -2.7, 1.45), (0, 1.8, 1.05), (0, 1.8, .95), 23)
def s_baby(s, u, n): v = u / n; s.put(**ROOM, baby=min(1, .08 + v / .5), on=inout((v - .6) / .2), night=.55 * inout((v - .55) / .3), u=u); s.pan(u, n, (-.95, -1.9, 1.35), (-.5, -2.0, 1.25), (.45, 1.3, .82), (.25, 1.4, .80), 24)
def s_mark(s, u, n): s.put(**ROOM, baby=1, mk=(min(1, u / (n - .9)), 0, 0, 0), u=u); s.pan(u, n, (MX + .30, 1.52, .90), (MX + .24, 1.46, .88), (MX + .04, FACE, .79), (MX + .03, FACE, .80), 34, None, 5)
def s_four(s, u, n): v = u / n; s.put(**ROOM, four=min(1, .06 + v / .62), mk=(1, min(1, max(0, (v - .66) / .2)), 0, 0), u=u); s.pan(u, n, (1.0, -2.3, 1.30), (.6, -2.4, 1.2), (-.25, 1.1, .75), (-.2, 1.1, .78), 23)
def s_nine(s, u, n): v = u / n; s.put(**ROOM, nine=min(1, .06 + v / .62), mk=(1, 1, min(1, max(0, (v - .66) / .2)), 0), u=u); s.pan(u, n, (-1.0, -1.9, 1.55), (-.7, -2.0, 1.45), (.15, 1.7, 1.0), (.1, 1.7, 1.02), 23)
def s_teen(s, u, n): v = u / n; s.put(**ROOM, teen=min(1, .06 + v / .55), mk=(1, 1, 1, min(1, max(0, (v - .6) / .2))), u=u); s.pan(u, n, (.75, -2.0, 1.5), (.35, -2.1, 1.45), (-.25, 1.6, 1.08), (-.25, 1.6, 1.12), 23)
def s_end(s, u, n): s.put(**ROOM, teen=1, mk=(1, 1, 1, 1), on=1, night=.6, u=u); s.pan(u, n, (MX + .75, .55, .86), (MX + .62, -.10, 1.38), (MX + .04, FACE, .86), (MX + .20, FACE, 1.36), 30, None, 5)


SHOTS = {'hook': (4.59, '', s_hook), 'raw': (3.5, '', s_raw), 'paint': (3.84, '', s_paint), 'baby': (4.09, '', s_baby), 'mark': (3, '', s_mark), 'four': (3.84, '', s_four), 'nine': (3.84, '', s_nine), 'teen': (3.84, '', s_teen), 'end': (4.67, '', s_end)}

if __name__ == '__main__': main('kids', SHOTS, lambda k: Kids())
