"""«نفس البيت»: one house seen from the same spot as a bare frame, as pipes and wires, and finished. The red window never changes.

    python3 scripts/film/same.py <out dir> <pct> <samples> <frame|pipes|done> [step | f=1,2]     frames already there are skipped
The camera never moves, so the three line up with each other and with the drawing (src/motion/SameHouse.tsx uses the same numbers).
"""
import sys
import numpy as np
import room as R
import trend as TR
from trend import *

SECS = {'frame': 4.6, 'pipes': 4.6, 'done': 4.8}
CAM = dict(at=(0, -9.5, .72), lens=74)
FACE = -.80                                     # where the ground is cut open
WINR = (.46, -.52, .40, .40, .34)               # the red window: x, wall, z, w, h


class Same(Trend):
    def __init__(self, one):
        self.one = one; self.mats(); self.redp = bumpy(mat('redp', '#e1071a', .32, coat=.5), 200, .08, .0004); self.tiles = []
        w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value, w.inputs[1].default_value = {'frame': (srgb('#d9dee4'), .8), 'pipes': (srgb('#0a1426'), .35), 'done': (srgb('#bcd8ee'), .75)}[one]
        self.lamp_ = []; getattr(self, 'w_' + one)()
        c = self.cam = camera(CAM['at'], (0, 0, CAM['at'][2]), CAM['lens']); c.rotation_euler = (math.pi / 2, 0, 0)

    def cutground(self, m, top=None):
        """The ground, sliced so the footings show."""
        slab('soil', (-6, FACE, -3), (6, 6, -.002), m, 0)
        if top: slab('top', (-6, FACE - .012, -.05), (6, 6, 0), top, .004)

    def redwin(self, light=0):
        """The four panes from the logo."""
        x, y, z, w, h = WINR; e = empty('rw', None, (x, y - .032, z)); t = .034; q = self.redp
        for lo, hi in (((-w / 2 - t, -.030, h / 2), (w / 2 + t, .03, h / 2 + t)), ((-w / 2 - t, -.030, -h / 2 - t), (w / 2 + t, .03, -h / 2)), ((-w / 2 - t, -.030, -h / 2), (-w / 2, .03, h / 2)), ((w / 2, -.030, -h / 2), (w / 2 + t, .03, h / 2)), ((-.013, -.024, -h / 2), (.013, .02, h / 2)), ((-w / 2, -.024, -.013), (w / 2, .02, .013))): slab('rf', lo, hi, q, .003, e)
        return e

    # ---------- the frame ----------
    def w_frame(self):
        conc = pbr('conc2', 'concrete_wall_008', 1.1, value=1.05, sat=.15); foot = pbr('conc3', 'concrete_wall_008', .8, value=.8, sat=.1); blk = bumpy(pbr('cblk', 'concrete_wall_008', .5, value=1.35, sat=.1), 220, .8, .004); soil = pbr('soilg', 'excavated_soil_wall', 1.6, value=.52, sat=.22); self.steel = bumpy(mat('rebar', '#5b4a42', .55, .7), 200, .5, .001); wood = timber('prop', .8, .5, .7)
        self.cutground(soil, pbr('sand', 'sandy_gravel_02', 1.2, value=.8, sat=.2)); slab('bgw', (-9, 5, -1), (9, 5.1, 9), mat('bgg', '#d3d8de', .9), 0)
        self.redwin(); C = .085
        for B in (BIG, SMALL):
            x0, x1, y0, y1, w, r = (B[k] for k in ('x0', 'x1', 'y0', 'y1', 'w', 'rise')); cx = (x0 + x1) / 2
            slab('raft', (x0 - .05, y0 - .05, 0), (x1 + .05, y1 + .05, .07), conc, .004)
            for y in (y0, y1 - C):
                for x in (x0, x1 - C): slab('col', (x, y, .07), (x + C, y + C, w), conc, .004)
                slab('beam', (x0, y + .002, w - .09), (x1, y + C - .002, w), conc, .004)
                for s in (-1, 1): e = empty('rk', None, (cx, y, w + r)); a = math.atan2(r, (x1 - x0) / 2); L = math.hypot(r, (x1 - x0) / 2); slab('rake', (-.002, .004, -.075), (L + .02, C - .004, 0), conc, .004, e); e.rotation_euler = Euler((0, a, 0) if s > 0 else (0, math.pi - a, 0)); e.scale.z = 1 if s > 0 else -1
                slab('kp', (cx - C / 2, y + .006, w), (cx + C / 2, y + C - .006, w + r - .05), conc, .004)
            for s in (-1, 1):
                for k in range(1, 6): q = k / 6; slab('pur', (cx + s * q * (x1 - x0) / 2 - .02, y0 - .08, w + r * (1 - q) + .004), (cx + s * q * (x1 - x0) / 2 + .02, y1 + .08, w + r * (1 - q) + .038), wood, .003)
            slab('ridge', (cx - .022, y0 - .08, w + r + .004), (cx + .022, y1 + .08, w + r + .04), wood, .003)
            # the footings, on the cut face
            for y in (y0 - .001, y1 - C + .002): k = empty('ap', None, (cx, y, w + r - .035)); k.rotation_euler.y = math.pi / 4; slab('ax', (-.045, .003, -.045), (.045, C - .003, .045), conc, .003, k)
            for x in (x0 + C / 2, x1 - C / 2) + ((cx,) if B is BIG else ()):
                if B is SMALL and x < .2: continue
                slab('neck', (x - C / 2, FACE - .03, -.42), (x + C / 2, FACE + .1, 0), foot, .004); slab('pad', (x - .19, FACE - .035, -.56), (x + .19, FACE + .1, -.42), foot, .005); slab('blind', (x - .23, FACE - .02, -.60), (x + .23, FACE + .1, -.56), pbr('blind', 'gravel_concrete_03', .5, value=.6, sat=.1), .003)
                for k in range(5): q = turned('bar', [(.0001, 0), (.0085, 0), (.0085, .02), (.0001, .02)], self.steel, None, seg=12); q.rotation_euler.x, q.location = math.pi / 2, (x - .15 + k * .075, FACE - .035, -.53)
        slab('gb', (-.92, FACE - .025, -.13), (.94, FACE + .1, -.03), foot, .004)
        # block walls laid in courses round the openings
        self.bl = []; bw, bh = .158, .072
        for B, holes in ((BIG, ((-.735, -.345, 0, .80),)), (SMALL, ((.46 - .24, .46 + .24, .40 - .21, .40 + .21),))):
            n = int((B['w'] - .09 - .07) / bh); x0, x1 = B['x0'] + C, B['x1'] - C
            for j in range(n):
                z = .07 + j * (B['w'] - .16) / n; x = x0 - (bw / 2 if j % 2 else 0)
                while x < x1 - .01:
                    a, b = max(x, x0), min(x + bw, x1); parts = [(a, b)]
                    for h0, h1, hz0, hz1 in holes:
                        if z + bh > hz0 and z < hz1: parts = [p for a_, b_ in parts for p in ((a_, min(b_, h0)), (max(a_, h1), b_)) if p[1] - p[0] > .012]
                    if B is BIG: parts = [(a_, min(b_, .0)) for a_, b_ in parts if a_ < -.012]           # behind the small gable
                    for a_, b_ in parts:
                        if b_ - a_ > .012 and not (j >= n - 2 and B is BIG and a_ > -.40 + .1 * (n - j)): o = slab('blk', (a_ + .002, B['y0'] + .012, z + .002), (b_ - .002, B['y0'] + .072, z + (B['w'] - .16) / n - .002), blk, .0025); self.bl.append((o, .35 + j * .20 + (a_ - x0) * .16 + (0 if B is BIG else .12), Vector(o.location)))
                    x += bw
        for x in (-.60, -.22): q = turned('jk', [(.0001, 0), (.05, 0), (.05, .008), (.014, .010), (.014, .72), (.010, .73), (.010, .84), (.05, .845), (.05, .855), (.0001, .855)], mat('jack', '#8d949a', .4, .8), None, seg=28); q.location = (x + .05, .55, .0)
        light('key', 'AREA', (-4, -5, 6), (0, 0, .6), 900, .8, '#fff4e6'); light('fill', 'AREA', (4, -7, 2.5), (0, 0, .5), 160, 3, '#dbe6f5')

    # ---------- pipes and wires ----------
    def tube(self, pts, r, color, t0, t1, glow=1.3, pulses=0, gap=.30, speed=.75, metal=False):
        pts = arc(pts, .045, 6); cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = r, 5, True; s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
        for q, p in zip(s.points, pts): q.co = (*p, 1)
        cu.bevel_factor_mapping_end = 'SPLINE'; m = mat('tb' + color + str(glow), color, .3, emit=glow); cu.materials.append(m); o = bpy.data.objects.new('tube', cu); bpy.context.scene.collection.objects.link(o)
        P = [Vector(p) for p in pts]; D = np.concatenate([[0], np.cumsum([(b - a).length for a, b in zip(P, P[1:])])]); at = lambda d: (lambda i: P[i].lerp(P[i + 1], (d - D[i]) / max(1e-6, D[i + 1] - D[i])))(min(len(P) - 2, int(np.searchsorted(D, d, 'right')) - 1))
        self.tb.append((cu, o, t0, t1)); n = int(D[-1] / gap) if pulses else 0; bm = mat('pulse' + color, color, .3, emit=9)
        q = bm.node_tree.nodes['Principled BSDF'].inputs['Emission Color']; q.default_value = tuple(.45 + .55 * v for v in srgb(color)[:3]) + (1,)
        if n: self.pl.append(([ball('pl', r * 1.35, (0, 0, 0), bm, None, seg=14) for _ in range(n)], at, D[-1], gap, speed, t1))

    def w_pipes(self):
        self.tb, self.pl = [], []; bg = mat('bgn', '#0a1830', .9); slab('bgw', (-9, 3.2, -4), (9, 3.3, 9), bg, 0); self.redwin(); self.redp.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = srgb('#ff1022'); self.redp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .9
        soil = pbr('soiln', 'excavated_soil_wall', 1.6, value=.24, sat=.5, tint='#6f8fd0'); self.cutground(soil)
        ln = '#6fa8ff'; T = lambda a, b, r=.0045: self.tube([a, b], r, ln, -1, -.5, .9)          # the house as an outline
        for B in (BIG, SMALL):
            x0, x1, y0, y1, w, r = (B[k] for k in ('x0', 'x1', 'y0', 'y1', 'w', 'rise')); cx = (x0 + x1) / 2
            for y in (y0, y1):
                F = [(x0, y, .02), (x1, y, .02), (x1, y, w), (cx, y, w + r), (x0, y, w)]
                for a, b in zip(F, F[1:] + F[:1]): T(a, b, .0055 if y == y0 else .003)
            for a in ((x0, w), (x1, w), (cx, w + r)): T((a[0], y0, a[1]), (a[0], y1, a[1]), .003)
            T((x0, y0, w), (x1, y0, w), .003)
        for a, b in (((-.70, 0, .02), (-.70, 0, .73)), ((-.70, 0, .73), (-.38, 0, .73)), ((-.38, 0, .73), (-.38, 0, .02))): T(a, b)
        glassy = mat('fl', '#31528c', .2); q = glassy.node_tree.nodes['Principled BSDF'].inputs; q['Alpha'].default_value = .16; slab('up', (-.92, 0, .925), (.52, 1.35, .945), glassy, 0); slab('gr', (-.92, -.52, .0), (.94, 1.35, .012), glassy, 0)
        cold, hot, el, dr = '#19b5ff', '#ff7a18', '#ffd21f', '#9aa7bd'; F = FACE - .03
        # water: in from the street, up the wall, to the tank and the fittings
        self.tube([(-3, F, -.42), (-.82, F, -.42), (-.82, F, .05), (-.82, -.06, .05), (-.82, -.06, 1.02), (-.62, -.02, 1.02)], .021, cold, .2, 1.3, .9, 1)
        self.tube([(-.82, -.06, .34), (.10, -.06, .34), (.10, -.06, .52)], .014, cold, 1.0, 1.5, .9, 1, .24); self.tube([(-.62, -.02, 1.02), (.06, -.02, 1.02), (.06, -.02, 1.16)], .014, cold, 1.3, 1.7, .9, 1, .24)
        self.tube([(-.42, -.02, 1.22), (-.42, -.05, 1.10), (.20, -.05, 1.10), (.20, -.05, 1.16)], .012, hot, 1.6, 2.0, .9, 1, .2); self.tube([(-.42, -.05, 1.10), (-.70, -.09, 1.10), (-.70, -.09, .42), (.18, -.09, .42), (.18, -.09, .52)], .012, hot, 1.7, 2.4, .9, 1, .22)
        # drains: wide, falling to the manhole
        self.tube([(.13, .02, 1.12), (.13, .02, .97), (.30, .02, .955), (.30, .02, .06), (.30, F, .06), (.30, F, -.22), (.62, F, -.30), (1.12, F, -.36)], .032, dr, .6, 1.8, .16); self.tube([(.14, .0, .50), (.14, .0, .22), (.30, .02, .16)], .022, dr, 1.4, 1.8, .16); self.tube([(1.12, F, -.36), (1.24, F, -.36), (3, F, -.62)], .040, dr, 1.6, 2.2, .16)
        mh = mat('mh', '#3d4b66', .7); slab('mh', (.98, F - .03, -.60), (1.22, F + .1, .0), mh, .006); slab('mhi', (1.01, F - .034, -.56), (1.19, F - .02, -.02), mat('mhd', '#0a1222', .9), 0); slab('lid', (.96, F - .05, .0), (1.24, F + .15, .022), mat('lid', '#64728c', .4, .7), .004)
        # wiring: a board, a ring at the ceiling, drops to sockets and lamps
        bd = mat('bd', '#dfe6f0', .4); slab('bd', (-.24, -.05, .54), (-.06, -.02, .76), bd, .006)
        for k in range(6): slab('br', (-.222 + k * .025, -.062, .63), (-.203 + k * .025, -.048, .69), mat('brk', '#1a2436', .4), .001)
        y = -.03; self.tube([(-.15, y, .76), (-.15, y, .885), (-.88, y, .885), (-.88, y, .30)], .0075, el, 1.5, 2.3, 1.6, 1, .20, 1.1); self.tube([(-.15, y, .885), (.44, y, .885)], .0075, el, 1.8, 2.2, 1.6, 1, .20, 1.1); self.tube([(-.20, y, .885), (-.20, y, 1.48), (-.20, y, 1.44)], .0075, el, 1.9, 2.6, 1.6, 1, .20, 1.1)
        self.tube([(-.10, y, .54), (-.10, -.55, .14), (.86, -.55, .14), (.86, -.55, .62), (.46, -.55, .84), (.46, -.55, .80)], .0075, el, 1.9, 2.9, 1.6, 1, .20, 1.1)
        for x, yy, z in ((-.88, y, .27), (.70, -.55, .17), (.24, -.55, .17)): slab('so', (x - .035, yy - .012, z - .03), (x + .035, yy + .01, z + .03), bd, .005); [slab('sh', (x + s * .012 - .004, yy - .0135, z - .004), (x + s * .012 + .004, yy - .012, z + .004), mat('brk', '#1a2436', .4), 0) for s in (-1, 1)]
        for x, yy, z, t in ((-.20, y, 1.40, 2.6), (.44, y, .84, 2.3), (.46, -.55, .755, 2.9), (-.54, -.06, .80, 2.4)):
            m = mat(f'bulb{x}{z}', '#ffd98a', .3, emit=1).copy(); o = ball('bulb', .034, (x, yy, z), m, None, seg=28); turned('cp', [(.0001, 0), (.018, 0), (.016, .022), (.0001, .024)], self.brass, None, seg=24).location = (x, yy, z + .030); l = light('bl', 'POINT', (x, yy - .05, z), (0, 0, 0), 0, 1, '#ffc873'); l.data.shadow_soft_size = .04; self.lamp_.append((m, l, t))
        # the tank, a basin, a sink
        wh = mat('tankw', '#e9eef5', .25, coat=.5); q = turned('tank', [(.0001, -.17), (.075, -.17), (.095, -.15), (.095, .15), (.075, .17), (.0001, .17)], wh, None, seg=56); q.rotation_euler.y, q.location = math.pi / 2, (-.50, .02, 1.22)
        for x, z in ((.13, 1.16), (.14, .53)): turned('bs', [(.0001, .0), (.05, .005), (.115, .055), (.122, .062), (.115, .066), (.045, .020), (.0001, .016)], wh, None, seg=48).location = (x, -.02, z)
        for x, z in ((.13, 1.20), (.14, .57)): sweep('tap', arc([(x, .05, z), (x, .05, z + .10), (x, -.03, z + .10), (x, -.03, z + .075)], .02, 6), .009, mat('chr', '#d8dde2', .1, 1), sides=16)
        self.k1 = light('key', 'AREA', (-3.5, -5, 4), (0, 0, .5), 90, 1.5, '#bcd2ff'); light('rim', 'AREA', (3.5, 2, 3.5), (0, 0, .8), 60, 1.2, '#6fa0ff')

    # ---------- finished ----------
    def w_done(self):
        self.house(); self.redwin(); grass = pbr('lawn', 'leafy_grass', .9, value=1.35, tint='#86b04e'); soil = pbr('soilf', 'excavated_soil_wall', 1.6, value=.95, sat=1.0, tint='#b98a62'); self.cutground(soil, grass)
        slab('bgw', (-14, 9, -4), (14, 9.1, 14), mat('skyw', '#8fc4ea', .95), 0); st = pbr('paving', 'concrete_pavement', .8, value=1.1, sat=.3)
        slab('path', (-.80, FACE - .02, -.06), (-.28, -.30, .008), st, .004); self.pop = []
        rs = np.random.RandomState(2); gm = [mat('gr1', '#5f9438', .7), mat('gr2', '#7bb04a', .7)]; v, f = [], []       # blades along the cut edge
        for i in range(2600):
            x, yb = rs.uniform(-2.2, 2.2), FACE - .01 + rs.exponential(.10); h, a, b = rs.uniform(.025, .06), rs.uniform(-.02, .02), .0035
            if -.82 < x < -.26 or yb > -.64 and -.12 < x < 1.06: continue
            k = len(v); v += [(x - b, yb, 0), (x + b, yb, 0), (x + a, yb - .008, h)]; f.append((k, k + 1, k + 2))
        mesh('blades', v, f, gm[0], None, smooth=False)
        for x, y, rr, hh, t, pot in ((-1.17, -.30, .125, .125, 2.05, 1), (1.17, -.42, .15, .15, 2.20, 0), (1.06, -.62, .085, .085, 2.35, 0), (-1.22, .55, .17, .62, 1.90, 0), (1.25, .60, .19, .74, 2.05, 0)): self.pop.append((self.bush(x, y, rr, hh, pot, int(x * 100) % 97), t))
        # paint: the walls start as grey plaster and turn white from left to right
        for m in (self.white,):
            n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; tc, sp, ns, ad, cr, mx = (n.new('ShaderNode' + k) for k in ('NewGeometry', 'SeparateXYZ', 'TexNoise', 'Math', 'Math', 'Mix')); ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = 7, 5
            l.new(tc.outputs['Position'], sp.inputs[0]); l.new(tc.outputs['Position'], ns.inputs['Vector']); ad.operation = 'MULTIPLY_ADD'; l.new(ns.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .35; l.new(sp.outputs['X'], ad.inputs[2]); cr.operation = 'LESS_THAN'; l.new(ad.outputs[0], cr.inputs[0]); self.edge = cr.inputs[1]
            mx.data_type = 'RGBA'; mx.inputs[6].default_value, mx.inputs[7].default_value = srgb('#8b8a86'), srgb('#f4efe5'); l.new(cr.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs['Base Color'])
        g = lambda k: [o for o in bpy.data.objects if o.type == 'EMPTY' and o.name.split('.')[0] == k]
        self.come = [(o, 1.15 + i * .12, o.location.copy()) for i, o in enumerate(g('door') + g('lamp') + g('win'))]
        light('sun', 'AREA', (-5, -6, 6.5), (0, 0, .6), 900, .9, '#fff0d6'); light('fill', 'AREA', (4.5, -7, 2.5), (0, 0, .5), 190, 3, '#dcebff'); light('bk', 'AREA', (0, 3, 9), (0, 9, 3), 900, 5, '#ffffff')

    def bush(self, x, y, rr, hh, pot, seed):
        """A clipped shrub (or a tall cypress) covered in small leaves."""
        rs = np.random.RandomState(seed); g = empty('bush', None, (x, y, 0)); z0 = .16 if pot else 0; n = int(5200 * (rr / .15) ** 1.2 * (hh / rr) ** .8); v, f = [], []
        for _ in range(n):
            d = Vector(rs.normal(0, 1, 3)).normalized(); k = rs.uniform(.86, 1.04); taper = 1 if hh < 2 * rr else max(.10, 1 - .85 * max(0, (d.z + 1) / 2)) ** .8
            c = Vector((d.x * rr * taper * k, d.y * rr * taper * k, z0 + hh * (1 + d.z * k))); a = Vector(rs.normal(0, 1, 3)).normalized(); u = (d.cross(a)).normalized() * .009; w = (d * .5 + a * .7).normalized() * .017; i = len(v); v += [tuple(c - u * .6), tuple(c - w * .2 + w), tuple(c + u * .6), tuple(c - w)]; f.append((i, i + 1, i + 2, i + 3))
        mm = mesh('leaves', v, f, mat('leafa', '#4f8a34', .55), g, smooth=False); core = ball('core', 1, (0, 0, z0 + hh), mat('leafd', '#1f3a18', .9), g, (rr * .80, rr * .80, hh * .84), 24)
        mm.data.materials.append(mat('leafb', '#6fae45', .5)); mm.data.materials.append(mat('leafc', '#3a6f2a', .55)); mm.data.polygons.foreach_set('material_index', rs.randint(0, 3, len(f)))
        if hh > 2 * rr: core.scale = (rr * .45, rr * .45, hh * .8)
        if pot: turned('pot', [(.0001, 0), (.075, 0), (.105, .15), (.115, .15), (.115, .17), (.09, .17), (.0001, .165)], mat('potr', '#2b2f36', .5), g, seg=40)
        return g

    def at(self, t):
        if self.one == 'frame':
            for o, t0, home in self.bl: q = ease((t - t0) / .30); o.location = home + Vector((0, -.05 * (1 - q), .38 * (1 - q))); o.rotation_euler = Euler((0, .25 * (1 - q), 0)); o.hide_render = t < t0
        elif self.one == 'pipes':
            for cu, o, t0, t1 in self.tb: q = min(1, max(0, (t - t0) / (t1 - t0))); cu.bevel_factor_end = q; o.hide_render = bool(q <= 0)
            for obs, at, L, gap, sp, t1 in self.pl:
                for k, o in enumerate(obs): d = (k * gap + (t - t1) * sp) % L; o.hide_render = bool(t < t1 or d < .02 or d > L - .02); o.location = at(d)
            for m, l, t0 in self.lamp_: q = 0 if t < t0 else .3 if t0 + .06 < t < t0 + .12 else 1; l.data.energy = 2.2 * q; m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .05 + 5 * q
        else:
            self.edge.default_value = -1.05 + 2.6 * inout((t - .25) / 1.5)
            for o, t0, home in self.come: q = back((t - t0) / .34); o.scale = (max(.001, q),) * 3; o.location = home + Vector((0, -.10 * (1 - min(1, q)), 0))
            for g, t0 in self.pop: q = back((t - t0) / .42); g.scale = (max(.001, q),) * 3
            on = 0 if t < 2.80 else .25 if 2.86 < t < 2.92 else 1; self.lit.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .10 + 1.05 * on; self.lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .1 + 5 * on; self.spot.data.energy = 1.6 * on


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; arg = sys.argv[5] if len(sys.argv) > 5 else '1'; import time
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True); R.setup(pct, samples); sc = bpy.context.scene; sc.render.fps = FPS; sc.view_settings.view_transform, sc.view_settings.look = 'Khronos PBR Neutral', 'None'; Trend.tm = None; del Trend.tm; s = Same(one)
        n = int(SECS[one] * FPS)
        for f in ([int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p): t0 = time.time(); s.at(f / FPS); render(p); print(one, f, round(time.time() - t0, 1), flush=True)
