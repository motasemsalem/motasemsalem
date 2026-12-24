"""«صمّم وحدتك»: the unit studio on the website. One unit turns on every beat and comes round in another material; then the phone shows it on a bathroom wall.

    python3 scripts/film/design.py <out dir> <pct> <samples> <studio|empty|placed>[,...] [step | f=1,2]     frames already there are skipped
'empty' and 'placed' share one camera path, so the phone in src/motion/DesignUnit.tsx is a window from one into the other.
Times are counted in beats; design_beats.py holds them; keep DesignUnit.tsx in step.
"""
import sys, time
import numpy as np
import room as R
from build import *
from bath import marble
from door import timber
from trend import back
from water import sweep, turned, ring
from design_beats import *

SECS = {'studio': B(AR), 'empty': B(LINE - AR), 'placed': B(END - PLACED)}; T0 = {'studio': 0, 'empty': B(AR), 'placed': B(PLACED)}
D, H, T = .46, .50, .016
LOOK = [('clay', '#a9b6c6'), ('sage', '#f0b49c'), ('walnut', '#12386f'), ('navy', '#e7b04a'), ('oak', '#1d5a49'), ('black', '#d9d2c4'), ('oak', '#c9141f')]


def local(m, ob):
    """Veins that belong to the unit: they turn with it."""
    n, l = m.node_tree.nodes, m.node_tree.links; g = next(q for q in n if q.type == 'NEW_GEOMETRY'); tc = n.new('ShaderNodeTexCoord'); tc.object = ob
    for k in list(g.outputs['Position'].links): s = k.to_socket; l.remove(k); l.new(tc.outputs['Object'], s)
    return m


