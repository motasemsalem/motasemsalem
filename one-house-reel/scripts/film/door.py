"""«لوح خشب بقى باب»: a panelled timber door made by hand, from the rip cut to the latch. Real joints: grooves, mortise and tenon, raised panels.

    python3 scripts/film/door.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots: see SECS; frames already there are skipped
"""
import sys
import numpy as np
import room as R
from build import *
from mathutils import Matrix

SECS = {'hook': 3.6, 'saw': 4.0, 'plane': 4.0, 'chisel': 4.6, 'joint': 4.8, 'panel': 3.2, 'clamp': 4.4, 'sand': 3.4, 'varnish': 3.8, 'hinge': 4.4, 'hang': 4.6, 'end': 4.2}
W, H, T = .80, 2.05, .045           # the door
S, TOP_R, LOCK, BOT = .11, .12, (.80, .97), .22
FLAT = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0))).to_euler()   # laid on the bench: height along x, face up


def timber(name, value=1.0, sat=1.0, rough=None, coat=0, tint=None, folder='oak_veneer_01', scale=.8):
    """Wood whose grain follows the mesh's own UVs (metres)."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    old = n['Principled BSDF']; b = tex(m.node_tree, folder, scale, n.new('ShaderNodeUVMap').outputs[0]); n.remove(old)
    l.new(b.outputs[0], next(q for q in n if q.type == 'OUTPUT_MATERIAL').inputs[0])
    h = n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value, h.inputs['Value'].default_value = sat, value
    s = b.inputs['Base Color'].links[0].from_socket; l.new(s, h.inputs['Color']); src = h.outputs[0]
    if tint:
        x = n.new('ShaderNodeMix'); x.data_type, x.blend_type = 'RGBA', 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = srgb(tint); l.new(src, x.inputs[6]); src = x.outputs[2]
    l.new(src, b.inputs['Base Color'])
    if rough is not None:
        for q in list(b.inputs['Roughness'].links): l.remove(q)
        b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    return m


def rings(name, value=1.0):
    """End grain: growth rings cut across, with fine pores."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = mat(name, '#9a7448', .85); n, l = m.node_tree.nodes, m.node_tree.links
    w, rp, uv, mp = n.new('ShaderNodeTexWave'), n.new('ShaderNodeValToRGB'), n.new('ShaderNodeUVMap'), n.new('ShaderNodeMapping')
    w.wave_type = 'RINGS'; w.inputs['Scale'].default_value, w.inputs['Distortion'].default_value, w.inputs['Detail'].default_value, w.inputs['Detail Scale'].default_value = 42, 2.2, 3, 1.5
    mp.inputs['Location'].default_value = (.03, .09, 0)
    rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = [tuple(v * value for v in srgb(c)[:3]) + (1,) for c in ('#7c5730', '#b48c5c')]
    l.new(uv.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], w.inputs['Vector']); l.new(w.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], n['Principled BSDF'].inputs['Base Color'])
    return bumpy(m, 420, .35, .0006)


