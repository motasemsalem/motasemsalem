"""«شايلك من زمان، ومحدّش شافه من جوه»: the column in the living room, and how it was made. Usage: see games.py
The cage leans straight on the boards with nothing between, on purpose: the spacers are what the film asks for."""
from interior import *

C, K, H = .20, .172, 3.0                         # half the column; the cage's half; height to the slab
S = .14                                           # stirrup spacing


def cage(m, wire, h, z0=0):
    """Eight ribbed bars and their closed stirrups with hooks turned into the core."""
    bar = sweep('cb', [(0, 0, 0), (0, 0, h)], .0085, m, True, 10); k = K + .010
    hoop = sweep('hp', arc([(k - .055, -k + .062, .004), (k - .012, -k + .012, .004), (k, -k, 0), (k, k, 0), (-k, k, 0), (-k, -k, 0), (k, -k, 0), (k - .02, -k + .05, .009), (k - .062, -k + .062, .009)], .016), .0048, m, sides=8); bar.location = hoop.location = (0, 0, -50)
    b = [copy(bar, (x * K, y * K, z0)) for x in (-1, 0, 1) for y in (-1, 0, 1) if x or y]; hs = [copy(hoop, (0, 0, z0 + .06 + i * S), (0, 0, (i % 4) * math.pi / 2)) for i in range(int((h - .08) / S))]; return b, hs