class Studio:
    def __init__(self, one):
        self.one = one; w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value, w.inputs[1].default_value = srgb('#e8eef6'), .55 if one == 'studio' else .35
        self.rig = empty('rig'); self.mats(); self.u, self.dw, self.lit = {}, [], []; g, k, c = self.gold, self.blk, self.chrome
        P = dict(clay=(.80, self.clay, self.clay, 'doors', self.clay, self.clay, 'under', self.clay, 0, self.clay),
                 navy=(.80, self.navy, self.navy, 'doors', self.white, self.cer, 'rect', g, 1, g), oak=(.80, self.oak, self.oak, 'flute', self.white, self.cer, 'bowl', g, 0, g),
                 sage=(.80, self.sage, self.sage, 'shaker', self.white, self.cer, 'under', g, 0, g), black=(.80, self.blackb, self.dark, 'doors', self.dark, self.cer, 'under', g, 1, g), walnut=(.80, self.walnut, self.carr, 'bar', self.cer, self.cer, 'under', k, 0, c))
        for n, p in P.items():
            if one == 'studio' or one == 'placed' and n not in ('clay', 'black'): self.u[n] = self.unit(n, *p)
        if one == 'studio':
            for w_, n in ((.60, 'oak60'), (1.0, 'oak100')): self.u[n] = self.unit(n, w_, *P['oak'][1:])
            self.set_()
        elif one == 'placed': self.outline()
        if one != 'studio': self.bath()
        self.cam = camera((0, -3, 1), (0, 0, .3), 50); self.cam.data.dof.use_dof = one != 'studio'; self.rig.rotation_mode = 'XYZ'

    def mats(self):
        lac = lambda n, c, r=.32: bumpy(mat(n, c, r, coat=.35), 420, .10, .0004)
        self.clay, self.navy, self.sage, self.blackb = bumpy(mat('clay', '#eceae6', .85), 300, .15, .0005), lac('navyb', '#0c2a58'), lac('sageb', '#8fa27c', .42), lac('blackb', '#17181b')
        self.oak, self.walnut = timber('oakv', 1.12, .95, .42), timber('walv', .95, 1.05, .40, folder='walnut_veneer'); self.ply = bumpy(mat('plyw', '#dedbd4', .55), 300, .1, .0003)
        self.gold, self.blk, self.chrome = bumpy(mat('gold2', '#e9bd6c', .24, 1), 300, .08, .0003), mat('blkm', '#141517', .35, .6), mat('chrome', '#d8dde2', .08, 1)
        self.cer = mat('ceramic', '#fbfbf9', .07, coat=1); self.white = local(marble('whitem', '#f4f2ee', '#b9b2a8', .12, 1.3), self.rig); self.dark = local(marble('darkm', '#101113', '#e6dfd2', .12, 1.6), self.rig); self.carr = local(marble('carrm', '#f1efec', '#7d8288', .16, 1.5), self.rig)

    # ---------- the unit ----------
    def unit(self, name, w, body, front, kind, topm, bowl, basin, hm, strip, tapm):
        e = empty(name, self.rig); y0, y1, x = -D / 2, D / 2, w / 2; b = .0014; band = H - .100
        for s in (-1, 1): a, c = sorted((s * x, s * (x - T))); slab('sd', (a, y0 + .020, 0), (c, y1, H), body, b, e)
        slab('fl', (-x + T, y0 + .020, 0), (x - T, y1, T), body, b, e); slab('bk', (-x + T, y1 - .012, T), (x - T, y1, H), self.ply, b, e); slab('bd', (-x, y0, band), (x, y0 + .019, H), body, b, e)
        if strip: slab('st', (-x + .001, y0 + .010, band - .022), (x - .001, y0 + .019, band), self.gold, .0006, e)
        top = band - (.024 if strip else .003)
        if kind in ('doors', 'shaker'):
            n = 2 if w < .95 else 3; dw = (w - .002) / n
            for i in range(n):
                a, c = -x + .001 + i * dw + .001, -x + .001 + (i + 1) * dw - .001
                if kind == 'doors': slab('dr', (a, y0, .001), (c, y0 + .018, top), front, b, e)
                else:
                    slab('dr', (a + .02, y0 + .008, .02), (c - .02, y0 + .018, top - .02), front, .0005, e); f = .058
                    for lo, hi in (((a, y0, .001), (a + f, y0 + .018, top)), ((c - f, y0, .001), (c, y0 + .018, top)), ((a + f, y0 + .0004, .001), (c - f, y0 + .018, .001 + f)), ((a + f, y0 + .0004, top - f), (c - f, y0 + .018, top))): slab('fr', lo, hi, front, .0022, e)
                hx = c - .026 if i % 2 == 0 and i < n - 1 else a + .026; self.pull(e, (hx, y0, top * .60), .16, hm, 0)
        else:
            h2 = (top - .003) / 2
            for j in range(2):
                z0 = .001 + j * (h2 + .002); d = empty('dw', e); self.dw.append((d, j, name)); z1 = z0 + h2 - (.012 if kind == 'flute' else 0)
                if kind == 'flute':
                    n = int(w / .0165) * 10; X = np.linspace(-x + .001, x - .001, n + 1); Y = y0 + .010 - .010 * np.abs(np.sin(np.linspace(0, n / 10 * np.pi, n + 1))) ** .55; v = [(X[i], Y[i], z) for i in range(n + 1) for z in (z0, z1)]
                    o = mesh('flt', v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], front, d); uv = o.data.uv_layers.new(name='u')
                    for q in o.data.polygons:
                        for i in q.loop_indices: p = o.data.vertices[o.data.loops[i].vertex_index].co; uv.data[i].uv = (p.x, p.z)
                    slab('db', (-x + .001, y0 + .0095, z0), (x - .001, y0 + .019, z1), front, 0, d); slab('gp', (-x + T, y0 + .024, z1), (x - T, y0 + .030, z1 + .012), self.blk, 0, e)
                else: slab('db', (-x + .001, y0, z0), (x - .001, y0 + .018, z1), front, b, d); self.pull(d, (0, y0, z0 + h2 * .74), w * .58, hm, 1)
                if name == 'oak100':
                    q, yb, zt = x - T - .012, y1 - .08, z0 + h2 * .62       # the box behind the front
                    slab('b0', (-q, y0 + .018, z0 + .018), (q, yb, z0 + .030), self.ply, 0, d); slab('b1', (-q, yb - .012, z0 + .018), (q, yb, zt), self.ply, b, d); [slab('b2', (min(s * q, s * (q - .012)), y0 + .018, z0 + .018), (max(s * q, s * (q - .012)), yb, zt), self.ply, b, d) for s in (-1, 1)]
                    fab = [bumpy(mat('tw' + c, c, .95), 900, 1, .003) for c in ('#f3efe7', '#d9a08a', '#7f9c94')]
                    for i in range(5): x0 = -q + .05 + i * .165; [slab('tw', (x0, y0 + .05 + .002 * m, z0 + .032 + m * .021), (x0 + .135, y0 + .27, z0 + .051 + m * .021), fab[(i + j) % 3], .009, d) for m in range(4)]
        q = slab('pl', (x - .092, y0 - .0025, H - .056), (x - .022, y0 + .002, H - .036), mat('brass2', '#d9ae52', .3, .8), .001, e); g = empty('pg', e, (x - .057, y0 - .0025, H - .046)); decal('pll', f'{ROOT}/public/brand/wordmark-white.png', .056, .056 * 180 / 1578, .5, g, (0, -.0006, 0), color='#1a1206')
        t = empty('top', e, (0, 0, H)); vessel = basin != 'under'
        if vessel: slab('ct', (-x - .010, y0 - .014, .0005), (x + .010, y1, .024), topm, .003, t); getattr(self, basin)(t, bowl)
        else: self.sink(t, w, topm, bowl)
        self.tap(t, tapm, .024 if vessel else .030, vessel); return e

    def pull(self, e, at, L, m, flat):
        g = empty('pull', e, at); g.rotation_euler.y = math.pi / 2 if flat else 0; q = turned('pb', ring(.0001, .0052, -L / 2, L / 2), m, g, seg=24); q.location.y = -.028
        for s in (-1, 1): p = turned('pp', ring(.0001, .0042, 0, .028), m, g, seg=18); p.rotation_euler.x, p.location = math.pi / 2, (0, 0, s * (L / 2 - .022))

    def loft(self, g, m, rings, p, at, seg=112):
        """Superellipse rings (half width, half depth, height), outside then inside: a thin-walled basin."""
        v = [(a * math.copysign(abs(math.cos(t)) ** (2 / p), math.cos(t)), b * math.copysign(abs(math.sin(t)) ** (2 / p), math.sin(t)), z) for a, b, z in rings for t in [2 * math.pi * i / seg for i in range(seg)]]; k = len(rings)
        f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(k - 1) for i in range(seg)] + [tuple((k - 1) * seg + i for i in range(seg))]
        o = mesh('bsn', v, f, m, g); o.location = at; turned('dn', [(.0001, 0), (.021, 0), (.020, .003), (.0001, .0035)], self.chrome, g, seg=40).location = (at[0], at[1], at[2] + rings[-1][2]); return o

    def bowl(self, g, m):
        out = [(.200 * math.sin(a), .200 * math.sin(a), .142 * (1 - math.cos(a)) / (1 - math.cos(1.35))) for a in np.linspace(.38, 1.35, 14)]; r, z = out[-1][0], .142; self.loft(g, m, [(q[0] * .97, q[1] * .97, 0) for q in out[:1]] + out + [(r - .001, r - .001, z + .003), (r - .006, r - .006, z + .004), (r - .010, r - .010, z + .001)] + [(max(.012, a - .010), max(.012, b_ - .010), max(.010, zz + .002)) for a, b_, zz in out[::-1]] + [(.012, .012, .010)], 2, (0, -.030, .024))

    def rect(self, g, m):
        out = [(.205 + .035 * q ** .5, .125 + .030 * q ** .5, .118 * q) for q in np.linspace(.0, 1, 10)]; a, c, z = out[-1]; self.loft(g, m, out + [(a - .001, c - .001, z + .003), (a - .006, c - .006, z + .004), (a - .010, c - .010, z + .001)] + [(q[0] - .012, q[1] - .012, max(.016, q[2])) for q in out[::-1]] + [(.15, .08, .013), (.02, .02, .011)], 6, (0, -.040, .024), 160)

    def sink(self, g, w, topm, bowlm):
        x, y0, y1 = w / 2 + .010, -D / 2 - .014, D / 2; n, k = 360, 200; v, f, dep = [], [], []; bw = min(.27, w / 2 - .05)
        for j in range(k + 1):
            for i in range(n + 1): a, c = -x + 2 * x * i / n, y0 + (y1 - y0) * j / k; u_, q = abs(a) / bw, abs(c - (y0 + .195)) / .140; r = (u_ ** 6 + q ** 5) ** .18; z = .098 * inout((1.02 - r) / .22); v.append((a, c, .030 - z)); dep.append(z)
        for j in range(k):
            for i in range(n): q = j * (n + 1) + i; f.append((q, q + 1, q + n + 2, q + n + 1))
        o = mesh('btop', v, f, topm, g); o.data.materials.append(bowlm); o.data.polygons.foreach_set('material_index', [int(np.mean([dep[i] for i in q]) > .004) for q in f]); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness, s.offset = .010, -1
        for lo, hi in (((-x, y0, .001), (x, y0 + .012, .0285)), ((-x, y0, .001), (-x + .012, y1, .0285)), ((x - .012, y0, .001), (x, y1, .0285)), ((-x, y1 - .012, .001), (x, y1, .0285))): slab('ed', lo, hi, topm, .001, g)
        turned('dn', [(.0001, 0), (.021, 0), (.020, .003), (.0001, .0035)], self.chrome, g, seg=40).location = (0, y0 + .195, -.068)

    def tap(self, g, m, z, tall):
        h = .25 if tall else .115; t = empty('tap', g, (0, D / 2 - .055, z)); turned('tb', [(.0001, 0), (.026, 0), (.026, .005), (.0195, .008), (.0195, h), (.017, h + .006), (.0001, h + .006)], m, t, seg=48); sweep('ts', arc([(0, 0, h - .03), (0, -.135, h - .012), (0, -.138, h - .030)], .012, 6), .0098, m, sides=24, parent=t); sweep('tl', [(0, .006, h + .012), (0, -.040, h + .020), (0, -.075, h + .022)], .0050, m, sides=16, parent=t); turned('tc', ring(.0001, .0150, h + .006, h + .020), m, t, seg=40)

    # ---------- the coloured set ----------
    def set_(self):
        m = mat('setc', '#ffffff', .75); n, l = m.node_tree.nodes, m.node_tree.links; lp, mx, rgb, gr = n.new('ShaderNodeLightPath'), n.new('ShaderNodeMix'), n.new('ShaderNodeRGB'), n.new('ShaderNodeMix'); mx.data_type = gr.data_type = 'RGBA'; self.back_ = rgb.outputs[0]
        gr.inputs[0].default_value = .72; l.new(rgb.outputs[0], gr.inputs[6]); gr.inputs[7].default_value = (.42, .41, .40, 1); l.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); l.new(gr.outputs[2], mx.inputs[6]); l.new(rgb.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], n['Principled BSDF'].inputs['Base Color'])
        P = [(-6., 0.)] + [(1.4 + 1.2 * math.sin(a), 1.2 * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 24)] + [(2.6, 7.)]; v = [(x, y, z - .42) for y, z in P for x in (-7, 7)]; mesh('cyc', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(P) - 1)], m)
        light('key', 'AREA', (-2.6, -2.8, 3.0), (0, 0, .25), 125, 1.0, '#fff2e0'); light('fill', 'AREA', (3.0, -2.6, 1.2), (0, 0, .2), 45, 1.8, '#e4eeff'); light('rim', 'AREA', (1.6, 1.9, 2.2), (0, 0, .4), 70, .8, '#ffffff'); light('bk', 'AREA', (0, -1.0, 3.6), (0, 2.6, 1.4), 90, 2.5, '#ffffff')

    # ---------- a bathroom with nothing under the mirror yet ----------
    def bath(self):
        W = D / 2; tile, fl = marble('tileb', '#e6ded1', '#b8a993', .22, .7), marble('floorb', '#8c8378', '#c9bfb1', .30, .8); gr = mat('jnt', '#b9afa0', .9)
        slab('wb', (-2.2, W + .012, -.6), (2.2, W + .1, 2.6), gr, 0); slab('fb', (-2.2, -4, -.62), (2.2, W + .1, -.606), gr, 0)
        for i in range(7):
            for j in range(10): slab('tl', (-2.1 + i * .6 + .0012, W, -.6 + j * .3 + .0012), (-2.1 + (i + 1) * .6 - .0012, W + .012, -.6 + (j + 1) * .3 - .0012), tile, .0012)
            for j in range(7): slab('ft', (-2.1 + i * .6 + .0012, W - (j + 1) * .6 + .0012, -.61), (-2.1 + (i + 1) * .6 - .0012, W - j * .6 - .0012, -.60), fl, .0012)
        slab('sk', (-2.2, W - .012, -.60), (2.2, W, -.52), fl, .002); self.pip = empty('pip')
        for s in (-1, 1): q = turned('vb', ring(.0001, .010, 0, .040), self.chrome, self.pip, seg=28); q.rotation_euler.x, q.location = math.pi / 2, (s * .09, W, .20); q = turned('vr', [(.010, 0), (.026, .001), (.022, .007), (.010, .009)], self.chrome, self.pip, seg=36); q.rotation_euler.x, q.location = math.pi / 2, (s * .09, W, .20); q = turned('vh', [(.0001, 0), (.013, 0), (.016, .004), (.016, .016), (.011, .020), (.0001, .020)], self.chrome, self.pip, seg=8); q.rotation_euler.x, q.location = math.pi / 2, (s * .09, W - .038, .20)
        q = turned('dp', ring(.022, .026, -.02, .055), mat('pvcg', '#9a9d9f', .5), self.pip, seg=40); q.rotation_euler.x, q.location = math.pi / 2, (0, W, .08)
        slab('mg', (-.36, W - .022, .92), (.36, W - .004, 1.80), self.blk, .004); slab('mm', (-.348, W - .025, .932), (.348, W - .020, 1.788), mat('mirr', '#e8eef2', .02, 1), .001)
        lt = mat('lamp', '#ffe2b8', .4, emit=7); q = turned('lm', ring(.0001, .022, -.30, .30), lt, None, seg=32); q.rotation_euler.y, q.location = math.pi / 2, (0, W - .06, 1.93); slab('lb', (-.05, W - .06, 1.915), (.05, W, 1.945), self.blk, .003)
        tw = bumpy(mat('towelb', '#c9705a', .95), 900, 1, .004); sweep('bar', arc([(.66, W, 1.12), (.66, W - .07, 1.12), (1.14, W - .07, 1.12), (1.14, W, 1.12)], .012, 5), .008, self.blk, sides=16); slab('tw', (.72, W - .092, .62), (1.02, W - .050, 1.132), tw, .016); slab('tw2', (.735, W - .100, .80), (1.005, W - .090, 1.128), tw, .005)
        p = asset('pachira_aquatica_01', (-1.02, -.02, -.30), 1.2, .60, '_b', 0); q = turned('pot', [(.0001, 0), (.12, 0), (.165, .33), (.15, .33), (.135, .29), (.0001, .29)], mat('potw', '#3a3632', .6), None, seg=48); q.location = (-1.02, -.02, -.60)
        slab('lw', (-2.2, -4, -.6), (-2.15, W, 2.6), tile, 0); slab('ce', (-2.2, -4, 2.3), (2.2, W, 2.35), mat('ceil', '#f1eee8', .9), 0); slab('rw', (-2.2, -4.05, -.6), (2.2, -4, 2.6), mat('rearw', '#d6cbb9', .9), 0)
        light('win', 'AREA', (2.4, -1.6, 1.4), (0, 0, .4), 85, 1.3, '#fff1dc'); light('fill', 'AREA', (-1.4, -2.8, 1.9), (0, 0, .4), 32, 1.4, '#e2ebff'); light('mir', 'AREA', (0, W - .12, 1.93), (0, -.5, .3), 9, .5, '#ffdcae')

    def outline(self):
        """Where it will hang: a thin bright box drawn on the wall and standing out from it, before the unit arrives."""
        m = mat('ol', '#36c6ff', .3, emit=6); g = self.ol = empty('ol'); x, y0, y1, r = .41, -D / 2, D / 2 - .004, .0028; C = [(a, b, c) for a in (-x, x) for b in (y0, y1) for c in (0, H + .03)]
        for i, a in enumerate(C):
            for c in C[i + 1:]:
                if sum(p != q for p, q in zip(a, c)) == 1: L = (Vector(c) - Vector(a)).length; n = max(1, int(L / .045)); [sweep('oe', [Vector(a).lerp(Vector(c), k / n), Vector(a).lerp(Vector(c), (k + .6) / n)], r, m, sides=8, parent=g) for k in range(n)]

    # ---------- frames ----------
    def pose(self, t):
        if self.one == 'studio':
            i = 0; a = -.46 + .16 * math.sin(t * .9)
            for k, s in enumerate(STYLES):
                p = (t - (B(s) - .10)) / .52; a += 2 * math.pi * (p * p * (3 - 2 * p) if 0 < p < 1 else p > 0); i = k + 1 if p > .5 else i
            name, col = LOOK[i]; sx = 1
            if i == 6:
                name = 'oak60'
                for s, n, r in zip(SIZES, ('oak60', 'oak', 'oak100'), (1, .75, .8)):
                    if t >= B(s) - .02: name = n; sx = r + (1 - r) * back((t - B(s) + .02) / .22)
            self.show_(name); self.rig.rotation_euler.z = a; self.rig.scale = (sx, 1, 1); self.back_.default_value = srgb(col)
            q = [ease((t - B(OPEN + j * .5)) / .40) - inout((t - B(SHUT + .25 * (1 - j))) / .28) for j in (1, 0)]
            for d, j, n in self.dw: d.location.y = -(.30 if j == 0 else .17) * q[j] if n == 'oak100' else 0
            hop = .05 * math.sin(math.pi * min(1, max(0, (t - B(STYLES[0])) / .4))); self.rig.location.z = .012 * math.sin(t * 1.7) + hop; z = inout((t - B(OPEN)) / 1.0); w = inout((t - B(SIZES[2] - .3)) / .45); c = Vector((0, -3.55 - .55 * w + .1 * z, 1.18 + .15 * w + .42 * z)); at = Vector((0, -.06 * z, .315 - .03 * z)); lens = 74 - 9 * w
        else:
            k = (t - B(AR)) / (B(END) - B(AR)); c = Vector((-.62 + .50 * inout(k), -2.95 + .55 * inout(k), .92 - .05 * k)) + Vector((noise.noise(Vector((t * .8, 1, 0))), noise.noise(Vector((t * .8, 5, 0))), noise.noise(Vector((t * .8, 9, 0))))) * .035; at = Vector((.03, 0, .50)); lens = 37 + 7 * inout((k - .35) / .45)
            if self.one == 'placed':
                z = .55 * (1 - back((t - B(DROP)) / .40, 1.2)); n = ['navy', 'oak', 'sage', 'walnut'][sum(t >= B(s) for s in SWAPS)]; s0 = max([B(s) for s in SWAPS if t >= B(s)] + [-9]); q = 1 + .035 * math.exp(-(t - s0) * 14) * math.cos((t - s0) * 40) if t - s0 < 1 else 1
                self.show_(n if t >= B(DROP) else None); self.rig.location.z = z; self.rig.scale = (q, q, q); show(tree(self.pip), t < B(DROP)); g = inout((t - B(PLACED + .6)) / .5); self.ol.scale = (max(.001, g),) * 3; show(tree(self.ol), B(PLACED + .6) < t < B(DROP) + .3)
        self.cam.location, self.cam.rotation_euler, self.cam.data.lens = c, (at - c).to_track_quat('-Z', 'Y').to_euler(), lens; d = self.cam.data.dof; d.focus_distance, d.aperture_fstop = (Vector((0, -.2, .3)) - c).length, 5.6

    def show_(self, name):
        if name != getattr(self, 'now', 0):
            self.now = name
            for n, e in self.u.items(): show(tree(e), n == name)

    def key(self, t):
        """Two keys, this frame and the next, so the turn smears as a camera would see it."""
        L = [self.rig, self.cam] + [d for d, _, n in self.dw if n == 'oak100']
        for q in (1, 0):
            self.pose(t + q / FPS)
            for o in L:
                for c in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(c, frame=q)
        bpy.context.scene.frame_set(0)


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True); R.setup(pct, samples); sc = bpy.context.scene; sc.render.fps = FPS; sc.view_settings.view_transform, sc.view_settings.look = 'Khronos PBR Neutral', 'None'
        sc.render.use_motion_blur, sc.render.motion_blur_shutter, sc.render.motion_blur_position = True, .5, 'START'; s = Studio(one); n = round(SECS[one] * FPS)
        for f in ([int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p): t0 = time.time(); s.key(T0[one] + f / FPS); render(p); print(one, f, round(time.time() - t0, 1), flush=True)
