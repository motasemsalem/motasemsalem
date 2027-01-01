"""«ازرعها النهارده»: bare dirt beside the house of villa.py becomes a garden, and one sapling grows into a tree a child can swing under. Usage: see games.py
No irrigation is laid, on purpose: it is the step the film asks for."""
from pool import *
from bath import marble

TX, TY = 3.9, -4.7                              # the tree
STEPS = [('clear', .9), ('soil', .7), ('stone', .8), ('turf', 1.0), ('beds', .8), ('plant', .5), ('grow', 1.8)]
PATH = [(1.55 + .55 * math.sin(i * .62) + i * .10, -7.6 + i * .62) for i in range(10)]


def clear_of(x, y): return min(math.hypot(x - a, y - b) for a, b in PATH) > .36


def leafy(t):
    """The scanned leaves are almost black in this light: lift them to a living green."""
    for m in {s.material for o in tree(t) if o.type == 'MESH' for s in o.material_slots if s.material}:
        b = next((q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'), None); k = b and b.inputs['Base Color'].links
        if not k or not any(w in m.name.lower() for w in ('leav', 'leaf', 'foli', 'branch', 'twig')): print('MAT', m.name); continue
        h = m.node_tree.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value, h.inputs['Saturation'].default_value = 5.0, 1.1; m.node_tree.links.new(k[0].from_socket, h.inputs['Color']); m.node_tree.links.new(h.outputs[0], b.inputs['Base Color'])


def limb(name, pts, r0, r1, m, parent=None, sides=20):
    """A real-looking bough: a smooth path from the tree (offsets from its foot), thick where it leaves the trunk, thin and a little crooked at the tip."""
    P = [Vector((TX + x, TY + y, z)) for x, y, z in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; C = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        C += [.5 * (2 * b + (c - a) * s + (2 * a - 5 * b + 4 * c - d) * s * s + (3 * b - a - 3 * c + d) * s ** 3) for s in (i / 14 for i in range(14))]
    C.append(P[-2]); q = sweep(name, [tuple(p) for p in C], 1, m, sides=sides, parent=parent); n = len(C)
    for i, p in enumerate(C):
        u = i / (n - 1); r = (r0 + (r1 - r0) * u ** .6) * (1 + .07 * math.sin(i * .9) + .05 * math.sin(i * 2.3))
        for j in range(sides):
            v = q.data.vertices[i * sides + j]; w = Vector(C[i]); v.co = w + (v.co - w) * r * (1 + .05 * math.sin(j * 1.9 + i * .35) + .03 * math.sin(j * 3.1 - i * .6))
    return q


class Garden(Pool):
    def steelwork(self): pass
    def shell(self): pass
    def linings(self): pass
    def deck(self): pass
    def water(self): pass

    def stuff_(self):
        r = random.Random(4); self.lawn and show([self.lawn], False); show(self.blades[:2600], False); self.pump = empty('nopump')
        o, x, y = self.pf; self.rough = rough_(x, y, 1.6, 8) * .11 + rough_(x, y, 4, 3) * .05; self.edge = np.clip(np.minimum(np.minimum(x - A0, A1 - x), np.minimum(y - B0, B1 - y)) / .3, 0, 1)
        self.tilth = field('til', (240, 230), A0 + .06, A1 - .06, B0 + .06, B1 - .04, bumpy(speckled('til', '#4a3526', '#3a291d', '#5e4633', 24, .95, .1, .9, .003), 60, 1, .006)); self.tn = rough_(self.tilth[1], self.tilth[2], 5, 4)
        # rubbish that goes first
        rk = bumpy(speckled('rkm', '#a8967c', '#85745d', '#c4b496', 30, .95, .1, .9, .003), 50, 1, .006); st = [ball('rk', .07, (0, 0, -50), rk, None, (1, .8, .6), 14) for _ in range(4)]
        for i, q in enumerate(st):
            for v in q.data.vertices: v.co *= 1 + .9 * noise.noise(v.co * 16 + Vector((i * 7, 0, 0))) + .35 * noise.noise(v.co * 45 + Vector((0, i * 5, 0)))
        self.jk = [copy(r.choice(st), (r.uniform(A0 + .3, A1 - .3), r.uniform(B0 + .3, B1 - .3), .0), (r.random() * 6,) * 3, None, (s := r.uniform(.4, 1.7),) * 3) for _ in range(120)] + [copy(r.choice(self.proto), (r.uniform(A0 + .4, A1 - .4), r.uniform(B0 + .4, B1 - .4), .02), (r.choice((0, 1.57)), 0, r.random() * 6)) for _ in range(26)]
        g0_ = self.base0 + self.rough * self.edge
        for j in self.jk: k = int(np.argmin((x - j.location.x) ** 2 + (y - j.location.y) ** 2)); j.location.z = float(np.ravel(g0_)[k]) + (.006 if j.scale.x != 1 else .022)      # they sit in the dirt
        self.jk.sort(key=lambda o: -o.location.y + r.random())
        # stepping stones
        m = marble('stp2', '#d8cfbf', '#a99c86', .55, 3.0); self.ss = []
        for i, (a, b) in enumerate(PATH):
            n = 9; ph = r.random() * 6; P = [((.27 + .05 * math.sin(k * 2.3 + ph)) * math.cos(2 * math.pi * k / n), (.24 + .04 * math.cos(k * 1.9 + ph)) * math.sin(2 * math.pi * k / n)) for k in range(n)]
            q = mesh('sto', [(x_, y_, z) for z in (-.05, .035) for x_, y_ in P], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)], m, None, False); w = q.modifiers.new('b', 'BEVEL'); w.width, w.segments = .014, 3; q.location = (a, b, .0); self.ss.append((q, Vector((0, 0, .8))))
        # turf: strips unrolled towards the camera, with real blades on them
        lawn = bumpy(boxmap('lawn', 'leafy_grass', 1.4, 1.5, 1, tint='#7fae45'), 40, 1, .03); self.tf = []; w = .62; n = int((6.72 - A0 - .1) / w); self.tw = w; self.tnx = n; k = 22; y0, y1 = B0 + .12, B1 - .06; self.ty = (y0, y1)
        for i in range(n): x0 = A0 + .08 + i * w; self.tf.append([slab('tu', (x0 + .004, y1 - (y1 - y0) * (j + 1) / k, -.045), (x0 + w - .004, y1 - (y1 - y0) * j / k + .002, -.004), lawn, 0) for j in range(k)])
        self.trl = sweep('trl', [(-w / 2 + .01, 0, 0), (w / 2 - .01, 0, 0)], .15, bumpy(speckled('rollm', '#5b4630', '#4a3826', '#6d8a3c', 30, .95, .1, .9, .003), 60, 1, .006), sides=30); tufts = self.blades[0], self.blades[1], self.blades[5], self.blades[9]; self.bd2 = []
        while len(self.bd2) < 5200:
            x_, y_ = r.uniform(A0 + .1, A0 + .06 + n * w), r.uniform(y0, y1)
            if clear_of(x_, y_) and math.hypot(x_ - TX, y_ - TY) > .30: q = copy(r.choice(tufts), (x_, y_, -.006), (0, 0, r.random() * 6)); i = int((x_ - A0 - .08) / w); self.bd2.append((q, max(0, min(n - 1, i)), (y1 - y_) / (y1 - y0)))
        # beds: along the right side and against the house
        self.bs2 = []; a = lambda o, d: self.bs2.append((o, Vector((0, 0, d)))); bx = A0 + .08 + n * w; a(slab('edg', (bx, y0, -.08), (bx + .05, y1, .05), self.white, .006), .5)
        for i in range(13): t = plant(i * 1.7); big(t, (.85, .6, 1.0)[i % 3]); t.location = (bx + .42 + .10 * (i % 2), y0 + .25 + i * .47, -.06); a(t, -.9)
        for i in range(6): t = plant(i * 2.3 + 1); big(t, (.55, .42)[i % 2]); t.location = (3.0 + i * .62, B1 - .28, -.06); a(t, -.7)
        fl = [mat(f'fl{i}', c, .6) for i, c in enumerate(('#d8405a', '#f2b632', '#f4f0ea', '#8a5bb0'))]; g0 = mat('stemg', '#4f7a2f', .7)
        for i in range(70):
            x_ = bx + r.uniform(.10, .75); y_ = r.uniform(y0 + .1, y1 - .1); h = r.uniform(.14, .32); g = empty('flw', None, (x_, y_, -.05)); sweep('s', [(0, 0, 0), (.01, 0, h)], .004, g0, sides=6, parent=g); [ball('p', .016, (.01 + .020 * math.cos(k * 1.257), .020 * math.sin(k * 1.257), h), fl[i % 4], g, (1, 1, .5), 8) for k in range(5)]; ball('c', .011, (.01, 0, h + .006), fl[1] if i % 4 != 1 else fl[2], g, (1, 1, .7), 8); a(g, -.4)
        # the tree, its stake, its watering can
        t = self.tree = asset('jacaranda_tree', (0, 0, 0), 2.1, 1); big(t, 6.9); self.ts = t.scale.copy(); t.location = (TX, TY, -.02); leafy(t); self.stk = sweep('stk', [(TX + .10, TY, -.1), (TX + .10, TY, 1.15)], .014, mat('pole', '#c98f4e', .5), sides=12); self.hole2 = lathe('hol', [(.001, .004), (.34, .004), (.40, .05), (.30, .012)], self.tilth[0].data.materials[0], None, 40); self.hole2.location = (TX, TY, -.02)
        g = self.can = empty('can'); cm = mat('canm', '#c8442f', .3, .2, coat=.5); lathe('cb', [(.001, 0), (.11, 0), (.12, .02), (.115, .22), (.10, .24), (.001, .24)], cm, g, 40); sweep('cs', [(.10, 0, .05), (.22, 0, .16), (.34, 0, .30)], .016, cm, sides=14, parent=g); q = lathe('cr', [(.001, 0), (.045, 0), (.02, -.05), (.001, -.05)], cm, g, 24); q.location = (.355, 0, .315); q.rotation_euler.y = .85; sweep('ch', arc([(-.09, 0, .20), (-.20, 0, .26), (-.16, 0, .08), (-.11, 0, .06)], .05), .009, cm, sides=10, parent=g)
        self.sun2 = light('sw2', 'AREA', (5.3, -8.6, 2.2), (TX - .5, TY - 1.1, .9), 0, 1.6, '#fff0d8'); dm = mat('drop', '#eaf6fb', .05); self.dr2 = [ball('dr', .011, (0, 0, -50), dm, None, (1, 1, 1.8), 8) for _ in range(60)]
        # the swing on its bough
        g = self.swg = empty('swg', None, (TX - .55, TY - 1.35, 2.75)); rp = bumpy(mat('rope', '#c9ae82', .9), 260, .5, .001); wd = pbr('teak', 'red_oak_veneer', .9, value=.9, rough=.55); [sweep('rp', [(s * .24, 0, 0), (s * .24, 0, -2.18)], .010, rp, sides=10, parent=g) for s in (-1, 1)]; slab('sw', (-.32, -.12, -2.21), (.32, .12, -2.17), wd, .010, g); self.bgh = limb('bgh', [(.50, -.92, 1.86), (.40, -1.02, 2.18), (.20, -1.13, 2.48), (-.12, -1.25, 2.67), (-.55, -1.36, 2.77), (-1.0, -1.44, 2.83), (-1.45, -1.60, 2.98), (-1.85, -1.66, 3.22)], .105, .018, bk := bumpy(speckled('bark', '#6a4a33', '#3c2a1e', '#8a6a4c', 34, .95, .1, .9, .02), 45, 1, .012)); [limb('bgt', q, a, .007, bk, self.bgh) for a, q in ((.032, [(-.98, -1.43, 2.83), (-1.18, -1.60, 2.98), (-1.30, -1.82, 3.24)]), (.028, [(-1.30, -1.54, 2.92), (-1.55, -1.42, 2.96), (-1.85, -1.30, 3.06)]), (.030, [(.02, -1.20, 2.61), (-.05, -1.38, 2.86), (-.20, -1.52, 3.16)]))]; self.fu = []
        g = empty('bnc'); [slab('b', (-.75, -.20 + k * .10, .42), (.75, -.12 + k * .10, .455), wd, .006, g) for k in range(5)]; [slab('bl', (s * .6 - .03, -.18, 0), (s * .6 + .03, .26, .42), self.black, .004, g) for s in (-1, 1)]; [slab('bb', (-.75, .27 + .02 * k, .56 + k * .12), (.75, .295 + .02 * k, .64 + k * .12), wd, .006, g) for k in range(3)]; g.location = (2.9, B1 - .75, .0); self.fu.append((g, Vector((0, 0, .8))))
        em = self.gl2 = mat('blb', '#ffdca8', .4); q = em.node_tree.nodes['Principled BSDF']; q.inputs['Emission Color'].default_value = (1, .58, .24, 1); self.glk = q.inputs['Emission Strength']; self.lg, self.bol = [], []
        for a_, b_ in (PATH[1], PATH[4], PATH[7]):
            x_ = a_ + .52; self.bol += [sweep('bo', [(x_, b_, -.05), (x_, b_, .42)], .035, self.black, sides=16), slab('bg', (x_ - .037, b_ - .037, .34), (x_ + .037, b_ + .037, .39), em, .004)]; l = self.lamp((x_, b_, .50), (x_, b_, 0), 0, .1); self.lg.append((l, 9))
        P, Q = Vector((TX, TY, 2.7)), Vector((.9, -1.45, 2.95))
        for i in range(15): t = (i + .5) / 15; p = P.lerp(Q, t) + Vector((0, 0, -.45 * 4 * t * (1 - t) * .5)); ball('sb', .032, p, em, None, (1, 1, 1.2), 14)
        self.str_ = [o for o in bpy.data.objects if o.name.startswith('sb')] + [sweep('swr', [tuple(P.lerp(Q, t / 20) + Vector((0, 0, -.45 * 2 * (t / 20) * (1 - t / 20) + .035))) for t in range(21)], .004, self.black, sides=6)]; l = self.lamp((2.4, -3.2, 2.4), (2.4, -3.4, 0), 0, .8); self.lg.append((l, 40)); l = self.lamp((TX + .4, TY - .6, .2), (TX, TY, 3), 0, .2); self.lg.append((l, 75)); l = self.lamp((TX - .9, TY - 2.4, 2.3), (TX - .5, TY - 1.3, .4), 0, .4); self.lg.append((l, 32))

    def go2(self, u=0, clear=0, soil=0, stone=0, turf=0, beds=0, plant=0, grow=0, pour=0, night=0, led=0, swing=0, wind=1):
        self.state(**KEEP, night=night, led=led, room=led); show(tree(self.stuff) + [o for o, _ in self.stones] + [self.lawn] + self.blades[:2600], False); h = self.front * (1 - self.rim) - .102 * self.rim; lift(self.soil, self.gx, self.gy, np.where(self.hole, -3.5, h))
        o, x, y = self.pf; q = ease(clear); lift(o, x, y, self.base0 + self.rough * self.edge * (1 - q) - .05 * q * self.edge); n = len(self.jk); [setattr(j, 'hide_render', clear * n * 1.02 > i) for i, j in enumerate(self.jk)]
        o, x, y = self.tilth; o.hide_render = soil <= 0; f = smooth(((soil * 1.25) - (B1 - y) / (B1 - B0) + self.tn * .05) / .12); lift(o, x, y, -.17 + .125 * f + self.tn * .012 * f)
        self.fly(self.ss, stone, .3); show(self.bol, stone >= 1); n = self.tnx; t = turf * n
        for i, s in enumerate(self.tf): m = len(s); [setattr(p, 'hide_render', not (t - i) * m > j) for j, p in enumerate(s)]
        for p, i, v in self.bd2: p.hide_render = not (t - i) > v + .02; p.scale = (1, 1, 1 + .25 * grow)
        show([self.trl], 0 < turf < 1); i = min(n - 1, int(t)); v = t - i; self.trl.location = (A0 + .08 + (i + .5) * self.tw, self.ty[1] - (self.ty[1] - self.ty[0]) * v, .10 - .06 * v); self.trl.rotation_euler.x = v * 22
        self.fly(self.bs2, beds, .3); s = .13 * ease(min(1, plant * 1.6)) + .87 * inout(grow); show(tree(self.tree) + [self.hole2], plant > 0); self.tree.scale = self.ts * max(.001, s) * 1; self.tree.rotation_euler.y = .010 * math.sin(u * 1.7) * wind; show([self.stk], plant > .5 and grow < .45); show([self.hole2], plant > 0 and grow < .5)
        show(tree(self.can) + self.dr2, pour > 0); self.can.location = (TX - .78, TY - .46, .86); self.can.rotation_euler = (0, .62 + .03 * math.sin(u * 3), .12)
        for i, d in enumerate(self.dr2): k = (u * 1.5 + i * .618) % 1; d.location = (TX - .32 + .03 * math.sin(i * 2.1) + k * .16, TY - .40 + .03 * math.cos(i * 1.7) + k * .10, .84 - .86 * k * k) if pour > 0 else (0, 0, -50)
        show(tree(self.swg) + tree(self.bgh), grow >= .97); self.swg.rotation_euler = (.30 * swing * math.sin(u * 2.4), 0, .15); self.fly(self.fu, min(1, max(0, grow * 1.6 - .6)), .3); show(self.str_, grow >= .97)
        self.glk.default_value = 18 * led; self.sun2.data.energy = 170 * (1 - night) * (grow >= .97)
        for l, e in self.lg: l.data.energy = e * led


def upt(name): i = [a for a, _ in STEPS].index(name); return {a: 1 for a, _ in STEPS[:i + 1]}


def s_hook(s, u, n):
    p = u / n * 7.6; k, t = {}, .15
    for a, d in STEPS: k[a] = min(1, max(0, (p - t) / d)); t += d
    q = inout((p - t - .05) / .6); s.go2(u, **k, night=q, led=q, swing=k['grow'] >= .97); s.shoot(u, n, (5.2, -10.7, 1.9), (4.8, -10.9, 1.8), (3.1, -3.4, 1.55), (3.0, -3.2, 1.75), 21)
def s_clear(s, u, n): v = u / n; s.go2(u, clear=min(1, .05 + v / .58), soil=min(1, max(0, (v - .5) / .46))); s.shoot(u, n, (5.9, -9.9, 2.0), (5.2, -9.7, 2.3), (2.9, -3.9, .3), (3.0, -4.2, .2), 23, (3.5, -5, 0), 8)
def s_stone(s, u, n): s.go2(u, clear=1, soil=1, stone=min(1, .08 + u / (n - .5))); s.shoot(u, n, (2.9, -9.3, 1.15), (2.5, -9.0, 1.4), (1.9, -4.6, .1), (1.95, -4.4, .1), 23, (1.9, -5.5, 0), 6)
def s_turf(s, u, n): s.go2(u, **upt('stone'), turf=min(1, .10 + .9 * u / (n - .3))); s.shoot(u, n, (4.9, -9.2, 1.05), (5.5, -9.6, 1.6), (2.4, -4.4, .1), (3.0, -4.2, .2), 23, (3.2, -5.6, 0), 6)
def s_plant(s, u, n): s.go2(u, **upt('beds'), plant=min(1, .15 + u / 1.0), pour=u > 1.2); s.shoot(u, n, (3.0, -7.0, .85), (3.4, -7.3, .95), (TX - .1, TY, .50), (TX, TY, .55), 26, (TX, TY, .5), 5)
def s_grow(s, u, n):
    v = min(1, u / (n - .35)); d = .5 + .5 * math.cos(v * 6 * math.pi); s.go2(u, **upt('plant'), grow=v, night=.28 * (1 - d) * (v < 1), wind=3); s.shoot(u, n, (4.9, -8.6, .75), (5.3, -10.6, 1.25), (3.7, TY, .9), (3.4, -4.2, 1.9), 23, (TX, TY, 1), 8)
def s_swing(s, u, n): s.go2(u, **upt('grow'), swing=1); s.shoot(u, n, (4.7, -9.0, .95), (4.2, -9.2, 1.0), (3.42, -5.8, 1.15), (3.36, -5.6, 1.3), 26, (TX - .55, TY - 1.35, .8), 6)
def s_end(s, u, n): q = inout((u - .2) / 1.5); s.go2(u, **upt('grow'), swing=.8, night=q, led=inout((u - .8) / .8)); s.shoot(u, n, (4.6, -9.0, 1.35), (5.0, -10.9, 1.8), (3.3, -3.8, 1.75), (3.1, -3.2, 2.05), 21)


SHOTS = {'hook': (4.42, '', s_hook), 'clear': (3.42, '', s_clear), 'stone': (3.5, '', s_stone), 'turf': (3, '', s_turf), 'plant': (3.25, '', s_plant), 'grow': (4.59, '', s_grow), 'swing': (3.25, '', s_swing), 'end': (5, '', s_end)}

if __name__ == '__main__': main('garden', SHOTS, lambda k: Garden())
