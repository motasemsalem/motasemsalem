"""«رحلة المية من الخزان للحنفية»: the water's way through a house, with every fitting cut open.

    python3 scripts/film/water.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots: see SECS; frames already there are skipped
"""
import sys
import numpy as np
import room as R
import mistakes as M_
import wall as W_
from build import *
from mistakes import thin

SECS = {'hook': 3.4, 'tank': 4.8, 'valve': 4.0, 'inside': 3.7, 'shaft': 3.8, 'filter': 4.0, 'heater': 4.0, 'wall': 3.8, 'mixer': 4.2, 'aerator': 4.2, 'end': 4.4}
AT = {k: Vector((0, 60.0 * i, 0)) for i, k in enumerate(('hook', 'tank', 'valve', 'inside', 'shaft', 'filter', 'heater', 'wall', 'mixer', 'aerator'))}   # each set stands on its own


def turned(name, prof, m, parent, a0=0, a1=2 * math.pi, seg=64):
    """A turned part with a wedge left out, its cut faces closed: a real section. 'prof' is a closed outline of (radius, height)."""
    full = a1 - a0 > 6.28
    v, f, n = [], [], len(prof)
    for i in range(seg + (0 if full else 1)):
        a = a0 + (a1 - a0) * i / seg
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    rows = seg if full else seg + 1
    for i in range(seg):
        k = (i + 1) % rows
        for j in range(n): q = (j + 1) % n; f.append((i * n + j, k * n + j, k * n + q, i * n + q))
    if not full: f += [tuple(range(n)), tuple(range(seg * n + n - 1, seg * n - 1, -1))]
    o = mesh(name, v, f, m, parent)
    o.data.polygons[-1].use_smooth = o.data.polygons[-2].use_smooth = False
    b = o.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method, b.angle_limit = .0006, 2, 'ANGLE', .6
    return o