# ---------- the room it stands in -------------------------------------------------------------
class Home(Inside):
    def __init__(self): super().__init__(2.1, -2.6, 3.2, H, (-1.15, 1.15, .75, 2.25), (), paint=('#dcc7ae', '#d3bda3', '#e4d1ba'), rubble=0)

    def build(self):
        self.oak = pbr('oakv', 'oak_veneer_01', .8, value=1.1, rough=.5); self.tiles(marble('flr', '#d9cdbb', '#a2937c', .2, 1.7), .8); self.lid(H - .12, ((-1.5, -1.2), (1.5, -1.2), (-1.5, .8), (1.5, .8), (-1.5, 2.6), (1.5, 2.6)), 8); self.window(2, 'win', '#1d2023'); self.col(); self.live()

    def col(self):
        """Paint, then concrete, wiped away from the floor up; the cage stays."""
        self.at = Vector((.28, .85, 0)); x, y, _ = self.at; pa = bumpy(speckled('cp', '#efe6d8', '#e9dfcf', '#f4ede1', 2, .8, 0, .5, .002), 240, .3, .0008); q1, self.k['cpaint'] = coating('cpaint', 2, H + .3, -.1, pa, None, 4, wet=None); q2, self.k['cconc'] = coating('cconc', 2, H + .3, -.1, self.conc, None, 3, wet=None)
        self.shell = [slab('c1', (x - C - .022, y - C - .022, 0), (x + C + .022, y + C + .022, H), q1, .008)]; self.core = [slab('c2', (x - C, y - C, 0), (x + C, y + C, H), q2, .006)]; b, h = cage(self.steel, self.wire, H, .0); self.cg = b + h
        for o in self.cg: o.location.x += x; o.location.y += y
        self.gl = [light('gl', 'POINT', (x, y, z), (x, y, 0), 0, .05, '#ff9a4a') for z in (.5, 1.3, 2.1)]; w = self.wht = mat('wh', '#f3efe7', .4); self.sk = getattr(self, 'sk', {}); self.base = [slab('sk', (x - C - .036, y - C - .036, F), (x + C + .036, y + C + .036, F + .09), w, .004)]

    def live(self):
        A = lambda o, h=1.0: self.add('live', o, (0, 0, h)); x, y, _ = self.at; A(R.cushion((2.5, 1.9, .02), (-.75, .55, .052), bumpy(mat('rug', '#d8c6a8', .97), 220, 1, .004), None, 0, .009)); so = R.sofa(); so.location, so.rotation_euler = (-1.52, .75, .045), (0, 0, math.pi / 2); A(so); A(asset('coffee_table_round_01', (-.48, .65, .06), .4, .68)); A(asset('mid_century_lounge_chair', (1.35, 1.95, .045), -.5, .95))
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.45); t.location = (-1.65, 2.72, .36); A(t); A(slab('pt', (-1.82, 2.55, .045), (-1.48, 2.89, .42), mat('potw', '#e8e2d6', .6), .02))
        g = empty('lp', None, (1.62, 1.15, 0)); lathe('b', [(.001, F), (.15, F), (.15, F + .02), (.012, F + .03), (.012, 1.5), (.001, 1.5)], self.black, g, 40); m = mat('shade', '#f7e6c8', .9); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .62, .3, 1); self.shk = b.inputs['Emission Strength']; lathe('s', [(.19, 1.42), (.15, 1.72), (.147, 1.72), (.186, 1.42)], m, g, 60); A(g); l = self.lamp((1.62, 1.15, 1.6), (0, .5, 0), 0, .1); l.data.spread = math.pi; self.lit.append((l, 12))
        cu = bumpy(mat('cur', '#efe6d4', .95), 260, .5, .001)
        for a, b_ in ((-1.62, -1.08), (1.08, 1.62)): n = 60; o = mesh('cu', [(a + (b_ - a) * i / n, 3.08 + .026 * math.sin(i * .9), z) for z in (F + .01, H - .13) for i in range(n + 1)], [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)], cu, None, False); o.data.polygons.foreach_set('use_smooth', [True] * n); A(o)
        self.fr = []; wd = self.oak      # the family's pictures, hung on the column itself
        for z, w, h, c in ((1.62, .15, .19, '#7c97a3'), (1.36, .19, .14, '#c99a6a')):
            g = empty('fr', None, (x, y - C - .022, z)); slab('f', (-w / 2 - .014, -.016, -h / 2 - .014), (w / 2 + .014, 0, h / 2 + .014), wd, .002, g); slab('p', (-w / 2, -.0175, -h / 2), (w / 2, -.016, h / 2), mat('fp', '#f4efe4', .8), 0, g); k = .75; slab('i', (-w / 2 * k, -.0182, -h / 2 * k), (w / 2 * k, -.0175, h / 2 * k), mat('fi' + c, c, .8), 0, g)
            for i, (dx, r, cc) in enumerate(((-.030, .013, '#5a3d2b'), (.012, .012, '#2f2a28'), (.040, .008, '#6b4a33'))): q = lathe('hd', [(.001, 0), (r, 0), (r, .0006), (.001, .0006)], mat('hd' + cc, cc, .8), g, 24); q.rotation_euler.x = math.pi / 2; q.location = (dx, -.0182, -.005 - .012 * i); slab('bd', (dx - r * 1.3, -.0190, -h / 2 * k), (dx + r * 1.3, -.0182, -.012 - .012 * i - r), mat(f'bd{i}', ('#e8e0d2', '#a3473a', '#e0b04a')[i], .8), 0, g)
            self.fr += tree(g)

    def extra(self, on, night, g):
        p, c = g.get('skin', 1), g.get('core', 1); self.k['cpaint'].default_value = p; self.k['cconc'].default_value = c; show(self.shell, p > 0); show(self.core, c > 0); show(self.cg, c < 1); show(self.base, p >= 1); show(self.fr, p >= 1); self.shk.default_value = .1 + 5 * on
        for l in self.gl: l.data.energy = 16 * (1 - c)


# ---------- the site it was made on -----------------------------------------------------------
GX, GY = (-3.4, 0, 3.4), (0, 3.4)


