"""«أوضة بتطلع من الأرض»: one room built at full scale on a working site, seen from eye level and close up. Every bar, tie, brick and board is its own piece.

    python3 scripts/film/build.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots: see SECS; frames already there are skipped
"""
import sys
import numpy as np
import room as R
from room import *
from mathutils import noise, Matrix

X, Y0, Y1 = 1.70, 0.0, 3.0        # column centres
C = .15                           # half a column
FOOT, FT, FB = .62, -1.02, -1.50  # half a footing, its top, its bottom; blinding below
TOP, DROP = 3.0, 2.62             # top of the roof slab, underside of its beams
BL, BH, BD, J = .25, .065, .12, .012   # brick and joint
SECS = {'hook': 3.6, 'dig': 4.3, 'mesh': 4.2, 'cage': 4.2, 'pour': 4.4, 'fill': 3.2, 'form': 4.6, 'roof': 5.0, 'brick': 5.0, 'wall': 3.6, 'pipes': 4.0, 'plaster': 5.0, 'paint': 4.2, 'end': 4.6}
WIN = (-.62, .62, .98, 2.14)      # window: x0, x1, z0, z1


# ---------- materials ----------
def boxmap(name, folder, scale, value=1, sat=1, tint=None, rough=None, bump=1.0):
    """A scanned material projected from three sides in world space: no stretching on slopes, no UVs needed."""
    m = pbr(name, folder, scale, tint, 0, rough, value, sat)
    n, l = m.node_tree.nodes, m.node_tree.links
    co = n.new('ShaderNodeTexCoord').outputs['Object']
    mp = next(q for q in n if q.type == 'MAPPING')
    l.new(co, mp.inputs[0])
    for q in n:
        if q.type == 'TEX_IMAGE':
            q.projection, q.projection_blend = 'BOX', .3
        if q.type == 'NORMAL_MAP':
            q.inputs['Strength'].default_value = bump
    return m


def bumpy(m, scale, strength, dist=.004, detail=6, coord='Object'):
    """Adds fine relief on top of whatever normal a material already has."""
    n, l = m.node_tree.nodes, m.node_tree.links
    b = next(q for q in n if q.type == 'BSDF_PRINCIPLED')
    t, q = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeBump')
    t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, detail
    q.inputs['Strength'].default_value, q.inputs['Distance'].default_value = strength, dist
    l.new(n.new('ShaderNodeTexCoord').outputs[coord], t.inputs['Vector']); l.new(t.outputs[0], q.inputs['Height'])
    if b.inputs['Normal'].links:
        l.new(b.inputs['Normal'].links[0].from_socket, q.inputs['Normal'])
    l.new(q.outputs[0], b.inputs['Normal'])
    return m


def speckled(name, a, b, c, scale, rough=.85, each=.0, bump=.5, dist=.003):
    """Two-tone mineral surface with pits; 'each' lets every object differ a little."""
    m = mat(name, a, rough)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']
    co = n.new('ShaderNodeTexCoord').outputs['Object']
    inf = n.new('ShaderNodeObjectInfo')
    t = n.new('ShaderNodeTexNoise'); t.noise_dimensions = '4D'
    t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, 8
    w = n.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = 40
    l.new(inf.outputs['Random'], w.inputs[0]); l.new(w.outputs[0], t.inputs['W']); l.new(co, t.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[1].position = .34, .66
    e[0].color, e[1].color = srgb(b), srgb(c)
    q = e.new(.5); q.color = srgb(a)
    l.new(t.outputs[0], r.inputs[0])
    hs = n.new('ShaderNodeHueSaturation')
    k = n.new('ShaderNodeMapRange'); k.inputs['To Min'].default_value, k.inputs['To Max'].default_value = 1 - each, 1 + each
    l.new(inf.outputs['Random'], k.inputs[0]); l.new(k.outputs[0], hs.inputs['Value'])
    l.new(r.outputs[0], hs.inputs['Color']); l.new(hs.outputs[0], p.inputs['Base Color'])
    return bumpy(m, scale * 4, bump, dist)


def steel_bar():
    """Rebar as it sits on a site: grey mill skin with rust breaking through."""
    m = mat('rebar', '#5a4a40', .6, .55)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n['Principled BSDF']
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 14, 9
    l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], t.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = .40, .62, srgb('#57524f'), srgb('#7a4a2f')
    l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], p.inputs['Base Color'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = .85, .1
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = .4, .62
    l.new(t.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], p.inputs['Metallic'])
    return bumpy(m, 180, .3, .001, coord='Generated')


