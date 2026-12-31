"""«خرسانة خشنة بقت باركيه»: a rough floor, levelled, lined, laid in herringbone. Usage: see games.py"""
from interior import *

W, Y0, Y1, H = 1.95, -2.6, 2.7, 2.85
LV, UN, TOP = .024, .028, .042                 # levelled floor, underlay, parquet
L, B, GAP = .60, .10, .014                     # a board, and the gap left at the walls
F_ = TOP


def clip(P, axis, v, keep):
    """Cuts a convex polygon at a wall."""
    out = []
    for p, q in zip(P, P[1:] + P[:1]):
        a, b = (p[axis] - v) * keep, (q[axis] - v) * keep
        if a >= 0: out.append(p)
        if a * b < 0: t = a / (a - b); out.append(tuple(p[i] + (q[i] - p[i]) * t for i in (0, 1)))
    return out


def stone_(i, m):
    q = ball('gr', .012, (0, 0, -50), m, None, (1, 1, 1), 10)
    for v in q.data.vertices: v.co *= 1 + .5 * noise.noise(v.co * 90 + Vector((i * 7, 0, 0)))
    return q


class Parquet(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, (-1.05, 1.05, .45, 2.35), (), rubble=9)

    def build(self):
        self.lid(H - .13, ((-1.2, 1.7), (1.2, 1.7), (-1.2, -.3), (1.2, -.3)), 7); self.window(3)
        self.dirt(); self.pour(); self.under(); self.boards(); self.edge(); self.room_()

    def dirt(self):
        r = random.Random(5); d = bumpy(speckled('dust', '#a08e74', '#8a7a62', '#b7a68b', 26, .95, .1, .9, .003), 60, 1, .004); g = self.dust = field('dust', (170, 230), -W, W, Y0, Y1, d); self.dn = rough_(g[1], g[2], 1.7, 12) + .5 * rough_(g[1], g[2], 7, 4)
        st = [stone_(i, d) for i in range(4)]; self.grit = [copy(r.choice(st), (r.uniform(-W + .1, W - .1), r.uniform(Y0 + .3, Y1 - .1), .008), (r.random() * 6,) * 3, None, (s := r.choice((.4, .6, 1, 1.4)),) * 3) for _ in range(260)]; self.gat = [Vector(o.location) for o in self.grit]
        self.broom = asset('plastic_broom', (0, 0, 0), 0, 1); self.broom.rotation_euler = (-.5, 0, 0)

    def pour(self):
        """Self-levelling compound, poured from a bucket and drawn with a pin rake."""
        m = bumpy(speckled('level', '#9d9b96', '#94928d', '#a7a5a0', 3, .5, 0, .3, .001), 30, .25, .002); self.lm = m; g = self.lv = field('lv', (200, 280), -W, W, Y0, Y1, m); self.ln = (rough_(g[1], g[2], 1.6, 7), rough_(g[1], g[2], 7, 9)); wet = m.copy(); self.lr = [q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'][0]
        for q in list(self.lr.inputs['Roughness'].links): m.node_tree.links.remove(q)
        r = self.rake = empty('rake'); slab('rh', (-.30, -.02, .02), (.30, .02, .06), self.galv, .004, r); [sweep('rp', [(-.28 + i * .04, 0, .03), (-.28 + i * .04, 0, -.012)], .003, self.galv, sides=6, parent=r) for i in range(15)]; sweep('rs', [(0, 0, .05), (0, -.45, .55), (0, -1.0, 1.25)], .013, mat('pole', '#c98f4e', .5), sides=12, parent=r)
        b = self.bkt = empty('bkt'); lathe('bk', [(.001, 0), (.13, 0), (.16, .33), (.17, .33), (.17, .345), (.155, .34), (.125, .01), (.001, .01)], mat('bkm', '#2f6ea8', .4), b, 44); lathe('bb', [(.1405, .10), (.1525, .24)], mat('bkl', '#f2efe8', .5), b, 44); lathe('bi', [(.001, .20), (.142, .20)], m, b, 40); self.strm = sweep('sm', arc([(0, 0, 0), (-.05, 0, -.03), (-.075, 0, -.16), (-.08, 0, -.52)], .04), .020, m, sides=14)

    def under(self):
        f = bumpy(mat('foil', '#8fa8c4', .28, .55), 90, .5, .0015); n = 4; w = 2 * W / n; self.ul = []; k = 26; LL = Y1 - Y0
        for i in range(n): x = -W + i * w; self.ul.append([slab('u', (x + .002, Y1 - LL * (j + 1) / k, LV + .001), (x + w - .002, Y1 - LL * j / k, UN), f, 0) for j in range(k)])
        self.roll = sweep('ro', [(-w / 2 + .01, 0, 0), (w / 2 - .01, 0, 0)], .085, f, sides=30); t = mat('alt', '#d5d9dc', .25, .8); self.seam = [slab('st', (-W + i * w - .025, Y0, UN), (-W + i * w + .025, Y1, UN + .0006), t, 0) for i in range(1, n)]; self.rw = w

    def boards(self):
        """Herringbone: every board runs into the side of the next. Pieces are cut at the walls."""
        r = random.Random(3); ms = [pbr(f'oak{i}', 'oak_veneer_01', 1.0, value=v, sat=s, rough=.38, coat=.15) for i, (v, s) in enumerate(((1.0, 1.05), (.86, 1.1), (1.12, 1.0), (.94, 1.15)))]; c = math.sqrt(.5); P = []
        for a in range(-40, 60):
            for b in range(-8, 9):
                ox, oy = a * B + b * L, a * B - b * L
                for vert in (0, 1):
                    q = [(ox, oy), (ox + L, oy), (ox + L, oy + B), (ox, oy + B)] if not vert else [(ox + L, oy + B - L), (ox + L + B, oy + B - L), (ox + L + B, oy + B), (ox + L, oy + B)]
                    if vert: q = q[1:] + q[:1]      # the first edge is always the long one
                    p = [((x - y) * c, (x + y) * c) for x, y in q]; cx, cy = sum(x for x, _ in p) / 4, sum(y for _, y in p) / 4
                    if abs(cx) > W + .4 or not Y0 - .5 < cy < Y1 + .4: continue
                    s = [(cx + (x - cx) * (1 - .0011 / B), cy + (y - cy) * (1 - .0011 / B)) for x, y in p]
                    for ax, v, k in ((0, -W + GAP + .024, 1), (0, W - GAP - .024, -1), (1, Y1 - GAP - .024, -1), (1, Y0, 1)): s = clip(s, ax, v, k) if s else s
                    if len(s) < 3: continue
                    P.append((cy + .02 * vert, cx, s, Vector((p[1][0] - p[0][0], p[1][1] - p[0][1])).normalized()))
        P.sort(key=lambda q: (-round(q[0] / .14), q[1])); self.bo = []
        for cy, cx, s, d in P:
            n = len(s); o = mesh('pq', [(x - cx, y - cy, z) for z in (UN - TOP, 0) for x, y in s], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], r.choice(ms), None, False); o.location = (cx, cy, TOP); u = o.data.uv_layers.new(name='u'); a, b = r.random() * 3, r.random() * 3; e = Vector((-d.y, d.x))
            for lp in o.data.loops: v = o.data.vertices[lp.vertex_index].co.xy; u.data[lp.index].uv = (a + v.dot(e), b + v.dot(d))
            w = o.modifiers.new('b', 'BEVEL'); w.width, w.segments, w.limit_method = .0012, 1, 'ANGLE'; self.bo.append((o, Vector(o.location), d))
        h = self.mal = empty('mal'); slab('mh', (-.055, -.04, -.04), (.055, .04, .04), mat('rub', '#1b1b1c', .7), .012, h); sweep('ms', [(0, 0, 0), (0, -.30, .10)], .012, mat('pole', '#c98f4e', .5), sides=12, parent=h); bl = self.tap = slab('tp', (-.09, -.03, 0), (.09, .03, .03), mat('tapb', '#e4572e', .5), .003)

    def edge(self):
        """Wedges hold the gap; then the skirting hides it."""
        w = mat('wed', '#e8641f', .5); self.wed = []
        for y in np.arange(Y0 + .2, Y1, .5):
            for s in (-1, 1): a, b = sorted((s * (W - .024), s * (W - .024 - GAP + .001))); self.wed.append(slab('we', (a, y - .02, UN), (b, y + .02, TOP + .018), w, .001))
        for x in np.arange(-W + .3, W, .5): self.wed.append(slab('we', (x - .02, Y1 - .024 - GAP + .001, UN), (x + .02, Y1 - .024, TOP + .018), w, .001))
        sk = mat('skt', '#f4f1ea', .45); z = TOP; h = .11
        for lo, hi, d in (((-W + .024, Y1 - .042, z), (W - .024, Y1 - .0245, z + h), (0, -.4, .1)), ((-W + .0245, Y0, z), (-W + .042, Y1 - .024, z + h), (.4, 0, .1)), ((W - .042, Y0, z), (W - .0245, Y1 - .024, z + h), (-.4, 0, .1))): self.add('skirt', slab('sk', lo, hi, sk, .004), d)

    def room_(self):
        """A bedroom: low bed, linen, two lamps, a rug, a plant."""
        a = lambda o, d=.9: self.add('furn', o, (0, 0, d)); z = TOP; wd = pbr('wal', 'walnut_veneer', .9, value=1.15, rough=.45); cr = pbr('cream', 'poly_wool_herringbone', .4, '#fff4e4', value=1.8); sg = pbr('sage', 'poly_wool_herringbone', .35, '#8a9a86', value=1.3); ru = pbr('rust', 'poly_wool_herringbone', .3, '#b5653f', value=1.25); hb = pbr('hb', 'poly_wool_herringbone', .4, '#cbb79a', value=1.5)
        g = empty('bed'); x0, x1, y = -.80, .80, Y1 - .10; slab('fr', (x0 - .05, y - 2.12, .10), (x1 + .05, y, .28), wd, .01, g); slab('ft', (x0 + .1, y - 1.95, 0), (x1 - .1, y - .15, .10), self.black, 0, g)
        for i in range(4): R.cushion((.43, .10, .78), (x0 - .06 + .215 + i * .43, y + .01, .66), hb, g, .022, .035)
        R.cushion((1.58, 2.04, .24), (0, y - 1.07, .39), cr, g, .012, .06); R.cushion((1.68, 1.35, .12), (0, y - 1.42, .50), sg, g, .02, .05); R.cushion((1.70, .42, .07), (0, y - .86, .565), cr, g, .02, .03)
        for sx in (-.39, .39): R.cushion((.68, .20, .44), (sx, y - .20, .70), cr, g, .05, .08, (-.35, 0, 0)); R.cushion((.46, .16, .40), (sx * .8, y - .42, .69), ru if sx < 0 else sg, g, .05, .07, (-.4, 0, .1 * sx))
        g.location.z = z; a(g, 1.0)
        for s in (-1, 1):
            x = s * 1.22; q = empty('ns'); slab('n', (x - .22, y - .42, .14), (x + .22, y - .02, .46), wd, .008, q); slab('nd', (x - .21, y - .424, .305), (x + .21, y - .42, .31), self.black, 0, q); [slab('l', (x + i * .17 - .015, y - .22 + j * .15 - .015, 0), (x + i * .17 + .015, y - .22 + j * .15 + .015, .14), self.black, .002, q) for i in (-1, 1) for j in (-1, 1)]
            lathe('lb', [(.001, .46), (.07, .46), (.075, .48), (.05, .56), (.012, .60), (.012, .66), (.001, .66)], mat('cerl', '#d8cdbb', .4), q, 40).location = (x, y - .22, 0); lathe('ls', [(.13, .64), (.10, .84), (.098, .84), (.128, .64)], self.shade(), q, 44).location = (x, y - .22, 0); q.location.z = z; a(q, .7); l = light('nl', 'POINT', (x, y - .22, z + .74), (x, y, 0), 0, .05, '#ffb870'); self.lit.append((l, 9))
        a(R.cushion((2.5, 1.5, .022), (.1, .15, z + .011), pbr('rug', 'poly_wool_herringbone', 1.0, '#efdcc0', value=1.6), None, .001, .009), .4); cu = mat('cur', '#efe6d6', .95)
        for s in (-1, 1): p, q = sorted((s * 1.02, s * 1.62)); a(sweep_sheet(p, q, z + .01, H - .14, Y1 - .12, cu), 0)
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.05); t.location = (1.60, .75, z + .30); g = empty('pt'); lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#e9e6e0', .5), g, 48).location = (1.60, .75, z); t.parent = g; a(g)
        a(asset('mid_century_lounge_chair', (-1.35, .35, z), .9, .9), .8); s = empty('sl')
        for x in (0, .27): R.cushion((.10, .26, .05), (x * .55, 0, .026), sg, s, .008, .024)
        s.location, s.rotation_euler.z = (.55, -.35, z + .022), .25; a(s, .3)

    def shade(self):
        m = mat('shd', '#f6e6c8', .9); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .62, .28, 1); self.shk = b.inputs['Emission Strength']; return m

    def extra(self, on, night, g):
        u = g.get('u', 0); c = g.get('clean', 0); l = g.get('level', 0); un = g.get('under', 0); bo = g.get('boards', 0); o, x, y = self.dust; o.hide_render = c >= 1 or l > 0
        k = Y1 - (Y1 - Y0 + .3) * c; sweep_ = .10 * np.exp(-((y - k + .05) / .07) ** 2) * (0 < c < 1) * (.7 + self.dn * .8); lift(o, x, y, np.where(y > k, -.02, -.004 + .012 * np.clip(self.dn, -.4, 1)) + sweep_ * .45)
        for q, at in zip(self.grit, self.gat): q.hide_render = c >= 1 or l > 0; w = k - .04; q.location = at if at.y < w else Vector((at.x, w - (at.x * 37 % 1) * .05, .02 + (at.y * 53 % 1) * .035))
        show(tree(self.broom), 0 < c < 1); self.broom.location = (.55 * math.sin(c * 22), k + .02, .02)
        o, x, y = self.lv; o.hide_render = l <= 0; f = 1.25 * l * (Y1 - Y0) ; h = smooth((f - (Y1 - y) + self.ln[0] * .35) / .30); lift(o, x, y, -.012 + (LV + .012) * h + .006 * np.exp(-((f - .22 - (Y1 - y) + self.ln[0] * .35) / .14) ** 2) * (l < 1) + self.ln[1] * .002 * (l < 1)); self.lr.inputs['Roughness'].default_value = .12 if l < 1 else .62
        fy = Y1 - min(f, Y1 - Y0 - .3); on_ = 0 < l < .95; show(tree(self.rake) + tree(self.bkt) + [self.strm], on_); self.rake.location = (-.55 + .5 * math.sin(l * 26), fy + .25, LV); self.bkt.location = (1.0 + .3 * math.sin(l * 9), fy - .05, .56); self.bkt.rotation_euler = (0, -1.80, 0); self.strm.location = self.bkt.location + Vector((-.31, 0, -.09))
        n = len(self.ul); t = un * n
        for i, s in enumerate(self.ul): m = len(s); [setattr(q, 'hide_render', not (t - i) * m > j) for j, q in enumerate(s)]
        show([self.roll], 0 < un < 1); i = min(n - 1, int(t)); v = t - i; self.roll.location = (-W + (i + .5) * self.rw, Y1 - (Y1 - Y0) * v, UN + .085 - .03 * v); show(self.seam, un >= 1)
        n = len(self.bo); t = bo * (n + 8); sp = 8.
        for i, (o, at, d) in enumerate(self.bo): q = min(1, max(0, (t - i) / sp)); o.hide_render = q <= 0; e = 1 - ease(q); o.location = at + Vector((d.x * .10 * e, -abs(d.y) * .12 * e - .1 * e, .32 * e)); o.rotation_euler = (-.35 * e, 0, 0)
        i = min(n - 1, max(0, int(t) - 7)); at = next((self.bo[j][1] for j in range(i, -1, -1) if abs(self.bo[j][1].x + .05) < .45), self.bo[i][1]); show(tree(self.mal) + [self.tap], 0 < bo < 1 and g.get('tool', 0) > 0); self.tap.location = at + Vector((0, -.16, .016)); self.mal.location = at + Vector((0, -.26 - .10 * abs(math.sin(g.get('tool', 0) * 9)), .05))
        wd = g.get('wedge', 0); m = len(self.wed); [setattr(q, 'hide_render', not (bo > 0 and wd > 0 and q.location.y > Y1 - (Y1 - Y0) * 1.05 * bo and g.get('skirt', 0) <= .02)) for q in self.wed]
        self.shk.default_value = 2.6 * on


