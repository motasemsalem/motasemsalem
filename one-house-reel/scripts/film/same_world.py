"""Everything round the house in «نفس البيت»: a working site, a town of pipes, a street at sunset. Each one fills the frame to its edges and keeps moving.

Called from same.py once a world's house stands; whatever moves is added to s.anim as a function of time.
The camera sees x within .137 (y + 9.5) and z from .72 - .243 (y + 9.5) to .72 + .243 (y + 9.5).
"""
import numpy as np
from trend import *

FACE = -.80
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def mixc(a, b, k): return '#%02x%02x%02x' % tuple(int(v) for v in hexc(a) * (1 - k) + hexc(b) * k)
half = lambda y: .1368 * (y + 9.5)


def backdrop(stops, y=15, name='backdrop'):
    """A sky that gives its own light: colours against height."""
    m = mat(name, '#000000', 1); n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; g, sp, mr, cr = (n.new('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'MapRange', 'ValToRGB'))
    mr.inputs[1].default_value, mr.inputs[2].default_value = stops[0][0], stops[-1][0]; l.new(g.outputs['Position'], sp.inputs[0]); l.new(sp.outputs['Z'], mr.inputs[0]); l.new(mr.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (z, c) in zip(e, stops): q.position = (z - stops[0][0]) / (stops[-1][0] - stops[0][0]); q.color = srgb(c)
    l.new(cr.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
    slab('sky', (-16, y, -5), (16, y + .1, 16), m, 0)


def copyof(o, at, turn=0, scale=1, parent=None):
    q = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(q); q.location, q.rotation_euler, q.scale = at, (0, 0, turn), (scale,) * 3 if not isinstance(scale, tuple) else scale; q.parent = parent; return q


def rocks(n, cols, seed, lo=-1.55, skip=()):
    """Stones and darker seams in the cut face of the ground."""
    rs = np.random.RandomState(seed); ms = [bumpy(mat(f'rk{seed}{i}', c, .85), 60, .8, .01) for i, c in enumerate(cols)]; src = []
    for i in range(6):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1); d = rs.normal(0, 1, (5, 3))
        for v in bm.verts: v.co *= 1 + .10 * sum(math.sin(2.1 * v.co.dot(Vector(q)) + k) for k, q in enumerate(d)) * .7
        me = bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); me.materials.append(ms[i % len(ms)]); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); src.append(me)
    for _ in range(n):
        x, z, r = rs.uniform(-1.25, 1.25), rs.uniform(lo, -.12), rs.choice([.02, .03, .045, .07], p=[.4, .3, .2, .1])
        if any(a < x < b and c < z < d for a, b, c, d in skip): continue
        o = bpy.data.objects.new('rock', src[rs.randint(6)]); bpy.context.scene.collection.objects.link(o); o.location, o.rotation_euler, o.scale = (x, FACE + r * .1, z), rs.uniform(0, 6, 3), (r * rs.uniform(1, 1.5), r * .7, r)


def seams(rows, seed):
    """Wavy layers of other earth: (top, thickness, material)."""
    rs = np.random.RandomState(seed)
    for z, h, m in rows:
        a, b, p = rs.uniform(1.5, 3), rs.uniform(4, 7), rs.uniform(0, 6, 2); X = np.linspace(-1.5, 1.5, 70); w = lambda x, k: .030 * math.sin(a * x + p[0] + k) + .013 * math.sin(b * x + p[1] + 2 * k); v = [(x, FACE - .006, z + w(x, 0)) for x in X] + [(x, FACE - .006, z - h + w(x, .7)) for x in X]; n = len(X)
        o = mesh('seam', v, [(i, n + i, n + i + 1, i + 1) for i in range(n - 1)], m, None, smooth=False); u = o.data.uv_layers.new(name='u')
        for q in o.data.loops: c = v[q.vertex_index]; u.data[q.index].uv = (c[0], c[2])


def lattice(L, w, m, parent, r=.008, step=None):
    """A square truss along local z."""
    cu = bpy.data.curves.new('truss', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth, cu.bevel_resolution = r, 1; h = w / 2; step = step or w * 1.15; n = max(1, round(L / step)); C = [(-h, -h), (h, -h), (h, h), (-h, h)]
    def ln(a, b): s = cu.splines.new('POLY'); s.points.add(1); s.points[0].co, s.points[1].co = (*a, 1), (*b, 1)
    for x, y in C: ln((x, y, 0), (x, y, L))
    for i in range(n):
        z0, z1 = L * i / n, L * (i + 1) / n
        for (a, b), (c, d) in zip(C, C[1:] + C[:1]): ln((a, b, z0), (c, d, z1) if i % 2 else (c, d, z0)); ln((c, d, z0) if i % 2 == 0 else (a, b, z1), (a, b, z1) if i % 2 == 0 else (c, d, z1))
    cu.materials.append(m); o = bpy.data.objects.new('truss', cu); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o


def crane(s, x, y, H, jib, k, col, a0, speed, load, haze):
    m, dk = mat('crane' + col, mixc(col, haze, k), .45), mat('craned' + col, mixc('#2b323b', haze, k), .5); g = empty('crane', None, (x, y, 0)); w = .10
    lattice(H, w, m, g, .0065); top = empty('slew', g, (0, 0, H)); slab('cab', (-.05, -.12, .0), (.09, -.04, .13), m, .008, top); slab('cabg', (-.03, -.124, .05), (.07, -.119, .11), mat('cabgl', '#20364f', .1, coat=1), 0, top)
    lattice(.30, w * .8, m, top, .006); j = lattice(jib, w * .72, m, top, .0055); j.rotation_euler.y, j.location = math.pi / 2, (0, 0, .06); c = lattice(jib * .32, w * .72, m, top, .0055); c.rotation_euler.y, c.location = -math.pi / 2, (0, 0, .06); slab('cw', (-jib * .34, -.05, -.10), (-jib * .22, .05, .05), dk, .006, top)
    for q in (jib * .72, -jib * .28): sweep('stay', [(0, 0, .30), (q, 0, .095)], .004, dk, sides=6, parent=top)
    tr = empty('trolley', top, (jib * .6, 0, .02)); slab('tl', (-.05, -.03, -.02), (.05, .03, .0), dk, .004, tr); sw = empty('swing', tr); sweep('rope', [(0, 0, 0), (0, 0, -1)], .0035, dk, sides=6, parent=sw); rope = sw.children[0]; hook = empty('hook', sw)
    if load == 'bricks':
        slab('pal', (-.14, -.10, -.235), (.14, .10, -.21), mat('pal', mixc('#a87b4a', haze, k), .8), .003, hook); br = mat('lbr', mixc('#b4482c', haze, k), .8)
        for i in range(5):
            for q in range(4): slab('lb', (-.13 + q * .066, -.09, -.208 + i * .028), (-.13 + q * .066 + .062, .09, -.208 + i * .028 + .025), br, .002, hook)
    else: [slab('ib', (-.26, -.02 + d, -.12 - e), (.26, .02 + d, -.10 - e), mat('ibm', mixc('#c0522b', haze, k), .5, .4), .002, hook) for d, e in ((0, 0), (0, .03), (.05, 0), (.05, .03))]
    for q in ((-.13, 0), (.13, 0)): sweep('sl', [(0, 0, 0), (q[0], 0, -.10)], .003, dk, sides=6, parent=hook)
    def an(t):
        top.rotation_euler.z = a0 + speed * t + .04 * math.sin(t * .9); L = 1.0 + .22 * math.sin(t * .8 + a0); rope.scale.z = L; hook.location.z = -L; sw.rotation_euler = (.05 * math.sin(t * 2.1), .07 * math.sin(t * 1.7 + 1), 0); tr.location.x = jib * (.62 + .12 * math.sin(t * .6))
    s.anim.append(an)


def shell(x0, x1, y0, D, floors, fh, k, haze, seed, conc, z0=0):
    """A building going up: slabs, columns, some floors already bricked in or shuttered."""
    rs = np.random.RandomState(seed); c = .055; br = [mat(f'bk{i}{k:.2f}', mixc(h, haze, k), .85) for i, h in enumerate(('#a9502f', '#b9633f', '#9c4527'))]; ply = mat(f'ply{k:.2f}', mixc('#c99a5b', haze, k), .7); net = mat(f'net{k:.2f}', mixc('#2f8f62', haze, k), .8); st = mat('stub', mixc('#6b4a3c', haze, k), .6); n = max(2, round((x1 - x0) / .34)); X = [x0 + (x1 - x0 - c) * i / n for i in range(n + 1)]
    for f in range(floors + 1):
        z = z0 + f * fh; slab('fl', (x0 - .03, y0 - .03, z - .035), (x1 + .03, y0 + D, z), conc, .003)
        if f == floors: break
        for x in X: slab('co', (x, y0, z), (x + c, y0 + c, z + fh - .035), conc, .002); slab('co', (x, y0 + D * .6, z), (x + c, y0 + D * .6 + c, z + fh - .035), conc, 0)
        for a, b in zip(X, X[1:]):
            q = rs.uniform(); q = q * .55 if f < floors - 2 else q
            if q < .36:
                h = fh - .035; win = rs.uniform() < .7; m = br[rs.randint(3)]; A, B = a + c, b
                if win: w = (B - A) * .27; slab('w', (A, y0 + .012, z), (A + w, y0 + .04, z + h), m, 0); slab('w', (B - w, y0 + .012, z), (B, y0 + .04, z + h), m, 0); slab('w', (A + w, y0 + .012, z), (B - w, y0 + .04, z + h * .36), m, 0); slab('w', (A + w, y0 + .012, z + h * .82), (B - w, y0 + .04, z + h), m, 0)
                else: slab('w', (A, y0 + .012, z), (B, y0 + .04, z + h * rs.choice([.4, .7, 1])), m, 0)
            elif q < .46: slab('nt', (a + c, y0 - .036, z - .02), (b, y0 - .032, z + fh * .9), net, 0)
            elif q > .72: [sweep('pr', [(p, y0 + .06, z), (p, y0 + .06, z + fh - .05)], .007, ply, sides=6) for p in np.linspace(a + .08, b - .03, 4)]; slab('py', (a, y0 - .02, z + fh - .06), (b + c, y0 + .1, z + fh - .036), ply, 0)
    for x in X: [sweep('rb', [(x + p, y0 + q, z0 + floors * fh), (x + p, y0 + q, z0 + floors * fh + rs.uniform(.10, .17))], .0035, st, sides=5) for p in (.01, .045) for q in (.01, .045)]


def works(s):
    """The site round the bare frame."""
    haze = '#cfd6dc'; backdrop([(-4, '#e9d9bf'), (1, '#f0dfc4'), (3.2, '#c9d9e6'), (8, '#7fb0d8')]); C = lambda k: s.concs.setdefault(k, bumpy(mat(f'cf{k}', mixc('#a7a39b', haze, k), .85), 50, .4, .004)) ; s.concs = {}
    for a in ((-2.05, -1.02, 2.4, 1.3, 5, .42, .06, 1), (1.02, 2.0, 2.0, 1.3, 4, .40, .05, 2), (-1.35, -.10, 4.6, 1.2, 7, .44, .24, 3), (.35, 1.75, 5.2, 1.4, 8, .43, .30, 4), (-2.6, -1.5, 7.2, 1.2, 9, .45, .42, 5), (-.6, .65, 8.4, 1.2, 9, .44, .50, 6), (1.6, 2.7, 8.2, 1.2, 10, .44, .48, 7)): shell(*a[:7], haze, a[7], C(a[6]))
    crane(s, -.95, 3.6, 3.05, 1.55, .08, '#f2b400', -.5, .22, 'bricks', haze); crane(s, 1.55, 6.6, 3.9, 1.7, .30, '#f2b400', 2.5, -.18, 'beams', haze); crane(s, .1, 10, 4.6, 1.8, .5, '#e07b2a', .4, .2, 'beams', haze)
    # scaffold against both sides of the plot
    tubm, pl = mat('scf', '#e8a01f', .4, .3), pbr('plk', 'wood_planks_dirt', .7, value=1.2)
    for x0, x1, lv in ((-1.52, -1.02, 4), (1.06, 1.56, 3)):
        for y in (.75, 1.05):
            for x in np.linspace(x0, x1, 3): sweep('sc', [(x, y, 0), (x, y, lv * .40 + .18)], .011, tubm, sides=10)
        for f in range(1, lv + 1):
            z = f * .40; [sweep('sc', [(x0 - .05, y, z), (x1 + .05, y, z)], .009, tubm, sides=8) for y in (.75, 1.05)]; sweep('sc', [(x0 - .05, .75, z + .16), (x1 + .05, .75, z + .16)], .008, tubm, sides=8); [slab('pk', (x0 - .06, .76 + i * .095, z + .010), (x1 + .06, .76 + i * .095 + .088, z + .028), pl, .003) for i in range(3)]; sweep('sc', [(x0, .75, z - .40), (x1, .75, z)], .007, tubm, sides=8)
    # what lies about: bags, pallets of brick, bars, a barrel, a mixer that turns
    R.asset('cement_bag', (-1.10, -.34, 0), .2, .42); R.asset('cement_bag', (-1.13, -.33, .055), -.15, .42); R.asset('cement_bag', (-1.09, -.35, .11), .35, .42); R.asset('Barrel_01', (-1.16, .22, 0), 0, .34); R.asset('ladder_sectioned_01', (-1.0, .62, 0), .1, .5)
    bk = [mat('sb%d' % i, c, .85) for i, c in enumerate(('#b04c2d', '#c0603a', '#9a4226'))]; rs = np.random.RandomState(4)
    slab('pl2', (1.02, -.62, 0), (1.34, -.36, .03), pl, .003); [slab('sbk', (1.03 + i * .076, -.61 + .125 * q, .032 + j * .034), (1.03 + i * .076 + .072, -.61 + .125 * q + .12, .032 + j * .034 + .031), bk[rs.randint(3)], .002) for i in range(4) for j in range(6 - (rs.uniform() < .4)) for q in range(2)]
    st = mat('rbx', '#7a4a34', .55, .6); [sweep('bar', [(-1.45, -.58 + .02 * (i % 6), .012 + .018 * (i // 6)), (-.95, -.60 + .02 * (i % 6), .012 + .018 * (i // 6))], .008, st, sides=8) for i in range(16)]
    g = empty('mixer', None, (1.17, .25, .30)); g.rotation_euler.y = -.55; d = turned('drum', [(.0001, -.15), (.07, -.15), (.135, -.03), (.135, .05), (.075, .17), (.068, .17), (.12, .05), (.12, -.03), (.0001, -.13)], mat('drum', '#ef7d1a', .45, .2), g, seg=40); [slab('fin', (-.006, .128, -.04), (.006, .15, .06), mat('fin', '#3a3f45', .5, .4), .002, empty('fe', d)) for _ in range(1)]
    for i in range(8): e = empty('fe', d); e.rotation_euler.z = i * math.pi / 4; slab('fin', (-.010, .130, -.035), (.010, .146, .055), mat('fin', '#3a3f45', .5, .4), .002, e)
    for p in ((-.12, 0), (.12, 0), (0, .12)): sweep('leg', [(1.17 + p[0] * .4, .25 + p[1], .22), (1.17 + p[0] * 1.3, .25 + p[1] * 1.2, 0)], .012, mat('fin', '#3a3f45', .5, .4), sides=8)
    s.anim.append(lambda t, d=d: setattr(d.rotation_euler, 'z', t * 3.2))
    seams([(-.72, .20, pbr('sm1', 'sandy_gravel_02', .9, value=.85, sat=.6, tint='#d8b98c')), (-1.18, .16, pbr('sm2', 'excavated_soil_wall', 1.2, value=.9, sat=.5, tint='#c98f66')), (-.20, .07, pbr('sm3', 'gravel_concrete_03', .8, value=.8, sat=.3))], 3); rocks(150, ('#8d8880', '#6e655b', '#a89a86'), 5, skip=((-1.1, 1.15, -.62, 0),))
    light('warm', 'AREA', (4, -3, 5), (0, 3, 1), 260, 2, '#ffd9a6')


def mains(s):
    """Pipes and wires to the edge of the frame, all of it running."""
    cold, hot, el, dr, ln = '#19b5ff', '#ff7a18', '#ffd21f', '#9aa7bd', '#4f7fd6'; rs = np.random.RandomState(8)
    # the rest of the street as outlines, one row behind the other
    for x, y, k, b in ((-1.75, 2.6, 1.15, .7), (1.75, 2.4, 1.05, .7), (-.75, 2.9, 1.5, .45), (.95, 2.95, 1.65, .45), (0, 3.05, 2.05, .3)):
        for (x0, x1, w, r) in ((-.55, .35, .94, .5), (.05, .72, .66, .36)):
            F = [(x + a * k, y, z * k) for a, z in ((x0, .0), (x1, 0), (x1, w), ((x0 + x1) / 2, w + r), (x0, w))]
            for a, c in zip(F, F[1:] + F[:1]): s.tube([a, c], .006, ln, -1, -.5, b)
            for a in (x0 + (x1 - x0) * .25, x0 + (x1 - x0) * .62): q = [(x + (a + p) * k, y, (w * .52 + v) * k) for p, v in ((0, 0), (.14, 0), (.14, .16), (0, .16))]; [s.tube([m, n], .004, ln, -1, -.5, b) for m, n in zip(q, q[1:] + q[:1])]
    # runs on a grid, each turning as it goes
    G = .165; used = set()
    for i in range(46):
        c, r = ((cold, .017), (hot, .014), (el, .008), (dr, .026))[i % 4]; y = 2.2 - .06 * (i % 9); x, z = rs.randint(-10, 11), rs.randint(4, 22) if i % 3 else rs.randint(8, 22); d = [(1, 0), (0, 1), (-1, 0), (0, -1)][rs.randint(4)]; P = [(x, z)]
        for _ in range(rs.randint(4, 8)):
            n = rs.randint(2, 6); q = (x + d[0] * n, z + d[1] * n); x, z = q; P.append(q); d = (d[1], d[0]) if rs.uniform() < .5 else (-d[1], -d[0])
        P = [p for k, p in enumerate(P) if not k or p != P[k - 1]]; t0 = -.6 + rs.uniform(0, 1.6); s.tube([(a * G, y, max(-.1, b * G)) for a, b in P], r, c, t0, t0 + 1.1, .07 if c == dr else .20, 1, .55, rs.choice([.6, .9, 1.2]))
        for a, b in P[1:-1][:2]:
            if i % 4 != 2: turned('col', [(.0001, -.02), (r * 1.55, -.02), (r * 1.55, .02), (.0001, .02)], mat('colr', '#5b6f96', .35, .7), None, seg=20).location = (a * G, y, max(-.1, b * G))
    dkp = mat('dkp', '#060d1e', .95)            # a dark back wall keeps the house readable
    for B in (BIG, SMALL): m = (B['x0'] + B['x1']) / 2; prism('bk', [(B['x0'] - .05, -.02), (B['x1'] + .05, -.02), (B['x1'] + .05, B['w'] + .01), (m, B['w'] + B['rise'] + .07), (B['x0'] - .05, B['w'] + .01)], 1.40, 1.42, dkp, None, 0)
    rocks(120, ('#2b4272', '#1d2f55', '#3a558c'), 11, lo=-.70)
    # under the street: four mains, their collars, a pump
    F = FACE - .05; steel = mat('stl', '#7f93b8', .3, .8)
    for z, r, c, dd, sp in ((-.80, .055, dr, 1, .5), (-1.00, .040, cold, 1, .9), (-1.15, .034, hot, -1, .8), (-1.30, .016, el, 1, 1.6), (-1.36, .016, el, -1, 1.4), (-1.50, .060, cold, 1, .7)):
        A, B = (-1.7 * dd, F, z), (1.7 * dd, F, z); s.tube([A, (0, F, z), B], r, c, -1, .3, .14 if c == dr else .8, 1, .34, sp)
        if r > .02: [turned('cl', [(r, -.022), (r * 1.4, -.022), (r * 1.4, .022), (r, .022)], steel, None, seg=28).__setattr__('rotation_euler', (0, math.pi / 2, 0)) or setattr(bpy.context.scene.collection.objects[-1], 'location', (x, F, z)) for x in np.arange(-1.05, 1.3, .52) + z % .3]
    for x, a, b, c, r in ((-1.05, -.42, -1.0, cold, .021), (-.45, -1.15, -.95, hot, .014), (.95, -.6, -.8, dr, .034), (.35, -1.30, -1.0, el, .010), (-.75, -1.5, -1.0, cold, .02)): s.tube([(x, F - .02, a), (x, F - .02, b)], r, c, 0, .8, .3 if c == dr else .8, 1, .2)
    # wheels, dials and a pump that turn
    wh = mat('whl', '#eef4ff', .35, emit=.35); dk = mat('dkb', '#101c33', .5); nd = mat('nd', '#ffd21f', .4, emit=2)
    def wheel(x, y, z, r, sp):
        g = empty('whl', None, (x, y, z)); o = turned('rim', [(r * .86, -.012), (r, -.012), (r, .012), (r * .86, .012)], wh, g, seg=44); o.rotation_euler.x = math.pi / 2; turned('hub', [(.0001, -.02), (r * .2, -.02), (r * .2, .02), (.0001, .02)], wh, g, seg=24).rotation_euler.x = math.pi / 2
        for i in range(5): a = i * 2 * math.pi / 5; sweep('spk', [(0, 0, 0), (r * .9 * math.cos(a), 0, r * .9 * math.sin(a))], r * .06, wh, sides=8, parent=g)
        s.anim.append(lambda t: setattr(g.rotation_euler, 'y', sp * t))
    def dial(x, y, z, r, ph):
        for q, m, d in ((r, wh, 0), (r * .86, dk, .008)): turned('dl', [(.0001, 0), (q, 0), (q, .03 + d), (.0001, .03 + d)], m, None, seg=40).__setattr__('rotation_euler', (math.pi / 2, 0, 0)) or setattr(bpy.context.scene.collection.objects[-1], 'location', (x, y, z))
        for i in range(9): a = -.7 + i * 4.55 / 8; slab('tk', (r * .62, -.043, -r * .02), (r * .78, -.039, r * .02), wh, 0, empty('tke', None, (x, y, z))).parent.rotation_euler.y = a + math.pi
        n = empty('ndl', None, (x, y, z)); slab('nl', (-r * .12, -.050, -r * .03), (r * .66, -.044, r * .03), nd, 0, n); s.anim.append(lambda t: setattr(n.rotation_euler, 'y', math.pi - .7 + 4.55 * min(1, max(0, (t + .4) / 2.4)) * (.72 + .05 * math.sin(t * 9 + ph) + .08 * math.sin(t * 2.3 + ph))))
    for a in ((-1.27, 1.5, 1.72, .13, 1.6), (1.30, 1.4, 2.25, .15, -1.4), (-1.0, 1.5, 2.72, .10, 2.4), (.62, 1.5, 2.78, .09, -2.2), (-.80, F - .10, -1.0, .085, 2), (.70, F - .10, -1.50, .10, -1.6)): wheel(*a)
    for a in ((1.22, 1.4, 1.56, .14, 0), (-1.28, 1.4, 2.30, .13, 2), (.0, 1.5, 2.62, .11, 1), (.18, F - .09, -1.15, .085, 3), (-1.12, F - .09, -1.36, .08, 5)): dial(*a)
    light('up', 'AREA', (0, -4, 3.6), (0, 2, 2.2), 45, 2, '#9cc0ff')


def cottage(s, x, y, z, k, wall, roof, seed, turn=0):
    """A neighbour: body, gable roof, chimney, door and windows that come on one group at a time."""
    rs = np.random.RandomState(seed); g = empty('cot', None, (x, y, z)); g.scale, g.rotation_euler.z = (k,) * 3, turn; w, h, r, d = rs.uniform(.30, .42), rs.uniform(.42, .72), rs.uniform(.26, .40), .7; prism('cb', [(-w, -.6), (w, -.6), (w, h), (0, h + r), (-w, h)], 0, d, wall, g, .003); a = math.atan2(r, w); L = math.hypot(w, r) + .07
    for q in (-1, 1): e = empty('rf', g, (0, 0, h + r + .012)); e.rotation_euler = Euler((0, a, 0) if q > 0 else (0, a, math.pi)); p0, p1 = (-.06, d + .04) if q > 0 else (-d - .04, .06); slab('rs', (0, p0, -.03), (L, p1, .008), roof, .003, e); [slab('rr', (L * i / 7, p0, .008), (L * i / 7 + .014, p1, .016), roof, 0, e) for i in range(1, 7)]; slab('rv', (0, p0 - .008, -.034) if q > 0 else (0, p1, -.034), (L + .004, p0, .014) if q > 0 else (L + .004, p1 + .008, .014), s.trim, 0, e)
    slab('ch', (w * .4, d * .4, h + r * .3), (w * .4 + .09, d * .4 + .09, h + r + .10), s.brk, .003, g)
    def win(cx, cz, ww, hh): m = s.lits[rs.randint(len(s.lits))]; slab('wf', (cx - ww / 2 - .018, -.016, cz - hh / 2 - .018), (cx + ww / 2 + .018, .004, cz + hh / 2 + .018), s.trim, .002, g); slab('wl', (cx - ww / 2, -.020, cz - hh / 2), (cx + ww / 2, -.015, cz + hh / 2), m, 0, g); slab('wm', (cx - .005, -.024, cz - hh / 2), (cx + .005, -.019, cz + hh / 2), s.trim, 0, g); slab('wm', (cx - ww / 2, -.024, cz - .005), (cx + ww / 2, -.019, cz + .005), s.trim, 0, g)
    win(0, h + r * .28, .12, .13); win(-w * .5, h * .62, .14, .17); win(w * .5, h * .62, .14, .17); slab('cd', (-.055, -.014, 0), (.055, .004, .22), s.doors[rs.randint(3)], .003, g)


def tree(s, src, x, y, z, k, seed, sway=.03):
    o = copyof(src, (x, y, z), seed * 1.7, k); s.anim.append(lambda t: setattr(o, 'rotation_euler', (sway * math.sin(t * 1.6 + seed), sway * math.sin(t * 1.9 + seed * 2), seed * 1.7))); return o


def treemesh(s, seed, tall, cols):
    """One tree in a single mesh: trunk and a few thousand leaves."""
    rs = np.random.RandomState(seed); v, f, mi = [], [], []
    for i in range(12):
        a0, a1 = i * math.pi / 6, (i + 1) * math.pi / 6; b = len(v); v += [(.028 * math.cos(a0), .028 * math.sin(a0), 0), (.028 * math.cos(a1), .028 * math.sin(a1), 0), (.018 * math.cos(a1), .018 * math.sin(a1), .5), (.018 * math.cos(a0), .018 * math.sin(a0), .5)]; f.append((b, b + 1, b + 2, b + 3)); mi.append(3)
    B = [((0, 0, .62), (.13, .13, .50))] if tall else [((rs.uniform(-.14, .14), rs.uniform(-.12, .12), .56 + rs.uniform(-.10, .16)), (rs.uniform(.13, .20),) * 3) for _ in range(7)]
    for c, r in B:
        for _ in range(3000 if tall else 750):
            d = Vector(rs.normal(0, 1, 3)).normalized(); q = max(.12, 1 - .8 * (d.z + 1) / 2) if tall else 1; p = Vector((c[0] + d.x * r[0] * q, c[1] + d.y * r[1] * q, c[2] + d.z * r[2])) * 1; p += d * rs.uniform(-.02, .012); a = Vector(rs.normal(0, 1, 3)).normalized(); u = d.cross(a).normalized() * .013; w = (d * .5 + a * .7).normalized() * .022; b = len(v); v += [tuple(p - u), tuple(p + w), tuple(p + u), tuple(p - w)]; f.append((b, b + 1, b + 2, b + 3)); mi.append(rs.randint(3))
    o = mesh('tree', v, f, mat(f'lf{seed}0', cols[0], .6), None, smooth=False); [o.data.materials.append(m) for m in (mat(f'lf{seed}1', cols[1], .6), mat(f'lf{seed}2', cols[2], .6), mat('trunk', '#5a3d28', .8))]; o.data.polygons.foreach_set('material_index', mi); o.hide_render = True; return o


def street(s):
    """A hillside town at sunset, its windows coming on."""
    backdrop([(-3, '#ffd27a'), (1.6, '#ffc46b'), (2.7, '#ff9a5e'), (3.7, '#e9798a'), (4.9, '#8a6fb8'), (6.8, '#3f57a6')]); rs = np.random.RandomState(12)
    s.lits = [mat(f'lt{i}', '#ff9a2e', .5, emit=1) for i in range(7)]; s.brk = mat('chm', '#8e4a35', .85); s.doors = [mat(f'dr{i}', c, .5) for i, c in enumerate(('#7a3f2a', '#1f5f6b', '#2b3f6e'))]; hz = '#b0688a'
    def an(t):
        for i, m in enumerate(s.lits): q = min(1, max(0, (t - .3 - i * .36) / .12)); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .08 + 3.2 * q
    s.anim.append(an)
    # hills, one behind the other
    top = lambda y: -.02 if y < 1.9 else .36 * (y - 1.9) - .012 * (y - 1.9) ** 2
    for j, y in enumerate(np.arange(1.9, 10.6, .85)):
        k = min(.4, j * .045); X = np.linspace(-3.4, 3.4, 60); hh = [top(y) + .10 * math.sin(1.7 * x + j * 1.9) + .05 * math.sin(4 * x + j) for x in X]; n = len(X); v = [(x, y - .35, -.3) for x in X] + [(x, y - .22, h - .06) for x, h in zip(X, hh)] + [(x, y + .7, h + .02) for x, h in zip(X, hh)]; mesh('hill', v, [(i + a * n, i + 1 + a * n, i + 1 + (a + 1) * n, i + (a + 1) * n) for a in (0, 1) for i in range(n - 1)], bumpy(mat(f'hl{j}', mixc(('#6d9a3c', '#5c8c3a')[j % 2], hz, k), .9), 40, .9, .02))
    walls, roofs = ('#e8d6bd', '#dba46c', '#c9785a', '#8fb5b0', '#e0b95a', '#b98aa8'), ('#1f3f78', '#a8442f', '#2c6f78', '#7a3650', '#c56a34')
    W = {}; M = lambda c, k, r: W.setdefault((c, round(k, 1), r), bumpy(mat(f'{r}{c}{k:.1f}', mixc(c, hz, round(k, 1)), .75), 70, .3, .003)); seed = 20
    for j, y in enumerate((1.9, 2.75, 3.6, 4.45, 5.3, 6.15, 7.0, 7.85, 8.7)):
        step = 1.02; m = int(half(y) / step) + 2; k = min(.30, j * .034)
        for i in range(-m, m + 1):
            x = (i + (.5 if j % 2 else 0)) * step + rs.uniform(-.10, .10); seed += 1
            if abs(x) > half(y) + .5 or (y < 3 and abs(x) < 1.0): continue
            cottage(s, x, y, top(y) + .02, rs.uniform(.92, 1.15), M(walls[rs.randint(6)], k, 'w'), M(roofs[rs.randint(5)], k, 'r'), seed, rs.uniform(-.16, .16))
    T = [treemesh(s, 1, False, ('#5f8f35', '#86ad42', '#3f6d2c')), treemesh(s, 2, True, ('#2f5f35', '#477a3c', '#234a2c')), treemesh(s, 3, False, ('#e08a35', '#f0b04a', '#b9602a')), treemesh(s, 4, False, ('#d76f8d', '#f0a0b0', '#b54f74'))]
    for i in range(46):
        y = 1.6 + 7 * rs.uniform() ** 1.3; x = rs.uniform(-1, 1) * (half(y) + .2)
        if y < 3 and abs(x) < 1.05: x = math.copysign(1.05 + rs.uniform(0, .5), x)
        tree(s, T[rs.choice(4, p=[.4, .3, .18, .12])], x, y - .45, top(y) - .04, rs.uniform(.55, .95), i)
    tree(s, T[0], -1.27, .05, 0, 1.25, 71, .02); tree(s, T[2], 1.30, .35, 0, 1.30, 72, .02)
    # the sun, clouds that slide, birds
    ball('sun', .62, (.75, 14.5, 4.15), mat('sun', '#fff0b8', 1, emit=3.2), None, seg=48); cl = [mat('cl0', '#ffd9c2', 1, emit=.7), mat('cl1', '#f7a9a6', 1, emit=.6), mat('cl2', '#b98cc9', 1, emit=.55)]
    for m, c in zip(cl, ('#ffd0ae', '#f79c9c', '#a583cc')): m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = srgb(c)
    for i, (x, y, z, k, sp) in enumerate(((-1.7, 12.5, 4.35, 1, .16), (1.5, 13, 5.0, 1.2, -.13), (.2, 13.5, 5.75, 1.3, .11), (-2.2, 13.8, 5.35, .9, -.10), (2.1, 12.8, 3.95, .8, .14), (-.6, 13.2, 4.75, .7, .18))):
        g = empty('cloud', None, (x, y, z)); g.scale = (k, k * .5, k); [ball('puff', r, (a, 0, b), cl[i % 3], g, seg=28) for a, b, r in ((0, 0, .26), (.28, -.04, .20), (-.28, -.03, .21), (.13, .13, .20), (-.13, .10, .17), (.52, -.09, .13), (-.52, -.09, .14), (.70, -.12, .08), (-.72, -.12, .08))]; s.anim.append(lambda t, g=g, x=x, sp=sp: setattr(g.location, 'x', x + sp * t))
    bm = mat('bird', '#33305a', .9)
    for i in range(7):
        g = empty('bird', None); L, Rr = (mesh('wg', [(0, 0, 0), (q * .06, 0, .012), (q * .13, 0, 0), (q * .06, 0, -.012)], [(0, 1, 2, 3)], bm, g, smooth=False) for q in (-1, 1)); a, b = -1.75 - .30 * abs(i - 3), 3.35 + .115 * (i - 3)
        s.anim.append(lambda t, g=g, L=L, Rr=Rr, a=a, b=b, i=i: (setattr(g, 'location', (a + .42 * t, 7, b + .02 * math.sin(3 * t + i) + .10 * t)), setattr(L.rotation_euler, 'y', .5 * math.sin(t * 13 + i)), setattr(Rr.rotation_euler, 'y', -.5 * math.sin(t * 13 + i))))
    # lamp posts and a line of bulbs between them, a car going by behind
    ir = mat('iron', '#1c2433', .4, .6); gl = mat('lpg', '#ffe0a0', .4, emit=5); P = []
    for x, y in ((-1.06, -.60), (1.13, -.68), (-1.45, 1.2), (1.5, 1.2)): sweep('post', arc([(x, y, 0), (x, y, 1.12), (x + (-.13 if x > 0 else .13), y, 1.12), (x + (-.13 if x > 0 else .13), y, 1.06)], .05, 6), .011, ir, sides=12); turned('pb', [(.0001, 0), (.030, 0), (.022, .05), (.0001, .05)], ir, None, seg=20).location = (x, y, 0); q = (x + (-.13 if x > 0 else .13), y, 1.02); ball('lg', .036, q, gl, None, seg=24); light('lp', 'POINT', (q[0], y - .03, 1.0), (0, 0, 0), 1.4, 1, '#ffc873').data.shadow_soft_size = .05
    for (a, za), (b, zb) in ((((-1.55, 1.0), 1.75), ((-.25, .35), 1.72)), (((1.62, 1.0), 1.70), ((-.12, .35), 1.72))):
        q = [(a[0] + (b[0] - a[0]) * i / 14, a[1] + (b[1] - a[1]) * i / 14, za + (zb - za) * i / 14 - .22 * math.sin(math.pi * i / 14)) for i in range(15)]; sweep('wire', q, .003, ir, sides=6); [ball('sb', .017, (p[0], p[1], p[2] - .022), gl, None, seg=14) for p in q[1:-1]]
    # below: layers, stones, roots, the finished services
    seams([(-.16, .08, pbr('sf1', 'excavated_soil_wall', 1.2, value=.55, sat=.8, tint='#6b4a30')), (-.62, .22, pbr('sf2', 'sandy_gravel_02', .9, value=1.1, sat=.9, tint='#e8b478')), (-1.10, .14, pbr('sf3', 'excavated_soil_wall', 1.2, value=1.2, sat=1, tint='#cf7f50')), (-1.40, .3, pbr('sf4', 'excavated_soil_wall', 1.3, value=.6, sat=.8, tint='#7a5240'))], 6); rocks(190, ('#c9b194', '#8f7a66', '#e0cda9', '#a86f52'), 9); rt = bumpy(mat('root', '#8a6243', .85), 60, .6, .004)
    for x0 in (-1.15, 1.14):
        for i in range(9):
            p, a = [Vector((x0 + rs.uniform(-.05, .05), FACE - .008, -.03))], -math.pi / 2 + (i - 4) * .30
            for _ in range(8): a += rs.uniform(-.35, .35); p.append(p[-1] + Vector((math.cos(a) * .06, 0, math.sin(a) * .06)))
            [sweep('rt', [p[k], p[k + 1]], .011 * (1 - k / 9), rt, sides=7) for k in range(8)]
    F = FACE - .02
    for z, r, c in ((-.42, .020, '#1c93d8'), (-.80, .034, '#d9dde2'), (-.98, .012, '#ffc52e')): sweep('sv', [(-1.6, F, z), (0, F, z - .012), (1.6, F, z - .03)], r, mat('sv' + c, c, .35, coat=.4), sides=20); [turned('svc', [(r, -.02), (r * 1.35, -.02), (r * 1.35, .02), (r, .02)], mat('svcm', '#b9c2cc', .3, .7), None, seg=24).__setattr__('rotation_euler', (0, math.pi / 2, 0)) or setattr(bpy.context.scene.collection.objects[-1], 'location', (x, F, z)) for x in (-.9, -.1, .7)]
    light('low', 'AREA', (5, 1, 2.6), (0, 3, 1), 300, 2, '#ff9d52'); light('hillk', 'AREA', (-5, -2, 7), (0, 6, 1.5), 330, 2, '#c9b0ff')