class Site(Plot):
    def __init__(self):
        super().__init__(yard=False); r = random.Random(4); c = self.conc; self.land(0); rough = bumpy(boxmap('screed', 'concrete_floor_02', 1.6, 1.45, .3), 45, .6, .006); slab('fl', (-4.2, -1.5, -.25), (4.2, 4.2, 0), rough, .01); self.others = []; pro = cage(self.steel, self.wire, .9)
        for x in GX:
            for y in GY:
                if x or y: self.others.append(slab('oc', (x - C, y - C, 0), (x + C, y + C, H), c, .008)); [copy(o, (x + o.location.x, y + o.location.y, H - .06 + o.location.z)) for o in pro[0] + pro[1][:5]]
        self.top = [o for o in bpy.data.objects if o.parent is None and o.location.z > H - .2 and o.name.startswith(('cb', 'hp'))]
        slab('kick', (-C - .05, -C - .05, 0), (C + .05, C + .05, .03), self.mortar, .006); st = [copy(o, (o.location.x * .90, o.location.y * .90, 0)) for o in pro[0]]; self.starter = st
        self.bars, self.hoops = cage(self.steel, self.wire, H + .55, .03); ti = tie(self.wire); ti.location = (0, 0, -50); self.ties = []
        for i, h in enumerate(self.hoops):
            for x, y in ((-1, -1), (1, -1), (0, -1), (-1, 0)):
                if (i + x) % 2 == 0: q = copy(ti, (x * K, y * K, h.location.z), (r.random() * 3, r.random() * 3, r.random() * 6)); self.ties.append((i, q))
        self.shutter(); self.pourset(); self.after(); self.tower(); self.lamp1 = light('sf', 'AREA', (-3, -4, 3.2), (0, 0, 1.4), 90, 3, '#ffeeda')

    def shutter(self):
        """Four boards with their battens, and steel clamps."""
        t = .02; e = C + .001; self.pan = []
        for i, (dx, dy) in enumerate(((0, 1), (1, 0), (-1, 0), (0, -1))):
            g = empty('pn'); w = e + (t if dy else 0)
            if dy: y0, y1 = sorted((dy * e, dy * (e + t))); slab('p', (-w, y0, .03), (w, y1, H - .02), self.ply, .002, g); [slab('b', (x - .024, *sorted((dy * (e + t), dy * (e + t + .06)))[:1], .06), (x + .024, sorted((dy * (e + t), dy * (e + t + .06)))[1], H - .04), self.timber, .004, g) for x in (-.18, 0, .18)]
            else: x0, x1 = sorted((dx * e, dx * (e + t))); slab('p', (x0, -w, .03), (x1, w, H - .02), self.ply, .002, g); [slab('b', (sorted((dx * (e + t), dx * (e + t + .06)))[0], y - .024, .06), (sorted((dx * (e + t), dx * (e + t + .06)))[1], y + .024, H - .04), self.timber, .004, g) for y in (-.18, 0, .18)]
            self.pan.append((g, Vector((dx, dy, 0))))
        self.clamp = []; q = e + t + .062
        for z in (.35, .85, 1.4, 2.0, 2.65):
            g = empty('cl', None, (0, 0, z)); 
            for s in (-1, 1): slab('c', (-q - .13, min(s * q, s * (q + .045)), -.03), (q + .13, max(s * q, s * (q + .045)), .03), self.prop, .003, g); slab('c', (min(s * q, s * (q + .045)), -q - .13, .035), (max(s * q, s * (q + .045)), q + .13, .095), self.prop, .003, g); [sweep('rd', [(s2 * (q + .09), -q - .10, 0), (s2 * (q + .09), q + .10, 0)], .008, self.galv, sides=10, parent=g) for s2 in (-1, 1)]
            self.clamp.append(g)
        self.shore = []
        for dx, dy in ((-1, 0), (1, 0), (0, 1)): g = empty('sh'); sweep('s', [(dx * 1.5, dy * 1.5, .03), (dx * (q + .06), dy * (q + .06), 2.1)], .026, self.prop, sides=14, parent=g); sweep('s', [(dx * 1.05, dy * 1.05, .75), (dx * (q + .06), dy * (q + .06), 2.1)], .020, self.galv, sides=14, parent=g); slab('sp', (dx * 1.5 - .07, dy * 1.5 - .07, 0), (dx * 1.5 + .07, dy * 1.5 + .07, .02), self.prop, .002, g); self.shore.append(g)

    def pourset(self):
        self.con = slab('cc', (-C, -C, .03), (C, C, 1.03), self.wetc, 0); self.con.location.z = 0; bpy.context.view_layer.update(); self.wet, self.wx, self.wy = field('wt', (70, 70), -C, C, -C, C, self.wetc); self.wr = rough_(self.wx, self.wy, 10, 3, 5)
        self.vib = empty('vb'); sweep('h', arc([(0, 0, .30), (0, 0, 2.2), (.10, -.12, 2.75), (.55, -.50, 3.15), (1.2, -.9, 2.9)], .2, 8), .017, mat('rub', '#17181a', .5), sides=16, parent=self.vib); lathe('t', [(.001, 0), (.016, .012), (.021, .04), (.021, .30), (.015, .33), (.001, .33)], self.galv, self.vib, 28)

    def after(self):
        c = bumpy(boxmap('newc', 'concrete_wall_005', 1.4, 1.9, .2), 60, .2); self.hard = [slab('hc', (-C, -C, .03), (C, C, H), c, .006)]; bl = pbr('jute', 'poly_wool_herringbone', .25, '#c9a877', value=1.3); q, self.jk = coating('jutek', 2, H + .2, -.1, bumpy(bl, 90, 1, .010), None, 3, wet=None); self.jute = [slab('jt', (-C - .012, -C - .012, .05), (C + .012, C + .012, H + .008), q, .02)] + [sweep('rp', arc([(-C - .018, -C - .018, z), (C + .018, -C - .018, z + .01), (C + .018, C + .018, z), (-C - .018, C + .018, z - .01), (-C - .018, -C - .018, z)], .03), .005, mat('rope', '#a88a5c', .9), sides=8) for z in (.5, 1.2, 1.9, 2.6)]
        self.pip = sweep('ho', arc([(-1.7, -.9, 0), (-1.55, -.9, 1.3), (-1.0, -.55, 2.35), (-.62, -.40, 2.62)], .25, 9), .015, mat('gh', '#2f7a4a', .4, coat=.4), sides=16); w = mat('wat', '#dfeef5', .05); b = w.node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .55; r = random.Random(1); self.dr = [(ball('dp', r.uniform(.004, .009), (0, 0, -50), w, None, (1, 1, 1.8), 10), r.random(), r.random(), r.uniform(-.14, .14), r.uniform(-.25, .18)) for _ in range(150)]; self.puddle = lathe('pu', [(.001, .001), (.55, .001), (.56, .0005)], mat('pud', '#4a4640', .05), None, 70); b = bpy.data.materials['pud'].node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .5; [setattr(v, 'co', Vector((v.co.x * (1 + .35 * noise.noise(v.co * 3)), v.co.y * (1 + .35 * noise.noise(v.co * 3 + Vector((4, 0, 0)))), v.co.z))) for v in self.puddle.data.vertices]

    def tower(self):
        self.fl = []; c = self.conc; dk = mat('drk', '#23262a', .4)
        for k in range(4):
            z = H + k * 3.15; g = empty('lv', None, (0, 0, z)); slab('s', (-3.75, -.45, 0), (3.75, 3.85, .18), c, .01, g)
            if k < 3:
                for x in GX:
                    for y in GY: slab('c', (x - C, y - C, .18), (x + C, y + C, 3.15), c, .006, g)
                for x0, x1 in ((-3.2, -.2), (.2, 3.2)): slab('w', (x0, -.10, .18), (x1, .10, 1.05), boxmap('bw', 'red_brick_03', 1.2, 1.0), .004, g); slab('w', (x0, -.10, 2.55), (x1, .10, 3.15), boxmap('bw', 'red_brick_03', 1.2, 1.0), .004, g); [slab('w', (a, -.10, 1.05), (b, .10, 2.55), boxmap('bw', 'red_brick_03', 1.2, 1.0), .004, g) for a, b in ((x0, x0 + .7), (x1 - .7, x1))]
            else: slab('pr', (-3.75, -.45, .18), (3.75, -.33, 1.0), c, .006, g)
            self.fl.append(g)
        g = empty('lw')
        for x0, x1 in ((-3.2, -.2), (.2, 3.2)): slab('w', (x0, .0, 0), (x1, .16, 1.0), boxmap('bw', 'red_brick_03', 1.2, 1.0), .004, g)
        self.low = tree(g)

    def put(self, bars=0, hoops=0, form=0, clamp=0, pour=0, strip=0, jute=0, rise=0, cut=False, u=0):
        n = len(self.bars)
        for i, o in enumerate(self.bars): t = min(1, max(0, bars * 1.5 - .5 * i / n)); o.hide_render = t <= 0 or pour >= 1; o.location.z = .03 + 2.6 * (1 - ease(t))
        n = len(self.hoops)
        for i, o in enumerate(self.hoops): t = min(1, max(0, (hoops * 1.25 - i / n) / .25)); z = .09 + i * S; o.hide_render = t <= 0 or pour >= 1; o.location.z = z + (H + .8 - z) * (1 - ease(t))
        for i, q in self.ties: q.hide_render = hoops * 1.25 - i / n < .28 or pour >= 1
        for i, (g, d) in enumerate(self.pan): t = min(1, max(0, form * 1.6 - .6 * i / 3)); on = t > 0 and strip < 1 and not (cut and i == 3); show(tree(g), on); g.location = d * (1.1 * (1 - ease(t)) + 1.3 * inout(min(1, max(0, strip * 1.5 - .5 * i / 3)))) ; g.rotation_euler = (0, 0, 0)
        for i, g in enumerate(self.clamp): t = min(1, max(0, clamp * 1.6 - .6 * i / 4)); show(tree(g), t > 0 and strip <= 0 and not (cut and i in (1, 2, 3))); g.scale = (1 + .5 * (1 - ease(t)),) * 2 + (1,)
        for i, g in enumerate(self.shore): show(tree(g), clamp >= .6 and strip <= 0)
        p = pour < 1 and pour > 0; h = .05 + (H - .10) * pour; self.con.hide_render = self.wet.hide_render = not p; self.con.scale.z = max(.01, h - .02); self.con.location.z = .03 * (1 - self.con.scale.z); a = np.exp(-((self.wx - .02) ** 2 + (self.wy + .02) ** 2) / .008); lift(self.wet, self.wx, self.wy, h + .012 + self.wr * .012 + .035 * a)
        if p: self.stream(.02, -.02, h + .02, u, 1, top=H + .30)
        elif hasattr(self, 'jet'): show([self.jet, self.hose, *self.bits], False)
        show(tree(self.vib), p); self.vib.location = (-.09, .05, max(.05, h - .28 + .10 * math.sin(u * 2.2))); show(self.hard, pour >= 1); self.jk.default_value = jute; show(self.jute[:1], jute > 0); seq(self.jute[1:], max(0, jute * 2 - 1)); w = jute > .75; show([self.pip, self.puddle], w); self.puddle.scale = (min(1, max(.01, (jute - .75) * 4 + (u * .1))),) * 2 + (1,)
        for o, ph, xx, dx, dz in self.dr: t = (u * 1.5 + ph) % 1; o.hide_render = not w; o.location = (-.60 + .42 * t + dx * t, -.39 + .17 * t + dx * t, 2.62 + dz * t - .5 * t * t) if t < .6 else (-C - .02 + 2 * C * xx, -C - .018, 2.9 * (1 - ((u * .35 + xx * 7.3 + ph) % 1)))
        for i, g in enumerate(self.fl): t = min(1, max(0, rise * 4.6 - i)); show(tree(g), t > 0); g.location.z = H + i * 3.15 + 1.6 * (1 - ease(t))
        show(self.low, rise > 0); show(self.top + self.starter, rise <= 0 or True)