def coating(name, axis, lo, hi, base, patchy=None, noise_scale=2.4, rough=.6, wet=None):
    """A layer over whatever lies behind it: spreads along an axis with a hand-worked edge ('k' 0..1). With 'patchy' it stays in blobs, like a thrown splash coat."""
    m = base.copy(); m.name = name
    n, l = m.node_tree.nodes, m.node_tree.links
    out = next(q for q in n if q.type == 'OUTPUT_MATERIAL')
    src = out.inputs[0].links[0].from_socket
    geo, sep, ns = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeTexNoise')
    l.new(geo.outputs['Position'], sep.inputs[0]); l.new(geo.outputs['Position'], ns.inputs['Vector'])
    ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = noise_scale, 6

    def op(kind, a, b, clamp=False):
        q = n.new('ShaderNodeMath'); q.operation, q.use_clamp = kind, clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: l.new(v, q.inputs[i])
        return q.outputs[0]
    k = n.new('ShaderNodeValue'); k.outputs[0].default_value = 0
    edge = op('ADD', op('MULTIPLY', op('SUBTRACT', sep.outputs[axis], lo), 1 / (hi - lo)), op('MULTIPLY', op('SUBTRACT', ns.outputs[0], .5), .22))
    front = op('ADD', op('MULTIPLY', k.outputs[0], 1.4), -.2)
    mask = op('MULTIPLY', op('SUBTRACT', front, edge), 60, True)
    if patchy:
        blob = n.new('ShaderNodeTexNoise'); blob.inputs['Scale'].default_value, blob.inputs['Detail'].default_value = patchy, 7
        l.new(geo.outputs['Position'], blob.inputs['Vector'])
        mask = op('MULTIPLY', mask, op('MULTIPLY', op('SUBTRACT', blob.outputs[0], .47), 22, True))
    if wet:  # darker and shinier just behind the working edge
        p = next(q for q in n if q.type == 'BSDF_PRINCIPLED')
        age = op('MULTIPLY', op('SUBTRACT', front, edge), wet, True)
        c = p.inputs['Base Color'].links[0].from_socket if p.inputs['Base Color'].links else None
        mx = n.new('ShaderNodeMix'); mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'; mx.inputs[0].default_value = 1
        g = n.new('ShaderNodeMapRange'); g.inputs['To Min'].default_value, g.inputs['To Max'].default_value = .55, 1
        l.new(age, g.inputs[0])
        if c: l.new(c, mx.inputs[6])
        else: mx.inputs[6].default_value = p.inputs['Base Color'].default_value
        l.new(g.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], p.inputs['Base Color'])
        for q in list(p.inputs['Roughness'].links): l.remove(q)
        h = n.new('ShaderNodeMapRange'); h.inputs['To Min'].default_value, h.inputs['To Max'].default_value = .30, .85
        l.new(age, h.inputs[0]); l.new(h.outputs[0], p.inputs['Roughness'])
    tr, mx = n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader')
    l.new(mask, mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(src, mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    return m, k.outputs[0]


# ---------- shapes ----------
def sweep(name, pts, r, m, ribs=False, sides=8, closed=False, parent=None):
    """A bar bent through the points. Ribs are real: slanted, every 9 mm, with the two lengthways seams rebar has."""
    P = [Vector(p) for p in pts]
    if closed: P.append(P[0])
    out = []
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        k = max(1, int(L / .003)) if ribs else 1
        out += [a.lerp(b, i / k) for i in range(k)]
    out.append(P[-1])
    v, f, along = [], [], 0
    up = Vector((0, 0, 1))
    for i, p in enumerate(out):
        a, b = out[max(0, i - 1)], out[min(len(out) - 1, i + 1)]
        d = (b - a).normalized()
        s = d.cross(up)
        s = (s if s.length > .05 else d.cross(Vector((1, 0, 0)))).normalized(); t = s.cross(d)
        along += (p - out[i - 1]).length if i else 0
        for j in range(sides):
            q = 2 * math.pi * j / sides
            rr = r
            if ribs:
                rr = r * (1.0 + (.17 if (along / .009 + (j % (sides // 2)) / (sides / 2) * .9) % 1 < .40 else -.03)) if j % (sides // 2) else r * 1.13
            v.append(p + s * math.cos(q) * rr + t * math.sin(q) * rr)
    n = len(out)
    for i in range(n - 1):
        for j in range(sides):
            f.append((i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j))
    f += [tuple(range(sides - 1, -1, -1)), tuple((n - 1) * sides + j for j in range(sides))]
    return mesh(name, v, f, m, parent)


def arc(pts, r=.03, n=5):
    """Round the corners of a path."""
    P = [Vector(p) for p in pts]; out = [P[0]]
    for a, b, c in zip(P, P[1:], P[2:]):
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        out += [p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t for t in [i / n for i in range(n + 1)]]
    return out + [P[-1]]


def copy(ob, at=(0, 0, 0), rot=(0, 0, 0), parent=None, scale=(1, 1, 1)):
    q = bpy.data.objects.new(ob.name, ob.data)
    for m in ob.modifiers:
        w = q.modifiers.new(m.name, m.type)
        for p in ('width', 'segments', 'limit_method'):
            if hasattr(m, p): setattr(w, p, getattr(m, p))
    bpy.context.scene.collection.objects.link(q)
    q.location, q.rotation_euler, q.scale, q.parent = at, rot, scale, parent
    return q


def tie(m):
    """A twist of black binding wire round a crossing."""
    pts = [(.016 * math.cos(a) * (1 + .1 * math.sin(3 * a)), .016 * math.sin(a), .006 * math.sin(2 * a) + .004) for a in [i / 14 * 4 * math.pi for i in range(29)]]
    pts += [(.016 + .0022 * math.cos(i * 1.7) + i * .0011, .0022 * math.sin(i * 1.7), .006 + i * .0022) for i in range(14)]
    return sweep('tie', pts, .0009, m, sides=5)


def field(name, n, x0, x1, y0, y1, m, z=0):
    """A grid to be shaped by numpy."""
    xs, ys = np.linspace(x0, x1, n[0]), np.linspace(y0, y1, n[1])
    v = [(x, y, z) for y in ys for x in xs]
    f = [(j * n[0] + i, j * n[0] + i + 1, (j + 1) * n[0] + i + 1, (j + 1) * n[0] + i) for j in range(n[1] - 1) for i in range(n[0] - 1)]
    ob = mesh(name, v, f, m)
    ob['xy'] = 1
    return ob, np.array([q[0] for q in v]), np.array([q[1] for q in v])


def lift(ob, x, y, z):
    co = np.empty(len(x) * 3); co[0::3], co[1::3], co[2::3] = x, y, z
    ob.data.vertices.foreach_set('co', co); ob.data.update()


def rough_(x, y, scale, seed=0, octaves=5):
    return np.array([noise.fractal(Vector((a * scale + seed, b * scale, seed * .37)), 1.0, 2.0, octaves) for a, b in zip(x, y)])


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def show(obs, on):
    for o in obs:
        o.hide_render = not on


def tree(g):
    return [g, *g.children_recursive]


def glass():
    m = bpy.data.materials.new('pane'); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    t, g, x, f, o = n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeBsdfGlossy'), n.new('ShaderNodeMixShader'), n.new('ShaderNodeFresnel'), n.new('ShaderNodeOutputMaterial')
    t.inputs[0].default_value, g.inputs['Roughness'].default_value, f.inputs[0].default_value = (.62, .72, .74, 1), .02, 1.9
    l.new(f.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    return m


def plant(turn):
    """One bush of the scanned set, stood at the origin."""
    g = asset('shrub_04', (0, 0, 0), turn, 1)
    ms = [o for o in g.children if o.type == 'MESH']
    keep = max(ms, key=lambda o: o.dimensions.z)
    for o in ms:
        if o is not keep: bpy.data.objects.remove(o)
    keep.location = (0, 0, 0)
    return g


def big(g, size, axis=2):
    """Scale a scanned model so it measures 'size' metres along an axis."""
    bpy.context.view_layer.update()
    q = [(o.matrix_world @ Vector(c))[axis] for o in tree(g) if o.type == 'MESH' for c in o.bound_box]
    g.scale = (size / (max(q) - min(q)),) * 3


# ---------- the site ----------
class Build:
    def __init__(self):
        sky('hilltop_construction', float(os.environ.get('SUN', -48)))
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .8
        self.haze()
        self.mats(); self.ground(); self.foundations(); self.columns(); self.roof(); self.bricks(); self.pipes(); self.finish(); self.yard(); self.street()
        self.fillight = light('bounce', 'AREA', (-3.5, -6, 3.5), (0, 0, 1), 60, 4, '#ffeeda')
        self.inside = light('inside', 'AREA', (.9, 1.0, 2.2), (-1.7, 1.7, 1.2), 0, .8, '#ffffff')
        self.cam = camera((-3.4, -5, 1.6), (0, 0, 1), 35)
        self.cam.data.dof.use_dof = True

    def haze(self):
        """What the camera sees of the sky: pale at the skyline, blue above. The light still comes from the real one."""
        nt = bpy.context.scene.world.node_tree; n, l = nt.nodes, nt.links
        out = next(q for q in n if q.type == 'OUTPUT_WORLD'); real = out.inputs[0].links[0].from_socket
        tc, sp, rp, bg, lp, mx = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValToRGB'), n.new('ShaderNodeBackground'), n.new('ShaderNodeLightPath'), n.new('ShaderNodeMixShader')
        cl = n.new('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value, cl.inputs['Detail'].default_value = 3.2, 9
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 4.5)
        l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(tc.outputs['Generated'], mp.inputs[0]); l.new(mp.outputs[0], cl.inputs['Vector']); l.new(sp.outputs[2], rp.inputs[0])
        e = rp.color_ramp.elements; e[0].position, e[1].position, e[0].color, e[1].color = 0, .75, srgb('#ecdfc8'), srgb('#4f86bd')
        q = e.new(.22); q.color = srgb('#b4cfe2')
        cr = n.new('ShaderNodeValToRGB'); c = cr.color_ramp.elements; c[0].position, c[1].position, c[0].color, c[1].color = .52, .78, (0, 0, 0, 1), (.55, .55, .55, 1)
        w = n.new('ShaderNodeMix'); w.data_type = 'RGBA'; l.new(cl.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], w.inputs[0]); l.new(rp.outputs[0], w.inputs[6]); w.inputs[7].default_value = srgb('#fbf6ec')
        l.new(w.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.5
        l.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); l.new(real, mx.inputs[1]); l.new(bg.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])

    def mats(self):
        self.conc = bumpy(boxmap('conc', 'concrete_wall_005', 1.7, 1.75, .25), 60, .25)
        self.wetc = bumpy(boxmap('wetc', 'gravel_concrete_03', .9, 1.05, .35, rough=.22), 55, 1.0, .010)
        self.ply = boxmap('ply', 'plywood', 1.1, 1.15, 1.0)
        self.timber = boxmap('timber', 'plywood', .55, .95, 1.15, rough=.75)
        self.dirty = boxmap('dirty', 'wood_planks_dirt', 1.4, 1.2, .9)
        self.steel, self.wire = steel_bar(), mat('wire', '#26221f', .45, .7)
        self.prop = bumpy(mat('prop', '#b8431f', .5, .2), 30, .3)
        self.galv = bumpy(mat('galv', '#9aa0a3', .38, .9), 40, .15)
        self.brk = speckled('brk', '#a4583c', '#874430', '#b9765a', 34, .88, .16, .7, .003)
        self.mortar = speckled('mortar', '#8f8a82', '#77726b', '#a8a399', 26, .92, .04, .9, .006)
        self.plas = bumpy(speckled('plas', '#a7a198', '#9b958c', '#b2aca3', 3.5, .9, 0, .5, .002), 160, .45, .0012)
        self.black = mat('blackp', '#16181a', .4)

    def ground(self):
        self.soilm = bumpy(boxmap('soil', 'brown_mud_dry', 1.9, 1.35, .75), 9, .5, .03)
        self.soil, x, y = field('ground', (300, 300), -7, 7, -5.2, 8.8, self.soilm)
        self.gx, self.gy = x, y
        a, b = rough_(x, y, .55, 3) * .035, rough_(x, y, 4.5, 9) * .018
        self.flat = a + b - .015
        dx = np.maximum(np.maximum(-2.62 - x, x - 2.62), 0); dy = np.maximum(np.maximum(-.92 - y, y - 3.92), 0)
        d = np.hypot(dx, dy) + rough_(x, y, 1.6, 5) * .14
        self.pit = -1.62 * smooth(1 - d / .62) + rough_(x, y, 2.2, 21) * .05 + b * 1.6
        self.pile = 1.15 * np.exp(-(((x - 4.7) / 1.15) ** 2 + ((y - 3.2) / 1.7) ** 2)) + .75 * np.exp(-(((x + 4.6) / .8) ** 2 + ((y - 4.6) / 1.3) ** 2))
        self.pile *= 1 + rough_(x, y, 2.0, 40) * .35
        self.dist = d
        # far ground, so the plot does not end
        far = mesh('far', [(-60, -60, -.10), (60, -60, -.10), (60, 60, -.10), (-60, 60, -.10), (-6.9, -5.1, -.10), (6.9, -5.1, -.10), (6.9, 8.7, -.10), (-6.9, 8.7, -.10)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], boxmap('farm', 'brown_mud_dry', 5, 1.25, .7))
        # white setting-out lines
        lime = mat('lime', '#f3f1ea', .95)
        self.lime = []
        r = random.Random(3)
        def line(ax, ay, bx, by):
            L = math.hypot(bx - ax, by - ay); n = int(L / .010)
            v, f = [], []
            for i in range(n):
                t = i / n + r.uniform(-.004, .004); s = .003 + r.random() * .007
                px, py = ax + (bx - ax) * t + r.gauss(0, .018), ay + (by - ay) * t + r.gauss(0, .018)
                k = len(v); h = .004 + r.random() * .006
                v += [(px - s, py - s, 0), (px + s, py - s, 0), (px + s, py + s, 0), (px - s, py + s, 0), (px, py, h)]
                f += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
            ob = mesh('lime', v, f, lime, None, False)
            for w in ob.data.vertices:
                i = int(np.argmin((self.gx[:300] - w.co.x) ** 2)); j = int(np.argmin((self.gy[::300] - w.co.y) ** 2))
                w.co.z += self.flat[j * 300 + i] + .003
            self.lime.append(ob)
        for a_ in ((-2.7, -1, 2.7, -1), (2.7, -1, 2.7, 4), (-2.7, 4, 2.7, 4), (-2.7, -1, -2.7, 4), (-X - C, -1.4, -X - C, 4.4), (X + C, -1.4, X + C, 4.4), (-3.1, -C, 3.1, -C)):
            line(*a_)
        self.pegs = []
        for px, py in ((-3.1, -1.25), (3.1, -1.25), (-3.1, 4.25), (3.1, 4.25), (-X, -1.5), (X, -1.5)):
            q = slab('peg', (px - .022, py - .022, -.2), (px + .022, py + .022, .42), self.timber, .004); q.rotation_euler = (r.gauss(0, .04), r.gauss(0, .04), r.random())
            self.pegs.append(q)
        red = mat('string', '#d8402a', .7)
        for a_, b_ in ((0, 1), (0, 2), (1, 3)):
            p, q = self.pegs[a_].location, self.pegs[b_].location
            self.pegs.append(sweep('string', [(p.x, p.y, .36), ((p.x + q.x) / 2, (p.y + q.y) / 2, .345), (q.x, q.y, .36)], .0022, red, sides=5))
        # loose stones
        self.stones = []
        proto = []
        stone = speckled('stone', '#a08c70', '#7a684f', '#c2b093', 14, .9, .25, .6)
        for i in range(5):
            o = ball('stn', .03, (0, 0, -50), stone, None, (1, 1, 1), 12)
            for w in o.data.vertices: w.co *= 1 + .5 * noise.noise(w.co * 38 + Vector((i * 7, 0, 0)))
            proto.append(o)
        for i in range(520):
            px, py = r.uniform(-6.4, 6.4), r.uniform(-4.4, 7)
            if abs(px) < 3.2 and -1.5 < py < 4.5: continue
            s = r.choice((.25, .35, .5, .5, .8, 1.3))
            j = int(np.argmin((self.gx[:300] - px) ** 2)); k = int(np.argmin((self.gy[::300] - py) ** 2))
            self.stones.append((copy(r.choice(proto), (px, py, 0), (r.random() * 6, r.random() * 6, r.random() * 6), None, (s, s, s * .7)), k * 300 + j))
        self.clods = []
        for i in range(260):  # dug earth in the air
            s = r.choice((.6, .9, 1.4, 2.0, 3.0))
            q = copy(r.choice(proto), (0, 0, -40), (r.random() * 6,) * 3, None, (s, s, s * .8))
            q.active_material_index = 0
            self.clods.append((q, r.random(), r.uniform(-2.4, 2.4), r.uniform(-.7, 3.6), r.uniform(2.0, 4.2), r.choice((-1, 1, 1)), r.random()))
        clodm = speckled('clod', '#7c6245', '#5b452f', '#9b7f5c', 16, .95, .2, .8)
        clod = [bpy.data.meshes.new_from_object(p) for p in proto]
        for c in clod: c.materials.clear(); c.materials.append(clodm)
        for i, q in enumerate(self.clods): q[0].data = clod[i % 5]

    def land(self, pit=0, fill=0, pile=1):
        """fill: how far the pit has been brought back up, in level layers."""
        h = self.flat * (1 - pit) + self.pit * pit
        if fill:
            level = -1.62 + 1.62 * fill
            h = np.maximum(h, np.minimum(level + self.flat * .7 - .01, np.where(self.dist < .7, 9, -9)))
            h = np.where(h > .15, self.flat, h)
        h = h + self.pile * pile
        lift(self.soil, self.gx, self.gy, h)
        for o, i in self.stones: o.location.z = h[i] + .004
        return h

    def foundations(self):
        s = self.steel
        self.blind, self.fbars, self.fties, self.fform, self.fconc, self.chairs, self.tar = [], [], [], [], [], [], []
        lean = bumpy(boxmap('lean', 'concrete_floor_02', 1.2, 1.5, .2), 50, .6, .008)
        L = FOOT - .05
        bent = lambda n, k: sweep(n, arc([(-L, 0, .30), (-L, 0, 0), (L, 0, 0), (L, 0, .30)], .05), .0080, s, True, 10)
        one = bent('fb', 0); one.location = (0, 0, -50)
        wire = tie(self.wire); wire.location = (0, 0, -50)
        self.wireproto = wire
        cube = slab('biscuit', (-.025, -.025, -.025), (.025, .025, .025), self.mortar, .004); cube.location = (0, 0, -50)
        r = random.Random(6)
        tarm = bumpy(mat('tar', '#0e0e10', .28), 45, .7, .006)
        self.tark = []
        for i, (cx, cy) in enumerate(((-X, Y0), (X, Y0), (-X, Y1), (X, Y1))):
            self.blind.append(slab('blinding', (cx - FOOT - .12, cy - FOOT - .12, FB - .10), (cx + FOOT + .12, cy + FOOT + .12, FB), lean, .015))
            z = FB + .058
            n = 9
            for k in range(n):
                t = -L + .03 + k * (2 * L - .06) / (n - 1)
                self.fbars.append((copy(one, (cx, cy + t + r.gauss(0, .003), z), (0, 0, r.gauss(0, .006))), i, k / n * .5))
                self.fbars.append((copy(one, (cx + t + r.gauss(0, .003), cy, z + .017), (0, 0, math.pi / 2 + r.gauss(0, .006))), i, .5 + k / n * .5))
                for q in range(n):
                    if (k + q) % 2 == 0 or i > 1 and False:
                        u = -L + .03 + q * (2 * L - .06) / (n - 1)
                        self.fties.append((copy(wire, (cx + u, cy + t, z + .012), (r.gauss(0, .2), r.gauss(0, .2), r.random() * 6)), i, (k * n + q) / n / n))
            for a in (-.4, 0, .4):
                for b in (-.4, 0, .4):
                    self.chairs.append(copy(cube, (cx + a + .03, cy + b + .03, FB + .025), (0, 0, r.random())))
            # boards round the footing, with stakes and struts
            g = []
            F = FOOT + .003
            for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                for j in range(3):
                    z0 = FB + j * .165
                    if sx: g.append(slab('fbd', (min(sx * F, sx * (F + .025)) + cx, cy - F - .06, z0 + .002), (max(sx * F, sx * (F + .025)) + cx, cy + F + .06, z0 + .160), self.timber, .003))
                    else: g.append(slab('fbd', (cx - F - .03, min(sy * F, sy * (F + .025)) + cy, z0 + .002), (cx + F + .03, max(sy * F, sy * (F + .025)) + cy, z0 + .160), self.timber, .003))
                for j in (-.42, 0, .42):
                    a = (cx + sx * (F + .05), cy + j) if sx else (cx + j, cy + sy * (F + .05))
                    g.append(slab('stk', (a[0] - .024, a[1] - .024, FB - .1), (a[0] + .024, a[1] + .024, FT + .10), self.dirty, .003))
            self.fform.append(g)
            self.fconc.append(slab('footing', (cx - FOOT, cy - FOOT, FB), (cx + FOOT, cy + FOOT, FT), self.conc, .012))
            m, k = coating(f'tar{i}', 2, FB, FT + .45, tarm, noise_scale=4)
            self.tark.append(k)
            self.tar.append(slab('tar', (cx - FOOT - .004, cy - FOOT - .004, FB), (cx + FOOT + .004, cy + FOOT + .004, FT + .004), m, .012))
            self.tar.append(slab('tar', (cx - C - .004, cy - C - .004, FT), (cx + C + .004, cy + C + .004, FT + .55), m, .006))
        self.lake, self.lx, self.ly = field('lake', (110, 110), -X - FOOT, -X + FOOT, -FOOT, FOOT, self.wetc)
        self.ln = rough_(self.lx, self.ly, 9, 2, 6)
        self.ln2 = rough_(self.lx, self.ly, 26, 7, 4)
        # tie beams between the footings' stubs, at ground level
        self.ground_beams = [slab('gb', (-X, Y0 - .12, -.34), (X, Y0 + .12, .06), self.conc, .008), slab('gb', (-X - .12, Y0, -.34), (-X + .12, Y1, .06), self.conc, .008), slab('gb', (X - .12, Y0, -.34), (X + .12, Y1, .06), self.conc, .008), slab('gb', (-X, Y1 - .12, -.34), (X, Y1 + .12, .06), self.conc, .008)]
        self.floor = slab('floor', (-X, Y0, -.05), (X, Y1, .05), lean, .005)

    def columns(self):
        s, r = self.steel, random.Random(8)
        K = C - .032
        H = TOP + .55
        bar = sweep('cb', arc([(.16, 0, 0), (0, 0, 0), (0, 0, H - FB - .08)], .05), .0085, s, True, 10); bar.location = (0, 0, -50)
        hoop = sweep('hoop', arc([(K + .012, K - .055, .012), (K + .012, K + .012, 0), (-K - .012, K + .012, 0), (-K - .012, -K - .012, 0), (K + .012, -K - .012, 0), (K + .012, K + .012, .009), (K - .045, K - .03, .012)], .018), .0042, s, False, 8); hoop.location = (0, 0, -50)
        self.cbars, self.hoops, self.cties, self.cols, self.cform, self.cwet = [], [], [], [], [], []
        spots = [(a, b) for a in (-K, 0, K) for b in (-K, 0, K) if a or b]
        for i, (cx, cy) in enumerate(((-X, Y0), (X, Y0), (-X, Y1), (X, Y1))):
            for a, b in spots:
                self.cbars.append((copy(bar, (cx + a, cy + b, FB + .085), (r.gauss(0, .001), r.gauss(0, .001), math.atan2(b, a))), i))
            z, k = FB + .22, 0
            zs = []
            while z < TOP + .15:
                zs.append(z)
                d = min(abs(z - .1), abs(z - DROP), abs(z - FT)); z += .085 if d < .5 else .15
            for k, z in enumerate(zs):
                self.hoops.append((copy(hoop, (cx, cy, z), (r.gauss(0, .008), r.gauss(0, .008), (k % 4) * math.pi / 2)), i, k / len(zs), z))
                for a, b in spots[::2]:
                    if i in (0,) or k % 3 == 0:
                        self.cties.append((copy(self.wireproto, (cx + a * 1.03, cy + b * 1.03, z), (1.2, r.random(), r.random() * 6), None, (.9,) * 3), i, k / len(zs)))
            self.cols.append(slab('column', (cx - C, cy - C, FT), (cx + C, cy + C, DROP + .02), self.conc, .008))
            # plywood shutter: four faces, uprights, clamps, raking struts
            g = empty(f'shutter{i}')
            faces = []
            for a, (sx, sy) in enumerate(((0, -1), (-1, 0), (1, 0), (0, 1))):
                h = empty('face', g); faces.append((h, sx, sy))
                w = C + (.018 if sy else 0)
                lo = (cx - w, cy + sy * C - (.018 if sy < 0 else 0), .06) if sy else (cx + sx * C - (.018 if sx < 0 else 0), cy - w, .06)
                hi = (cx + w, cy + sy * C + (.018 if sy > 0 else 0), DROP) if sy else (cx + sx * C + (.018 if sx > 0 else 0), cy + w, DROP)
                slab('ply', lo, hi, self.ply, .001, h)
                for t in (-.12, 0, .12):
                    q = C + .018
                    if sy: slab('up', (cx + t - .024, cy + sy * q - (.048 if sy < 0 else 0), .08), (cx + t + .024, cy + sy * q + (.048 if sy > 0 else 0), DROP - .03), self.timber, .003, h)
                    else: slab('up', (cx + sx * q - (.048 if sx < 0 else 0), cy + t - .024, .08), (cx + sx * q + (.048 if sx > 0 else 0), cy + t + .024, DROP - .03), self.timber, .003, h)
                for z in (.28, .72, 1.22, 1.76, 2.3):
                    q = C + .066
                    if sy: slab('clamp', (cx - .36, cy + sy * q - (.008 if sy < 0 else 0), z), (cx + .36, cy + sy * q + (.008 if sy > 0 else 0), z + .045), self.galv, .001, h)
                    else: slab('clamp', (cx + sx * q - (.008 if sx < 0 else 0), cy - .36, z + .05), (cx + sx * q + (.008 if sx > 0 else 0), cy + .36, z + .095), self.galv, .001, h)
                    for t in (-.245, .245):
                        p = (cx + t, cy + sy * (q + .012), z + .02) if sy else (cx + sx * (q + .012), cy + t, z + .07)
                        slab('wedge', (p[0] - .012, p[1] - .012, p[2] - .05), (p[0] + .012, p[1] + .012, p[2] + .055), self.prop, .003, h)
            st = empty('struts', g)
            if cy == Y0:
                sweep('rk', [(cx, cy - .24, 1.7), (cx, cy - 1.45, .03)], .024, self.prop, sides=12, parent=st)
            ox = -1 if cx < 0 else 1
            sweep('rk', [(cx + ox * .24, cy, 1.7), (cx + ox * 1.35, cy, .03)], .024, self.prop, sides=12, parent=st)
            self.cform.append((g, faces, st))

    def roof(self):
        s, r = self.steel, random.Random(12)
        D = .16
        self.props, self.deck, self.rmesh, self.rties, self.slabs, self.edge = [], [], [], [], [], []
        def prop(x, y, h):
            g = empty('prop', None, (x, y, .05))
            slab('pl', (-.06, -.06, 0), (.06, .06, .008), self.prop, .001, g)
            sweep('o', [(0, 0, .005), (0, 0, 1.55)], .030, self.prop, sides=14, parent=g); sweep('i', [(0, 0, 1.5), (0, 0, h - .06)], .024, self.galv, sides=14, parent=g)
            lathe('nut', [(.03, 1.50), (.046, 1.50), (.046, 1.57), (.03, 1.57)], self.galv, g, 14); sweep('h', [(-.12, 0, 1.535), (.12, 0, 1.535)], .008, self.galv, sides=8, parent=g)
            sweep('pin', [(-.06, 0, 1.63), (.06, 0, 1.63)], .006, self.steel, sides=8, parent=g)
            slab('hd', (-.07, -.07, h - .066), (.07, .07, h - .058), self.prop, .001, g)
            return g
        under = TOP - D - .018
        for x in (-1.28, -.42, .42, 1.28):
            for y in (.42, 1.5, 2.58):
                g = prop(x, y, under - .10 - .10 - .05); g.rotation_euler = (0, 0, r.random() * 6); self.props.append(g)
        for y in (.42, 1.5, 2.58):
            self.deck.append(slab('main', (-1.52, y - .035, under - .20), (1.52, y + .035, under - .10), self.timber, .004))
        for i in range(8):
            x = -1.42 + i * .4057
            self.deck.append(slab('joist', (x - .03, C + .06, under - .10), (x + .03, Y1 - C - .06, under), self.dirty, .004))
        for a, b in ((-1.55, -.33), (-.327, .893), (.896, 1.55)):
            for c, d in ((C, 1.5), (1.503, Y1 - C)):
                self.deck.append(slab('sheet', (a, c, under), (b, d, under + .018), self.ply, .001))
        # beam boxes and edge boards
        for lo, hi in (((-X - C - .02, -C - .02, DROP - .02), (X + C + .02, -C, TOP + .02)), ((-X - C - .02, -C, DROP - .02), (-X - C, Y1 + C, TOP + .02)), ((X + C, -C, DROP - .02), (X + C + .02, Y1 + C, TOP + .02)), ((-X - C, Y1 + C, DROP - .02), (X + C, Y1 + C + .02, TOP + .02)),
                       ((-X + C, -C, DROP - .02), (X - C, C, DROP)), ((-X - C, C, DROP - .02), (-X + C, Y1 - C, DROP)), ((X - C, C, DROP - .02), (X + C, Y1 - C, DROP)), ((-X + C, C, DROP), (X - C, C + .018, under)), ((-X + C, C, DROP), (-X + C + .018, Y1 - C, under)), ((X - C - .018, C, DROP), (X - C, Y1 - C, under))):
            self.edge.append(slab('form', lo, hi, self.ply, .001))
        for i in range(9):
            x = -X + i * .425
            self.edge.append(slab('wal', (x - .025, -C - .07, DROP - .10), (x + .025, -C - .02, TOP + .04), self.timber, .003))
        for i in range(8):
            y = .02 + i * .425
            self.edge.append(slab('wal', (-X - C - .07, y - .025, DROP - .10), (-X - C - .02, y + .025, TOP + .04), self.timber, .003))
        self.edge.append(slab('ledger', (-X - C - .1, -C - .11, DROP - .09), (X + C + .1, -C - .07, DROP - .02), self.dirty, .004))
        self.edge.append(slab('ledger', (-X - C - .11, -C - .1, DROP - .16), (-X - C - .07, Y1 + C, DROP - .09), self.dirty, .004))
        for x in (-1.1, 0, 1.1):
            g = prop(x, -.05, DROP - .02 - .05); self.props.append(g)
        for y in (.75, 1.6, 2.4):
            g = prop(-X, y, DROP - .02 - .05); self.props.append(g)
        # beam cages and slab mesh
        for k, (a, b) in enumerate((((-X - .1, 0), (X + .1, 0)), ((-X, -.1), (-X, Y1 + .1)), ((X, -.1), (X, Y1 + .1)))):
            d = (Vector((*b, 0)) - Vector((*a, 0))); L = d.length; nx = Vector((-d.y, d.x, 0)).normalized()
            for o in (-.10, 0, .10):
                for z in (DROP + .035, TOP - .05):
                    p, q = Vector((*a, z)) + nx * o, Vector((*b, z)) + nx * o
                    self.rmesh.append((sweep('bb', [p, q], .008, s, True, 8), .2 * k / 3))
        lx = sweep('sx', [(-X - .1, 0, 0), (X + .1, 0, 0)], .0055, s, True, 8); ly = sweep('sy', [(0, -.1, 0), (0, Y1 + .1, 0)], .0055, s, True, 8)
        lx.location = ly.location = (0, 0, -50)
        nX, nY = 21, 23
        for i in range(nX):
            self.rmesh.append((copy(lx, (r.gauss(0, .01), .05 + i * (Y1 - .1) / (nX - 1) + r.gauss(0, .004), TOP - D + .032)), .25 + .3 * i / nX))
        for i in range(nY):
            self.rmesh.append((copy(ly, (-X + .05 + i * (2 * X - .1) / (nY - 1) + r.gauss(0, .004), r.gauss(0, .01), TOP - D + .044)), .55 + .4 * i / nY))
        for i in range(nX):
            for j in range(nY):
                if (i + j) % 2 == 0:
                    self.rties.append((copy(self.wireproto, (-X + .05 + j * (2 * X - .1) / (nY - 1), .05 + i * (Y1 - .1) / (nX - 1), TOP - D + .04), (0, 0, r.random() * 6)), .55 + .4 * j / nY))
        self.slabs = [slab('roof', (-X - C, -C, TOP - D), (X + C, Y1 + C, TOP), self.conc, .008), slab('bm', (-X - C, -C, DROP), (X + C, C, TOP - D + .001), self.conc, .006), slab('bm', (-X - C, C, DROP), (-X + C, Y1 + C, TOP - D + .001), self.conc, .006), slab('bm', (X - C, C, DROP), (X + C, Y1 + C, TOP - D + .001), self.conc, .006), slab('bm', (-X + C, Y1 - C, DROP), (X - C, Y1 + C, TOP - D + .001), self.conc, .006)]
        self.wet, self.wx, self.wy = field('wetroof', (240, 200), -X - C + .002, X + C - .002, -C + .002, Y1 + C - .002, self.wetc)
        self.wn, self.wn2 = rough_(self.wx, self.wy, 5, 31, 6), rough_(self.wx, self.wy, 22, 37, 4)

    def bricks(self):
        r = random.Random(21)
        proto = []
        for i in range(4):
            o = slab('brick', (-BL / 2, -BD / 2, -BH / 2), (BL / 2, BD / 2, BH / 2), self.brk, .0035)
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            for v in me.vertices:
                v.co += Vector((noise.noise(v.co * 22 + Vector((i * 9, 0, 0))), noise.noise(v.co * 22 + Vector((0, i * 9, 3))), noise.noise(v.co * 22 + Vector((5, 0, i * 9))))) * .0028
            o.modifiers.clear(); o.data = me; o.location = (0, 0, -50); proto.append(o)
        half = [bpy.data.meshes.new_from_object(p) for p in proto]
        for h in half:
            for v in h.vertices: v.co.x *= .478
        self.wallb, self.beds = [], []
        step = BH + J
        rows = int((DROP - .06) / step)
        self.rows = rows
        def wall(kind, a0, a1, at, hole):
            L = a1 - a0
            n = round(L / (BL + J)); pitch = L / n; fit = (pitch - J) / BL
            for k in range(rows + 1):
                z = .06 + J + k * step + BH / 2
                if z + BH / 2 > DROP + .004: break
                xs = []
                p = a0 + J * .5
                if k % 2: xs.append((p + BL * .239, True)); p += pitch * .5
                while p + BL * .9 < a1 + .02:
                    xs.append((p + BL / 2, False)); p += pitch
                if k % 2: xs.append((a1 - BL * .239 - J * .5, True))
                segs = [(a0, a1)]
                if hole and hole[2] - .01 < z < hole[3] + .01: segs = [(a0, hole[0]), (hole[1], a1)]
                laid = []
                for x, hf in xs:
                    w = BL * (.239 if hf else .5)
                    if len(segs) == 2:
                        if x - w > hole[0] - .002 and x + w < hole[1] + .001: continue
                        if x + w > hole[0] and x - w < hole[0]:  # cut brick at the opening
                            nw = (hole[0] - (x - w)); x = x - w + nw / 2; sc = nw / (2 * w)
                            if nw < .03: continue
                        elif x - w < hole[1] and x + w > hole[1]:
                            nw = (x + w) - hole[1]; x = x + w - nw / 2; sc = nw / (2 * w)
                            if nw < .03: continue
                        else: sc = 1
                    else: sc = 1
                    if sc == 1 and not hf: sc = fit
                    b = copy(proto[0], (0, 0, 0)); b.data = (half if hf else proto_mesh)[r.randrange(4)]
                    b.scale.x = sc
                    j = Vector((r.gauss(0, .0012), r.gauss(0, .0016), r.gauss(0, .0012)))
                    b.location = (Vector((x, at, z)) if kind == 'x' else Vector((at, x, z))) + j
                    b.rotation_euler = (r.gauss(0, .006), r.gauss(0, .005), (0 if kind == 'x' else math.pi / 2) + r.gauss(0, .004) + (math.pi if r.random() < .5 else 0))
                    laid.append((b, b.location.copy(), x))
                bed = []
                for s0, s1 in segs:
                    e = BD / 2 - .009
                    lo, hi = ((s0, at - e, z - BH / 2 - J), (s1, at + e, z + BH / 2 - .003)) if kind == 'x' else ((at - e, s0, z - BH / 2 - J), (at + e, s1, z + BH / 2 - .003))
                    bed.append(slab('bed', lo, hi, self.mortar, .002))
                self.wallb.append((kind, k, laid, bed))
        proto_mesh = [p.data for p in proto]
        self.proto = proto
        f = C - BD / 2 - .012
        wall('x', -X + C, X - C, Y0 - f, WIN); wall('y', Y0 + C, Y1 - C, -X - f + .0, None); wall('x', -X + C, X - C, Y1 + f, None)
        self.lintel = slab('lintel', (WIN[0] - .2, Y0 - f - BD / 2 - .001, WIN[3]), (WIN[1] + .2, Y0 - f + BD / 2 + .001, WIN[3] + .14), self.conc, .005)
        self.face = Y0 - f - BD / 2   # outer brick face, front
        self.side = -X - f - BD / 2   # outer brick face, left
        self.inner = -X - f + BD / 2  # inner brick face, left
        # a fresh bed with relief for the close-up, on top of row 9
        self.fresh, self.fx, self.fy = field('fresh', (420, 34), -X + C, X - C, Y0 - f - .058, Y0 - f + .058, speckled('mortarwet', '#7d7871', '#66615a', '#938e85', 26, .42, 0, .9, .006))
        self.fn = rough_(self.fx, self.fy, 26, 4, 5) * .007 + rough_(self.fx, self.fy, 9, 14, 3) * .006
        self.trowel = asset('trowel_01', (0, 0, -50))
        self.line = sweep('mason line', [(-X + C - .05, self.face - .004, 0), (X - C + .05, self.face - .004, 0)], .0012, mat('nylon', '#e8e04a', .6), sides=5)

    def pipes(self):
        import wall as W
        self.pipework = []
        ora = bumpy(mat('orange', '#d2601a', .42), 20, .1)
        x = self.inner + .010
        chase = speckled('chase', '#6e4538', '#53342a', '#9a7a6a', 22, .95, 0, 1.0, .012)
        P = [([(x, .62, DROP), (x, .62, 1.24)], 0), ([(x, .74, DROP), (x, .74, .40)], .12), ([(x, 2.05, DROP), (x, 2.05, 1.0), (x, 1.62, 1.0), (x, 1.62, .40)], .25), ([(x, 2.17, DROP), (x, 2.17, 1.24)], .4)]
        for pts, at in P:
            self.pipework.append((W.corrugated('conduit', .0105, pts, ora), at, 'z'))
        for pts, at in P:  # the chases cut for them, raw at the edges
            for a, b in zip(pts, pts[1:]):
                lo, hi = [min(a[i], b[i]) for i in (1, 2)], [max(a[i], b[i]) for i in (1, 2)]
                self.pipework.append((slab('chase', (self.inner - .003, lo[0] - .024, lo[1] - .02), (self.inner + .003, hi[0] + .024, hi[1] + .02), chase, .002), at - .1, 's'))
        clip = self.galv
        for y, z0 in ((.62, 1.4), (.74, .7), (2.05, 1.2), (2.17, 1.5)):
            z = z0
            while z < DROP - .1:
                self.pipework.append((sweep('clip', arc([(x - .008, y - .028, z), (x + .013, y - .013, z), (x + .013, y + .013, z), (x - .008, y + .028, z)], .008), .0022, clip, sides=6), at, 's')); z += .42
        boxm = mat('backbox', '#2e6fb0', .5)
        cu = [mat(n, c, .4) for n, c in (('wr', '#c3271d'), ('wb', '#1d3f9b'), ('wg', '#3d8a3a'))]
        self.boxes = []
        r = random.Random(4)
        for y, z in ((.68, 1.19), (.74, .35), (1.62, .35), (2.17, 1.19)):
            g = empty('bx', None, (x - .012, y, z))
            w = .075 if z > 1 and y < 1 else .042
            for lo, hi in (((0, -w, -.042), (.004, w, .042)), ((0, -w, -.042), (.045, -w + .003, .042)), ((0, w - .003, -.042), (.045, w, .042)), ((0, -w, .039), (.045, w, .042)), ((0, -w, -.042), (.045, w, -.039))):
                slab('b', lo, hi, boxm, .0008, g)
            for i, m in enumerate(cu * (2 if w > .05 else 1)):
                a = (i - 1) * .018 + (.03 if i > 2 else (-.03 if w > .05 else 0))
                pts = [(.006, a * .6, .03), (.03, a, .005 + r.gauss(0, .01)), (.075 + r.random() * .02, a * 1.5 + r.gauss(0, .006), -.03 + r.gauss(0, .015)), (.10 + r.random() * .02, a * 1.8 + r.gauss(0, .01), -.055 + r.gauss(0, .02))]
                sweep('w', arc(pts, .02), .0019, m, sides=6, parent=g)
            dab = ball('dab', 1, (-.004, 0, 0), self.mortar, g, (.012, w + .035, .075), 20)
            self.boxes.append(g)
        # water: white pipe in the corner, with elbows
        white, green = mat('ppr', '#e9ebe6', .35), mat('pprg', '#2f8a4e', .4)
        y0 = 2.62
        for d, m in ((0, white), (.09, white)):
            self.pipework.append((W.pipe('ppr', .0125, [(x, y0 + d, DROP), (x, y0 + d, .55 + d), (x, 2.36 - d, .55 + d), (x + .09, 2.36 - d, .55 + d)], m, .012), .5, 'z'))
            for p in ((x, y0 + d, .55 + d), (x, 2.36 - d, .55 + d)):
                self.pipework.append((ball('elbow', .021, p, m, None, (1, 1, 1), 20), .5, 's'))
        self.dabs = []

    def finish(self):
        r = random.Random(31)
        x0, x1, f, s = -X - C, X + C, self.face, self.side
        # splash coat, then plaster, then paint: front face and left face
        rough = bumpy(speckled('splash', '#8d8880', '#757069', '#a5a097', 30, .95, 0, 1.0, .012), 90, 1.0, .010)
        paint = mat('paintbase', '#efe6d4', .7)
        paint = bumpy(bumpy(paint, 260, .25, .0008), 3, .08, .01)
        fy, sx = -C - .010, -X - C - .010   # finished planes sit just proud of the frame
        self.layers = {}
        def panel(name, m, front, d):
            """A skin over the wall with the window cut out."""
            q = []
            if front:
                for lo, hi in (((x0 - .012, fy - d, .06), (WIN[0], -C + .001, TOP)), ((WIN[1], fy - d, .06), (x1 + .012, -C + .001, TOP)), ((WIN[0], fy - d, .06), (WIN[1], -C + .001, WIN[2])), ((WIN[0], fy - d, WIN[3]), (WIN[1], -C + .001, TOP))):
                    q.append(slab(name, lo, hi, m, .0008))
            else:
                q.append(slab(name, (sx - d, -C - .010, .06), (-X - C + .001, Y1 + C + .01, TOP), m, .0008))
            return q
        self.sk, self.pk, self.ck = [], [], []
        self.skins = {'s': [], 'p': [], 'c': []}
        for front, ax, lo, hi in ((True, 2, 0, TOP), (False, 2, 0, TOP)):
            m, k = coating('splashk' + str(front), 0 if front else 1, x0 if front else -C, x1 if front else Y1 + C, rough, 26); self.sk.append(k)
            q = []
            b0 = f if front else s
            if front:
                for lo_, hi_ in (((-X + C, b0 - .006, .06), (WIN[0], b0 - .001, DROP)), ((WIN[1], b0 - .006, .06), (X - C, b0 - .001, DROP)), ((WIN[0], b0 - .006, .06), (WIN[1], b0 - .001, WIN[2])), ((WIN[0], b0 - .006, WIN[3]), (WIN[1], b0 - .001, DROP))): q.append(slab('sp', lo_, hi_, m, .0005))
            else: q.append(slab('sp', (b0 - .006, C, .06), (b0 - .001, Y1 - C, DROP), m, .0005))
            self.skins['s'] += q
            m, k = coating('plask' + str(front), 2, 0, TOP, self.plas, None, 3.2, wet=2.2); self.pk.append(k); self.skins['p'] += panel('pl', m, front, .004)
            m, k = coating('paintk' + str(front), 0 if front else 1, x0 if front else -C, x1 if front else Y1 + C, paint, None, 5, wet=5); self.ck.append(k); self.skins['c'] += panel('pt', m, front, .0065)
        # screed dots and strips
        self.dots, self.strips = [], []
        pm = speckled('screed', '#a19b91', '#8b857b', '#b6b0a5', 30, .8, .03, .8, .004)
        for x in (-1.42, -.82, .82, 1.42):
            for z in (.30, 1.05, 1.80, 2.5):
                self.dots.append(slab('dot', (x - .05, fy - .003, z - .05), (x + .05, f - .001, z + .05), pm, .006))
            self.strips.append(slab('strip', (x - .045, fy - .0032, .08), (x + .045, f - .001, DROP), pm, .006))
        self.rule = empty('rule')
        slab('ruler', (-1.75, fy - .035, -.045), (1.75, fy - .004, .045), mat('alu', '#c9ccce', .28, .95), .004, self.rule)
        for i in range(60):  # plaster dragged along on the edge
            a = r.uniform(-1.7, 1.7)
            o = ball('rag', r.uniform(.012, .03), (a, fy - .018, .05 + r.random() * .02), self.plas, self.rule, (1.9, .8, .6), 10)
        # roller
        g = self.roller = empty('roller')
        fleece = bumpy(mat('fleece', '#f3ead9', .95), 220, 1.0, .008)
        w = lathe('fl', [(.001, -.115), (.026, -.115), (.029, -.108), (.029, .108), (.026, .115), (.001, .115)], fleece, g, 32); w.rotation_euler = (0, math.pi / 2, 0)
        self.sleeve = w
        sweep('fr', arc([(.10, 0, 0), (.150, 0, 0), (.150, -.10, -.05), (0, -.14, -.07), (0, -.24, -.16)], .02), .0035, self.galv, sides=8, parent=g)
        sweep('pole', [(0, -.22, -.145), (0, -1.05, -.95)], .013, mat('polew', '#d9b27a', .55), sides=12, parent=g); sweep('grip', [(0, -.20, -.13), (0, -.30, -.225)], .017, mat('gripr', RED, .45), sides=12, parent=g)
        # window: frame, sashes, glass, sill, reveal
        self.win = empty('win')
        fr, gl = mat('alub', '#1d2126', .35, .5), glass()
        a, b, c, d = WIN
        y = -C + .05
        for lo, hi in (((a, y, c), (a + .05, y + .06, d)), ((b - .05, y, c), (b, y + .06, d)), ((a, y, c), (b, y + .06, c + .05)), ((a, y, d - .05), (b, y + .06, d))): slab('fr', lo, hi, fr, .003, self.win)
        for x, o in ((a + .05, 0), (-.03, .022)):
            w = (b - a) / 2 - .02
            for lo, hi in (((x, y + .008 + o, c + .05), (x + .045, y + .028 + o, d - .05)), ((x + w - .045, y + .008 + o, c + .05), (x + w, y + .028 + o, d - .05)), ((x, y + .008 + o, c + .05), (x + w, y + .028 + o, c + .095)), ((x, y + .008 + o, d - .095), (x + w, y + .028 + o, d - .05))): slab('sa', lo, hi, fr, .002, self.win)
            slab('gl', (x + .04, y + .016 + o, c + .09), (x + w - .04, y + .020 + o, d - .09), gl, .0005, self.win)
        slab('sill', (a - .05, -C - .055, c - .035), (b + .05, y + .01, c + .002), pbr('marb', 'marble_01', .8, coat=.4), .005, self.win)
        rev = mat('rev', '#efe6d4', .7)
        for lo, hi in (((a - .001, -C - .01, c), (a + .004, y, d)), ((b - .004, -C - .01, c), (b + .001, y, d)), ((a, -C - .01, d - .004), (b, y, d + .001))): slab('rv', lo, hi, rev, .001, self.win)
        # last touches
        self.done = empty('done')
        slab('plinth', (x0 - .03, -C - .035, 0), (x1 + .03, -C - .012, .42), pbr('plinthm', 'stone_brick_wall_001', 1.1, value=1.35, sat=.7), .003, self.done); slab('plinth', (sx - .025, -C - .035, 0), (sx - .003, Y1 + C, .42), pbr('plinthm', 'stone_brick_wall_001', 1.1, value=1.35, sat=.7), .003, self.done)
        rr = random.Random(5)
        cop = pbr('copm', 'marble_01', .9)
        slab('coping', (x0 - .05, -C - .05, TOP), (x1 + .05, Y1 + C + .05, TOP + .05), cop, .006, self.done)
        for i in range(-6, 16):
            for j in range(-9, 9):
                if j < 2 or i < 3:
                    slab('pav', (-3.05 + i * .5, -1.15 + j * .5, .02 + rr.gauss(0, .0012)), (-3.05 + .494 + i * .5, -1.15 + .494 + j * .5, .055 + rr.gauss(0, .0012)), pbr(f'pav', 'concrete_pavement', 2.4, value=1.25, sat=.4), .006, self.done)
        for x in (-1.2, 1.2):
            slab('lampb', (x - .045, -C - .06, 1.85), (x + .045, -C - .012, 2.05), self.black, .006, self.done)
        for i, (x, y, k) in enumerate(((-2.15, -.95, .8), (1.75, -.62, .9), (.95, -.62, .6))):
            q = lathe('pot', [(.001, 0), (.14, 0), (.16, .02), (.20, .36), (.185, .36), (.16, .30), (.001, .30)], speckled('terra', '#b0623c', '#934c2b', '#c98058', 8, .8, .1, .3), self.done, 40); q.location, q.scale = (x, y, .05), (k,) * 3
            t = plant(i * 2.0); big(t, (.95, .8, .55)[i]); t.location = (x, y, .05 + .28 * k); t.parent = self.done
        q = asset('painted_wooden_bench', (0, 0, 0), 0, 1); big(q, 1.25, 0); q.location = (-.02, -.62, .055); q.parent = self.done
        for i, (x, y, w) in enumerate(((-2.9, 1.2, 1.3), (-2.7, 2.6, 1.6), (2.7, .6, 1.3), (3.2, 1.8, 1.7), (-3.5, 3.4, 1.8))):
            t = plant(i * 1.7); big(t, w); t.location = (x, y, 0); t.parent = self.done
        cur = mat('curtain', '#efe0c6', .9, emit=.35)
        n = 160; v = [(WIN[0] + (WIN[1] - WIN[0]) * i / n, -C + .20 + .022 * math.sin(i * .62), z) for z in (WIN[2], WIN[3]) for i in range(n + 1)]
        mesh('cur', v, [(i, i + 1, i + n + 2, i + n + 1) for i in range(n) if i < 62 or i > 98], cur, self.done)

    def yard(self):
        """What lies around a working plot."""
        r = random.Random(77)
        self.stuff = empty('stuff')
        G = self.stuff
        def heap(cx, cy, rad, h, m, seed):
            ob, x, y = field('heap', (110, 110), cx - rad * 1.3, cx + rad * 1.3, cy - rad * 1.3, cy + rad * 1.3, m)
            d = np.hypot(x - cx, y - cy) / rad
            z = h * np.clip(1 - d ** 1.25, -.2, 1) * (1 + rough_(x, y, 1.8, seed) * .22) + rough_(x, y, 7, seed + 3) * .025
            lift(ob, x, y, z - .02); ob.parent = G
            return ob
        heap(-4.95, .6, 1.15, .78, bumpy(boxmap('sand', 'coast_sand_01', 1.5, 1.7, .9, tint='#d3b27a'), 70, .4, .004), 5)
        heap(4.95, .2, 1.05, .62, bumpy(boxmap('grav', 'sandy_gravel_02', .7, 1.3, .3, tint='#b5aea2'), 24, 1.0, .03), 8)
        b = self.proto
        self.bx, self.by = -1.25, -3.35
        for k in range(9):  # bricks stacked on edge
            for i in range(9):
                for j in range(3):
                    if k == 8 and (i > 5 or j > 1): continue
                    o = copy(b[0], (self.bx + i * .072 + r.gauss(0, .002), self.by + j * .262 + r.gauss(0, .003), .07 + k * .124), (math.pi / 2, 0, math.pi / 2 + r.gauss(0, .02)), G) if k % 2 == 0 else copy(b[1], (self.bx + .11 + j * .262 + r.gauss(0, .003) - .02, self.by - .07 + i * .072, .07 + k * .124), (math.pi / 2, 0, r.gauss(0, .02)), G)
        for i in range(14):
            copy(r.choice(b), (-1.75 + r.gauss(0, .28), -2.9 + r.gauss(0, .22), .035), (r.choice((0, math.pi / 2)), 0, r.random() * 6), G)
        for i, (x, y, z, t) in enumerate(((.35, -2.75, 0, .1), (.33, -2.70, .13, .25), (.37, -2.76, .26, 0), (.95, -2.95, 0, .5))):
            q = asset('cement_bag', (x, y, z), t, 1); q.parent = G
        q = asset('Barrel_01', (3.6, 1.8, 0), .4, 1); q.parent = G
        q = asset('rusted_spade_01', (-4.4, .1, .45), .5, 1); q.parent = G; q.rotation_euler = (.25, .1, .6)
        self.ladder = asset('wooden_ladder', (0, 0, 0), 0, 1); self.ladder.parent = G
        b = self.tub = lathe('tub', [(.001, .004), (.13, .004), (.135, .02), (.185, .27), (.198, .275), (.198, .29), (.178, .285), (.128, .022), (.001, .02)], bumpy(mat('tubm', '#1c1c1d', .6), 25, .4), G, 40); b.location = (-3.45, -1.65, 0)
        q = lathe('mx', [(.001, .20), (.10, .195), (.170, .19)], self.wetc, G, 40); q.location = b.location; b = self.proto
        q = asset('namaqualand_stones_01', (5.2, 5.6, 0), .4, .6); q.parent = G
        for i in range(16):  # timber stack
            slab('tm', (3.2 + (i % 4) * .13, 3.9, .02 + (i // 4) * .06), (3.31 + (i % 4) * .13, 6.7 + r.uniform(-.2, .2), .07 + (i // 4) * .06), r.choice((self.timber, self.dirty)), .003, G)
        for i in range(22):  # bundle of bars
            a, c = r.uniform(-.09, .09), r.uniform(0, .09)
            sweep('bn', [(-4.6 + a, -3.0 + r.uniform(-.2, .2), .03 + c), (-4.3 + a, 3.0, .03 + c)], .008, self.steel, sides=6, parent=G)

    def street(self):
        """The neighbours: concrete frames and red brick, some finished, some still waiting for a floor."""
        r = random.Random(5)
        br = boxmap('nbrick', 'red_brick_03', 1.6, 1.5, .85); co = self.conc
        pl = [boxmap(f'nplas{i}', 'grey_plaster_02', 3, 1.7, .5, tint=t) for i, t in enumerate(('#d9c6a4', '#cfae8b', '#e0d8c8'))]
        dark = mat('hole', '#14161a', .4)
        for x, y, w, d, fl in ((-19, 27, 9, 8, 4), (-7, 31, 8, 8, 5), (4.5, 28, 7.5, 8, 3), (15, 31, 9, 8, 5), (27, 25, 9, 9, 4), (-31, 16, 8, 9, 3)):
            m = r.choice([br, br] + pl)
            for k in range(fl):
                z = k * 3
                slab('nd', (x - w / 2 - .15, y - d / 2 - .15, z + 2.78), (x + w / 2 + .15, y + d / 2 + .15, z + 3), co, .01)
                raw = k == fl - 1 and r.random() < .6
                if not raw: slab('nw', (x - w / 2, y - d / 2, z), (x + w / 2, y + d / 2, z + 2.78), br if k == fl - 1 else m, .01)
                n = 3 if w < 8.5 else 4
                for i in range(n + 1):
                    a = x - w / 2 + i * w / n
                    slab('nc', (a - .15, y - d / 2 - .06, z), (a + .15, y - d / 2 + .2, z + 2.8), co, .01)
                    if raw: slab('nc', (a - .15, y + d / 2 - .3, z), (a + .15, y + d / 2, z + 2.8), co, .01)
                    if i < n and not raw:
                        q = r.uniform(.45, .7)
                        slab('nh', (a + w / n / 2 - q, y - d / 2 - .012, z + .9), (a + w / n / 2 + q, y - d / 2 + .02, z + 2.2), dark, .01)
                        if r.random() < .4: slab('nb', (a + .2, y - d / 2 - 1.0, z - .02), (a + w / n - .2, y - d / 2, z + .95), m, .02)
                    if k == fl - 1:
                        for e in (-.08, .08): sweep('ns', [(a + e, y - d / 2 + .05, z + 3), (a + e, y - d / 2 + .05, z + 3.9)], .012, self.steel, sides=5)

    # ---------- one state of the job ----------
    def state(self, pit=1, fill=0, blind=1, mesh_=1, form=0, foot=0, tar=0, cage=1, col=0, shut=0, beams=0, deck=0, rmesh=0, roof=0, rows=0, lay=1, splash=0, dots=0, strips=0, plaster=0, paint=0, win=0, done=0, stuff=1, lime=0, pipes=0, starters=None):
        """Everything as progress 0..1 (rows: courses laid; shut: 0 away, 1 closed)."""
        self.land(pit, fill)
        show(self.lime + self.pegs, lime > 0)
        for o in self.blind: o.hide_render = blind <= 0;
        for o, i, k in self.fbars: o.hide_render = not mesh_ > k
        for o, i, k in self.fties: o.hide_render = not mesh_ > .3 + .7 * k
        show(self.chairs, mesh_ > 0)
        for g in self.fform: show(g, form > 0)
        show(self.fconc, foot >= 1)
        for k in self.tark: k.default_value = tar
        show(self.tar, tar > 0)
        self.lake.hide_render = True
        cut = starters if starters is not None else 99
        for o, i in self.cbars: o.hide_render = cage <= 0
        for o, i, k, z in self.hoops: o.hide_render = not cage > k; o.location.z = z
        for o, i, k in self.cties: o.hide_render = not cage > k + .04
        show(self.cols, col >= 1)
        for g, faces, st in self.cform:
            show(tree(g), shut > 0)
            for i, (h, sx, sy) in enumerate(faces):
                a = 1 - inout(shut * 1.9 - i * .22)
                h.location = (sx * a * 1.5, sy * a * 1.5, a * .10)
                show(tree(h), shut * 1.9 - i * .22 > .02)
            show(tree(st), shut > .92)
        show(self.ground_beams + [self.floor], beams > 0)
        for i, g in enumerate(self.props): show(tree(g), deck > i / len(self.props) * .35)
        for i, o in enumerate(self.deck): o.hide_render = not deck > .35 + .35 * i / len(self.deck)
        for i, o in enumerate(self.edge): o.hide_render = not deck > .68 + .3 * i / len(self.edge)
        for o, k in self.rmesh: o.hide_render = not rmesh > k or roof >= 1
        for o, k in self.rties: o.hide_render = not rmesh > k + .05 or roof >= 1
        show(self.slabs, roof >= 1); self.wet.hide_render = not 0 < roof < 1
        if 0 < roof < 1:
            t = (self.wx + X + C) / (2 * X + 2 * C) + self.wn * .10
            h = smooth((roof * 1.35 - .1 - t) / .10)
            ruff = np.exp(-((roof * 1.35 - .16 - t) / .09) ** 2)
            lift(self.wet, self.wx, self.wy, TOP - .165 + .165 * h + self.wn * .05 * ruff + self.wn2 * .012 * (.25 + ruff))
        for kind, k, laid, bed in self.wallb:
            on = k < math.ceil(rows)
            part = 1 if k < math.floor(rows) else rows - math.floor(rows)
            for i, (b, p, x) in enumerate(laid):
                b.hide_render = not (on and i < part * len(laid)); b.location = p
            show(bed, k < math.floor(rows))
        self.lintel.hide_render = not rows > (WIN[3] - .06) / (BH + J)
        show([self.fresh, self.line], False); self.trowel.location = (0, 0, -50)
        for k in self.sk: k.default_value = splash
        show(self.skins['s'], splash > 0 and plaster < 1)
        for i, o in enumerate(self.dots): o.hide_render = not (dots > i / len(self.dots) and strips <= 0)
        for i, o in enumerate(self.strips): o.hide_render = not strips > i / len(self.strips) or plaster >= 1
        for k in self.pk: k.default_value = plaster
        show(self.skins['p'], plaster > 0)
        for k in self.ck: k.default_value = paint
        show(self.skins['c'], paint > 0)
        show(tree(self.rule) + tree(self.roller), False)
        show(tree(self.win), win > 0); show(tree(self.done), done > 0); show(tree(self.stuff), stuff > 0)
        for o, i in self.stones: o.hide_render = done > 0 and abs(o.location.x) < 3.2 and -2 < o.location.y < 4.5
        on = pipes > 0
        for o, at, kind in self.pipework: o.hide_render = not pipes > at
        for i, g in enumerate(self.boxes): show(tree(g), pipes > .45 + i * .12)
        self.inside.data.energy = 0
        for q in self.clods: q[0].location = (0, 0, -40)
        self.ladder.location = (0, 0, -50)

    def look(self, c, at, lens, focus=None, f=5.6):
        self.cam.location = c
        self.cam.rotation_euler = (Vector(at) - Vector(c)).to_track_quat('-Z', 'Y').to_euler()
        d = self.cam.data
        d.lens, d.dof.aperture_fstop = lens, f
        d.dof.focus_distance = (Vector(focus if focus is not None else at) - Vector(c)).length

    # finished frame of the structure, used by several shots
    def shell(self, **k):
        self.state(**{**dict(pit=0, blind=0, mesh_=0, cage=0, foot=1, col=1, beams=1, roof=1), **k})

    def hand(self, u, a=.004):  # a held camera is never quite still
        return Vector((noise.noise(Vector((u * .9, 1, 0))), noise.noise(Vector((u * .9, 5, 0))), noise.noise(Vector((u * .9, 9, 0))))) * a

    def flying(self, u, total):
        """Earth thrown clear of the pit."""
        for q, a, x, y, h, side, b in self.clods:
            t = (u / total * 3.2 + a * 3.2) % 1
            depth = -1.5 * min(1, u / total)
            q.location = (x + side * t * 2.6, y - t * .6 * b, depth + h * 4 * t * (1 - t) * .62 - depth * t)
            q.rotation_euler = (t * 7 + a * 9, t * 5, a * 6)

    def at(self, one, u):
        T = SECS[one]; k = inout(u / T); p = u / T
        mix = lambda a, b, q=k: Vector(a).lerp(Vector(b), q)
        h = self.hand(u, .012)
        if one == 'hook':  # the whole job in three seconds
            s = p * 11.5
            if s < 1: self.state(pit=inout(s), blind=0, mesh_=0, cage=0, lime=0); self.flying(s, 1) if .05 < s < .95 else None
            elif s < 2: self.state(mesh_=s - 1, cage=s - 1)
            elif s < 3: self.state(foot=1, tar=s - 2, col=0)
            elif s < 4: self.state(foot=1, tar=1, fill=s - 3)
            elif s < 5: self.shell(pit=1, fill=1, cage=1, col=0, roof=0, shut=s - 4)
            elif s < 6: self.shell(cage=1, shut=0, roof=0, deck=s - 5, rmesh=max(0, s - 5.4) * 1.7)
            elif s < 7: self.shell(cage=1, deck=1, rmesh=1, roof=min(.99, s - 6))
            elif s < 8: self.shell(cage=1, rows=(s - 7) * self.rows)
            elif s < 9: self.shell(cage=1, rows=99, splash=1, strips=1, plaster=(s - 8) * .99)
            elif s < 10: self.shell(rows=99, plaster=1, paint=(s - 9) * .99, win=1)
            else: self.shell(rows=99, plaster=1, paint=1, win=1, done=1, stuff=0)
            self.look(mix((-4.5, -5.9, 2.5), (-3.6, -6.2, 2.1), p), (-.35, 0, .85), 28, (-1.2, 0, 1), 11)
        elif one == 'dig':
            q = inout((u - 1.8) / 2.2)
            self.state(pit=q, blind=0, mesh_=0, cage=0, lime=u < 2.05)
            if 1.85 < u < 4.1: self.flying(u - 1.85, 2.25)
            self.look(mix((-3.1, -2.9, .85), (-3.15, -3.0, 2.75)) + h, mix((-1.7, -.6, -.05), (-.7, .7, -1.1)), 27, (-2.2, -1, -.1), 6.3)
        elif one == 'mesh':
            self.state(mesh_=min(1, u / 3.2) * 1.001, cage=0)
            for o, i, d in self.fbars:  # each bar drops into place
                a = min(1, max(0, (min(1, u / 3.2) - d) * 6)); base = o.get('z', None)
                if base is None: o['z'] = base = o.location.z
                o.location.z = base + .35 * (1 - ease(a))
            self.look(mix((-2.45, -1.02, -.72), (-2.15, -.86, -1.05)) + h * .3, mix((-1.72, .05, -1.45), (-1.66, .02, -1.44)), 40, mix((-1.75, -.25, -1.43), (-1.80, -.30, -1.43)), 3.5)
        elif one == 'cage':
            q = min(1, u / 3.6)
            self.state(cage=1)
            n = max(1, sum(1 for o in self.hoops if o[1] == 0))
            for o, i, d, z in self.hoops:  # hoops slide down the bars, one after another
                a = (q * 1.25 - d * .95) * 5
                o.location.z = z + (1 - ease(a)) * 1.6; o.hide_render = a <= 0
            for o, i, d in self.cties: o.hide_render = (q * 1.25 - d * .95) * 5 < .9
            self.look(mix((-2.62, -1.20, -.55), (-2.45, -1.05, .85)) + h * .4, mix((-1.70, 0, -1.05), (-1.69, 0, .55)), 38, mix((-1.8, -.12, -1.05), (-1.8, -.12, .55)), 3.2)
        elif one == 'pour':
            self.state(form=1, cage=1)
            lv = -1.47 + .44 * inout(u / 3.9)
            cx, cy = -1.95 + .16 * math.sin(u * 1.1), -.26 + .06 * math.cos(u * 1.4)
            d = np.hypot(self.lx - cx, self.ly - cy)
            pour = 1 - inout((u - 3.6) / .4)
            z = lv + .11 * np.exp(-(d / .20) ** 2) * pour + self.ln * .035 * (1 - .5 * k) + self.ln2 * .010 + .010 * np.sin(d * 46 - u * 13) * np.exp(-d * 5) * pour
            self.lake.hide_render = False
            lift(self.lake, self.lx, self.ly, np.minimum(z, FT + .03))
            self.stream(cx, cy, lv + .10, u, pour)
            self.look(mix((-2.72, -1.35, -.42), (-2.50, -1.22, -.36)) + h * .4, mix((-1.78, -.10, -1.22), (-1.76, -.06, -1.12)), 34, (-1.95, -.26, -1.2), 4)
        elif one == 'fill':
            self.state(foot=1, tar=min(1, u / 1.1), fill=inout((u - 1.0) / 2.0) if u > 1.0 else 0, beams=0)
            self.look(mix((-2.95, -2.7, 1.75), (-3.3, -3.1, 2.1)) + h, mix((-1.05, .35, -1.0), (-.9, .5, -.35)), 27, (-1.7, 0, -.9), 7)
        elif one == 'form':
            s = inout(u / 1.7) if u < 2.5 else 1 - inout((u - 2.75) / 1.3)
            self.shell(cage=1, roof=0, shut=max(0, s), col=1 if u > 2.2 else 0)
            self.look(mix((-3.75, -2.55, 1.05), (-3.35, -2.35, 1.45)) + h * .6, mix((-1.62, .05, 1.15), (-1.62, .05, 1.40)), 29, (-1.8, -.15, 1.3), 4.5)
        elif one == 'roof':
            a = u < 2.3
            self.shell(cage=1, deck=1 if not a else min(1, .15 + u / 1.5), rmesh=min(1, max(0, (u - 1.0) / 1.7)), roof=0 if u < 2.7 else min(.985, (u - 2.7) / 2.0 + .02))
            if a: self.look(mix((-3.0, -3.1, .8), (-2.7, -2.9, 1.0), u / 2.3) + h, (-.6, .6, 2.05), 24, (-1.3, 0, 2.2), 8)
            else:
                q = inout((u - 2.3) / 2.7)
                self.look(mix((-2.75, -1.55, 3.95), (-2.35, -1.45, 3.85), q) + h * .5, mix((-.55, .9, 2.92), (-.30, 1.0, 2.92), q), 30, mix((-1.3, .2, 2.95), (-.9, .5, 2.95), q), 5)
        elif one == 'brick':
            self.close_brick(u, mix, k, h)
        elif one == 'wall':
            self.shell(cage=1, rows=9 + (self.rows + 1 - 9) * min(1, u / 3.1))
            row = 9 + (self.rows + 1 - 9) * min(1, u / 3.1)
            self.line.hide_render = row > self.rows; self.line.location.z = .06 + (math.floor(row) + 1) * (BH + J)
            self.look(mix((-4.0, -3.7, 1.25), (-3.6, -3.9, 1.7)) + h, (-.35, .4, 1.45), 27, (-1.4, 0, 1.4), 8)
        elif one == 'pipes':
            self.shell(rows=99, pipes=.02 + min(1, u / 2.9))
            for o, at, kind in self.pipework:  # conduits run down from the ceiling
                if kind == 'z':
                    o.data.bevel_factor_end = max(.001, inout((u / 2.9 - at) * 2.2)); o.data.bevel_factor_mapping_end = 'SPLINE'
            self.inside.data.energy = 75
            self.look(mix((.10, .75, 1.60), (-.35, .85, 1.20)) + h * .5, mix((-1.75, 1.45, 1.40), (-1.75, 1.14, 1.05)), 25, mix((-1.72, 1.2, 1.3), (-1.72, .75, 1.15)), 3.2)
        elif one == 'plaster':
            sp = min(1, u / .9)
            q = .95 * min(1, max(0, (u - 2.0) / 2.75)) ** .9
            self.shell(rows=99, splash=sp, dots=min(1, max(0, (u - .7) / .5)), strips=max(0, (u - 1.25) / .6), plaster=q * .999 if u > 2.0 else 0)
            if u > 2.0:
                show(tree(self.rule), (1.4 * q - .2) * TOP < TOP + .01)
                self.rule.location = (.05 * math.sin(u * 9), 0, max(.12, -.02 + (1.4 * q - .2) * TOP))
                self.rule.rotation_euler = (0, .012 * math.sin(u * 5), 0)
            self.look(mix((-2.75, -1.75, 1.05), (-2.55, -2.35, 1.35)) + h * .6, mix((-1.05, -.15, 1.10), (-.75, -.15, 1.45)), 27, mix((-1.3, -.2, 1.1), (-1.1, -.2, 1.4)), 4)
        elif one == 'paint':
            q = min(1, u / 3.9)
            self.shell(rows=99, plaster=1, paint=.10 + q * .72, win=1)
            show(tree(self.roller), True)
            x = -X - C + (1.4 * (.10 + q * .72) - .2) * (2 * X + 2 * C) + .06
            over = inout((x + 1.05) / .35) * (1 - inout((x - .75) / .3))  # stays off the glass
            w = (1.45 + .75 * math.sin(u * 5.2)) * (1 - over) + (2.56 + .26 * math.sin(u * 7.5)) * over
            self.roller.location = (min(x, 1.7), -C - .0165 - .030, w); self.sleeve.rotation_euler = (w / .029, math.pi / 2, 0)
            self.look(mix((-2.2, -2.15, 1.35), (-1.35, -2.5, 1.45)) + h * .6, mix((-.95, -.15, 1.55), (.05, -.15, 1.5)), 27, mix((-1.1, -.2, 1.5), (.0, -.2, 1.5)), 4)
        elif one == 'end':
            self.shell(rows=99, plaster=1, paint=1, win=1, done=1, stuff=0); self.inside.data.energy = 40
            self.look(mix((-2.6, -4.3, 1.15), (-3.3, -5.6, 1.6)) + h, mix((-.55, 0, 1.45), (-.25, .4, 1.5)), 27, (-1.2, -.2, 1.4), 8)

    def stream(self, cx, cy, z0, u, pour):
        """Wet concrete falling from the pump's rubber hose."""
        top = -.55
        if not hasattr(self, 'jet'):
            self.nz, self.na = 60, 26
            v = [(0, 0, 0)] * (self.nz * self.na)
            f = [(i * self.na + j, i * self.na + (j + 1) % self.na, (i + 1) * self.na + (j + 1) % self.na, (i + 1) * self.na + j) for i in range(self.nz - 1) for j in range(self.na)]
            self.jet = mesh('jet', v, f, self.wetc)
            prof = [(.050, 0), (.066, 0), (.068, .03), (.066, .06)] + [(.064 + .009 * (i % 4 > 1), .07 + i * .009) for i in range(110)]
            self.hose = lathe('hose', prof, bumpy(mat('rubber', '#1b1b1c', .55), 60, .3), None, 40)
            self.bits = [ball('bit', 1, (0, 0, -40), mat('bitm', '#5d5d5b', .35), None, (1, 1, .8), 10) for _ in range(46)]
        self.jet.hide_render = pour < .05
        co = []
        for i in range(self.nz):
            t = i / (self.nz - 1); z = top + (z0 - .03 - top) * t
            r = (.050 - .012 * t) * (.3 + .7 * pour)
            for j in range(self.na):
                a = 2 * math.pi * j / self.na
                n = noise.fractal(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, z * 7 + u * 13)), 1, 2, 4)
                w = r * (1 + .42 * n * (.35 + t))
                co += [cx + math.cos(a) * w + .010 * t * math.sin(z * 8 + u * 9), cy + math.sin(a) * w, z]
        self.jet.data.vertices.foreach_set('co', co); self.jet.data.update()
        self.hose.location = (cx, cy, top - .02); self.hose.rotation_euler = (.05 * math.sin(u * 2), .06 * math.cos(u * 1.7), 0); self.hose.hide_render = False
        r = random.Random(9)
        for b in self.bits:
            a, v, ph, s = r.random() * 6.28, r.uniform(.3, .8), r.random(), r.uniform(.003, .007)
            t = (u * 2.6 + ph) % 1
            b.scale = (s, s, s * .8); b.hide_render = pour < .3
            b.location = (cx + math.cos(a) * (.05 + v * t * .35), cy + math.sin(a) * (.05 + v * t * .35), z0 + v * .9 * t * .6 - 1.4 * t * t * .5)

    def close_brick(self, u, mix, k, h):
        """Course 10 going on: a bed of mortar, then brick after brick pressed down to the line."""
        row = 10
        self.shell(cage=1, rows=row)
        laid = next(l for kind, r_, l, b in self.wallb if kind == 'x' and r_ == row)
        z = .06 + J + row * (BH + J) - J
        prog = max(0, (u - .55) / .56)
        n = int(prog)
        front = -X + C + .02 + max(0, prog) * (BL + J + .01)
        bedx = front + .44 + .1 * math.sin(u * 2)
        self.fresh.hide_render = False
        lead = np.clip((bedx - self.fx) / .06, 0, 1)
        prof = np.clip(1 - np.abs(self.fy - (self.face + BD / 2)) / .058, 0, 1) ** .45
        press = np.where(self.fx < front, .0, 1)
        lift(self.fresh, self.fx, self.fy, z - .004 + (J + .004 + (self.fn * 1.6 + .010) * press) * lead * prof)
        for i, (b, p, x) in enumerate(laid):
            t = prog - i
            b.hide_render = t <= 0
            q = ease(t / .75); tap = .004 * math.exp(-max(0, t - .75) * 12) * abs(math.sin(t * 30)) if t > .75 else 0
            b.location = p + Vector((0, -.05 * (1 - q), .26 * (1 - q) + tap))
            b.rotation_euler.x = .5 * (1 - q)
        self.line.hide_render = False; self.line.location.z = z + J + BH
        self.trowel.location = (bedx + .02, self.face - .02, z + .055); self.trowel.rotation_euler = (.25, .15 + .1 * math.sin(u * 7), 1.2)
        x = mix((-1.35, 0, 0), (.10, 0, 0), u / SECS['brick']).x
        self.look(Vector((x - .62, -1.02, z + .46)) + h * .3, (x + .02, self.face + .04, z + .02), 40, (x - .03, self.face, z + .04), 3.5)


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    s = Build()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                for o in (getattr(s, 'jet', None), getattr(s, 'hose', None), *getattr(s, 'bits', [])):
                    if o: o.hide_render = True
                s.at(one, f / FPS)
                render(p)
