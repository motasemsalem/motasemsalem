"""«خمّن المرحلة»: three close-ups that give nothing away, then the camera backs off and shows the job: foam round a window, a felt roof under the torch, plaster dabs on a wall. Usage: see games.py"""
from games import *
from mistakes import thin
from wall import pipe

HOLD = 4.0                    # the close-up; the camera leaves it here
WX, WZ0, WZ1 = .62, .92, 2.12   # the window opening
FG = .032                     # gap round the frame


def flame_skin(seed):
    """A sheet of gas flame: u runs from the nozzle to the tip, v across; ragged, blue-white at the root, orange where it dies out."""
    m = bpy.data.materials.new('flame'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    def op(kind, a, b=0, clamp=False):
        q = n.new('ShaderNodeMath'); q.operation, q.use_clamp = kind, clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: l.new(v, q.inputs[i])
        return q.outputs[0]
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(n.new('ShaderNodeTexCoord').outputs['UV'], sep.inputs[0]); u, v = sep.outputs[0], sep.outputs[1]
    t = n.new('ShaderNodeValue'); t.name = 'time'
    cb = n.new('ShaderNodeCombineXYZ'); l.new(op('SUBTRACT', op('MULTIPLY', u, 2.4), op('MULTIPLY', t.outputs[0], 3.4)), cb.inputs[0]); l.new(op('MULTIPLY', v, 1.7), cb.inputs[1]); cb.inputs[2].default_value = seed * 4.7
    ns = n.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = 1.5, 5; l.new(cb.outputs[0], ns.inputs['Vector'])
    d = op('ABSOLUTE', op('ADD', v, op('MULTIPLY', op('SUBTRACT', ns.outputs[0], .5), op('MULTIPLY', u, 3.2))))
    w = op('MULTIPLY', op('ADD', .10, op('MULTIPLY', op('SQRT', u), .85)), op('POWER', op('SUBTRACT', 1.0, u, True), .55))
    a = op('MULTIPLY', op('DIVIDE', op('SUBTRACT', w, d), .42), 1.0, True)
    heat = op('SUBTRACT', op('MULTIPLY', a, 1.15), op('MULTIPLY', u, .62), True)
    rp = n.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].color, e[1].color = srgb('#ff3d08'), srgb('#cfe0ff')
    for p, c in ((.22, '#ff7a14'), (.48, '#ffb33a'), (.72, '#ffe2a6')): q = e.new(p); q.color = srgb(c)
    l.new(heat, rp.inputs[0])
    tr, em, mx, out = (n.new('ShaderNode' + k) for k in ('BsdfTransparent', 'Emission', 'MixShader', 'OutputMaterial'))
    l.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 3.4
    l.new(op('MULTIPLY', op('POWER', a, 1.5), .80), mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(em.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    return m


class Stage:
    def __init__(self, kind):
        self.r = random.Random(4); self.steel, self.black = mat('steelg', '#9aa0a5', .3, 1), mat('blk', '#17191c', .4)
        getattr(self, kind)()

    def raw_room(self, back):
        """An unplastered room round the wall at y = 0; 'back' builds that wall."""
        brick = pbr('rb', 'red_brick_03', 1.35, value=1.9, sat=1.1); back(brick)
        slab('floor', (-2.6, -5, -.1), (2.6, .2, 0), pbr('rf', 'concrete_floor_worn_001', 2.2, value=1.7))
        slab('side', (2.3, -5, 0), (2.5, .2, 2.9), brick); slab('sidel', (-2.5, -5, 0), (-2.3, .2, 2.9), brick)
        slab('ceil', (-2.6, -5, 2.8), (2.6, .2, 3.0), pbr('rc', 'concrete_wall_008', 2.4, value=1.25))
        light('fill', 'AREA', (.4, -4.4, 2.3), (0, 0, 1.3), 210, 2.4, '#fff1e0').visible_glossy = False

    # ---- foam round a window frame ----
    def foam(self):
        sky('hilltop_construction', 330); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1.1
        def back(b):
            for lo, hi in (((-2.6, 0, 0), (-WX, .22, 2.9)), ((WX, 0, 0), (2.6, .22, 2.9)), ((-WX, 0, 0), (WX, .22, WZ0)), ((-WX, 0, WZ1), (WX, .22, 2.9))): slab('w', lo, hi, b, .003)
        self.raw_room(back)
        sill = pbr('lint', 'concrete_wall_005', 1.4, value=1.3); slab('lintel', (-WX - .2, -.004, WZ1), (WX + .2, .22, WZ1 + .16), sill, .002)
        fr, gk = mat('alu', '#2b3036', .32, .85), mat('gasket', '#0c0d0e', .6)
        a, b, c, d = -WX + FG, WX - FG, WZ0 + FG, WZ1 - FG
        for lo, hi in (((a, .07, c), (a + .06, .15, d)), ((b - .06, .07, c), (b, .15, d)), ((a, .07, c), (b, .15, c + .06)), ((a, .07, d - .06), (b, .15, d)), ((-.03, .075, c), (.03, .145, d))): slab('f', lo, hi, fr, .004)
        for x0, x1 in ((a + .06, -.03), (.03, b - .06)):
            slab('gl', (x0, .108, c + .06), (x1, .114, d - .06), thin('pane', '#eef6f8', .05), .0005)
            for lo, hi in (((x0, .098, c + .06), (x0 + .007, .124, d - .06)), ((x1 - .007, .098, c + .06), (x1, .124, d - .06)), ((x0, .098, c + .06), (x1, .124, c + .067)), ((x0, .098, d - .067), (x1, .124, d - .06))): slab('gk', lo, hi, gk, .001)
        # protective film, still on
        slab('film', (a + .062, .104, 1.75), (-.032, .107, 1.95), mat('tapeb', '#2f7fd6', .35), .0003)
        for x, z in ((a, WZ1 - .35), (b, WZ1 - .35), (a, WZ0 + .3), (b, WZ0 + .3)): slab('wedge', (x - FG if x < 0 else x, .055, z), (x if x < 0 else x + FG, .13, z + .05), pbr('wdg', 'plywood', .6, value=1.1), .001)
        # the bead: lumps along the gap, each swelling after the nozzle has passed
        m = mat('foam', '#f0b445', .62, sss=.35); bumpy(m, 260, .5, .0015, coord='Object')
        proto = [stone('fo', m, .021, i, None, .38, 34) for i in range(7)]
        for q in proto: q.location.z = 60
        e, L = FG / 2, []
        self.way = [(-WX + e, WZ0 + e), (-WX + e, WZ1 - e), (WX - e, WZ1 - e), (WX - e, WZ0 + e), (-WX + e, WZ0 + e)]; self.len = [abs(p[0] - q[0]) + abs(p[1] - q[1]) for p, q in zip(self.way, self.way[1:])]
        s = 0
        while s < sum(self.len):
            x, z = self.at_(s)
            for k in range(2):
                q = copy(proto[self.r.randrange(7)], (x + self.r.gauss(0, .005), .050 + self.r.gauss(0, .007) + k * .02, z + self.r.gauss(0, .005)), [self.r.random() * 6 for _ in range(3)]); L.append((q, s, self.r.uniform(.8, 1.25), self.r.random()))
            s += .0125
        self.lumps = L
        g = self.gun = empty('gun'); org = mat('gunr', '#d5202b', .35, coat=.4)
        sweep('noz', [(0, 0, 0), (0, -.20, .03)], .0042, self.steel, sides=16, parent=g); sweep('noz2', [(0, -.20, .03), (0, -.30, .045)], .014, self.black, sides=20, parent=g)
        slab('gb', (-.016, -.44, .02), (.016, -.29, .075), org, .008, g); q = slab('gh', (-.014, -.45, -.10), (.014, -.405, .04), self.black, .008, g)
        q = lathe('can', [(.001, 0), (.030, 0), (.032, .004), (.032, .17), (.022, .19), (.012, .20), (.012, .215), (.001, .215)], mat('can', '#f2c21a', .3, .2, coat=.5), g, 48); q.location = (0, -.34, .085)
        lathe('canl', [(.0325, .05), (.0325, .12)], mat('canl', '#14284a', .4), g, 48).location = (0, -.34, .085)
        for i, (x, y, z, t) in enumerate(((.98, -.40, 0, .2), (.94, -.37, .13, .05))): asset('cement_bag', (x, y, z), t, 1)
        asset('ladder_sectioned_01', (-1.02, -.30, 0), .15, 1); asset('wooden_bucket_01', (.35, -.75, 0), 1.1, .8); asset('plastic_crate_01', (-.35, -.62, 0), .3, .9)
        light('sun', 'SUN', (2.2, 4.5, 3.6), (0, 0, 1), 3.2, .02, '#ffe2b8'); light('rim', 'AREA', (-1.6, -1.3, 2.3), (-.6, 0, 1.5), 34, .5, '#fff0d8')

    def at_(self, s):
        for (p, q), L in zip(zip(self.way, self.way[1:]), self.len):
            if s <= L: return p[0] + (q[0] - p[0]) * s / L, p[1] + (q[1] - p[1]) * s / L
            s -= L
        return self.way[-1]

    def bead(self, s0):
        for q, s, k, h in self.lumps:
            a = (s0 - s) / .10; q.hide_render = a <= 0; q.scale = (k * (.25 + .85 * ease(a) + .02 * math.sin(h * 9)),) * 3
        x, z = self.at_(min(s0, sum(self.len))); self.gun.location = (x, .034, z); self.gun.rotation_euler = (-.95, 0, .30)

    # ---- felt on a flat roof ----
    def torch(self):
        sky('belfast_sunset_puresky', 120); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .8
        conc = pbr('roofc', 'concrete_floor_02', 2.5, value=1.2); par = bumpy(mat('par', '#d8d0c0', .9), 14, .35, .006)
        slab('roof', (-6, -6, -.3), (6, 4.2, 0), conc)
        for lo, hi in (((-6, 4.0, 0), (6, 4.2, .75)), ((-4.0, -6, 0), (-3.8, 4.2, .75)), ((3.8, -6, 0), (4.0, 4.2, .75)), ((-6, 3.97, .75), (6, 4.23, .80))): slab('para', lo, hi, par, .005)
        self.felt = speckled('feltm', '#2e3238', '#1e2125', '#565c64', 150, .8, .03, .9, .0015); wet = mat('melt', '#050506', .06, coat=1)
        for x in (-2.95, -1.96, 1.01, 2.0): slab('strip', (x, -6, 0), (x + 1.08, 3.95, .006 + .002 * (x < 0)), self.felt, .001)
        self.strip = slab('live', (-.99, -6, .004), (.07, 0, .012), self.felt, .0008); self.strip.location.y = 0
        me = self.strip.data; self.sv = [v for v in me.vertices if v.co.y > 0]
        R_ = self.rr = .105; pr = [(.045, -.53), (R_ - .002, -.53)] + [(R_, -.53 + .002), (R_, .53 - .002), (R_ - .002, .53), (.045, .53)]
        g = self.roll = empty('roll', None, (-.46, 0, R_ + .012)); q = lathe('rl', pr, self.felt, g, 96); q.rotation_euler = (0, math.pi / 2, 0)
        for x in (-.531, .531):  # the wound layers at its ends
            for k in range(9): w = lathe('ring', [(.05 + k * .006, 0), (.053 + k * .006, 0)], mat('ringm', '#4a4d52', .6), g, 72); w.location, w.rotation_euler = (x * 1.001, 0, 0), (0, math.pi / 2, 0)
        self.seam = slab('seam', (-.99, -.045, .0125), (.07, .004, .0165), wet, .0015)
        self.flames = []
        for i in range(6):
            q = mesh('fl', [(-1, 0, 0), (1, 0, 0), (1, 0, 1), (-1, 0, 1)], [(0, 1, 2, 3)], flame_skin(i), None, False); uv = q.data.uv_layers.new(name='UVMap')
            for k, c in enumerate(((0, -1), (0, 1), (1, 1), (1, -1))): uv.data[k].uv = c
            q.visible_shadow = False; self.flames.append((q, (i - 2.5) / 2.5))
        self.glow = light('fireg', 'POINT', (0, 0, .1), (0, 0, 0), 9, .05, '#ff9a3c'); self.glow.data.shadow_soft_size = .05
        t = self.gunt = empty('torch'); lathe('tc', [(.020, 0), (.030, .0), (.032, .01), (.032, .10), (.016, .125), (.009, .13), (.009, .80), (.001, .80)], mat('brass', '#b98a3a', .28, 1), t, 40)
        lathe('tg', [(.001, .62), (.018, .62), (.020, .64), (.020, .76), (.016, .78), (.001, .78)], mat('gunr', '#d5202b', .35, coat=.4), t, 32)
        self.hose = tube('hose', .010, mat('hoseo', '#e0641a', .45), None, 7)
        c = empty('gas', None, (1.72, -.75, 0)); lathe('gb', [(.001, 0), (.13, 0), (.15, .03), (.15, .36), (.10, .44), (.03, .46), (.03, .52), (.001, .52)], mat('gasb', '#1f6fc4', .35, coat=.4), c, 64); lathe('gc', [(.09, .44), (.105, .44), (.105, .56), (.09, .56)], mat('gasb', '#1f6fc4', .35), c, 40)
        for x, y, a in ((2.3, 1.6, .2), (2.55, 1.95, 1.2)): q = lathe('spare', pr, self.felt, None, 72); q.location, q.rotation_euler = (x, y, .53), (0, 0, a)
        # the town beyond the parapet
        tones = [bumpy(mat('tw%d' % i, c, .9), 6, .2, .02) for i, c in enumerate(('#d9b78f', '#cf9670', '#ead9bb', '#c4b29c'))]; win, tank = mat('twin', '#23303f', .2), mat('tank', '#e8e6df', .5)
        for i in range(16):
            x, y, w, h = -13 + i * 1.75 + self.r.uniform(-.3, .3), self.r.uniform(8, 17), self.r.uniform(1.6, 2.6), self.r.uniform(1.0, 4.4); slab('bld', (x, y, -9), (x + w, y + 3, h), tones[i % 4], .01)
            for zz in np.arange(-.2, h - .5, .8):
                for k in range(3): slab('bw', (x + .25 + k * w / 3.2, y - .02, zz), (x + .25 + k * w / 3.2 + .3, y + .01, zz + .42), win, .002)
            if i % 2: lathe('tk', [(.001, 0), (.35, 0), (.35, .7), (.12, .85), (.001, .85)], tank, None, 32).location = (x + w / 2, y + .8, h)
        light('sun', 'SUN', (-5, 6, 2.2), (0, 0, 0), 2.4, .03, '#ffb877')

    def burn(self, y, u):
        """The roll stands at y, the flame licks the line where it meets the roof."""
        for v in self.sv: v.co.y = y - self.strip.location.y
        self.strip.data.update(); self.roll.location.y = y + .004; self.roll.rotation_euler.x = -y / self.rr; self.seam.location.y = y
        self.roll.location.z = self.rr + .012
        src, hit = Vector((-.34, y - .40, .17)), Vector((-.44, y - .01, .03)); d = hit - src
        self.gunt.location = src; self.gunt.rotation_euler = (-d).to_track_quat('Z', 'Y').to_euler()
        eye = bpy.context.scene.camera.location if bpy.context.scene.camera else Vector((0, -3, 1))
        for i, (q, w) in enumerate(self.flames):
            to = hit + Vector((w * .17, .03 - .07 * abs(w), .10 + .035 * (i % 3))); e = to - src; z = e.normalized()
            y = (eye - src); y = (y - z * y.dot(z)).normalized(); x = y.cross(z)
            q.matrix_world = Matrix(((x.x * .10, y.x, z.x * e.length * 1.12, src.x), (x.y * .10, y.y, z.y * e.length * 1.12, src.y), (x.z * .10, y.z, z.z * e.length * 1.12, src.z), (0, 0, 0, 1)))
            q.data.materials[0].node_tree.nodes['time'].outputs[0].default_value = u + i * 1.3
        b = src - d.normalized() * .80; set_tube(self.hose, [b, b + Vector((.02, -.18, .02)), (b.x + .15, b.y - .5, .10), (b.x + .5, b.y - .55, .015), (1.0, (b.y - 1.2) / 2 - .4, .015), (1.45, -.9, .02), (1.60, -.78, .05)])
        self.glow.location = hit + Vector((0, -.05, .07)); self.glow.data.energy = 9 + 4 * noise.noise(Vector((u * 9, 1, 1)))

    # ---- plaster dabs ----
    def dabs(self):
        sky('sunset_jhbcentral', 200); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .8
        def back(b): slab('w', (-2.6, 0, 0), (2.6, .2, 2.9), b, .003)
        self.raw_room(back)
        c = self.mort = speckled('dabm', '#b9b2a5', '#a49c8e', '#cbc5b9', 30, .95, 0, .6)
        X_, Z_ = (-1.65, -.55, .55, 1.65), (.45, 1.25, 2.05, 2.62)
        n = 34
        def dab(k):
            v, f = [], []
            for j in range(n):
                for i in range(n):
                    a, b = i / (n - 1) * 2 - 1, j / (n - 1) * 2 - 1; q = Vector((a * 2.2 + k * 5, b * 2.2, 0))
                    d = max(abs(a), abs(b)) * .55 + math.hypot(a, b) * .45 + .16 * noise.noise(q); h = 1 - smooth(np.float64((d - .62) / .30)); v.append((a * .085 * (1 + .07 * noise.noise(q * 2)), .005 - .031 * float(h) - .0022 * h * noise.fractal(q * 3, 1, 2, 4) - .0016 * h * math.sin(b * 26 + 3 * noise.noise(q)), b * .085))
            for j in range(n - 1):
                for i in range(n - 1): f.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
            return mesh('dab', v, f, c)
        pr = [dab(k) for k in range(4)]
        for q in pr: q.location.z = 60
        self.d = [copy(pr[(i * 3 + j) % 4], (x, 0, z), (0, self.r.uniform(-.15, .15), 0)) for i, x in enumerate(X_) for j, z in enumerate(Z_)]
        self.strips = []
        for i, x in enumerate(X_):
            N = 160; v, f = [], []
            for k in range(N + 1):
                z = .02 + 2.74 * k / N
                for a, y in ((-.075, 0), (-.058, -.024), (0, -.026), (.058, -.024), (.075, 0)): w = 1 + .10 * noise.noise(Vector((z * 9, i * 5, a * 30))); v.append((x + a * w, y - .0012 * noise.noise(Vector((z * 40, a * 60, i))), z))
            for k in range(N):
                for a in range(4): f.append((k * 5 + a, k * 5 + a + 1, k * 5 + a + 6, k * 5 + a + 5))
            m, k_ = coating('strip%d' % i, 2, .0, 2.8, c, noise_scale=9); self.strips.append(k_); q = mesh('st', v, f, m)
        m, self.fill_ = coating('fillm', 2, 0, 2.8, speckled('fresh', '#b3aca0', '#a49d91', '#c2bbaf', 5, .9, 0, .25), noise_scale=3.0, wet=5)
        q = mesh('fillp', [(-2.3, -.0225, 0), (2.3, -.0225, 0), (2.3, -.0225, 2.8), (-2.3, -.0225, 2.8)], [(0, 1, 2, 3)], m, None, False); u = q.data.uv_layers.new(name='u')
        for i, p in enumerate(q.data.vertices): u.data[i].uv = (p.co.x, p.co.z)
        # the straightedge, the string and the job round them
        g = self.bar = empty('bar'); slab('sb', (-.72, -.056, -.03), (.72, -.028, .03), self.steel, .003, g)
        s_ = mat('string', '#e8472c', .6)
        self.str = [sweep('str', [(-2.29, -.030, z), (2.29, -.030, z)], .0011, s_) for z in (1.25, 2.05)]
        self.str += [sweep('nl', [(x, .0, z), (x, -.04, z + .003)], .0022, self.steel) for x in (-1.9, 1.9) for z in (1.25, 2.05)]
        for i, (x, y, z, t) in enumerate(((1.15, -.42, 0, .2), (1.11, -.39, .13, .05))): asset('cement_bag', (x, y, z), t, 1)
        asset('wooden_bucket_01', (.55, -.80, 0), 1.1, .9); asset('ladder_sectioned_01', (-2.05, -.6, 0), .4, 1); asset('trowel_01', (.35, -.62, .02), .7, 1)
        slab('trough', (-1.35, -1.15, .02), (-.45, -.65, .16), pbr('tr', 'plywood', .8), .01); q = stone('mud', c, .30, 3, None, .25, 40); q.location, q.scale = (-.9, -.9, .13), (1.25, .7, .38)
        self.key = light('rake', 'AREA', (-1.9, -.55, 2.2), (-.45, 0, 1.25), 26, .25, '#ffe3bd'); light('sun', 'SUN', (-3, -3.2, 3.2), (.3, 0, 1.0), 2.4, .02, '#ffd9ad')


def back_off(u, near, far, t0=HOLD, sec=1.25):
    """(camera, target, lens) from the close-up to the wide shot, slow at both ends."""
    k = inout((u - t0) / sec) if u > t0 else 0; k = k * .97 + .03 * min(1, max(0, (u - t0) / 4))
    return mixv(near[0], far[0], k), mixv(near[1], far[1], k), near[2] + (far[2] - near[2]) * k, k


def s_foam(s, u, n):
    p0 = 1.45 - WZ0 + .036 * u; s.bead(p0 if u < HOLD else p0 + (sum(s.len) - p0) * .93 * inout((u - HOLD) / 3.4))
    e = .010 * u; c, a, l, k = back_off(u, ((-WX + .10 - e, -.24, 1.47 + e), (-WX + .014, .04, 1.448 + e), 50), ((.42, -2.75, 1.52), (0, 0, 1.44), 28)); aim(c + hand(u, .0006 + .004 * k), a, l, a, 7 + 3 * k)


def s_torch(s, u, n):
    y = .04 * u if u < HOLD else .16 + 1.5 * inout((u - HOLD) / 5.5)
    c, a, l, k = back_off(u, ((-.98, y - .34, .19), (-.44, y + .0, .085), 34), ((1.30, y - 2.75, 1.70), (-.12, y + .75, .42), 27)); aim(c + hand(u, .0008 + .004 * k), a, l, a, 6 + 2 * k); s.burn(y, u)


def s_dabs(s, u, n):
    q = max(0, u - HOLD)
    for o in s.str: o.hide_render = q > 1.2   # the strings come off before the wall is filled
    s.fill_.default_value = .92 * inout((q - 1.45) / 2.3)
    for i, k_ in enumerate(s.strips): k_.default_value = 1.05 * ease((q - .55 - i * .12) / .9) if q > 0 else 0
    z = (s.fill_.default_value * 1.4 - .2) * 2.8 + .05; s.bar.location = (0, 0, max(.1, z)) if q > 1.45 else (0, 0, -9); s.bar.rotation_euler.y = .03 * math.sin(u * 9)
    e = .006 * u; c, a, l, k = back_off(u, ((-.70 + e, -.30, 1.30), (-.545 + e, 0, 1.248), 46), ((.45, -3.0, 1.55), (0, 0, 1.38), 27)); aim(c + hand(u, .0006 + .004 * k), a, l, a, 7 + 3 * k)


def late(fn, t0):
    return lambda s, u, n: fn(s, u + t0, n)


SHOTS = {'foam': (4, 'foam', s_foam), 'foam_r': (4, 'foam', late(s_foam, 4)), 'torch': (4, 'torch', s_torch), 'torch_r': (4, 'torch', late(s_torch, 4)),
         'dabs': (4, 'dabs', s_dabs), 'dabs_r': (4, 'dabs', late(s_dabs, 4)), 'dabs_e': (3, 'dabs', late(s_dabs, 8))}
if __name__ == '__main__': main('guess', SHOTS, Stage)