def s_hook(s, u, n):
    a, b = inout((u - .7) / 1.0), inout((u - 1.2) / 1.2); s.put(plas=1, paint=1, tile=1, lid=1, win=1, live=1, spot=1, on=.0 + .8 * b, night=.55 * b, skin=1 - a, core=1 - b); s.pan(u, n, (.75, -2.7, 1.45), (.42, -1.35, 1.40), (.15, 1.2, 1.35), (.26, .85, 1.42), 22, (.28, .85, 1.4), 6)
def s_bars(s, u, n): s.put(bars=min(1, .05 + u / (n * .75)), u=u); k = inout(u / n); s.look(mixv((-1.5, -3.2, 1.1), (-1.1, -3.0, 1.5), k) + s.hand(u, .008), mixv((0, 0, 1.25), (0, 0, 1.6), k), 24, (0, 0, 1.4), 7)
def s_ties(s, u, n): s.put(bars=1, hoops=min(1, .1 + u / (n * .85)), u=u); k = inout(u / n); s.look(mixv((-.75, -1.35, 1.05), (-.60, -1.20, 1.45), k) + s.hand(u, .005), mixv((0, 0, .85), (0, 0, 1.30), k), 27, (0, -.15, 1.1), 5)
def s_form(s, u, n): v = u / n; s.put(bars=1, hoops=1, form=min(1, .05 + v / .45), clamp=min(1, max(0, (v - .45) / .4)), u=u); k = inout(v); s.look(mixv((-1.7, -2.6, 1.9), (-.62, -.85, 4.25), k) + s.hand(u, .008), mixv((0, 0, 1.5), (0, 0, 2.95), k), 25, (0, 0, 2.6), 7)
def s_pour(s, u, n): v = u / n; s.put(bars=1, hoops=1, form=1, clamp=1, pour=.12 + .62 * v, cut=True, u=u); k = inout(v); s.look(mixv((-.95, -2.1, 1.15), (-.75, -2.0, 1.85), k) + s.hand(u, .006), mixv((0, 0, .95), (0, 0, 1.75), k), 25, (0, -.2, 1.3), 6)
def s_cure(s, u, n): v = u / n; s.put(bars=1, hoops=1, form=1, clamp=1, pour=1, strip=min(1, max(.001, v / .34)), jute=min(1, max(0, (v - .34) / .36)), u=u); k = inout(v); s.look(mixv((-1.4, -3.3, 1.35), (-.95, -2.7, 1.75), k) + s.hand(u, .008), mixv((0, 0, 1.45), (-.05, 0, 1.75), k), 24, (0, 0, 1.6), 7)
def s_rise(s, u, n): v = u / n; s.put(pour=1, strip=1, rise=min(1, .06 + v / .8), u=u); k = inout(min(1, v / .9)); s.look(mixv((-1.9, -4.2, 1.2), (-4.6, -14.5, 2.0), k) + s.hand(u, .01), mixv((0, 0, 2.0), (0, 1.0, 6.4), k), 22, (0, 0, 3), 11)
def s_end(s, u, n): s.put(plas=1, paint=1, tile=1, lid=1, win=1, live=1, spot=1, on=1, night=.62); s.pan(u, n, (.05, -.75, 1.45), (.30, -2.4, 1.45), (.28, .85, 1.50), (.12, 1.0, 1.30), 24, (.28, .85, 1.45), 6)


SHOTS = {'hook': (4.42, 'in', s_hook), 'bars': (3.5, 'out', s_bars), 'ties': (3.17, 'out', s_ties), 'form': (4, 'out', s_form), 'pour': (3.75, 'out', s_pour), 'cure': (4.09, 'out', s_cure), 'rise': (4.09, 'out', s_rise), 'end': (4.67, 'in', s_end)}

if __name__ == '__main__': main('column', SHOTS, lambda k: Home() if k == 'in' else Site())