def plank(lo, hi, axis, m, end=None, parent=None, bevel=.0012, seed=None, base=(0, 0, 0)):
    """A board with the grain along 'axis'. Pieces that share 'seed' share the figure, so a board built round a hole stays one board."""
    lo, hi = [min(a, b) for a, b in zip(lo, hi)], [max(a, b) for a, b in zip(lo, hi)]
    ax = 'xyz'.index(axis)
    q = random.Random(seed if seed is not None else rnd.random()); du, dv = q.random() * 5, q.random() * 5
    c = [(hi[0] if i & 1 else lo[0], hi[1] if i & 2 else lo[1], hi[2] if i & 4 else lo[2]) for i in range(8)]
    F = [((0, 2, 3, 1), 2), ((4, 5, 7, 6), 2), ((0, 1, 5, 4), 1), ((2, 6, 7, 3), 1), ((0, 4, 6, 2), 0), ((1, 3, 7, 5), 0)]
    me = bpy.data.meshes.new('plank'); me.from_pydata(c, [], [f for f, _ in F]); me.materials.append(m); me.materials.append(end or m)
    uv = me.uv_layers.new()
    for p, (f, nrm) in zip(me.polygons, F):
        across = [a for a in range(3) if a not in (nrm, ax)]
        if nrm == ax and end: p.material_index = 1
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            if nrm == ax: a = [k for k in range(3) if k != ax]; uv.data[li].uv = (v[a[0]] - lo[a[0]] * 0 + base[0], v[a[1]] + base[1])
            else: uv.data[li].uv = (v[across[0]] + du + (nrm * .37), v[ax] + dv)
    ob = bpy.data.objects.new('plank', me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    if bevel:
        b = ob.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method = bevel, 2, 'ANGLE'
    return ob


def fielded(x0, x1, z0, z1, m, parent, seed, sides=(-1, 1)):
    """A raised panel: a flat field, a sloping margin, a thin tongue that sits in the groove."""
    v, f = [], []
    rng = random.Random(seed); du, dv = rng.random() * 5, rng.random() * 5
    for s in sides:
        for inset, y in ((0, .0045), (.012, .0045), (.052, .0120), (.0535, .0150)):
            k = len(v)
            v += [(x0 + inset, s * y, z0 + inset), (x1 - inset, s * y, z0 + inset), (x1 - inset, s * y, z1 - inset), (x0 + inset, s * y, z1 - inset)]
            if inset:
                for i in range(4): f.append((k - 4 + i, k - 4 + (i + 1) % 4, k + (i + 1) % 4, k + i) if s < 0 else (k - 4 + (i + 1) % 4, k - 4 + i, k + i, k + (i + 1) % 4))
        k = len(v) - 4; f.append((k, k + 1, k + 2, k + 3) if s < 0 else (k + 3, k + 2, k + 1, k))
    if len(sides) == 2: f += [(i, i + 16, (i + 1) % 4 + 16, (i + 1) % 4) for i in range(4)]
    me = bpy.data.meshes.new('panel'); me.from_pydata(v, [], f); me.materials.append(m)
    uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices: c = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (c.x + du, c.z + dv)
    ob = bpy.data.objects.new('panel', me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    b = ob.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method, b.angle_limit = .0008, 2, 'ANGLE', .6
    return ob


def moulding(x0, x1, z0, z1, m, parent):
    """A small ogee running round the inside of each opening, both faces, mitred."""
    prof = [(0, .0225), (.004, .0225), (.006, .0190), (.010, .0180), (.013, .0150), (.014, .0050), (0, .0050)]
    v, f = [], []
    for s in (-1, 1):
        k = len(v)
        for a, y in prof: v += [(x0 + a, s * y, z0 + a), (x1 - a, s * y, z0 + a), (x1 - a, s * y, z1 - a), (x0 + a, s * y, z1 - a)]
        for j in range(len(prof) - 1):
            for i in range(4):
                q = (k + j * 4 + i, k + j * 4 + (i + 1) % 4, k + (j + 1) * 4 + (i + 1) % 4, k + (j + 1) * 4 + i); f.append(q if s < 0 else q[::-1])
    me = bpy.data.meshes.new('mould'); me.from_pydata(v, [], f); me.materials.append(m); uv = me.uv_layers.new()
    for p in me.polygons:
        c = [me.vertices[i].co for i in p.vertices]; flat = abs(c[0].x - c[1].x) > abs(c[0].z - c[1].z)
        for li in p.loop_indices: q = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (q.z + q.y, q.x) if flat else (q.x + q.y, q.z)
    ob = bpy.data.objects.new('mould', me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
    return ob


class Door:
    def __init__(self):
        sky('carpentry_shop_01', 60)
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .8
        self.mats(); self.bench(); self.sawing(); self.planing(); self.mortise(); self.clamps(); self.lay(); self.hinges(); self.room_(); self.exploded(); self.waste()
        self.key = light('key', 'AREA', (-1.7, -1.5, 1.9), (0, 0, .05), 85, .7, '#ffe3bd'); self.rim = light('rim', 'AREA', (1.5, 1.6, 1.3), (0, 0, .05), 45, .6, '#dce9ff')
        self.cam = camera((0, -1, .6), (0, 0, 0), 40); self.cam.data.dof.use_dof = True

    def mats(self):
        self.raw, self.end = timber('raw', 1.28, .92, .75), rings('ends', 1.15)
        self.oil = timber('oiled', .74, .88, .30, .5, tint='#c9a07a')
        self.rough = bumpy(timber('sawn', .92, .55, .95, tint='#cfc6b8'), 240, .6, .0012)
        self.top = timber('benchtop', .62, .85, .6, .1, tint='#b99a80', scale=.9)
        self.steel = bumpy(mat('steelt', '#b9bdc0', .22, .95), 60, .06)
        self.dark = bumpy(mat('iron', '#2a2c2f', .45, .8), 90, .3, .001)
        self.brass = bumpy(mat('brassf', '#c49a48', .24, .95), 80, .06)
        self.red = bumpy(mat('jaw', '#a5281d', .45, .2), 120, .25, .0008)
        self.grip = timber('grip', .95, 1.3, .3, .5, folder='red_oak_veneer', scale=.4, tint='#d79a5a')
        self.glue = mat('glue', '#efe6c9', .18, coat=.6)
        self.lead = mat('lead', '#2b2a2b', .6)

    # ---------- the bench ----------
    def bench(self):
        g = self.bn = empty('bench')
        for i in range(5): plank((-1.5, -.46 + i * .185, -.075), (1.5, -.46 + i * .185 + .182, 0), 'x', self.top, self.end, g, .003)
        plank((-1.4, -.44, -.25), (1.4, -.39, -.08), 'x', self.top, self.end, g, .003)
        for x in (-1.2, 1.1):
            for y in (-.42, .36): plank((x, y, -.9), (x + .1, y + .1, -.08), 'z', self.top, self.end, g, .003)
        self.vice = asset('bench_vice_01', (.95, .22, 0), 2.4, 1.0)
        self.toolset = [self.vice]
        t = asset('hand_plane_no4', (-.86, .30, 0), .5, 1); self.toolset.append(t)
        self.floor = slab('wfl', (-4, -4, -.95), (4, 4, -.9), pbr('wfl', 'concrete_floor_02', 1.4), .002)

    def waste(self):
        """Shavings, chips and sawdust: a pool of each, placed per shot."""
        r = random.Random(5)
        pale = timber('shav', 1.5, .8, .7)
        self.curls = []
        for i in range(34):
            L, w, tight = r.uniform(.05, .20), r.uniform(.010, .040), r.uniform(.007, .014)
            v, f, n = [], [], 60
            x = z = th = 0
            for j in range(n + 1):
                th += L / n / (tight * (1 + .9 * j / n)); x += math.cos(th) * L / n; z += math.sin(th) * L / n
                v += [(x, -w / 2 + .10 * j / n * w, z), (x, w / 2 + .10 * j / n * w, z)]
            f = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)]
            me = bpy.data.meshes.new('curl'); me.from_pydata(v, [], f); me.materials.append(pale); uv = me.uv_layers.new(); du = r.random() * 4
            for p in me.polygons:
                for li in p.loop_indices: k = me.loops[li].vertex_index; uv.data[li].uv = (du + (k % 2) * w, (k // 2) * L / n)
            for p in me.polygons: p.use_smooth = True
            o = bpy.data.objects.new('curl', me); bpy.context.scene.collection.objects.link(o)
            zmin = min(q[2] for q in v)
            a = r.uniform(-1.3, 1.3), r.choice((-.34, -.28, .20, .28, .36, -.20)) + r.uniform(-.05, .05)
            o.location, o.rotation_euler = (a[0], a[1], -zmin + .001), (0, 0, r.random() * 6); self.curls.append((o, a))
        chip = [prism('chip', [(0, 0), (r.uniform(.006, .016), r.uniform(-.002, .002)), (r.uniform(.006, .014), .003), (.001, .0022)], 0, r.uniform(.003, .009), self.raw, None, 0, 1) for _ in range(5)]
        for c in chip: c.location = (0, 0, -20)
        self.chips = [(copy(r.choice(chip), (0, 0, -20)), r.random(), [r.gauss(0, 1) for _ in range(4)], r.random() * 6) for _ in range(170)]
        dm = mat('sawdust', '#d6b27c', .95)
        g = [ball('gr', .0017, (0, 0, -20), dm, None, (1.6, 1, .7), 5) for _ in range(2)]
        self.grains = [(copy(g[i % 2], (0, 0, -20), (0, 0, r.random() * 6), None, (r.uniform(.4, 1.3),) * 3), r.random(), [r.gauss(0, 1) for _ in range(4)], r.random() * 6) for i in range(1500)]
        self.heap, self.hx, self.hy = field('heap', (150, 150), -.16, .16, -.12, .12, bumpy(speckled('dustm', '#d3ae78', '#bd9660', '#e4c694', 420, .95, 0, 1, .002), 600, 1, .003))
        self.hn, self.hn2 = rough_(self.hx, self.hy, 14, 3), rough_(self.hx, self.hy, 90, 5)

    def fly(self, pool, u, dur, src, v0, spread, floor=0, g=9.8, count=None, rate=1.0, start=0):
        """Every piece leaves the tool at its own moment, flies, lands and stays."""
        for i, (o, b, (a, c, d, e), rot) in enumerate(pool[:count] if count else pool):
            t0 = start + b * dur; t = (u - t0) * rate
            if t < 0: o.location = (0, 0, -20); continue
            p = src(t0); vx, vy, vz = v0[0] + a * spread, v0[1] + c * spread, max(.05, v0[2] + d * spread)
            z0 = p[2] - floor; land = (vz + math.sqrt(vz * vz + 2 * g * max(0, z0))) / g; q = min(t, land)
            o.location = (p[0] + vx * q + e * .004, p[1] + vy * q, max(floor + .001, p[2] + vz * q - g * q * q / 2))
            o.rotation_euler = (rot + (9 * q if t < land else 0), .2 * a, rot + 5 * q)

    # ---------- tools and pieces per shot ----------
    def sawing(self):
        g = self.sawset = empty('sawset')
        y, k = .012, .0016
        plank((-.75, -.16, .30), (.55, y - k, .345), 'x', self.rough, self.end, g, .0015, 11); plank((-.75, y + k, .30), (.55, .16, .345), 'x', self.rough, self.end, g, .0015, 11)
        self.uncut = plank((-.75, y - k - .0002, .3003), (.55, y + k + .0002, .3448), 'x', self.rough, self.end, g, 0, 11)
        slab('line', (-.75, y - .0006, .3449), (.55, y + .0006, .3453), self.lead, 0, g)
        for x in (-.55, .475):      # two trestles hold it clear of the bench
            plank((x, -.24, .22), (x + .07, .24, .30), 'y', self.top, self.end, g, .003)
            for yy in (-.2, .14): plank((x + .01, yy, 0), (x + .06, yy + .06, .22), 'z', self.top, self.end, g, .003)
        self.saw = asset('handsaw_wood', (0, 0, -20), 0, 1)

    def planing(self):
        g = self.planeset = empty('planeset')
        plank((-.62, -T / 2, 0), (.62, T / 2, .110), 'x', self.raw, self.end, g, .0008, 21)
        m, self.rk = coating('sawnk', 0, .66, -.62, self.rough, None, 90)
        self.skin = plank((-.62, -T / 2 + .0003, .105), (.62, T / 2 - .0003, .1106), 'x', m, None, g, 0, 21)
        for x in (-.60, .52): plank((x, -.09, 0), (x + .05, -T / 2 - .001, .05), 'y', self.top, self.end, g); plank((x, T / 2 + .001, 0), (x + .05, .09, .05), 'y', self.top, self.end, g)
        self.plane = asset('hand_plane_no4', (0, 0, -20), 0, 1)
        n = self.rn = 150
        me = bpy.data.meshes.new('ribbon'); me.from_pydata([(0, 0, 0)] * (2 * (n + 1)), [], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)]); me.materials.append(timber('shav', 1.5, .8, .7))
        uv = me.uv_layers.new()
        for p in me.polygons:
            p.use_smooth = True
            for li in p.loop_indices: k = me.loops[li].vertex_index; uv.data[li].uv = (.3 + (k % 2) * .04, (k // 2) * .0035)
        self.ribbon = link(bpy.data.objects.new('ribbon', me), g)

    def mortise(self):
        """A stile with a real slot, and the rail whose tenon fits it."""
        g = self.morset = empty('morset')
        a, b, h = .045, .0075, .110             # half length, half width of the slot; the stile stands on its edge
        kw = dict(parent=g, bevel=0, seed=31)
        plank((-.55, -T / 2, 0), (-a, T / 2, h), 'x', self.raw, self.end, **kw); plank((a, -T / 2, 0), (.55, T / 2, h), 'x', self.raw, self.end, **kw)
        plank((-a, -T / 2, 0), (a, -b, h), 'x', self.raw, self.end, **kw); plank((-a, b, 0), (a, T / 2, h), 'x', self.raw, self.end, **kw)
        self.plug = plank((-a, -b, 0), (a, b, h), 'x', bumpy(timber('torn', 1.05, .9, .95), 500, 1, .003), self.end, g, 0, 31)
        for y in (-b, b): slab('gl', (-.10, y - .0003, h), (.10, y + .0003, h + .0003), self.lead, 0, g)
        for x in (-a, a): slab('gl', (x - .0003, -T / 2, h), (x + .0003, T / 2, h + .0003), self.lead, 0, g)
        c = self.chisel = empty('chisel')
        prism('bl', [(-.0065, 0), (.0065, 0), (.0065, .15), (-.0065, .15)], -.0022, .0022, self.steel, c, .0004, 1)
        o = mesh('bev', [(-.0065, -.0022, .009), (.0065, -.0022, .009), (.0065, .0022, 0), (-.0065, .0022, 0), (-.0065, .0022, .009), (.0065, .0022, .009)], [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2)], self.steel, c); o.location.z = -.009
        lathe('fer', [(.0085, .146), (.0125, .150), (.0125, .172), (.0100, .174)], self.brass, c, 28); lathe('hd', [(.0100, .172), (.0135, .185), (.0165, .215), (.0150, .265), (.0165, .285), (.0165, .300), (.001, .302)], self.grip, c, 32); lathe('hoop', [(.0168, .287), (.0178, .289), (.0178, .297), (.0168, .299)], self.brass, c, 32)
        self.mallet = asset('wooden_hammer_01', (0, 0, -20), 0, 1)
        t = self.rail = empty('rail')           # comes down into the slot
        plank((-.055, -T / 2, .0), (.055, T / 2, .60), 'z', self.raw, self.end, t, .0010, 41)
        plank((-a + .0004, -b + .0003, -.088), (a - .0004, b - .0003, .0), 'z', self.raw, self.end, t, .0015, 41)
        r = random.Random(3); self.beads = []
        for s in (-1, 1):                       # glue run on in a zigzag, thick here and thin there
            pts = [(a * .82 * math.sin(i * .42) + r.uniform(-.0012, .0012), s * (b - .0002), -.080 + i * .00125) for i in range(58)]
            o = sweep('run', pts, .0023, self.glue, sides=10, parent=t)
            for v in o.data.vertices: v.co.y = s * b + (v.co.y - s * b) * (.75 + .5 * noise.noise(v.co * 160)); v.co.x += .0014 * noise.noise(v.co * 210)
            for q in (pts[0], pts[-1]): ball('gb', .0034, q, self.glue, t, (1.2, .8, 1.2), 14)
        for s in (-1, 1):                       # what squeezes out at the shoulder
            for i in range(17):
                x = -.052 + i * .0065; o = ball('sq', r.uniform(.0018, .0034), (x, s * (T / 2 + .0006), h + .0004), self.glue, g, (1.5, .8, .8), 12); self.beads.append((o, r.random()))
        for i in range(5): o = ball('drip', .0024, (r.uniform(-.045, .045), -T / 2 - .0012, h - .006), self.glue, g, (.9, .7, 1.4), 12); self.beads.append((o, 1.3 + i * .1))

    def frame(self, g, m, end, mould=True, skip=()):
        """All the parts of the door in its own space; returns name -> objects."""
        P = {}
        def add(k, *o): P.setdefault(k, []).extend(o)
        e = .012                                 # groove depth
        for k, x0, x1, s in (('left', 0, S, 1), ('right', W - S, W, -1)):
            inner = x1 if s > 0 else x0; sd = 51 if s > 0 else 52
            a, b = (x0, x1 - e) if s > 0 else (x0 + e, x1)
            add(k, plank((a, -T / 2, 0), (b, T / 2, H), 'z', m, end, g, .0014, sd))
            for y0, y1 in ((-T / 2, -.0055), (.0055, T / 2)): add(k, plank((inner - s * e - s * .0001, y0, 0), (inner, y1, H), 'z', m, end, g, .0006, sd))
        for k, z0, z1 in (('bottom', 0, BOT), ('lock', *LOCK), ('top', H - TOP_R, H)): add(k, plank((S, -T / 2, z0), (W - S, T / 2, z1), 'x', m, end, g, .0010)); add(k, plank((S - .07, -.0075, z0 + .02), (W - S + .07, .0075, z1 - .02), 'x', m, end, g, .001))
        mx = W / 2
        for k, z0, z1 in (('mun1', BOT, LOCK[0]), ('mun2', LOCK[1], H - TOP_R)): add(k, plank((mx - .045, -T / 2, z0), (mx + .045, T / 2, z1), 'z', m, end, g, .0010))
        for i, (x0, x1) in enumerate(((S, mx - .045), (mx + .045, W - S))):
            for j, (z0, z1) in enumerate(((BOT, LOCK[0]), (LOCK[1], H - TOP_R))):
                add(f'p{i}{j}', fielded(x0 - e + .002, x1 + e - .002, z0 - .008, z1 + .008, m, g, 60 + i * 2 + j))
                if mould: add(f'p{i}{j}', moulding(x0, x1, z0, z1, m, g))
        return P

    def exploded(self):
        g = self.exp = empty('exp', None, (0, 0, 40)); self.ep = self.frame(g, self.oil, rings('endd', .7))
        self.eo = {'left': (-.42, 0, 0), 'right': (.42, 0, 0), 'bottom': (0, 0, -.36), 'top': (0, 0, .36), 'lock': (0, -.42, 0), 'mun1': (0, -.22, -.10), 'mun2': (0, -.22, .10), 'p00': (-.16, .30, -.14), 'p01': (-.16, .30, .14), 'p10': (.16, .30, -.14), 'p11': (.16, .30, .14)}
        sm = mat('studio', '#4a3d31', .9)
        slab('sf', (-6, -6, 39.0), (6, 6, 39.1), sm, .01); slab('sb', (-6, 3.6, 39), (6, 3.7, 47), sm, .01)
        light('e1', 'AREA', (-2.6, -2.8, 43.2), (.4, 0, 41), 260, 1.2, '#ffdcae'); light('e2', 'AREA', (2.6, 1.4, 42.6), (.4, 0, 41), 170, .9, '#bcd4ff'); light('e3', 'AREA', (.4, -3.6, 40.4), (.4, 0, 41), 45, 1.5, '#fff0dc')

    def lay(self):
        """The door lying on the bench: raw, then varnished."""
        g = self.flat = empty('flat', None, (-H / 2, -W / 2, .060)); g.rotation_euler = FLAT
        self.fp = self.frame(g, self.raw, self.end)
        self.fg = []
        r = random.Random(9)
        for z in (BOT, *LOCK, H - TOP_R):
            for x in (S, W - S):
                for i in range(9): o = ball('sq', r.uniform(.0014, .0032), (x + r.uniform(-.001, .001), T / 2 + .0003, z + (-1 if z in (BOT, LOCK[1]) else 1) * (.006 + i * .011)), self.glue, g, (.9, .7, 1.8), 10); self.fg.append((o, r.random()))
        # varnish: the same boards a hair larger, seen only behind the brush
        self.vm, self.vk = coating('varnk', 0, -H / 2, H / 2, self.oil, None, 13, wet=None)
        v = self.varn = empty('varn', None, (-H / 2 - .0003, -W / 2 - .0004, .0604)); v.rotation_euler = FLAT
        st = rnd.getstate()
        for k, obs in self.fp.items():
            for o in obs:
                q = bpy.data.objects.new('v', o.data.copy()); q.data.materials.clear(); q.data.materials.append(self.vm); q.data.materials.append(self.vm); bpy.context.scene.collection.objects.link(q); q.parent = v
        rnd.setstate(st)
        self.sk = None
        dm = speckled('dusty', '#d9bd90', '#c9a878', '#e6cfa6', 300, .98, 0, .6, .0006)
        m, self.sk = coating('dustk', 0, H / 2, -H / 2, dm, 22, 30)
        self.film = slab('film', (-H / 2, -W / 2 + .001, .0605 + T / 2), (H / 2, -W / 2 + S - .001, .0607 + T / 2), m, 0)
        for x in (-.85, .70): self.toolset.append(plank((x, -.44, 0), (x + .07, .44, .037), 'y', self.top, self.end, None, .002))
        b = self.block = empty('block')
        plank((-.055, -.035, .003), (.055, .035, .034), 'x', timber('cork', .9, 1, .8, folder='red_oak_veneer', scale=.3), self.end, b, .003); slab('pap', (-.056, -.0352, 0), (.056, .0352, .003), bumpy(mat('grit', '#8a4a2a', .95), 900, 1, .001), .0004, b)
        for s in (-1, 1): slab('pap', (s * .0555 - .0008, -.0352, 0), (s * .0555 + .0008, .0352, .022), bumpy(mat('grit', ''), 900, 1, .001), .0004, b)
        q = self.brush = empty('vbrush')
        br = mat('bristle', '#3a2a1c', .6); rr = random.Random(2)
        proto = sweep('bs', [(0, 0, 0), (.0004, .0015, .022), (0, 0, .045)], .00055, br, sides=4); proto.location = (0, 0, -20)
        for i in range(620): copy(proto, (rr.uniform(-.030, .030), rr.uniform(-.0065, .0065), 0), (rr.gauss(0, .07), rr.gauss(0, .06), rr.random() * 6), q)
        slab('fe', (-.033, -.009, .040), (.033, .009, .075), self.steel, .002, q)
        for x in (-.026, .026): ball('pin', .0016, (x, -.0092, .055), self.brass, q, (1, .5, 1), 10)
        prism('vh', [(-.032, .074), (.032, .074), (.030, .100), (.012, .135), (.011, .215), (.016, .245), (0, .258), (-.016, .245), (-.011, .215), (-.012, .135), (-.030, .100)], -.008, .008, self.grip, q, .004, 3)
        tn = self.tin = empty('tin', None, (.62, .55, 0))

    def clamps(self):
        self.cl = []
        for x in (-.72, .0, .72):
            g = empty('clamp', None, (x, 0, 0))
            slab('bar', (-.0045, -.60, .012), (.0045, .60, .040), self.dark, .0008, g)
            for i in range(44): slab('nt', (-.0048, -.58 + i * .022, .0385), (.0048, -.58 + i * .022 + .005, .0405), self.steel, .0003, g)
            prism('j1', [(-.012, .006), (.012, .006), (.012, .125), (-.012, .125)], .404, .436, self.red, g, .003, 2)
            m = empty('mov', g, (0, 0, 0))
            prism('j2', [(-.012, .006), (.012, .006), (.012, .118), (-.012, .118)], -.500, -.468, self.red, m, .003, 2)
            sc = empty('scr', m, (0, -.47, .083))
            pts = [(.0062 * math.cos(a), -.15 + a * .00042, .0062 * math.sin(a)) for a in [i * .5 for i in range(760)]]
            sweep('th', pts, .0011, self.steel, sides=5, parent=sc); q = lathe('core', [(.001, -.16), (.0058, -.16), (.0058, .06), (.001, .06)], self.steel, sc, 20); q.rotation_euler.x = -math.pi / 2
            q = lathe('pad', [(.001, .052), (.019, .052), (.019, .062), (.001, .064)], self.steel, sc, 28); q.rotation_euler.x = -math.pi / 2
            q = lathe('hd', [(.001, -.290), (.013, -.288), (.017, -.262), (.015, -.215), (.017, -.180), (.009, -.158), (.001, -.156)], self.grip, sc, 28); q.rotation_euler.x = -math.pi / 2
            for y0, y1 in ((-.405 - .004, -.4005), (.4005, .4035)): pass
            self.cl.append((g, m, sc))

    def hinges(self):
        """The edge of the door with its recess, a brass butt hinge and its screws; the lock on the other side."""
        g = self.hset = empty('hset', None, (0, 0, 60))
        w, L, d = T, .100, .0026                 # seen from the edge: x along the door, y across its thickness
        kw = dict(parent=g, bevel=.0008, seed=71)
        plank((-.45, 0, -.11), (.45, w, -d), 'x', self.oil, None, **kw)
        plank((-.45, 0, -d), (-L / 2, w, 0), 'x', self.oil, None, **kw); plank((L / 2, 0, -d), (.45, w, 0), 'x', self.oil, None, **kw)
        plank((-L / 2, .038, -d), (L / 2, w, 0), 'x', self.oil, None, **kw)
        slab('rec', (-L / 2 + .0002, .0002, -d - .0001), (L / 2 - .0002, .038, -d + .0001), timber('raw'), 0, g)
        h = self.hinge = empty('hinge', g)
        holes = (-.036, 0, .036)
        def leaf(parent):
            o = empty('leaf', parent)
            slab('lf', (-L / 2 + .0006, .0004, 0), (L / 2 - .0006, .0376, .0024), self.brass, .0006, o)
            for x in holes:
                q = lathe('cs', [(.0050, .00245), (.0036, .0012), (.001, .0010)], self.dark, o, 28); q.location = (x, .022 if x else .015, 0)
            return o
        leaf(h)
        up = empty('up', h, (0, -.0042, .0042)); self.leaf2 = empty('l2', up); o = leaf(self.leaf2); o.location, o.scale = (0, .0042, -.0042), (1, 1, 1)
        for i in range(5):
            q = lathe('kn', [(.001, 0), (.0046, 0), (.0050, .0005), (.0050, L / 5 - .0009), (.0046, L / 5 - .0004), (.001, L / 5 - .0004)], self.brass, h, 28); q.rotation_euler, q.location = (0, math.pi / 2, 0), (-L / 2 + i * L / 5, -.0042, .0042)
        for s in (-1, 1): ball('fin', .0046, (s * (L / 2 + .002), -.0042, .0042), self.brass, h, (1.2, 1, 1), 18)
        self.screws = []
        for x in holes:
            s = empty('screw', g, (x, .022 if x else .015, -.0002))
            lathe('sh', [(.001, .0022), (.0047, .0022), (.0049, .0018), (.0024, -.0008), (.0020, -.002), (.0018, -.020), (.0003, -.025)], self.brass, s, 24)
            sweep('th', [(.0022 * math.cos(a), .0022 * math.sin(a), -.003 - a * .00021) for a in [i * .6 for i in range(160)]], .00045, self.brass, sides=4, parent=s)
            slab('sl', (-.0046, -.0005, .0015), (.0046, .0005, .0023), self.dark, 0, s); self.screws.append(s)
        d_ = self.driver = empty('driver', g)
        lathe('ds', [(.0032, .012), (.0032, .120), (.006, .122), (.006, .130)], self.steel, d_, 20); prism('dt', [(-.0043, 0), (.0043, 0), (.0040, .008), (.0031, .016), (-.0031, .016), (-.0040, .008)], -.0004, .0004, self.steel, d_, 0, 1)
        lathe('dh', [(.006, .128), (.0125, .134), (.0135, .150), (.0110, .165), (.0145, .190), (.0145, .225), (.010, .240), (.001, .243)], mat('dgrip', '#b3261c', .25, coat=.8), d_, 12)
        slab('hb', (-3, -1.6, -1.5), (3, -1.5, 2), mat('studio', '#4a3d31', .9), .01, g)
        light('h1', 'AREA', (-.5, .55, 60.6), (0, 0, 60), 11, .28, '#ffe2ba'); light('h2', 'AREA', (.6, -.35, 60.5), (0, 0, 60), 7, .3, '#cfe0ff'); light('h3', 'AREA', (0, .8, 60.25), (0, 0, 60), 3.5, .5, '#fff2e0')

    def handle(self, g, m):
        """Lever on a rose, key plate below; both faces."""
        for s in (-1, 1):
            q = lathe('rose', [(.001, 0), (.026, 0), (.026, .005), (.022, .009), (.001, .009)], m, g, 40); q.rotation_euler, q.location = (s * -math.pi / 2, 0, 0), (0, s * T / 2, 0)
            sweep('lev', arc([(0, s * T / 2, 0), (0, s * (T / 2 + .052), 0), (-.118, s * (T / 2 + .052), 0)], .016, 8), .0088, m, sides=20, parent=g); ball('le', .0088, (-.118, s * (T / 2 + .052), 0), m, g, (1, 1, 1), 18)
            q = lathe('key', [(.001, 0), (.024, 0), (.024, .004), (.021, .007), (.001, .007)], m, g, 40); q.rotation_euler, q.location = (s * -math.pi / 2, 0, 0), (0, s * T / 2, -.075)
            slab('kh', (-.0018, s * (T / 2 + .0071) - .0004, -.083), (.0018, s * (T / 2 + .0071) + .0004, -.071), self.lead, 0, g); q = lathe('kc', [(.001, 0), (.0042, 0), (.0042, .0006), (.001, .0006)], self.lead, g, 20); q.rotation_euler, q.location = (s * -math.pi / 2, 0, 0), (0, s * (T / 2 + .0068), -.070)

    def room_(self):
        """A room with the frame in its wall, where the door ends up."""
        g = self.rm = empty('rm', None, (0, 0, 80))
        wall = bumpy(mat('wallp', '#8e9984', .75), 300, .25, .0008); trim = self.oil; e = None
        x0, x1 = -.035, W + .035
        slab('w', (-3, 0, 0), (x0 - .0, .14, 3), wall, 0, g); slab('w', (x1, 0, 0), (3, .14, 3), wall, 0, g); slab('w', (x0, 0, H + .045), (x1, .14, 3), wall, 0, g)       # square edges: no seams in the wall
        slab('wn', (-3, .0, -.0), (-2.9, -4, 3), wall, .002, g); slab('cl', (-3, -4, 2.9), (3, .14, 3.0), mat('gyp', '#efeae2', .7), .002, g)
        fl = pbr('herr', 'herringbone_parquet', 1.6, coat=.25); slab('f', (-3, -4, -.05), (3, .14, 0), fl, .001, g); slab('f2', (-3, .14, -.05), (3, 4, 0), fl, .001, g)
        ww = mat('warmw', '#e9c99c', .8); slab('fb', (-3, 3.6, 0), (3, 3.7, 3), ww, .002, g)
        for x in (-3, 2.9): slab('fs', (x, .14, 0), (x + .1, 3.6, 3), ww, 0, g)       # the far room's side walls
        plank((x0, -.01, 0), (-.003, .15, H + .010), 'z', trim, None, g, .002); plank((W + .003, -.01, 0), (x1, .15, H + .010), 'z', trim, None, g, .002); plank((x0, -.01, H + .004), (x1, .15, H + .045), 'x', trim, None, g, .002)
        plank((-.003, .030 + T / 2 + .001, 0), (.012, .15, H + .004), 'z', trim, None, g, .002); plank((W - .012, .030 + T / 2 + .001, 0), (W + .003, .15, H + .004), 'z', trim, None, g, .002); plank((0, .030 + T / 2 + .001, H - .010), (W, .15, H + .006), 'x', trim, None, g, .002)
        for a, b in ((x0 - .075, x0 + .010), (x1 - .010, x1 + .075)):       # architrave, two steps
            plank((a, -.018, 0), (b, 0, H + .036), 'z', trim, None, g, .004); plank((a + .012, -.026, 0), (b - .028, -.017, H + .064), 'z', trim, None, g, .003)
        plank((x0 - .075, -.018, H + .035), (x1 + .075, 0, H + .118), 'x', trim, None, g, .004); plank((x0 - .063, -.026, H + .063), (x1 + .063, -.017, H + .106), 'x', trim, None, g, .003)
        for a, b in ((-2.9, x0 - .075), (x1 + .075, 3)): plank((a, -.016, 0), (b, 0, .11), 'x', trim, None, g, .004)
        d = self.dr = empty('dr', g, (0, .030, 0)); self.dp = self.frame(empty('drf', d, (0, 0, .006)), self.oil, rings('endd', .7))
        for z in (.22, 1.02, 1.82):
            for i in range(5): q = lathe('kn', [(.001, 0), (.0062, 0), (.0066, .001), (.0066, .0185), (.0062, .0195), (.001, .0195)], self.brass, g, 20); q.location = (-.001, .030 - T / 2 - .006, z + i * .02)
        q = empty('hdl', d, (W - .058, 0, 1.02)); self.handle(q, self.brass)
        # lock case, face plate and latch in the door's edge; strike plate in the frame
        L = self.lockc = empty('lockc', d, (W, 0, .985))
        slab('fp', (-.0012, -.0105, -.105), (.0012, .0105, .105), self.brass, .0008, L); slab('case', (-.082, -.0075, -.080), (-.001, .0075, .080), self.dark, .002, L)
        for z in (-.092, .092): q = lathe('ls', [(.001, .0010), (.0040, .0010), (.0040, 0)], self.dark, L, 20); q.rotation_euler, q.location = (0, math.pi / 2, 0), (.0008, 0, z)
        self.latch = prism('la', [(0, -.0062), (.012, -.0062), (.0135, -.004), (.002, .0062), (0, .0062)], -.010, .010, self.steel, None, .0006, 2); self.latch.rotation_euler = (0, 0, 0)
        lt = self.lt = empty('lt', L, (0, 0, .035)); self.latch.parent = lt; self.latch.rotation_euler = (math.pi / 2, 0, 0)
        slab('bolt', (-.02, -.0055, -.052), (.0014, .0055, -.022), self.steel, .0008, L)
        slab('str', (W + .0024, .030 - .012, .985 - .075), (W + .0034, .030 + .014, .985 + .085), self.brass, .0006, g); slab('sth', (W + .0018, .030 - .0075, 1.006), (W + .0026, .030 + .0075, 1.034), self.lead, 0, g); slab('sth', (W + .0018, .030 - .0070, .930), (W + .0026, .030 + .0070, .966), self.lead, 0, g)
        q = asset('pachira_aquatica_01', (1.45, -.45, 0), .8, .95, '_b', 0); q.parent = g; q = lathe('pot', [(.001, 0), (.13, 0), (.15, .02), (.175, .36), (.16, .36), (.145, .31), (.001, .31)], mat('potw', '#8c4a30', .7), g, 48); q.location = (1.45, -.45, 0)
        q = asset('modern_wooden_cabinet', (-1.35, -.30, 0), 0, .8); q.parent = g; q = asset('ceramic_vase_03', (-1.35, -.30, .62), 0, 1); q.parent = g; self.cab = q
        light('r1', 'AREA', (-2.2, -2.9, 82.3), (.4, 0, 81.0), 80, 1.1, '#ffe8cd'); self.beyond = light('r2', 'AREA', (.4, 2.6, 82.5), (.4, .1, 80.6), 190, 1.0, '#ffc787'); light('r3', 'AREA', (2.4, -2.6, 81.8), (.5, 0, 81), 32, 1.0, '#d5e4ff')

    # ---------- frames ----------
    look = Build.look; hand = Build.hand

    def clear(self, tools=True):
        for g in (self.sawset, self.planeset, self.morset, self.rail, self.flat, self.varn): show(tree(g), False)
        for g in (self.saw, self.plane, self.mallet, self.chisel, self.block, self.brush): g.location = (0, 0, -20)
        for g, *_ in self.cl: show(tree(g), False)
        for o, *_ in self.chips + self.grains: o.location = (0, 0, -20)
        self.film.hide_render = self.heap.hide_render = True
        for g in self.toolset: show(tree(g), tools)
        for o, a in self.curls: o.hide_render = not tools

    def ribbon_at(self, L, x, z):
        """The shaving: out of the mouth, up, and round itself."""
        n, w, co = self.rn, .040, []
        px, pz, th = x, z, 1.75
        P = []
        for j in range(n + 1):
            s = L * j / n; P.append((px, pz, s))
            k = -(2 + 62 * min(1, max(0, s - .035) / .05) + 60 * (s / .4))
            th += k * L / n; px += math.cos(th) * L / n; pz += math.sin(th) * L / n
        for px, pz, s in P:
            dy = .16 * s; q = .0012 * math.sin(s * 160)
            co += [px, -w / 2 + dy, pz + q, px, w / 2 + dy, pz - q]
        self.ribbon.data.vertices.foreach_set('co', co); self.ribbon.data.update()

    def at(self, one, u):
        k = inout(u / SECS[one]); mix = lambda a, b, q=k: Vector(a).lerp(Vector(b), q)
        h = self.hand(u, .004); D = SECS[one]
        self.clear(one in ('saw', 'plane', 'chisel', 'joint'))
        if one == 'hook':
            q = inout((u - .9) / 1.9); C = (.4, 0, 41.05)
            for n_, obs in self.ep.items():
                for o in obs: o.location = Vector(self.eo[n_]) * q
            self.exp.rotation_euler.z = .30 + .10 * u
            self.look(mix((.1, -2.9, 41.2), (-.1, -4.1, 41.45)), (.33, 0, 41.02), 34, (.4, 0, 41), 9)
        elif one == 'saw':
            show(tree(self.sawset), True)
            fx = .34 - .20 * u / D; st = math.sin(u * 7.2)
            a = .80; s = .27 + .15 * st
            Rm = Matrix.Rotation(math.pi / 2, 3, 'Z') @ Matrix.Rotation(a, 3, 'X')
            self.saw.rotation_euler = (a, 0, math.pi / 2); self.saw.location = Vector((fx, .012, .325)) - Rm @ Vector((0, -s, -.052))
            self.uncut.scale.x = (fx + .75) / 1.30; self.uncut.location.x = -.75 + .75 * self.uncut.scale.x
            self.fly(self.grains, u + 1.2, D + 1.2, lambda t: (.34 - .20 * max(0, t - 1.2) / D + .006, .012, .295), (.10, -.03, .05), .16)
            self.heap.hide_render = False; hh = .012 + .026 * (u + 1) / (D + 1); r = np.hypot((self.hx) / .11, self.hy / .08)
            self.heap.location = (fx + .05, .0, 0); lift(self.heap, self.hx, self.hy, np.where(r < 1.15, hh * np.clip(1 - r + self.hn * .35, -.05, 1) + self.hn2 * .0012, -.004))
            self.look(mix((.86, -.72, .74), (.70, -.66, .62)) + h, mix((.14, .02, .30), (.10, .02, .29)), 36, (fx, .0, .345), 4.5)
        elif one == 'plane':
            show(tree(self.planeset), True)
            q = min(1, max(0, (u - .15) / 3.3)); x = -.42 + .72 * q ** .95
            self.plane.location = (x, .004, .1108); self.plane.rotation_euler = (0, 0, math.pi)
            self.rk.default_value = ((.66 - (x + .03)) / 1.28 + .2) / 1.4
            self.ribbon_at(max(.012, .62 * (x + .42)), x + .034, .118)
            for i, (o, a) in enumerate(self.curls): o.location.y = a[1] if abs(a[1]) > .13 else .2
            self.look(Vector((x + .46 - .1 * k, -.50, .43)) + h * .5, (x + .040, 0, .150), 35, (x + .03, -.02, .13), 3.6)
        elif one == 'chisel':
            show(tree(self.morset), True)
            for o, _ in self.beads: o.hide_render = True
            n = u * 2.4; hit = n % 1; i = int(n); dep = .004 + .0068 * (i + min(1, hit * 6 if i else 0))
            self.plug.scale.z = (.110 - dep) / .110
            x = -.034 + .068 * ((i * .37) % 1); s = 1 - min(1, hit / .10) if hit < .1 else inout((hit - .1) / .55) if hit < .65 else 1 - inout((hit - .65) / .35) ** 3
            z = .110 - dep + .006 * (1 - min(1, hit * 9)) - .004
            self.chisel.location = (x, .001, z + .009); self.chisel.rotation_euler = (0, .10 * math.sin(i * 2.1) + (.22 * inout((hit - .3) / .3) * (1 - inout((hit - .6) / .3))), 0)
            head = Vector((x, 0, z + .311)); ph = math.pi / 2 - .55 * s; self.mallet.location = head + Vector((-.10 * math.sin(ph) + .0, 0, .056 + .035 * s - .10 * math.cos(ph) + .16 * math.sin(.55 * s))); self.mallet.rotation_mode = 'ZYX'; self.mallet.rotation_euler = (0, ph, math.pi); self.mallet.location.x -= .060; self.mallet.location.z -= .011
            self.fly(self.chips, u, D, lambda t: (-.034 + .068 * ((int(t * 2.4) * .37) % 1), 0, .115), (.0, -.12, .85), .22, count=150)
            self.look(mix((.42, -.60, .46), (.30, -.50, .38)) + h * .5, mix((-.02, 0, .235), (-.01, 0, .20)), 34, (0, -.015, .11), 4)
        elif one == 'joint':
            show(tree(self.morset) + tree(self.rail), True); self.plug.scale.z = .2
            q = inout((u - .5) / 2.3); z = .110 + .125 * (1 - q) - 0; z = max(.1101, z)
            tap = max(0, u - 2.9)
            self.rail.location = (0, .0012 * math.sin(u * 5) * (1 - q), z)
            for o, b in self.beads: v = inout((u - 2.55 - b * .5) / .7); o.hide_render = v <= 0; o.scale = Vector((1.5, .8, .8)) * max(.01, v) if b < 1.05 else Vector((.9, .7, 1.4 + 2.2 * v)) * max(.01, v)
            self.look(mix((.30, -.44, .25), (.17, -.33, .185)) + h * .5, mix((0, 0, .150), (0, 0, .118)), 38, (0, -.02, .125), 4)
        elif one in ('panel', 'clamp', 'sand', 'varnish'):
            show(tree(self.flat), True)
            for o, b in self.fg: o.hide_render = one != 'clamp'
            loc = {k_: Vector() for k_ in self.fp}
            if one == 'panel':
                q = inout((u - .2) / 2.3); loc['top'] = Vector((0, 0, .34)); loc['p11'] = Vector((0, 0, .60 * (1 - q))); loc['right'] = Vector()
            for k_, obs in self.fp.items():
                for o in obs: o.location = loc[k_]
            if one == 'panel':
                self.look(mix((1.22, -.72, .62), (1.05, -.62, .55)) + h, mix((.62, .10, .06), (.52, .10, .06)), 32, mix((.8, .12, .08), (.62, .12, .08)), 5)
            elif one == 'clamp':
                q = min(1, u / 2.7)
                for i, (g, m, sc) in enumerate(self.cl):
                    show(tree(g), True); m.location.y = 0; e = .026 * (1 - ease(q))
                    sc.location.y = -.47 + .005 - e + .0; sc.rotation_euler.y = -26 * ease(q) * (1 if i != 1 else .9)
                for o, b in self.fg: v = inout((u - 1.0 - b * 1.0) / .9); o.hide_render = v <= 0; o.scale = Vector((.9, .7, 1.8)) * max(.01, v)
                self.look(mix((-.36, -1.02, .42), (-.95, -1.30, .86)) + h, mix((.0, -.42, .08), (.05, -.05, .04)), mix((36, 0, 0), (30, 0, 0)).x, mix((.0, -.47, .083), (.0, -.35, .08)), 4.5)
            elif one == 'sand':
                self.film.hide_render = False
                x = -.30 + .55 * u / D + .11 * math.sin(u * 9); y = -W / 2 + S / 2 + .006 * math.sin(u * 4)
                self.sk.default_value = ((H / 2 - (-.32 + .55 * u / D)) / H + .2) / 1.4
                self.block.location = (x, y, .0607 + T / 2); self.block.rotation_euler = (0, 0, .06 * math.sin(u * 9))
                self.fly(self.grains, u + 1, D + 1, lambda t: (-.30 + .55 * max(0, t - 1) / D + .11 * math.sin((t - 1) * 9) + .05, y - .02, .086), (.10, -.10, .12), .13, floor=.0605 + T / 2, count=900)
                self.look(mix((.42, -.98, .40), (.46, -.88, .33)) + h, mix((-.04, -.34, .08), (.08, -.34, .08)), 36, (x, y - .02, .09), 4)
            else:
                show(tree(self.varn), True); q = .30 + .42 * u / D; self.vk.default_value = q
                x = -H / 2 + (1.4 * q - .2) * H; y = -W / 2 + .30 + .26 * math.sin(u * 4.6)
                self.brush.location = (x + .01, y, .0607 + T / 2 + .001); self.brush.rotation_euler = (-.55 * math.cos(u * 4.6), -.35, math.pi / 2 + .25)
                self.brush.rotation_euler = (.0, .55, .35 * math.cos(u * 4.6))
                self.look(mix((.52, -1.02, .74), (.62, -.92, .66)) + h, mix((-.10, -.16, .05), (.12, -.14, .05)), 33, (x, y, .085), 5)
        elif one == 'hinge':
            q = ease(u / .7); self.hinge.location = (0, -.05 * (1 - q), .09 * (1 - q)); self.leaf2.rotation_euler = (1.62 - .0 * u, 0, 0)
            d = None
            for i, s in enumerate(self.screws):
                t = (u - .85 - i * 1.08) / .95; v = inout(t); show(tree(s), t > -.15); z = .024 * (1 - v)
                s.location.z = z; s.rotation_euler.z = -v * 20
                if -.15 < t < 1.1: d = (s, z)
            show(tree(self.driver), d is not None)
            if d: self.driver.location = d[0].location + Vector((0, 0, .0016)); self.driver.rotation_euler = (0, 0, d[0].rotation_euler.z)
            self.look(mix((.17, .24, 60.175), (.13, .20, 60.135)) + h * .3, mix((.0, .012, 60.020), (.006, .012, 60.008)), 40, (0, .012, 60.004), 5)
        elif one == 'hang':
            a = 1.0 * (1 - inout((u - 1.6) / 2.1)); self.dr.rotation_euler.z = -a
            s = inout((u - .1) / 1.1); self.lockc.location.x = W + .14 * (1 - s)
            near = min(1, a / .035) if u > 2 else 1; self.lt.location.x = -.012 * (1 if 0 < a < .03 and u > 2 else 0)
            p = Vector((W * math.cos(a), .030 - W * math.sin(a), 81.0))
            c0, c1 = Vector((p.x + .42, p.y - .34, 81.16)), Vector((1.02, -.62, 81.12))
            t = inout((u - 1.5) / 2.0); self.look(c0.lerp(c1, t) + h, Vector((p.x - .02, p.y, 81.0)).lerp(Vector((W - .02, 0, 81.0)), t), 34, p.lerp(Vector((W, .0, 81.0)), t), 5)
        elif one == 'end':
            self.lockc.location.x = W; self.lt.location.x = 0; self.dr.rotation_euler.z = .62 * inout((u - .9) / 2.6)
            self.look(mix((.95, -3.15, 81.30), (.70, -2.65, 81.22)) + h, mix((.38, 0, 81.06), (.40, 0, 81.04)), 28, (.4, 0, 81), 7)


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    bpy.context.scene.cycles.transparent_max_bounces = 24
    s = Door()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                s.at(one, f / FPS); render(p)