BASE = dict(plas=1, paint=1, lid=1, spot=1, alu=1)
STEPS = [('clean', .8), ('level', .8), ('under', .7), ('boards', 1.8), ('skirt', .4), ('furn', .7)]
def upto(n): return {m: 1 for names, _ in STEPS[:n] for m in names.split('+')}
DONE = upto(6)


def s_hook(s, u, n):
    p = u / n * 7.0; T = sum(d for _, d in STEPS)
    if p < T: phases(s, p, BASE, STEPS)
    else: q = inout((p - T - .1) / .7); s.put(**BASE, **DONE, on=q, night=.9 * q)
    s.pan(u, n, (.15, -2.35, 1.75), (.05, -2.25, 1.65), (0, 1.3, .60), (0, 1.4, .70), 21)

def s_clean(s, u, n): s.put(**BASE, clean=min(.99, .04 + u / (n * 1.05))); s.pan(u, n, (-.9, -1.6, 1.1), (-.6, -2.0, 1.2), (.3, 1.2, .1), (.2, .9, .1), 22, (0, .5, 0), 5)
def s_level(s, u, n): s.put(**BASE, clean=1, level=min(.94, .06 + .95 * u / n)); s.pan(u, n, (1.2, -1.5, .75), (1.0, -2.1, .95), (-.3, 1.3, .1), (-.2, .8, .1), 22, (0, .6, 0), 5)
def s_under(s, u, n): s.put(**BASE, **upto(2), under=min(1, .03 + u / (n - .4))); s.pan(u, n, (-1.0, -1.9, 1.35), (-.6, -2.2, 1.4), (.3, .9, .1), (.2, .8, .15), 21)
def s_first(s, u, n): s.put(**BASE, **upto(3), boards=.10 + .16 * u / n, tool=u + .01, wedge=1); s.pan(u, n, (-.65, .30, .85), (-.05, .35, .80), (-.1, 2.0, .0), (.1, 1.95, .0), 23, (0, 2.0, .05), 4)
def s_herr(s, u, n): s.put(**BASE, **upto(3), boards=.07 + .93 * min(1, u / (n - .3)), wedge=1); s.pan(u, n, (.7, -1.4, 1.0), (.2, -2.3, 1.35), (-.2, 1.6, .15), (0, 1.0, .2), 21)
def s_gap(s, u, n): s.put(**BASE, **upto(4), wedge=1, skirt=min(1, max(0, (u - n * .52) / (n * .36)))); s.pan(u, n, (-1.15, .75, .42), (-.95, .45, .52), (-1.95, 1.9, .06), (-1.8, 2.0, .10), 30, (-1.9, 1.7, .05), 4)
def s_end(s, u, n): q = inout((u - 1.0) / 1.2); s.put(**BASE, **{**DONE, 'furn': min(1, .05 + u / 1.3)}, on=q, night=.9 * q); s.pan(u, n, (-.55, -1.7, .85), (.10, -2.35, 1.45), (.1, 1.5, .55), (0, 1.5, .75), 21)


SHOTS = {'hook': (3.59, '', s_hook), 'clean': (3.59, '', s_clean), 'level': (4.92, '', s_level), 'under': (3, '', s_under), 'first': (3.42, '', s_first), 'herr': (3.59, '', s_herr), 'gap': (5.42, '', s_gap), 'end': (4.59, '', s_end)}

if __name__ == '__main__': main('parquet', SHOTS, lambda k: Parquet())