def sweep(name, pts, r, m, ribs=False, sides=8, closed=False, parent=None):
    """A round bar through the points; its rings are carried along the bends, so nothing twists."""
    P = [Vector(p) for p in pts]; n = len(P); v = []
    D = [(P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized() for i in range(n)]
    s = D[0].cross(Vector((0, 0, 1))); s = (s if s.length > .05 else D[0].cross(Vector((1, 0, 0)))).normalized()
    for p, d in zip(P, D):
        s = (s - d * s.dot(d)).normalized(); t = s.cross(d)
        v += [p + s * math.cos(6.2832 * j / sides) * r + t * math.sin(6.2832 * j / sides) * r for j in range(sides)]
    f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
    f += [tuple(range(sides - 1, -1, -1)), tuple((n - 1) * sides + j for j in range(sides))]
    o = mesh(name, v, f, m, parent); o.data.polygons[-1].use_smooth = o.data.polygons[-2].use_smooth = False
    return o


def clear_glass(name, ior, tint):
    """Real refraction to the eye, clear to the light."""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    g, t, lp, mx, out = (n.new(k) for k in ('ShaderNodeBsdfGlass', 'ShaderNodeBsdfTransparent', 'ShaderNodeLightPath', 'ShaderNodeMixShader', 'ShaderNodeOutputMaterial'))
    g.inputs['Color'].default_value = t.inputs[0].default_value = srgb(tint); g.inputs['Roughness'].default_value, g.inputs['IOR'].default_value = 0, ior
    l.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); l.new(g.outputs[0], mx.inputs[1]); l.new(t.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    return m


def around(name, lo, hi, m, bevel, parent, ang, axis=2):
    """A small block turned about its parent's middle."""
    e = empty('e', parent); slab(name, lo, hi, m, bevel, e); e.rotation_euler[axis] = ang
    return e


def ring(r0, r1, z0, z1): return [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]


def coil(R_, r, z0, z1, turns, m, parent, n=26):
    N = int(turns * n)
    return sweep('coil', [(R_ * math.cos(i / n * 6.2832), R_ * math.sin(i / n * 6.2832), z0 + (z1 - z0) * i / N) for i in range(N + 1)], r, m, sides=10, parent=parent)


class Water:
    haze = Build.haze; street = Build.street; look = Build.look; hand = Build.hand

    def __init__(self):
        sky('hilltop_construction', -48)
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .8
        self.haze(); self.mats()
        for k in AT: setattr(self, 'g_' + k, empty(k, None, AT[k])); getattr(self, 'make_' + k)(getattr(self, 'g_' + k))
        self.cam = camera((0, -1, .6), (0, 0, 0), 40); self.cam.data.dof.use_dof = True; self.cam.data.clip_start = .001

    def mats(self):
        Build.mats(self)
        self.brass = bumpy(mat('brassw', '#c59a45', .22, .95), 90, .10, .0008); self.cut = bumpy(mat('brasscut', '#e3bd6a', .38, .9), 500, .25, .0004)
        self.chrome = mat('chrome', '#d8dde2', .07, 1); self.inox = bumpy(mat('inox', '#c2c6c9', .25, .95), 80, .08)
        self.red, self.blue = mat('redp', '#a3161c', .38, coat=.3), mat('bluep', '#2458a6', .35, coat=.4)
        self.ppr = bumpy(mat('pprw', '#eceee9', .35), 40, .05); self.rubber = mat('gasket', '#17181a', .6); self.white = mat('enamel', '#f1f1ee', .18, coat=.8)
        self.poly = bumpy(mat('poly', '#2f6fae', .38), 70, .25, .003); self.polyc = mat('polycut', '#cfdde8', .6)
        self.cer = mat('ceramicd', '#f4f2ec', .15, coat=1); self.studio = mat('studio', '#26323b', .85)
        w = self.w = thin('water', '#dceef5', .05); self.soft(w, .16)
        self.wd = thin('waterdeep', '#bfe1ee', .05); self.soft(self.wd, .16)
        self.wh = thin('waterhot', '#f7cfbd', .05); self.soft(self.wh, .16)
        self.clear = thin('clearp', '#eef6f8', .05); self.soft(self.clear, .20)
        self.air = thin('bubble', '#ffffff', .10); self.soft(self.air, .55)

    def soft(self, m, v): next(n for n in m.node_tree.nodes if n.type == 'LAYER_WEIGHT').inputs[0].default_value = v

    def set_(self, g, lights, back=True, col=None, far=1.6):
        """A dark studio round a section, with a warm key and a cool edge."""
        if back:
            m = mat('st' + col[1:], col, .9) if col else self.studio
            w, lo = (4, -3) if far < 2 else (14, -12); slab('sb', (-w, far, lo), (w, far + .1, w), m, .01, g); slab('sf', (-w, -4, lo - .1), (w, far + .1, lo), m, .01, g)
        for i, (loc, to, e, size, c) in enumerate(lights): light('l', 'AREA', Vector(loc) + g.location, Vector(to) + g.location, e, size, c)

    def bubbles(self, n, g, seed=0, r=(.0008, .0030)):
        q = random.Random(seed); p = ball('bub', 1, (0, 0, -20), self.air, g, (1, 1, 1), 12); p.scale = (.001,) * 3; out = []
        for _ in range(n): s = q.uniform(*r); out.append((copy(p, (0, 0, -20), (0, 0, 0), g, (s, s, s * .85)), [q.random() for _ in range(4)]))
        return out

    def jet(self, name, m, g, nz=70, na=22):
        o = mesh(name, [(0, 0, 0)] * (nz * na), [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nz - 1) for j in range(na)], m, g)
        o['nz'], o['na'] = nz, na
        return o

    def run_jet(self, o, path, rad, u, wob=.18, fine=9, sp=16):
        """path(t), rad(t): a living thread of water."""
        nz, na = o['nz'], o['na']; co = []
        for i in range(nz):
            t = i / (nz - 1); p = path(t); r = rad(t)
            for j in range(na):
                q = 6.2832 * j / na; n = noise.noise(Vector((math.cos(q) * .9, math.sin(q) * .9, t * fine - u * sp)))
                w = r * (1 + wob * n * (.25 + t)); co += [p[0] + math.cos(q) * w, p[1] + math.sin(q) * w, p[2]]
        o.data.vertices.foreach_set('co', co); o.data.update()

    # ---------- the tap and the glass ----------
    def tap(self, g, spout=True):
        """A tall single-lever tap in chrome."""
        lathe('base', [(.001, 0), (.030, 0), (.031, .003), (.028, .008), (.0215, .012), (.0215, .150), (.0205, .154), (.001, .155)], self.chrome, g, 64)
        sweep('sp', arc([(0, 0, .118), (0, -.075, .150), (0, -.155, .150), (0, -.155, .112)], .034, 10), .0118, self.chrome, sides=32, parent=g)
        lathe('nz', [(.0095, -.004), (.0135, -.003), (.0138, .014), (.0118, .017)], self.chrome, g, 48).location = (0, -.155, .100)
        lathe('ms', [(.001, .0), (.0100, 0)], bumpy(mat('meshm', '#6d7276', .4, .9), 900, 1, .001), g, 32).location = (0, -.155, .0975)
        L = empty('lev', g, (0, 0, .160)); lathe('cap', [(.001, .026), (.017, .024), (.0212, .016), (.0215, 0), (.001, 0)], self.chrome, L, 48); sweep('lv', arc([(0, .004, .014), (0, .050, .040), (0, .098, .046)], .02, 6), .0050, self.chrome, sides=18, parent=L)
        return L

    def make_hook(self, g):
        self.lever = self.tap(g)
        gz = mat('glaze', '#2c4a41', .18, coat=.6); n, l = gz.node_tree.nodes, gz.node_tree.links
        t, rp = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB'); t.inputs['Scale'].default_value = 8; e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .38, srgb('#24434b'), .64, srgb('#5a8089')
        l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], t.inputs['Vector']); l.new(t.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], n['Principled BSDF'].inputs['Base Color']); self.glaze = gz
        M_.fingers(-.7, .7, -.03, .9, .20, gz).parent = g; slab('gr', (-.7, .197, -.03), (.7, .21, .9), mat('wjm', '#a9a698', .9), 0, g)
        slab('top', (-.7, -.10, -.03), (.7, .20, 0), boxmap('oakt', 'oak_veneer_01', .8, .8, .9, rough=.4), .004, g)
        slab('cab', (-.7, -.085, -.20), (.7, -.07, -.03), bumpy(mat('cabm', '#e9dfd0', .6), 60, .1), .001, g)      # closes the gap under the counter
        # a bowl in front, under the spout
        cer = mat('ceramic', '#fbfbf9', .07, coat=1)
        b = self.bowl = empty('bowl', g, (0, -.19, -.135)); slab('stand', (-.7, -.62, -.20), (.7, -.10, -.137), bpy.data.materials['oakt'], .004, g)
        lathe('bw', [(.001, 0), (.075, 0), (.125, .020), (.165, .070), (.178, .125), (.180, .130), (.176, .131), (.170, .125), (.157, .072), (.118, .026), (.070, .009), (.001, .008)], cer, b, 96)
        self.pool, self.px, self.py = field('pool', (150, 150), -.17, .17, -.17, .17, self.w); self.pool.parent = b
        self.jt = self.jet('jt', self.w, g); self.drops = self.bubbles(90, g, 3, (.0007, .0024))
        gl = self.glassw = empty('glass', g, (0, -.155, -.128)); q = 1.0
        lathe('gls', [(.0001, 0), (.0285, 0), (.0290, .0001), (.0302, .0010), (.0306, .0022), (.0307, .0030), (.0364, .1170), (.0365, .1180), (.0360, .1192), (.0352, .1190), (.0349, .1180), (.0348, .1170), (.0296, .0125), (.0290, .0105), (.0275, .0096), (.0260, .0094), (.0001, .0094)], clear_glass('glassr', 1.22, '#fafdfd'), gl, 96)
        nr, na = 26, 96; self.gn = (nr, na)
        self.gwat = mesh('gw', [(0, 0, 0)] * ((nr + 14) * na), [(i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na) for i in range(nr + 13) for j in range(na)], clear_glass('waterr', 1.14, '#f3fbfd'), gl); self.gbub = self.bubbles(150, gl, 6, (.0005, .0016))
        self.set_(g, [((-.6, -.7, .75), (0, -.1, .05), 16, .4, '#ffe6c4'), ((.7, -.35, .5), (0, -.15, .05), 8, .35, '#cfe3ff'), ((0, -1.2, .4), (0, 0, .05), 5, .8, '#ffffff')], False)

    def pour(self, u, level_glass=None):
        """The stream into the bowl, or into the glass."""
        top = Vector((0, -.155, .097))
        if level_glass is None:
            z1 = -.098; path = lambda t: (0, -.155 , .097 + (z1 - .097) * (t ** 1.0)); d = np.hypot(self.px, self.py - .035)
            z = .036 + .0030 * np.sin(d * 190 - u * 26) * np.exp(-d * 16) + .0008 * np.sin(self.px * 90 + u * 5) * np.sin(self.py * 80 - u * 4) + .006 * np.exp(-(d / .012) ** 2)
            lift(self.pool, self.px, self.py, np.where(np.hypot(self.px, self.py) < .133, z, -.05 * 0 + .010 if False else .012))
        else:
            z1 = -.128 + .010 + level_glass; path = lambda t: (0, -.155, .097 + (z1 - .008 - .097) * t)
        self.run_jet(self.jt, path, lambda t: .0092 * (1 - .42 * t ** .6), u, .16, 7, 14)
        for i, (o, (a, b, c, d_)) in enumerate(self.drops):
            t = (u * 1.7 + a) % 1.0 * .32; an = 6.2832 * b; v = .10 + .28 * c; r = .008 + v * t; h = (.5 + .75 * d_) * t - 4.9 * t * t
            lim = .031 if level_glass is not None else .125
            o.location = (r * math.cos(an), -.155 + r * math.sin(an), z1 + h) if h > -.002 and r < lim else (0, 0, -20)

    # ---------- the tank on the roof ----------
    def make_tank(self, g):
        before = set(bpy.data.objects); self.street()
        for o in [o for o in bpy.data.objects if o not in before]:
            if o.parent is None: o.location += AT['tank'] + Vector((0, 4, -9.0))
        slab('far', (-70, -40, -9.3), (70, 90, -9.1), boxmap('dirt', 'dirt_floor', 6, 1.3, .7), .01, g)
        roof = bumpy(boxmap('rooft', 'concrete_floor_worn_001', 2.2, 1.7, .5), 40, .5, .004)
        slab('rf', (-5, -5, -.2), (5, 4.2, 0), roof, .01, g)
        for lo, hi in (((-5, 4.0, 0), (5, 4.2, .85)), ((-5, -5, 0), (-4.8, 4.2, .85)), ((4.8, -5, 0), (5, 4.2, .85))): slab('pr', lo, hi, self.plas, .012, g); slab('cp', (lo[0] - .04, lo[1] - .04, .85), (hi[0] + .04, hi[1] + .04, .91), self.conc, .01, g)
        for x in (-.52, .30):      # block stand
            for i in range(3): slab('bl', (x, -.62 + i * .42, 0), (x + .20, -.62 + i * .42 + .40, .20), self.conc, .008, g)
        t = self.tk = empty('tk', g, (0, 0, .20)); a0, a1 = 0, math.pi
        prof = [(.001, 0), (.60, 0), (.635, .02)]
        for i in range(8): z = .10 + i * .115; prof += [(.635, z), (.655, z + .02), (.655, z + .050), (.635, z + .070)]
        prof += [(.635, 1.05), (.60, 1.12), (.34, 1.22), (.31, 1.225), (.31, 1.27), (.295, 1.27), (.295, 1.21), (.59, 1.105), (.617, 1.045)]
        for i in reversed(range(8)): z = .10 + i * .115; prof += [(.617, z + .070), (.637, z + .050), (.637, z + .02), (.617, z)]
        prof += [(.617, .028), (.59, .018), (.001, .018)]
        sh = turned('shell', prof, self.poly, t, a0, a1, 72); sh.data.materials.append(mat('lining', '#e8eef0', .45)); np_, k0 = len(prof), prof.index((.295, 1.27))
        for i, p in enumerate(sh.data.polygons[:-2]): p.material_index = int(i % np_ >= k0)
        light('tl', 'AREA', AT['tank'] + Vector((0, .15, 1.36)), AT['tank'] + Vector((0, 0, .2)), 9, .35, '#fff3df'); light('tl2', 'AREA', AT['tank'] + Vector((-.5, -2.2, 1.5)), AT['tank'] + Vector((0, 0, .8)), 30, .7, '#eef6ff')
        for a in (a0, a1): pass
        turned('lid', [(.001, 1.265), (.325, 1.262), (.335, 1.255), (.335, 1.235), (.342, 1.235), (.342, 1.262), (.325, 1.278), (.001, 1.300)], self.poly, t, a0, a1, 60)
        nr, na = 70, 150; q = [(.612 * i / (nr - 1), math.pi * j / (na - 1)) for i in range(nr) for j in range(na)]
        self.tx, self.ty = (np.array([a * f(b) for a, b in q]) for f in (math.cos, math.sin))
        self.tw = mesh('tw', [(x, y, 0) for x, y in zip(self.tx, self.ty)], [(i * na + j, (i + 1) * na + j, (i + 1) * na + j + 1, i * na + j + 1) for i in range(nr - 1) for j in range(na - 1)], self.wd, t)
        self.twall = self.jet('tws', self.wd, t, 6, 64)
        self.tface = mesh('tf', [(0, 0, 0)] * 6, [(0, 1, 2, 3), (1, 4, 5, 2)], self.wd, t)
        # float valve: brass body through the wall, arm, copper-red ball
        z = 1.00; fv = self.fv = empty('fv', t, (.30, .34, z)); fv.rotation_euler.z = 0
        sweep('in', [(.40, 0, 0), (.03, 0, 0)], .013, self.brass, sides=20, parent=fv); lathe('nut', [(.013, 0), (.026, 0), (.026, .012), (.013, .012)], self.brass, fv, 6).rotation_euler.y = math.pi / 2
        sweep('body', [(.05, 0, 0), (-.02, 0, 0)], .019, self.brass, sides=24, parent=fv); sweep('out', [(0, 0, 0), (0, 0, -.05)], .0105, self.brass, sides=20, parent=fv)
        ar = self.arm = empty('arm', fv, (-.02, 0, .004)); sweep('rod', [(0, 0, 0), (-.05, 0, .004), (-.44, 0, -.012)], .0042, self.brass, sides=12, parent=ar); ball('fl', .078, (-.50, 0, -.014), mat('floatb', '#d0532a', .3, coat=.6), ar, (1, 1, .88), 40)
        turned('seam', ring(.0775, .0795, -.0165, -.0115), mat('floatb', '#d0532a', .3), ar).location = (-.50, 0, 0)
        self.tj = self.jet('tj', self.w, t, 50, 18); self.tb = self.bubbles(120, t, 9, (.002, .007))
        for zz, y in ((.10, -.0),):    # the way out, low down
            sweep('outp', arc([(.60, .20, .09), (.95, .20, .09), (.95, .20, -.10), (.95, 2.2, -.10)], .05), .021, self.ppr, sides=20, parent=t); q = turned('fl', ring(.02, .046, 0, .014), self.brass, t, seg=6); q.location, q.rotation_euler.y = (.66, .20, .09), math.pi / 2
        W_.pipe('sup', .016, [Vector((1.6, .34, 0)) + AT['tank'], Vector((1.15, .34, 0)) + AT['tank'], Vector((1.15, .34, 1.2)) + AT['tank'], Vector((.70, .34, 1.2)) + AT['tank']], self.ppr, .05)
        q = asset('exterior_aircon_unit', (-2.6, 2.6, 0), .5, 1); q.parent = g
        # dish on its mast
        d = empty('dish', g, (2.9, 2.7, 1.1)); d.rotation_euler = (.9, 0, .7); q = lathe('di', [(.001, 0)] + [(.06 * i, .0036 * i * i * .6) for i in range(1, 9)], mat('dishm', '#d9d8d2', .5), d, 48); sweep('ms', [(2.9, 2.75, 0), (2.9, 2.75, 1.1)], .025, self.galv, sides=12, parent=g); sweep('lnb', [(0, .4, .12), (0, 0, .42)], .010, self.galv, sides=8, parent=d); ball('ln', .03, (0, 0, .42), self.ppr, d)

    # ---------- the ball valve ----------
    def make_valve(self, g):
        a0, a1 = math.radians(20), math.radians(270)      # the quarter towards the camera is cut away
        x = empty('x', g); x.rotation_euler = (0, math.pi / 2, 0)       # turned about the pipe's line
        r = .0115
        body = [(r, -.030), (r, -.024), (.0205, -.018), (.0205, .018), (r, .024), (r, .030), (.0115, .062), (.0150, .062), (.0150, .060), (.0195, .058), (.0195, .036), (.0225, .032), (.0285, .022), (.0295, 0), (.0285, -.022), (.0225, -.032), (.0195, -.036), (.0195, -.058), (.0150, -.060), (.0150, -.062), (.0115, -.062)]
        self.body = turned('bd', body, self.cut, x, math.radians(302), math.radians(552), 72); self.body.data.materials.append(self.brass)
        for p in self.body.data.polygons[:-2]: p.material_index = 1 if (Vector(p.center.xy).length > .0152) else 0
        for s in (-1, 1):
            turned('seat', [(r, s * .0150), (.0185, s * .0095), (.0203, s * .0105), (.0203, s * .0175), (r, s * .0205)], mat('ptfe', '#f3f3ef', .5), x, math.radians(302), math.radians(552), 60)
            sw = turned('hex', ring(.0150, .0265, s * .046 - .009, s * .046 + .009), self.brass, x, seg=6)
            turned('ppr', ring(.0115, .0185, s * .058 if s > 0 else -.40, .40 if s > 0 else -.058), self.ppr, x, math.radians(302), math.radians(552), 48)
        b = self.ball = empty('ball', g)
        n, m = 40, 72; v, f = [], []                    # the ball with its bore
        bo = .0110; th0 = math.asin(bo / .0190)
        for i in range(n + 1):
            th = th0 + (math.pi - 2 * th0) * i / n; v += [(.0190 * math.cos(th), .0190 * math.sin(th) * math.cos(6.2832 * j / m), .0190 * math.sin(th) * math.sin(6.2832 * j / m)) for j in range(m)]
        for i in range(n):
            for j in range(m): f.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
        for j in range(m): f.append((j, n * m + j, n * m + (j + 1) % m, (j + 1) % m))
        q = mesh('bl', v, f, self.chrome, b)
        for p in q.data.polygons[-m:]: p.use_smooth = True
        lathe('stem', [(.001, .017), (.0055, .017), (.0055, .046), (.001, .046)], self.brass, g, 32); turned('neck', [(.0057, .024), (.012, .024), (.012, .036), (.0095, .040), (.0057, .040)], self.brass, g, 0, 6.2832, 40); turned('or', ring(.0056, .0080, .031, .034), self.rubber, g)
        h = self.hand_ = empty('hnd', g, (0, 0, .044)); slab('hl', (-.012, -.011, 0), (.100, .011, .0026), self.red, .0010, h); prism('hr', [(.020, 0), (.100, 0), (.100, .010), (.028, .010)], -.011, -.0085, self.red, h, .001, 2); prism('hr', [(.020, 0), (.100, 0), (.100, .010), (.028, .010)], .0085, .011, self.red, h, .001, 2)
        turned('nt', ring(.003, .0085, .0026, .0085), self.galv, h, seg=6); lathe('bt', [(.001, .0115), (.0035, .0110), (.0035, .0026)], self.galv, h, 20)
        self.vj = self.jet('vj', self.wd, g, 110, 26); self.vb = self.bubbles(170, g, 4, (.0005, .0019))
        self.set_(g, [((-.25, -.35, .35), (0, 0, 0), 5.0, .16, '#ffe2bb'), ((.35, .15, .25), (0, 0, 0), 3.2, .14, '#bcd6ff'), ((.05, -.45, -.05), (0, 0, 0), 1.6, .3, '#ffffff')])

    # ---------- inside the pipe ----------
    def pipe_c(self, s): return Vector((.05 * math.sin(s * 3.1) + .02 * math.sin(s * 7.7), s, .035 * math.sin(s * 2.3 + 1)))

    def make_inside(self, g):
        n, m, r, L = 460, 60, .020, 2.3; v, f = [], []
        for i in range(n):
            c = self.pipe_c(L * i / (n - 1))
            for j in range(m):
                a = 6.2832 * j / m; q = r * (1 + .014 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, i * .05)))) * (1.07 if i % 92 < 4 else 1); v.append((c.x + q * math.cos(a), c.y, c.z + q * math.sin(a)))
        for i in range(n - 1):
            for j in range(m): f.append((i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m))
        w = mat('bore', '#7fb4c6', .16, coat=.5); nn, l = w.node_tree.nodes, w.node_tree.links; b = nn['Principled BSDF']
        # moving light on the wall, like sun through ripples
        co, vo, rp, mp = nn.new('ShaderNodeNewGeometry'), nn.new('ShaderNodeTexVoronoi'), nn.new('ShaderNodeValToRGB'), nn.new('ShaderNodeMapping')
        vo.feature = 'F1'; vo.inputs['Scale'].default_value = 60; vo.voronoi_dimensions = '4D'; self.cw = vo.inputs['W']; mp.inputs['Scale'].default_value = (1, .42, 1); self.cm = mp.inputs['Location']
        e = rp.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .50, (.01, .05, .08, 1), .98, (.55, .95, 1, 1)
        l.new(co.outputs['Position'], mp.inputs[0]); l.new(mp.outputs[0], vo.inputs['Vector']); l.new(vo.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9
        # the pattern is costly, so only the eye sees it; bounced light meets a plain wall (it took four minutes a frame otherwise)
        w.cycles.emission_sampling = 'NONE'
        lp, mx, pl = nn.new('ShaderNodeLightPath'), nn.new('ShaderNodeMixShader'), nn.new('ShaderNodeEmission'); df, ad = nn.new('ShaderNodeBsdfDiffuse'), nn.new('ShaderNodeAddShader')
        df.inputs[0].default_value = b.inputs['Base Color'].default_value; pl.inputs[0].default_value, pl.inputs[1].default_value = (.12, .30, .36, 1), .9
        l.new(df.outputs[0], ad.inputs[0]); l.new(pl.outputs[0], ad.inputs[1])
        l.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); l.new(ad.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], nn['Material Output'].inputs[0])
        mesh('bore', v, f, w, g)
        self.ib = self.bubbles(420, g, 8, (.0003, .0016)); end = self.pipe_c(L - .02)
        ball('sun', .012, end, mat('glow', '#dff6ff', .5, emit=26), g, (1, .2, 1), 20)
        self.lamp = light('il', 'POINT', AT['inside'], AT['inside'] + Vector((0, 1, 0)), .065, .01, '#d5f2ff')

    # ---------- the light well ----------
    def make_shaft(self, g):
        br = boxmap('nbrick', 'red_brick_03', 1.6, 1.5, .85); rend = bumpy(boxmap('shaftp', 'rough_plaster_03', 1.8, 1.25, .5), 60, .4)
        H0, H1 = -7, 4
        slab('bk', (-1.3, 0, H0), (1.3, .15, H1), rend, 0, g); slab('lf', (-1.45, -2.4, H0), (-1.3, .15, H1), br, 0, g); slab('rt', (1.3, -2.4, H0), (1.45, .15, H1), rend, 0, g)
        for z in (-6, -3, 0, 3): slab('sl', (-1.3, -.02, z - .12), (1.3, .02, z + .08), self.conc, .004, g)
        fr = mat('winf', '#d8d9d6', .4); gls = mat('wing', '#27343b', .08, coat=1)
        for z in (-5, -2, 1):       # bathroom windows
            slab('wf', (.45, -.035, z), (1.05, .01, z + .62), fr, .004, g); slab('wg', (.49, -.045, z + .04), (.735, -.02, z + .58), gls, .001, g); slab('wg', (.765, -.045, z + .04), (1.01, -.02, z + .58), gls, .001, g); slab('ws', (.40, -.09, z - .05), (1.10, .02, z), self.conc, .005, g)
        self.risers = []
        for i, (x, r, m, band) in enumerate(((-.42, .020, self.ppr, self.blue), (-.30, .016, self.ppr, self.red), (-.02, .055, bumpy(mat('pvc', '#8b9298', .38), 60, .06), None), (.20, .038, bumpy(mat('pvc', ''), 60, .06) if False else bpy.data.materials['pvc'], None))):
            sweep('ri', [(x, -.075, H0), (x, -.075, H1)], r, m, sides=36, parent=g)
            for k in range(11):
                z = H0 + .35 + k * 1.0
                turned('cl', ring(r + .0004, r + .0032, z - .011, z + .011), self.galv, g).location = (x, -.075, 0); turned('rb', ring(r - .0004, r + .0016, z - .013, z + .013), self.rubber, g).location = (x, -.075, 0)
                sweep('st', [(x, -.075 + r, z), (x, .0, z)], .0045, self.galv, sides=10, parent=g)
                for s in (-1, 1): slab('er', (x + s * (r + .003) - .0014 - (.012 if s < 0 else 0), -.078, z - .009), (x + s * (r + .003) + .0014 + (.012 if s > 0 else 0), -.072, z + .009), self.galv, .0006, g); q = turned('hx', ring(.001, .0052, 0, .004), self.galv, g, seg=6); q.rotation_euler, q.location = (math.pi / 2, 0, 0), (x + s * (r + .009), -.078, z)
                if band: turned('bd', ring(r, r + .0007, z + .42, z + .45), band, g).location = (x, -.075, 0)
                if k % 3 == 1: turned('co', ring(r, r * 1.22, z + .20, z + .20 + r * 2.4), m, g).location = (x, -.075, 0)
        for z in (-4.3, -1.3, 1.7):    # branches into each flat
            for x, r, zz in ((-.42, .013, z), (-.30, .013, z + .07)): sweep('br', arc([(x, -.075, zz), (x, -.125, zz), (.62, -.125, zz), (.62, .02, zz)], .03), r, self.ppr, sides=20, parent=g); turned('te', ring(.0, 1.35 * (.020 if x < -.4 else .016), zz - .03, zz + .03), self.ppr, g).location = (x, -.075, 0)
        for i in range(3): W_.pipe('cab', .005 + .001 * i, [AT['shaft'] + Vector((-.75 - .03 * i + .02 * math.sin(k * 1.3 + i), -.03 - .01 * math.sin(k * 2 + i), H0 + k * .8)) for k in range(14)], self.rubber, .1)
        for z in (-3.9, 2.2): q = asset('exterior_aircon_unit', (-.95, -.30, z), 0, .8); q.parent = g
        light('sh', 'AREA', AT['shaft'] + Vector((-.2, -1.6, 3.4)), AT['shaft'] + Vector((-.1, 0, -.8)), 190, 1.0, '#fff0d8'); light('sh2', 'AREA', AT['shaft'] + Vector((.8, -2.2, -1.5)), AT['shaft'] + Vector((-.2, 0, -1.6)), 34, 1.0, '#cfe2ff'); light('sh3', 'AREA', AT['shaft'] + Vector((-.9, -1.8, -4)), AT['shaft'] + Vector((-.2, 0, -3.6)), 30, .8, '#ffe9c8')

    # ---------- the filter ----------
    def make_filter(self, g):
        head = [(.001, .20), (.060, .20), (.066, .206), (.066, .236), (.052, .252), (.001, .254)]
        lathe('hd', head, self.blue, g, 72); turned('col', [(.060, .188), (.069, .188), (.069, .212), (.060, .212)], self.blue, g, seg=72)
        for i in range(36): a = i / 36 * 6.2832; around('rib', (.0675, -.0022, .188), (.0720, .0022, .212), self.blue, .0008, g, a)
        for s in (-1, 1): q = turned('po', [(.0115, .040), (.022, .040), (.022, .078), (.0115, .078)], self.blue, g); q.rotation_euler.y, q.location = s * math.pi / 2, (0, 0, .226); q = turned('nut', ring(.0115, .0215, .078, .100), self.brass, g, seg=6); q.rotation_euler.y, q.location = s * math.pi / 2, (0, 0, .226); sweep('pp', [(s * .09, 0, .226), (s * .6, 0, .226)], .0160, self.ppr, sides=28, parent=g)
        turned('cup', [(.0555, .204), (.0595, .204), (.0585, .02), (.050, -.004), (.030, -.014), (.001, -.016), (.001, -.012), (.029, -.010), (.047, 0), (.0545, .022)], self.clear, g, seg=72)
        for i in range(10): a = i / 10 * 6.2832; around('cr', (.0580, -.0012, .02), (.0608, .0012, .185), self.clear, .0006, g, a)
        # wound cartridge: yarn crossing over itself
        yarn = bumpy(speckled('yarn', '#e9e3d2', '#ddd4bd', '#f3efe3', 60, .95, 0, .8, .001), 900, 1, .001); self.dirty_m, self.dk = coating('muck', 2, .20, .0, bumpy(mat('muckm', '#8a6a3d', .95), 300, 1, .002), 62, 40)
        lathe('core', [(.001, .008), (.0285, .008), (.0285, .192), (.001, .192)], yarn, g, 48)
        for s in (-1, 1):
            for k in range(8): sweep('yn', [(.0300 * math.cos(s * a + k * .785), .0300 * math.sin(s * a + k * .785), .010 + .180 * a / 7.5) for a in [i / 60 * 7.5 for i in range(61)]], .0021, yarn, sides=7, parent=g)
        lathe('muck', [(.0312, .012), (.0322, .10), (.0312, .188)], self.dirty_m, g, 64)
        for z in (.002, .193): lathe('end', [(.001, z), (.031, z), (.032, z + .003), (.031, z + .006), (.001, z + .006)], self.rubber, g, 48)
        r = random.Random(4); grit = [ball('gt', 1, (0, 0, -20), mat(f'grit{i}', c, .9), g, (1, 1, .7), 6) for i, c in enumerate(('#6b4a24', '#a07b45', '#3c2f22'))]
        for q in grit: q.scale = (.0001,) * 3
        self.grit = [(copy(r.choice(grit), (0, 0, -20), (r.random() * 6,) * 3, g, (r.uniform(.0007, .0019),) * 3), [r.random() for _ in range(5)]) for _ in range(520)]
        # gauge
        d = self.gauge = empty('gauge', g, (0, -.004, .285)); q = lathe('gb', [(.001, .010), (.024, .010), (.026, .008), (.026, -.006), (.0235, -.008), (.0235, -.005)], self.chrome, d, 56); q.rotation_euler.x = -math.pi / 2; q = lathe('gf', [(.001, -.0035), (.0236, -.0035)], mat('dial', '#f6f5f0', .5), d, 48); q.rotation_euler.x = -math.pi / 2
        for i in range(21): a = math.radians(225 - i * 13.5); L = .004 if i % 5 == 0 else .002; around('tk', (-.0004, -.0042, .0205 - L), (.0004, -.0038, .0205), self.red if i > 15 else self.rubber, 0, d, -(a - math.pi / 2), 1)
        nd = self.needle = empty('nd', d, (0, -.0052, 0)); slab('n', (-.0006, -.0003, -.004), (.0006, .0003, .0165), self.red, 0, nd); lathe('nc', [(.001, .001), (.0022, .001), (.0022, -.001)], self.rubber, d, 20).rotation_euler.x = math.pi / 2; sweep('gs', [(0, 0, -.024), (0, .004, -.036)], .005, self.brass, sides=8, parent=d)
        self.fb = self.bubbles(80, g, 7, (.0006, .0019))
        self.set_(g, [((-.45, -.55, .55), (0, 0, .11), 11, .22, '#ffe6c6'), ((.45, .25, .30), (0, 0, .10), 9, .22, '#c3dcff'), ((.0, .45, .12), (0, 0, .10), 5, .35, '#eaf6ff'), ((.2, -.8, .1), (0, 0, .1), 3, .5, '#ffffff')])

    # ---------- the heater ----------
    def make_heater(self, g):
        a0, a1 = math.radians(-22), math.radians(202); foam = bumpy(speckled('foam', '#e2b64a', '#d1a23a', '#efc967', 240, .95, 0, 1, .002), 300, 1, .003)
        turned('sh', [(.205, .02), (.210, .02), (.210, .66), (.205, .66)], self.white, g, a0, a1, 72); turned('st', [(.001, .665), (.12, .668), (.19, .672), (.210, .66), (.207, .655), (.12, .662), (.001, .659)], self.white, g, a0, a1, 72); turned('sb', [(.03, .012), (.19, .012), (.210, .02), (.205, .026), (.03, .018)], self.white, g, a0, a1, 72)
        turned('fo', [(.158, .10), (.2045, .026), (.2045, .655), (.10, .657), (.001, .657), (.001, .618), (.10, .610), (.140, .590), (.158, .56)], foam, g, a0, a1, 72); turned('fo2', [(.045, .020), (.2045, .020), (.2045, .10), (.158, .10), (.140, .072), (.10, .055), (.045, .050)], foam, g, a0, a1, 72)
        turned('tn', [(.154, .10), (.158, .10), (.158, .56), (.140, .590), (.10, .610), (.001, .618), (.001, .614), (.099, .606), (.137, .587), (.154, .558)], self.inox, g, a0, a1, 72); turned('tn2', [(.045, .046), (.10, .051), (.140, .070), (.158, .10), (.154, .10), (.137, .074), (.099, .055), (.045, .050)], self.inox, g, a0, a1, 72)
        fl = turned('fln', [(.012, .030), (.060, .030), (.060, .044), (.012, .044)], self.galv, g)
        for i in range(6): a = i * 1.0472; q = turned('bo', ring(.001, .006, .022, .030), self.galv, g, seg=6); q.location = (.050 * math.cos(a), .050 * math.sin(a), 0)
        self.hot = mat('elem', '#7d3a22', .4, .6, emit=1).node_tree.nodes['Principled BSDF']; e = bpy.data.materials['elem']
        for a in (0, 1.5708): 
            q = empty('el', g); q.rotation_euler.z = a + .3; sweep('el', arc([(-.030, 0, .040), (-.030, 0, .11), (-.048, 0, .14), (-.048, 0, .33), (.048, 0, .33), (.048, 0, .14), (.030, 0, .11), (.030, 0, .040)], .03, 7), .0050, e, sides=16, parent=q)
        coil(.030, .0042, .13, .30, 7, e, g)
        sweep('an', [(.085, .04, .60), (.085, .04, .25)], .011, bumpy(mat('anode', '#a9aeb0', .8, .5), 200, 1, .003), sides=16, parent=g)
        sweep('ci', [(-.10, .05, -.12), (-.10, .05, .13)], .0095, self.ppr, sides=20, parent=g); sweep('ho', [(.10, -.0, -.12), (.10, .06, -.0), (.10, .06, .555)], .0095, self.inox, sides=20, parent=g)
        for x, y, m in ((-.10, .05, self.blue), (.10, .06, self.red)): turned('rg', ring(.0095, .014, -.030, -.012), m, g).location = (x, y, 0)
        self.hw = self.jet('hw', self.wd, g, 40, 60); m = self.wd.copy(); self.hw.data.materials.clear(); self.hw.data.materials.append(m)
        n, l = m.node_tree.nodes, m.node_tree.links; tr = next(q for q in n if q.type == 'BSDF_TRANSPARENT'); co, sp, rp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValToRGB'); el = rp.color_ramp.elements; self.front = n.new('ShaderNodeMath'); self.front.operation = 'MULTIPLY_ADD'
        el[0].color, el[1].color = srgb('#c4e6f3'), srgb('#fde3d6'); el[0].position, el[1].position = .40, .60; self.front.inputs[1].default_value = 1.6; self.front.inputs[2].default_value = 0
        l.new(co.outputs['Object'], sp.inputs[0]); l.new(sp.outputs[2], self.front.inputs[0]); l.new(self.front.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], tr.inputs[0])
        co = []
        for i in range(40):
            t = i / 39; z = .056 + .54 * t; r = .1525 * min(1, math.sqrt(max(0, 1 - max(0, (t - .90) / .13) ** 2)), math.sqrt(max(.2, 1 - max(0, (.08 - t) / .11) ** 2)))
            for j in range(60): a = 6.2832 * j / 60; co += [r * math.cos(a), r * math.sin(a), z]
        self.hw.data.vertices.foreach_set('co', co)
        self.hb = self.bubbles(260, g, 12, (.0010, .0040))
        self.set_(g, [((-.6, -.9, .9), (0, 0, .3), 26, .4, '#ffe6c6'), ((.8, .1, .5), (0, 0, .3), 20, .4, '#c3dcff'), ((.1, -1.2, .15), (0, 0, .3), 9, .6, '#ffffff')], col='#4a3c37', far=9)       # far enough that the heater's shadow falls out of the picture
        self.heat = light('heat', 'POINT', AT['heater'] + Vector((0, -.07, .22)), AT['heater'], .0, .04, '#ff8a3c')

    # ---------- behind the tiles ----------
    def make_wall(self, g):
        # brick, render, tile: each stops short of the next so the build-up shows
        r = random.Random(3); y0 = 0
        for j in range(26):
            for i in range(-1, 8):
                x = -1.0 + i * .26 + (.13 if j % 2 else 0); z = -.75 + j * .073
                slab('bk', (x + .005, y0, z + .005), (x + .255, y0 + .12, z + .068), self.brk, .004, g)
        slab('mo', (-1.1, y0 + .006, -.75), (1.1, y0 + .1, 1.15), self.mortar, 0, g)
        for lo, hi in (((-1.1, -.75), (1.1, -.30)), ((-1.1, .52), (1.1, 1.15)), ((-1.1, -.30), (-.36, .52)), ((.36, -.30), (1.1, .52))): slab('pl', (lo[0], y0 - .022, lo[1]), (hi[0], y0 + .002, hi[1]), self.plas, .004, g)
        for x0, x1, z0, z1 in ((-1.1, 1.1, -.76, -.34), (-1.1, 1.1, .56, 1.15), (-1.1, -.42, -.34, .56), (.42, 1.1, -.34, .56)): o = M_.fingers(x0, x1, z0, z1, y0 - .024, self.glaze); o.parent = g; slab('gt', (x0, y0 - .029, z0), (x1, y0 - .022, z1), mat('wjm', '#a9a698', .9), 0, g)
        y = -.012; foam = bumpy(speckled('insul', '#c9352b', '#b82c24', '#d8483c', 200, .9, 0, .6, .001), 300, .8, .002); blu = bumpy(speckled('insulb', '#2c62ad', '#255597', '#3a73c2', 200, .9, 0, .6, .001), 300, .8, .002)
        for s, ins in ((-1, foam), (1, blu)):
            sweep('pp', arc([(s * .19, y, -.31), (s * .19, y, .02), (s * .075, y, .02)], .03), .0100, self.ppr, sides=24, parent=g); sweep('in', [(s * .19, y, -.299), (s * .19, y, -.06)], .0185, ins, sides=28, parent=g); ball('el', .0165, (s * .19, y, .02), self.ppr, g, (1.1, 1, 1.1), 24)
            q = turned('nu', ring(.010, .0185, 0, .020), self.brass, g, seg=6); q.location, q.rotation_euler.y = (s * .100 - .010, y, .02), math.pi / 2
            for z in (-.36, -.10, .30): pass
        sweep('up', [(0, y, .05), (0, y, .56)], .0100, self.ppr, sides=24, parent=g)
        slab('bx', (-.075, y - .024, -.035), (.075, y + .022, .075), self.brass, .010, g); q = lathe('ct', [(.001, .0), (.030, 0), (.030, .030), (.026, .034), (.001, .034)], self.brass, g, 48); q.rotation_euler.x, q.location = math.pi / 2, (0, y - .020, .020)
        q = lathe('cs', [(.001, .034), (.019, .034), (.019, .060), (.001, .060)], mat('cart', '#e7e4dc', .4), g, 40); q.rotation_euler.x, q.location = math.pi / 2, (0, y - .020, .020); sweep('pin', [(0, y - .078, .020), (0, y - .105, .020)], .0045, self.brass, sides=12, parent=g)
        for s in (-1, 1):
            for z in (-.24, .16 if False else -.13): sweep('cl', arc([(s * .19 - .035, -.002, z), (s * .19 - .022, y - .022, z), (s * .19 + .022, y - .022, z), (s * .19 + .035, -.002, z)], .012), .0022, self.galv, sides=8, parent=g)
        sweep('cl', arc([(-.030, -.002, .34), (-.014, y - .013, .34), (.014, y - .013, .34), (.030, -.002, .34)], .008), .0022, self.galv, sides=8, parent=g)
        self.pulse = [[ball('ps', .0118, (0, 0, -20), mat(f'pl{k}', c, .4, emit=7), g, (1, 1, 1.8), 14) for _ in range(5)] for k, c in enumerate(('#ff5a3a', '#49a6ff', '#ffc9b8'))]
        self.set_(g, [((-.8, -1.1, 1.0), (0, 0, .05), 26, .5, '#ffe4c0'), ((.9, -.7, .3), (0, 0, .05), 9, .5, '#cfe3ff')], False)
        slab('ck', (-3, -3, -.8), (3, 1, -.75), self.studio, 0, g)

    # ---------- the mixer's heart ----------
    def make_mixer(self, g):
        P = self.mx = {}
        def part(k, z): e = empty(k, g, (0, 0, z)); P[k] = (e, z); return e
        b = part('body', 0); turned('bd', [(.0195, .060), (.0245, .060), (.0245, -.12), (.001, -.12), (.001, .018), (.0195, .018)], self.cut, b, math.radians(-10), math.radians(215), 72); o = self.last_body = b.children[0]; o.data.materials.append(self.chrome)
        for p in o.data.polygons[:-2]: p.material_index = int(Vector(p.center.xy).length > .0240)
        for s, m in ((-1, self.red), (1, self.blue)): sweep('ch', [(s * .0085, .002, -.119), (s * .0085, .002, .0185)], .0045, m, sides=20, parent=b)
        sweep('sp', arc([(0, .010, .0), (0, .075, .030), (0, .150, .030)], .03, 8), .0115, self.chrome, sides=28, parent=b)
        c = part('base', .020); lathe('cb', [(.001, 0), (.0185, 0), (.0190, .001), (.0190, .012), (.001, .012)], mat('cart', '#e7e4dc', .4), c, 60)
        for x, y in ((-.0085, .002), (.0085, .002), (0, -.009)): turned('or', ring(.0042, .0062, -.0012, .0008), self.rubber, c).location = (x, y, 0)
        def disc(e, holes, th):
            """A ceramic disc with real openings."""
            v, f, n = [], [], 90; g_ = 34
            o, x, y = field('dc', (150, 150), -.0165, .0165, -.0165, .0165, self.cer); o.parent = e
            rr = np.hypot(x, y); inside = rr > .0162
            for hx, hy, ax, ay in holes: inside |= ((x - hx) / ax) ** 2 + ((y - hy) / ay) ** 2 < 1
            bad = set(np.nonzero(inside)[0].tolist()); import bmesh
            bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bad], context='VERTS'); bm.to_mesh(o.data); bm.free()
            s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness, s.offset = th, 1
            turned('rim', ring(.0160, .0168, 0, th), self.cer, e)
        d1 = part('d1', .032); disc(d1, [(-.0082, .003, .0040, .0052), (.0082, .003, .0040, .0052), (0, -.0088, .0066, .0034)], .0032)
        d2 = part('d2', .0353); self.d2 = empty('d2i', d2); disc(self.d2, [(0, .0015, .0098, .0062)], .0034)
        h = part('house', .030); turned('hs', [(.0172, 0), (.0190, 0), (.0190, .020), (.0130, .026), (.0070, .026), (.0070, .0225), (.0125, .0225), (.0172, .0185)], mat('cartc', '#cfd6d9', .3, coat=.5), h, math.radians(-10), math.radians(215), 60)
        s = part('stem', .048); self.stem = empty('st', s); prism('pn', [(-.0035, -.006), (.0035, -.006), (.0035, .026), (-.0035, .026)], -.0035, .0035, self.brass, self.stem, .0006, 2); ball('sb', .0062, (0, 0, 0), self.cer, self.stem, (1, 1, 1), 24)
        n = part('nut', .056); turned('nt', [(.0125, 0), (.0240, 0), (.0240, .003), (.0225, .0045), (.0225, .010), (.0125, .010)], self.brass, n, seg=72)
        for i in range(48): around('kn', (.0236, -.0006, .0002), (.0248, .0006, .0030), self.brass, .0002, n, i / 48 * 6.2832)
        l_ = part('lever', .070); self.lv = empty('lvi', l_); lathe('cap', [(.0225, -.006), (.0240, -.006), (.0240, .010), (.0190, .019), (.001, .021), (.001, .018), (.018, .016), (.0225, .008)], self.chrome, self.lv, 72); sweep('lv', arc([(0, -.004, .013), (0, -.050, .030), (0, -.105, .034)], .02, 6), .0052, self.chrome, sides=20, parent=self.lv)
        lathe('dot', [(.001, .0212), (.004, .0208)], self.red, self.lv, 20)
        self.mb = [self.jet('mj', m, g, 40, 14) for m in (self.wh, self.wd)]
        self.gap = {'base': .022, 'd1': .044, 'd2': .064, 'house': .088, 'stem': .112, 'nut': .130, 'lever': .150}
        self.set_(g, [((-.35, -.45, .50), (0, 0, .12), 8.5, .2, '#ffe2bb'), ((.45, .15, .35), (0, 0, .12), 7, .2, '#bcd6ff'), ((-.10, -.6, .10), (0, 0, .08), 7, .35, '#ffffff')])

    # ---------- the aerator ----------
    def make_aerator(self, g):
        P = self.ae = {}
        def part(k, z): e = empty(k, g, (0, 0, z)); P[k] = (e, z); return e
        sweep('sp', arc([(0, .30, .16), (0, .0, .16), (0, 0, .034)], .055, 12), .0128, self.chrome, sides=36, parent=g); turned('sl', [(.0098, .034), (.0128, .034), (.0128, .026), (.0118, .026), (.0118, .016), (.0098, .016)], self.chrome, g, seg=64)
        for i in range(4): turned('thr', [(.0117, .0165 + i * .0024), (.0124, .0177 + i * .0024), (.0117, .0189 + i * .0024)], self.brass, g, seg=56)
        w = part('wash', .0140); turned('ws', ring(.0072, .0112, 0, .0018), self.rubber, w)
        s1 = part('s1', .0110); mm = self.inox
        def mesh_(e, r, step, th):
            k = int(r / step)
            for i in range(-k, k + 1):
                q = i * step; h = math.sqrt(max(0, r * r - q * q))
                if h < .001: continue
                for ax in (0, 1):
                    pts = [((t, q) if ax == 0 else (q, t)) + (th * .8 * (1 if (int(round(t / step)) + i + ax) % 2 else -1),) for t in np.arange(-h, h + 1e-6, step / 1.0)]
                    if len(pts) > 1: sweep('wr', pts, th, mm, sides=5, parent=e)
            turned('fr', ring(r - .0003, r + .0009, -.0008, .0008), mm, e)
        mesh_(s1, .0098, .00115, .00016)
        d = part('dif', .0060); turned('df', [(.001, 0), (.0100, 0), (.0104, .001), (.0104, .0040), (.0090, .0040), (.0085, .0022), (.001, .0022)], mat('pom', '#e9ecea', .4), d)
        for r, n in ((.0032, 6), (.0060, 12)):
            for i in range(n): a = i / n * 6.2832; q = lathe('ho', [(.0001, .00228), (.0007, .00228)], self.rubber, d, 12); q.location = (r * math.cos(a), r * math.sin(a), 0); q = lathe('ho', [(.0007, -.00006), (.0001, -.00006)], self.rubber, d, 12); q.location = (r * math.cos(a), r * math.sin(a), 0)
        s2 = part('s2', .0030); mesh_(s2, .0098, .00080, .00012)
        h = part('hou', -.0060); turned('hs', [(.0095, 0), (.0132, 0), (.0136, .0010), (.0136, .0200), (.0118, .0200), (.0118, .0080), (.0104, .0065), (.0104, .0025), (.0095, .0015)], self.chrome, h, seg=72)
        for i in range(24): around('kn', (.0134, -.0004, .004), (.0141, .0004, .018), self.chrome, .0002, h, i / 24 * 6.2832)
        self.agap = {'wash': -.012, 's1': -.026, 'dif': -.040, 's2': -.054, 'hou': -.078}
        self.aj = self.jet('aj', self.w, g, 90, 26); self.ab = self.bubbles(900, g, 5, (.00025, .00095))
        self.set_(g, [((-.22, -.30, .25), (0, 0, -.01), 3.6, .14, '#ffe6c6'), ((.28, .12, .15), (0, 0, -.02), 3.0, .14, '#c3dcff'), ((0, .30, -.08), (0, 0, -.05), 1.6, .2, '#e6f4ff'), ((.05, -.45, -.05), (0, 0, 0), 1.2, .3, '#ffffff')])

    # ---------- frames ----------
    def at(self, one, u):
        sc = bpy.context.scene.cycles; self.b0 = getattr(self, 'b0', (sc.max_bounces, sc.diffuse_bounces, sc.glossy_bounces))
        sc.max_bounces, sc.diffuse_bounces, sc.glossy_bounces = (4, 2, 2) if one == 'inside' else self.b0       # a closed tube: light would rattle around in it for ever
        k = inout(u / SECS[one]); D = SECS[one]; mix = lambda a, b, q=k: Vector(a).lerp(Vector(b), q)
        o_ = AT['hook' if one == 'end' else one]; h = self.hand(u, .002)
        cam = lambda c, at, lens, foc, f=5: self.look(Vector(c) + o_, Vector(at) + o_, lens, Vector(foc) + o_, f)
        if one in ('hook', 'end'):
            fill = one == 'end'; show(tree(self.glassw), fill); self.lever.rotation_euler = (.0, 0, 0)
            show(tree(self.bowl), not fill)
            if fill:
                q = min(1, u / 3.3); lv = .008 + .088 * q ** .9; on = u < 3.35; self.pour(u, lv); show([self.jt] + [o for o, _ in self.drops], on)
                R0 = .0293 + .0052 * lv / .107; a = 1 if on else math.exp(-(u - 3.35) * 5); nr, na = self.gn; co = []
                top_ = lambda d, an: .0094 + lv + a * (.0014 * math.sin(d * 11 - u * 30) * (1 - .5 * d) + .0008 * math.sin(d * math.cos(an) * 6 + u * 17) + .0030 * math.exp(-(d / .28) ** 2))
                for i in range(nr):
                    d = max(.002, i / (nr - 1))
                    for j in range(na): an = 6.2832 * j / na; co += [R0 * d * math.cos(an), R0 * d * math.sin(an), top_(d, an)]
                for i in range(14):                 # down the side and across the bottom, a hair inside the glass
                    t = min(1, i / 11); rr = (.0298 + .0052 * lv * (1 - t) / .107) if i < 12 else (.027, .0001)[i - 12]; zz = .0090 + lv * (1 - t)
                    for j in range(na): an = 6.2832 * j / na; co += [rr * math.cos(an), rr * math.sin(an), zz if i else top_(1, an)]
                self.gwat.data.vertices.foreach_set('co', co); self.gwat.data.update()
                for o, (a_, b, c_, d_) in self.gbub:
                    t = (u * (.8 + c_) + a_) % 1; rr = R0 * .85 * math.sqrt(b) * (.3 + .7 * t); an = 6.2832 * d_ + u; zz = .0095 + lv * (1 - .9 * math.sin(3.1416 * t) * (.4 + .6 * c_)); vis = on or a_ < math.exp(-(u - 3.35) * 2.2)
                    o.location = (rr * math.cos(an), rr * math.sin(an), zz - .001) if vis else (0, 0, -20)
                self.lever.rotation_euler.x = .30 * (1 - inout((u - 3.05) / .35))
                cam(mix((.24, -.58, .075), (.19, -.50, .055)) + h, mix((0, -.13, .02), (0, -.14, -.02)), 42, (0, -.155, -.05), 6)
            else:
                self.lever.rotation_euler.x = .30; self.pour(u); show([self.jt] + [o for o, _ in self.drops], True)
                cam(mix((.20, -.62, .16), (.13, -.46, .02)) + h, mix((0, -.12, .035), (0, -.13, .055)), 42, (0, -.155, .06), 5)
        elif one == 'tank':
            q = inout((u - .2) / 3.4); lv = .62 + .30 * q; on = 1 - inout((u - 2.9) / .7)
            a0, a1 = 0, math.pi; r = .612
            fx, fy = .30, .34; e = np.hypot(self.tx - fx, self.ty - fy)
            z = lv + (.007 * np.sin(e * 60 - u * 15) * np.exp(-e * 4) + .004 * np.sin(self.tx * 14 + u * 4) * np.sin(self.ty * 17 - u * 3)) * (.25 + .75 * on)
            lift(self.tw, self.tx, self.ty, z)
            # the curved side and the flat face where the tank is cut
            self.run_jet(self.twall, lambda t: (0, 0, .02 + (lv - .02) * t), lambda t: 0, 0, 0)
            na = 64; co = []
            for i in range(6):
                for j in range(na): a = a0 + (a1 - a0) * j / (na - 1); co += [r * math.cos(a), r * math.sin(a), .02 + (lv - .02) * i / 5]
            self.twall.data.vertices.foreach_set('co', co); self.twall.data.update()
            y = r * math.sin(a0); x = r * math.cos(a0)
            self.tface.data.vertices.foreach_set('co', [-x, y, .02, 0, y, .02, 0, y, lv, -x, y, lv, x, y, .02, x, y, lv]); self.tface.data.update()
            self.arm.rotation_euler.y = -math.asin(max(-.9, min(.9, (.985 - lv - .005) / .50)))
            show([self.tj], on > .04); self.run_jet(self.tj, lambda t: (fx, fy, .95 + (lv - .95) * t), lambda t: .0105 * on * (1 - .3 * t), u, .2, 5, 14)
            for o, (a, b, c, e_) in self.tb:
                t = (u * 1.3 + a) % 1; s = .10 * t * (.3 + b); an_ = 6.2832 * c + t; o.location = (fx + s * math.cos(an_), fy + s * math.sin(an_), lv - .16 * e_ * math.sin(3.1416 * t) - .004) if on > .1 else (0, 0, -20)
            cam(mix((-1.0, -3.3, 2.05), (-.45, -2.35, 1.72)) + h * 3, mix((.06, 0, .82), (.08, 0, .98)), 32, (0, 0, 1.0), 9)
        elif one == 'valve':
            q = inout((u - .5) / 1.3); a = math.pi / 2 * (1 - q); self.ball.rotation_euler.z = a; self.hand_.rotation_euler.z = -a
            fl = max(0, u - .9); lead = min(1, fl / .5); op = max(0, min(1, (q - .25) / .75))
            x1 = -.019 + (.40 + .019) * lead if op > 0 else -.0195
            def rad(t):
                x = -.40 + (x1 + .40) * t; e = .0112
                if -.019 < x < .019: e = .0107 * min(1, op * 1.05)
                return max(.0005, e * min(1, (x1 - x) / .012 + .02))
            self.lj(self.vj, x1, rad, u)
            for o, (a_, b, c, d) in self.vb:
                sp = .55 * op; x = -.38 + ((a_ * .78 + max(0, u - 1.0) * sp * (.7 + .5 * b)) % .78); rr = .0092 * math.sqrt(c); an = 6.2832 * d + x * 9
                ok = x < x1 - .008 and (op > .5 or x < -.02); o.location = (x, rr * math.cos(an), rr * math.sin(an)) if ok else (0, 0, -20)
            cam(mix((-.115, -.235, .125), (.085, -.225, .105)) + h * .3, mix((-.012, 0, .008), (.014, 0, .010)), 40, (0, -.012, .004), 6)
        elif one == 'inside':
            s = .06 + 1.35 * (u / D) ** 1.12; c = self.pipe_c(s); t = self.pipe_c(s + .10); r = Vector((0, 0, 0))
            c = c + Vector((.003 * math.sin(u * 2.1), 0, .003 * math.cos(u * 1.7))); self.lamp.location = AT['inside'] + self.pipe_c(s + .05)
            self.cw.default_value = u * .9; self.cm.default_value = (0, -u * .16, 0)
            for o, (a, b, cc, d) in self.ib:
                y = (a * 1.6 + u * (.50 + .22 * b)) % 1.6 + s + .012; p = self.pipe_c(y); rr = .0172 * math.sqrt(cc); an = 6.2832 * d + y * 6; o.location = p + Vector((rr * math.cos(an), 0, rr * math.sin(an)))
            cam(c, t, 20, self.pipe_c(s + .07), 8)
        elif one == 'shaft':
            z = 1.5 - 3.9 * inout(u / D * .92 + .04); cam(Vector((.42 - .15 * k, -1.02, z + .42)) + h * 2, (-.17, -.04, z - .22), 27, (-.2, -.08, z - .1), 6)
        elif one == 'filter':
            self.dk.default_value = .30 + .62 * k; self.needle.rotation_euler.y = -2.2 + 1.7 * ease(u / 1.1) + .03 * math.sin(u * 23)
            for i, (o, (a, b, c, d, e)) in enumerate(self.grit):
                t = u * .42 + a * 1.35 - .35
                if t < 0: o.location = (0, 0, -20); continue
                q = min(1, t / .8); rr = .051 - (.051 - .0325) * inout(q) + .003 * (c - .5) * (1 - q); an = 6.2832 * b + (1.6 + d) * q; z = .190 - (.05 + .125 * e) * min(1, q * 1.2); o.location = (rr * math.cos(an), rr * math.sin(an), z)
            for o, (a, b, c, d) in self.fb: t = (u * .6 + a) % 1; rr = .036 + .015 * b; an = 6.2832 * c + t * 3; o.location = (rr * math.cos(an), rr * math.sin(an), .01 + .18 * t)
            cam(mix((.20, -.52, .20), (-.15, -.40, .135)) + h * .5, mix((0, 0, .145), (0, 0, .125)), 38, (0, -.045, .12), 6)
        elif one == 'heater':
            q = inout(u / 3.6); g = .3 + .7 * inout(u / 1.2); self.hot.inputs['Emission Color'].default_value = srgb('#ff5a1c'); self.hot.inputs['Emission Strength'].default_value = 3.2 * g; self.heat.data.energy = 1.1 * g
            self.front.inputs[2].default_value = .02 + .62 * q - .42 * 1
            self.front.inputs[2].default_value = -.35 + .72 * q
            for o, (a, b, c, d) in self.hb:
                t = (u * (.35 + .3 * b) + a) % 1; rr = .030 + .035 * c + .012 * math.sin(t * 14 + d * 6); an = 6.2832 * d; o.location = (rr * math.cos(an), rr * math.sin(an), .13 + .45 * t) if g > .5 or t > .5 else (0, 0, -20)
            cam(mix((-.42, -1.18, .62), (.26, -.98, .46)) + h, mix((0, 0, .33), (0, 0, .31)), 34, (0, -.02, .28), 7)
        elif one == 'wall':
            def along(P, s):
                for a, b in zip(P, P[1:]):
                    a, b = Vector(a), Vector(b); L = (b - a).length
                    if s <= L: return a + (b - a) * s / L, (b - a) / L
                    s -= L
                return None, None
            y = -.0235; PP = ([(-.19, y, -.06), (-.19, y, .02), (-.075, y, .02)], [(.19, y, -.06), (.19, y, .02), (.075, y, .02)], [(0, y, .075), (0, y, .56)])
            for K, P in enumerate(PP):
                T_ = sum((Vector(b) - Vector(a)).length for a, b in zip(P, P[1:]))
                for i, o in enumerate(self.pulse[K]):
                    s = (u * .28 + i * T_ / 5) % T_; p, dd = along(P, s); o.location = p if (p is not None and (K < 2 or u > .5)) else (0, 0, -20); o.scale = (.16, .16, .5)
                    if p is not None: o.rotation_euler = dd.to_track_quat('Z', 'Y').to_euler()
            cam(mix((-.62, -1.15, .46), (.32, -.95, .24)) + h * 2, mix((-.03, 0, .06), (.02, 0, .05)), 33, (0, -.03, .03), 6)
        elif one == 'mixer':
            q = 1 - inout((u - 1.7) / 1.5)
            for k_, (e, z) in self.mx.items(): e.location.z = z + self.gap.get(k_, 0) * q
            t = max(0, u - .35); a = .55 * math.sin(t * 2.1) if u < 2.9 else .55 * math.sin(2.55 * 2.1) * (1 - inout((u - 2.9) / .5)); self.d2.rotation_euler.z = self.stem.rotation_euler.z = self.lv.rotation_euler.z = a; self.stem.rotation_euler.x = self.lv.rotation_euler.x = .10
            for j, o in enumerate(self.mb):
                s = -1 if j == 0 else 1; top = .020 + self.gap['base'] * q - .001 if q > .05 else .0; show([o], q > .10); self.run_jet(o, lambda t_: (s * .0085, .002, .0186 + (top - .0186) * t_), lambda t_: .0040 * (1 + .15 * t_), u, .12, 4, 14)
            z = .110 - .06 * (1 - q); cam(mix((.15, -.40, .24), (.17, -.27, .13)) + h * .4, Vector((0, -.004, z - .015)).lerp(Vector((0, -.012, .025)), 1 - q), 40, (0, -.015, z), 7)
        elif one == 'aerator':
            q = 1 - inout((u - 1.2) / 1.1)
            for k_, (e, z) in self.ae.items(): e.location.z = z + self.agap[k_] * q; e.rotation_euler.z = (5 * q if k_ == 'hou' else .3)
            on = inout((u - 2.4) / .35); show([self.aj], on > .02); L = .19 * min(1, max(0, u - 2.4) / .30)
            self.run_jet(self.aj, lambda t: (0, 0, -.004 - L * t), lambda t: .0088 * (1 - .12 * t), u, .10, 12, 20)
            for o, (a, b, c, d) in self.ab:
                t = (a + u * 1.5) % 1; rr = .0084 * math.sqrt(c); an = 6.2832 * b; z = -.006 - .19 * t; o.location = (rr * math.cos(an), rr * math.sin(an), z) if on > .2 and -z < L else (0, 0, -20)
            cam(mix((.085, -.225, .035), (.055, -.150, -.028)) + h * .3, mix((0, 0, -.018), (0, 0, -.020)), 40, (0, -.010, -.02), 6)

    def lj(self, o, x1, rad, u):
        """Water lying along the pipe."""
        nz, na = o['nz'], o['na']; co = []
        for i in range(nz):
            t = i / (nz - 1); x = -.40 + (x1 + .40) * t; r = rad(t)
            for j in range(na): a = 6.2832 * j / na; w = r * (1 + .05 * noise.noise(Vector((x * 60 - u * 9, math.cos(a) * 1.5, math.sin(a) * 1.5)))); co += [x, w * math.cos(a), w * math.sin(a)]
        o.data.vertices.foreach_set('co', co); o.data.update()


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    c = bpy.context.scene.cycles; c.transparent_max_bounces = 24; c.max_bounces = max(c.max_bounces, 12); c.transmission_bounces = 12
    s = Water()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                s.at(one, f / FPS); render(p)
