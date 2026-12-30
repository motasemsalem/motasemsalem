"""«صح ولا غلط؟»: three claims tried out on a test bench: concrete with no steel in it, water climbing a brick wall, tiles laid with no joints. Usage: see games.py"""
from games import *
from mistakes import thin

Z = .88                       # bench top
SPAN, SUP, BH_ = .50, .24, .13   # half the clear span, the blocks' height, the beam's depth
BZ = Z + SUP
GOAL = 1.02


def soak(m):
    """Lets a material go dark and wet below a ragged line; returns the socket holding the line's height."""
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(q for q in n if q.type == 'BSDF_PRINCIPLED')
    geo, sep, ns, k = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValue')
    l.new(geo.outputs['Position'], sep.inputs[0]); l.new(geo.outputs['Position'], ns.inputs['Vector']); ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = 7, 6
    def op(kind, a, b_, clamp=False):
        q = n.new('ShaderNodeMath'); q.operation, q.use_clamp = kind, clamp
        for i, v in enumerate((a, b_)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: l.new(v, q.inputs[i])
        return q.outputs[0]
    f = op('MULTIPLY', op('SUBTRACT', op('ADD', k.outputs[0], op('MULTIPLY', op('SUBTRACT', ns.outputs[0], .5), .16)), sep.outputs[2]), 45, True)
    c = b.inputs['Base Color']; src = c.links[0].from_socket if c.links else None
    mx = n.new('ShaderNodeMix'); mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'; l.new(f, mx.inputs[0]); mx.inputs[7].default_value = (.17, .24, .46, 1)
    if src: l.new(src, mx.inputs[6])
    else: mx.inputs[6].default_value = c.default_value
    l.new(mx.outputs[2], c)
    r = n.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .9, .28; l.new(f, r.inputs[0]); l.new(r.outputs[0], b.inputs['Roughness'])
    return k.outputs[0]


class Lab:
    def __init__(self, kind):
        self.kind = kind
        sky('carpentry_shop_02', 140); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .55
        self.concrete = speckled('testc', '#a9a69f', '#8f8c86', '#c2bfb8', 26, .9, .05, .5)
        self.steel, self.iron = mat('steelg', '#8d949a', .35, 1), bumpy(mat('iron', '#22262b', .5, .6), 60, .25, .001)
        self.world(); getattr(self, kind.split('_')[0])(kind.endswith('ok'))

    def world(self):
        slab('floor', (-4, -4, -.1), (4, 1.6, 0), pbr('lf', 'concrete_floor_worn_001', 2.2, value=1.3))
        slab('wall', (-4, 1.25, 0), (4, 1.45, 3.4), pbr('lw', 'white_plaster_rough_01', 2.0, tint='#b4c6d2'))
        slab('dado', (-4, 1.235, 0), (4, 1.252, 1.02), mat('dado', '#0f3a6b', .55)); slab('dadol', (-4, 1.225, 1.02), (4, 1.252, 1.05), mat('dadol', '#e9e4da', .5))
        wood = pbr('benchw', 'wood_table_001', 1.3, rough=.5, value=1.15)
        for i in range(5): slab('top', (-1.25, -.46 + i * .185, Z - .055), (1.25, -.46 + i * .185 + .182, Z), wood, .004)
        for x in (-1.12, 1.12):
            for y in (-.38, .38): slab('leg', (x - .03, y - .03, 0), (x + .03, y + .03, Z - .055), self.iron, .003)
            slab('rail', (x - .02, -.38, .22), (x + .02, .38, .26), self.iron, .002)
        slab('shelfb', (-1.12, -.36, .26), (1.12, .36, .285), wood, .003)
        for x, t in ((-.75, .1), (-.32, -.2)): asset('cement_bag', (x, .0, .285), t, .8)
        asset('plastic_crate_01', (.45, 0, .285), .1, .8); asset('wooden_bucket_01', (.93, -.05, .285), .4, .75)
        # the wall behind: planks on brackets with stock on them, and a clock
        for z in (1.62, 2.12):
            slab('pl', (.42, .97, z), (2.4, 1.235, z + .03), wood, .003)
            for x in (.60, 1.5): slab('br', (x, 1.0, z - .14), (x + .02, 1.235, z), self.iron, .001)
        asset('plastic_crate_01', (.92, 1.09, 1.65), .05, .62); asset('wooden_bucket_02', (.62, 1.10, 2.15), 0, .55); asset('lubricant_spray', (.55, 1.08, 1.65), .4, 1); asset('plastic_crate_01', (1.05, 1.09, 2.15), -.04, .62)
        asset('steel_frame_shelves_01', (-1.62, .98, 0), 0, .1); asset('ladder_sectioned_01', (-.95, 1.13, 0), .1, .9)
        g = self.clock = empty('clock', None, (-.30, 1.21, 2.06)); g.rotation_euler = (math.pi / 2, 0, 0)
        lathe('cr', [(.001, -.02), (.185, -.02), (.19, .0), (.185, .022), (.168, .022), (.165, .004), (.001, .004)], mat('crim', '#14181d', .3, coat=.6), g, 72)
        lathe('cf', [(.001, .005), (.164, .005)], mat('cface', '#f7f4ec', .5), g, 72)
        for i in range(12): a = i * math.pi / 6; q = slab('tk', (-.004, .128, .006), (.004, .152, .009), mat('cm', '#14181d', .5), .0005, g); L = q.location.copy(); q.location = (L.x * math.cos(a) - L.y * math.sin(a), L.x * math.sin(a) + L.y * math.cos(a), L.z); q.rotation_euler.z = a
        self.hands = []
        for L, w, c in ((.085, .007, '#14181d'), (.125, .005, '#d5202b')): h = empty('h', g, (0, 0, .012)); slab('hh', (-w, -.02, 0), (w, L, .004), mat('hand' + c, c, .4), .0008, h); self.hands.append(h)
        self.time(0)
        # a work lamp over the bench
        lathe('shade', [(.03, .16), (.045, .15), (.05, .10), (.17, .0), (.174, .0), (.055, .105), (.05, .17), (.03, .175)], mat('shade', '#c4121c', .35, coat=.6), None, 64).location = (.62, .15, 2.52)
        sweep('flex', [(.62, .15, 2.69), (.62, .15, 3.6)], .005, self.iron)
        ball('bulb', .035, (.62, .15, 2.57), mat('bulbw', '#ffe2b0', .3, emit=14))
        light('lampl', 'AREA', (.62, .10, 2.50), (.1, 0, Z), 26, .28, '#ffdcae')
        light('key', 'AREA', (-2.4, -2.0, 2.7), (0, 0, 1.0), 175, .9, '#fff0da'); light('fill', 'AREA', (2.2, -2.8, 1.8), (0, 0, 1.0), 45, 2.2, '#cfe0ff'); light('back', 'AREA', (-.3, .2, 3.2), (0, 1.2, 1.6), 40, 1.6, '#ffe9cc')

    def time(self, h):
        self.hands[0].rotation_euler.z, self.hands[1].rotation_euler.z = -(h + 10.2) * math.pi / 6, -(h * 1.0 + .2) * 2 * math.pi

    # ---- 1: a beam with and without steel ----
    def beam(self, ok):
        for s in (-1, 1): slab('sup', (s * (SPAN + .07) - .07, -.10, Z), (s * (SPAN + .07) + .07, .10, BZ), self.concrete, .006)
        self.disc = []
        rubber = mat('dred', '#c4121c', .4, coat=.3)
        for i in range(8):
            g = empty('disc'); r_ = .125
            lathe('d', [(.018, 0), (r_ - .006, 0), (r_, .006), (r_, .034), (r_ - .006, .040), (r_ - .02, .040), (r_ - .028, .034), (.05, .034), (.044, .042), (.018, .042)], self.iron, g, 72)
            lathe('dr', [(r_ + .0004, .012), (r_ + .001, .013), (r_ + .001, .027), (r_ + .0004, .028)], rubber, g, 72)
            g.rotation_euler.z = i * .9; self.disc.append(g)
        L = SPAN + .13
        if ok:
            chunk('back', -L, L, -.005, .07, BZ, BZ + BH_, self.concrete)
            for a, b, e in ((-L, -.27, 'right'), (.27, L, 'left')): chunk('front', a, b, -.07, -.005, BZ, BZ + BH_, self.concrete, .035, e, a)
            bar = steel_bar()
            for y, z, r_ in ((-.045, .024, .007), (-.018, .024, .007), (-.045, .108, .005)): sweep('bar', [(-L - .05, y, BZ + z), (L + .05, y, BZ + z)], r_, bar, True, 10)
            for i in range(7): x = -.24 + i * .08; sweep('st', arc([(x, -.055, BZ + .116), (x, -.055, BZ + .015), (x, .01, BZ + .015)], .012), .0035, bar); sweep('st2', [(x, -.055, BZ + .116), (x, .01, BZ + .116)], .0035, bar)
        else:
            self.half = []
            for s in (-1, 1):
                g = empty('half', None, (s * SPAN, 0, BZ)); a, b = (-L, .02) if s < 0 else (.02, L)
                q = chunk('h', a, b, -.07, .07, BZ, BZ + BH_, self.concrete, .045, 'right' if s < 0 else 'left', 4, (12, 14), g); q.location = (-s * SPAN, 0, -BZ); self.half.append(g)
            r = random.Random(5); self.bits = []
            for i in range(190):
                q = stone('bit', self.concrete, r.choice((.003, .004, .005, .006, .010, .016, .024)) * r.uniform(.6, 1), i, seg=8); q.data.shade_flat()
                self.bits.append((q, r.gauss(0, .55), r.gauss(-.25, .35), r.uniform(-.2, 1.3), r.uniform(-.06, .06), r.uniform(0, .12)))

    def crack(self, u, n=3):
        """u: seconds since it broke (negative: still whole); n discs already on it."""
        t = max(0, u); amax = math.asin((SUP - .012) / SPAN) * .97
        a = min(amax, 17 * t * t); b = 0
        if a >= amax: q = (t - math.sqrt(amax / 17)) / .14; b = .035 * 4 * q * (1 - q) if q < 1 else 0
        for s, g in zip((-1, 1), self.half): g.rotation_euler = (.0, -s * (a - b), 0); g.location.x = s * (SPAN + .02 * min(1, a / amax))
        fall = SPAN * math.sin(a - b)
        for i, g in enumerate(self.disc[:4]):
            w = min(1, a / amax); g.location = Vector((.012 * math.sin(i * 2) + w * (.035 * i - .05), .006 * math.cos(i * 3) - w * (.03 * i), BZ + BH_ + i * .042 - fall + w * .012 * i)); g.rotation_euler = (w * (.10 + .07 * i), w * (.12 * i - .16), i * .9)
        for q, vx, vy, vz, x0, dt in self.bits:
            k = u - dt * .5; q.hide_render = k <= 0
            z = BZ + .05 + vz * k - 4.9 * k * k; tf = (vz + math.sqrt(max(0, vz * vz + 19.6 * (BZ + .05 - Z)))) / 9.8; k = min(k, tf)
            q.location = (x0 + vx * k, vy * k, max(Z + .006, z)); q.rotation_euler = (k * 9, k * 6 + x0 * 30, 0)

    # ---- 2: a brick wall standing in water ----
    def brick(self, ok):
        glass, wat = mat('enamel', '#f3f1ea', .25, coat=.6), mat('waterb', '#1f74d4', .04, coat=1)
        clay = speckled('clayb', '#b5593a', '#9a4529', '#cd7650', 34, .9, .10, .5); mort = speckled('mortb', '#b3afa6', '#9d9990', '#c9c5bc', 40, .95, .02, .4)
        self.lines = []
        def stub(cx, w, damp):
            c, q = clay.copy(), mort.copy(); self.lines.append((soak(c), soak(q), damp)); r = random.Random(3); x0, x1 = cx - w / 2, cx + w / 2; z = Z + .008
            for row in range(7):
                if damp and row == 1:
                    slab('dpc', (x0 - .035, -.095, z - .001), (x1 + .035, .095, z + .006), bumpy(mat('dpcm', '#0c0d0f', .35, coat=.4), 90, .5, .001), .001); z += .007
                xs = [x0] + [x0 + (BL + J) * (k + (.5 if row % 2 else 1)) - J / 2 for k in range(3) if x0 + (BL + J) * (k + (.5 if row % 2 else 1)) < x1 - .03] + [x1]
                for a, b in zip(xs, xs[1:]): d = r.uniform(-.0015, .0015); slab('b', (a + (J / 2 if a > x0 else 0), -.06 + d, z), (b - (J / 2 if b < x1 else 0), .06 + d, z + BL * .26), c, .003)
                slab('m', (x0 + .004, -.055, z), (x1 - .004, .055, z + BL * .26 + J), q, .001); z += BL * .26 + J
        def tray(x0, x1):
            y, h, t = .15, .085, .005
            for a, b in (((x0, -y, Z), (x1, y, Z + t)), ((x0, -y, Z), (x1, -y + t, Z + h)), ((x0, y - t, Z), (x1, y, Z + h)), ((x0, -y, Z), (x0 + t, y, Z + h)), ((x1 - t, -y, Z), (x1, y, Z + h))): slab('t', a, b, glass, .001)
            slab('w', (x0 + t, -y + t, Z + t), (x1 - t, y - t, Z + .05), wat, .001)
        if ok: stub(-.27, .38, False); stub(.27, .38, True); tray(-.54, .54)
        else:
            stub(0, .52, False); tray(-.36, .36)
            jug = lathe('jug', [(.001, 0), (.052, 0), (.055, .004), (.062, .16), (.066, .165), (.059, .16), (.052, .008), (.001, .007)], glass, None, 48); jug.location = (-.56, -.10, Z)
            lathe('jw', [(.001, .008), (.051, .008), (.055, .07), (.001, .07)], wat, None, 48).location = (-.56, -.10, Z)

    def wet(self, h, h2=0):
        for a, b, damp in self.lines: a.default_value = b.default_value = Z + (min(h, .066) if damp else h)

    # ---- 3: tiles with and without joints, under a heater ----
    def tiles(self, ok):
        n, m, s = 6, 5, .15; g_ = .007 if ok else .0006
        slab('bed', (-n * s / 2 - .03, -m * s / 2 - .03, Z), (n * s / 2 + .03, m * s / 2 + .03, Z + .045), self.concrete, .004)
        slab('glue', (-n * s / 2, -m * s / 2, Z + .045), (n * s / 2, m * s / 2, Z + (.054 if ok else .049)), mat('grt', '#d9d4c8', .85) if ok else speckled('adh', '#8d8a84', '#7b7872', '#a19e98', 60, .95), .001)
        a, b = mat('ta', '#12706d', .34), mat('tb', '#f0e9da', .36); back = mat('tbk', '#b8795a', .9)
        self.t = []
        for j in range(m):
            for i in range(n):
                hinge = 0 if i < n / 2 else 1  # which edge stays down
                x0 = -n * s / 2 + i * s; g = empty('tg', None, (x0 + (s if hinge else 0), -m * s / 2 + (j + .5) * s, Z + .049))
                e = -s if hinge else 0
                slab('tl', (e + g_ / 2, -s / 2 + g_ / 2, .0015), (e + s - g_ / 2, s / 2 - g_ / 2, .009), (a, b)[(i + j) % 2], .0012, g); slab('tk', (e + g_ / 2 + .001, -s / 2 + g_ / 2 + .001, 0), (e + s - g_ / 2 - .001, s / 2 - g_ / 2 - .001, .002), back, .0004, g)
                self.t.append((g, i, j, g.location.copy()))
        # the heater
        h = self.heater = empty('heater', None, (0, .30, Z)); post = self.iron
        for x in (-.60, .60): slab('hp', (x - .012, -.012, 0), (x + .012, .012, .50), post, .002, h); slab('hf', (x - .07, -.05, 0), (x + .07, .05, .012), post, .002, h)
        slab('hh', (-.62, -.05, .47), (.62, .05, .56), mat('hbody', '#d9dcdf', .3, .9), .01, h)
        self.glow = mat('elem', '#ff5a1e', .4, emit=1)
        for z in (.488, .515, .542):
            q = lathe('el', [(.001, -.55), (.007, -.55), (.007, .55), (.001, .55)], self.glow, h, 16); q.location, q.rotation_euler = (0, -.062, z), (0, math.pi / 2, 0)
        for z in (.476, .502, .528, .554): slab('hg', (-.60, -.082, z), (.60, -.078, z + .003), self.steel, .0005, h)
        self.hot = light('hotl', 'AREA', (0, .16, Z + .48), (0, -.05, Z), 1, .6, '#ff7a3a')

    def heat(self, k, pop=0):
        self.glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .15 + 3.2 * k; self.hot.data.energy = .1 + 15 * k
        for g, i, j, at in self.t:
            a = 0
            if i in (2, 3):
                q = (pop - .10 * abs(j - 2) - (.03 if j > 2 else 0)) / .22; a = math.radians(27 - 3 * abs(j - 2) + 2 * math.sin(j * 5)) * (ease(q) + .16 * math.sin(min(1, max(0, q - .5)) * math.pi)) if q > 0 else 0
            g.rotation_euler.y = -a if i == 2 else a; g.location = at + Vector((0, 0, .001 * (a > 0)))
            if i in (1, 4) and pop > .4: g.rotation_euler.y = (-1 if i == 1 else 1) * .012


# ---------- shots ----------
def s_beam(s, u, n):
    s.crack(-1)
    for i, g in enumerate(s.disc):
        d = drop(u, 1.0 + i) if i < 3 else None; g.location.z = 50 if d is None else BZ + BH_ + i * .042 + d
    k = inout(u / n); aim(mixv((-.55, -2.45, 1.52), (-.30, -2.18, 1.42), k) + hand(u), (0, 0, 1.20), 30, (0, -.07, 1.2), 4)


def s_beam_r(s, u, n):
    t = .50; s.crack(u - t - .02)
    for g in s.disc[4:]: g.location.z = 50
    if u < t: d = drop(u, t); s.disc[3].location.z = 50 if d is None else BZ + BH_ + 3 * .042 + d
    shake = .012 * math.exp(-6 * max(0, u - t - .1)) * (u > t + .1)
    k = inout(u / n); aim(mixv((-.30, -2.10, 1.40), (-.22, -1.85, 1.34), k) + Vector((math.sin(u * 90) * shake, 0, math.cos(u * 77) * shake)), (0, 0, 1.12), 30, (0, -.07, 1.1), 4)


def s_beam_ok(s, u, n):
    for i, g in enumerate(s.disc): d = 0 if i < 4 else drop(u, .35 + .25 * (i - 4)); g.location = (.01 * math.sin(i * 2), .006 * math.cos(i * 3), 50 if d is None else BZ + BH_ + i * .042 + d)
    k = inout(u / n); aim(mixv((.75, -1.65, 1.28), (.45, -1.55, 1.22), k) + hand(u, .003), (0, 0, 1.20), 30, (0, -.05, 1.15), 4)


def s_brick(s, u, n):
    s.wet(.055 + .012 * u / n); s.time(.05 * u)
    k = inout(u / n); aim(mixv((.55, -1.95, 1.62), (.35, -1.65, 1.44), k) + hand(u), mixv((0, 0, 1.14), (0, 0, 1.11), k), 30, (0, -.06, 1.1), 4)


def s_brick_r(s, u, n):
    q = inout((u - .15) / (n - .35)); s.wet(.067 + .27 * q); s.time(14 * q)
    k = inout(u / n); aim(mixv((.35, -1.62, 1.42), (-.05, -1.45, 1.36), k), mixv((0, 0, 1.11), (0, 0, 1.12), k), 30, (0, -.06, 1.1), 4)


def s_brick_ok(s, u, n):
    s.wet(.337); s.time(14)
    k = inout(u / n); aim(mixv((.18, -1.95, 1.42), (.30, -1.70, 1.34), k), mixv((0, 0, 1.10), (.03, 0, 1.09), k), 30, (0, -.06, 1.1), 5)


def s_tiles(s, u, n):
    s.heat(.05 + .55 * inout(u / n))
    k = inout(u / n); aim(mixv((-.50, -1.45, 1.98), (-.28, -1.40, 1.86), k) + hand(u), (0, .02, Z + .10), 30, (0, -.1, Z), 5)


def s_tiles_r(s, u, n):
    s.heat(.6 + .4 * ease(u / .6), u - .50)
    k = inout(u / n); aim(mixv((-.28, -1.36, 1.80), (-.12, -1.15, 1.40), k), mixv((0, .0, Z + .10), (0, 0, Z + .08), k), 30, (0, -.2, Z), 5)


def s_tiles_ok(s, u, n):
    s.heat(1)
    k = inout(u / n); aim(mixv((.40, -1.20, 1.60), (.22, -1.05, 1.50), k), (0, -.02, Z + .06), 30, (0, -.1, Z), 5)


SHOTS = {'beam': (4, 'beam', s_beam), 'beam_r': (2.5, 'beam', s_beam_r), 'beam_ok': (2, 'beam_ok', s_beam_ok), 'brick': (4, 'brick', s_brick), 'brick_r': (2.5, 'brick', s_brick_r), 'brick_ok': (2, 'brick_ok', s_brick_ok),
         'tiles': (4, 'tiles', s_tiles), 'tiles_r': (2.5, 'tiles', s_tiles_r), 'tiles_ok': (5, 'tiles_ok', s_tiles_ok)}
if __name__ == '__main__': main('verdict', SHOTS, Lab)
