"""«يعني إيه بورديوم؟»: what the board is, shown on the board itself. Facts from the company's own guide (/guide/bordium-vs-wood): high-density foamed PVC sheet, no wood fibre in it.

    python3 scripts/film/bordium.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots: see SECS; frames already there are skipped
The other shots of the film (the unit, the drops, the ending) come from vanity.py.
"""
import sys
import numpy as np
import room as R
from build import *
from door import timber
from water import sweep, turned, ring, clear_glass

SECS = {'board': 50 / 24, 'core': 146 / 24, 'soak': 176 / 24, 'screw': 114 / 24, 'check': 84 / 24, 'care': 79 / 24}
T = .018       # the board's thickness
SET = {k: Vector((0, -40 * i, 0)) for i, k in enumerate(('edge', 'soak', 'screw', 'check', 'care'))}


def foam(name, cell, white='#f3f4f2', pit='#b4bbb9', deep=.45):
    """The cut face of foamed PVC: one colour right through, full of tiny closed cells."""
    m = mat(name, white, .55); n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1 / cell; l.new(n.new('ShaderNodeTexCoord').outputs['Object'], v.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = .24, .46; e[0].color, e[1].color = srgb(pit), srgb(white); l.new(v.outputs['Distance'], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color'])
    q = n.new('ShaderNodeBump'); q.inputs['Strength'].default_value, q.inputs['Distance'].default_value = .8, cell * deep; l.new(r.outputs[0], q.inputs['Height']); l.new(q.outputs[0], b.inputs['Normal'])
    return m


def fibre(name, wet=False):
    """MDF: pressed wood fibre. When 'wet', the darkness climbs from below; its height is the value node 'front'."""
    m = speckled(name, '#a5835a', '#86673f', '#bd9d74', 1500, .9, 0, .9, .0006)
    if wet:
        n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; dry = b.inputs['Base Color'].links[0].from_socket
        z = n.new('ShaderNodeSeparateXYZ'); l.new(n.new('ShaderNodeTexCoord').outputs['Object'], z.inputs[0])
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 160; l.new(n['Texture Coordinate'].outputs['Object'], t.inputs['Vector'])
        f = n.new('ShaderNodeValue'); f.name = 'front'; f.outputs[0].default_value = 0
        a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = .022; l.new(t.outputs[0], a.inputs[0]); l.new(f.outputs[0], a.inputs[2])
        s = n.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; l.new(a.outputs[0], s.inputs[0]); l.new(z.outputs[2], s.inputs[1])
        k = n.new('ShaderNodeMapRange'); k.inputs['From Min'].default_value, k.inputs['From Max'].default_value = .006, .016; l.new(s.outputs[0], k.inputs[0])
        x = n.new('ShaderNodeMixRGB'); x.inputs[2].default_value = srgb('#4a3520'); l.new(k.outputs[0], x.inputs[0]); l.new(dry, x.inputs[1]); l.new(x.outputs[0], b.inputs['Base Color'])
        g = n.new('ShaderNodeMapRange'); g.inputs['To Min'].default_value, g.inputs['To Max'].default_value = .9, .35; l.new(k.outputs[0], g.inputs[0]); l.new(g.outputs[0], b.inputs['Roughness'])
    return m


class Bordium:
    look = Build.look; hand = Build.hand

    def __init__(self):
        sky(); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .45
        self.navy = bumpy(mat('board', '#0c2a5c', .62), 420, .12, .0004); self.core, self.airy = foam('foam', .00042), foam('airy', .0019, pit='#98a09e', deep=.7)
        self.steel = bumpy(mat('hsteel', '#b9bdc0', .28, 1), 200, .1, .0004); self.blk = mat('blk', '#17181a', .45); self.white = mat('skin', '#eef0ee', .4)
        self.top = timber('benchtop', .62, .85, .6, .1, tint='#b99a80', scale=.9); self.w = clear_glass('dropw', 1.33, '#f6fbfd')
        for k in SET: self.stage(k)
        self.edge(); self.soak(); self.screws(); self.check(); self.care()
        self.cam = camera((0, -1, 1), (0, 0, 0), 50); self.cam.data.dof.use_dof = True; self.cam.data.clip_start = .004

    def stage(self, k):
        g = empty('s' + k, None, SET[k]); setattr(self, 'g_' + k, g); o = SET[k]
        slab('bench', (-.9, -.7, -.04), (.9, .7, 0), self.top, .002, g); slab('bg', (-4, 2.2, -1), (4, 2.3, 3), mat('backw', '#6f7d8a', .9), 0, g)
        for loc, to, e, s, c in (((-.55, -.35, .60), (0, 0, .03), 9, .35, '#ffeeda'), ((.60, -.20, .45), (0, 0, .03), 4.5, .30, '#d5e4ff'), ((.1, .6, .55), (0, 0, .05), 7, .30, '#ffe2bd'), ((-.6, 1.5, 1.0), (0, 2.2, .5), 30, .8, '#ffe0b8')): light('sl', 'AREA', o + Vector(loc), o + Vector(to), e, s, c)

    def bead(self, s, h, g):
        n, m = 14, 40; v = [(0, 0, h)]
        for i in range(1, n + 1):
            a = i / n * 1.75; rr = math.sin(a); zz = (math.cos(a) - math.cos(1.75)) / (1 - math.cos(1.75)); v += [(s * rr * math.cos(6.2832 * j / m), s * rr * math.sin(6.2832 * j / m), h * zz) for j in range(m)]
        f = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + [(1 + (i - 1) * m + j, 1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i - 1) * m + (j + 1) % m) for i in range(1, n) for j in range(m)] + [tuple(1 + (n - 1) * m + j for j in reversed(range(m)))]
        return mesh('bead', v, f, self.w, g)

    def flat(self, g, x0, x1, y0, y1, z, core, skin):
        """A board lying down, its cut edge towards us."""
        slab('co', (x0, y0, z + .0006), (x1, y1, z + T - .0006), core, .00015, g)
        for a in (z, z + T - .0006): slab('sk', (x0, y0, a), (x1, y1, a + .0006), skin, .0001, g)

    def edge(self):
        g = self.g_edge; self.flat(g, -.17, .17, 0, .26, .012, self.core, self.navy); self.flat(g, -.20, .13, .004, .30, -.0065, self.core, self.navy)
        self.run = self.bead(.0023, .0021, g); self.run.rotation_euler.x = math.pi / 2; r = random.Random(4)
        for i in range(26): b = self.bead(q := .0012 + .0034 * r.random() ** 2, q * .8, g); b.location = (r.uniform(-.09, .09), r.uniform(.012, .11), .012 + T)

    # ---------- the two boards standing in water ----------
    def soak(self):
        g = self.g_soak; en = mat('tray', '#f1f1ee', .18, coat=.8); W, D0, D1 = .078, -.050, .13
        slab('tb', (-W, D0, 0), (W, D1, .003), en, .001, g)
        for lo, hi in (((-W, D0, 0), (W, D0 + .003, .017)), ((-W, D1 - .003, 0), (W, D1, .017)), ((-W, D0, 0), (-W + .003, D1, .017)), ((W - .003, D0, 0), (W, D1, .017))): slab('tr', lo, hi, en, .001, g)
        v = [(-W + .003 + (2 * W - .006) * i / 60, D0 + .003 + (D1 - D0 - .006) * j / 60, .013) for j in range(61) for i in range(61)]; w = self.pool = mesh('pool', v, [(j * 61 + i, j * 61 + i + 1, (j + 1) * 61 + i + 1, (j + 1) * 61 + i) for j in range(60) for i in range(60)], thinwater(), g)
        x = .031; slab('co', (x - T / 2 + .0006, 0, .003), (x + T / 2 - .0006, .10, .150), self.core, .00015, g)
        for a in (x - T / 2, x + T / 2 - .0006): slab('sk', (a, 0, .003), (a + .0006, .10, .150), self.navy, .0001, g)
        self.wet = fibre('mdfw', True); self.nz, self.nx, self.ny = 110, 12, 40; self.mdf = []      # front, left, right
        for k, (a, m) in enumerate(((self.nx, self.wet), (self.ny, self.navy), (self.ny, self.navy))):
            n = a + 1; f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(self.nz) for i in range(a)]; f = [q[::-1] for q in f] if k == 1 else f
            self.mdf.append(mesh('mdf', [(0, 0, 0)] * (n * (self.nz + 1)), f, m, g))
        slab('mt', (-x - T / 2, 0, .1490), (-x + T / 2, .10, .150), self.navy, .0001, g); self.swell(0)

    def swell(self, k):
        """k: 0 dry .. 1 soaked. The board drinks from its foot, darkens and grows thick; the paint blisters with it."""
        zf = .013 + .066 * k; self.wet.node_tree.nodes['front'].outputs[0].default_value = zf - .008; x = -.031
        def half(z, y): a = smooth(max(0, min(1, (zf + .012 - z) / .040))) * min(1, k * 1.5); return T / 2 * (1 + .42 * a) + .0011 * a * noise.noise(Vector((y * 70, z * 60, 3))), a
        for q, (ob, a) in enumerate(zip(self.mdf, (self.nx, self.ny, self.ny))):
            v = []
            for j in range(self.nz + 1):
                z = .003 + .1463 * j / self.nz
                for i in range(a + 1):
                    y = .10 * i / a if q else 0; h, s = half(z, y)
                    if q: v += [x + (-h if q == 1 else h), y - .0016 * s * (1 - i / a), z]
                    else: u = -1 + 2 * i / a; v += [x + h * u, -.0016 * s + .0004 * s * noise.noise(Vector((u * 5, z * 300, 9))) - .0012 * s * (1 - u * u), z]
            ob.data.vertices.foreach_set('co', v); ob.data.update()

    # ---------- the same screw in a light board and a dense one ----------
    def screws(self):
        g = self.g_screw; self.sc = []
        for s, core in ((-1, self.airy), (1, self.core)):
            x = s * .030; c = slab('co', (x - T / 2 + .0006, 0, 0), (x + T / 2 - .0006, .09, .075), core, 0, g)
            for a in (x - T / 2, x + T / 2 - .0006): slab('sk', (a, 0, 0), (a + .0006, .09, .075), self.navy, .0001, g)
            cut = turned('cut', [(.0001, .040), (.0024, .045), (.0024, .090), (.0001, .090)], self.blk, g, seg=24); cut.location = (x, 0, 0); cut.hide_render = True
            c.modifiers.clear()
            bo = c.modifiers.new('b', 'BOOLEAN'); bo.object, bo.operation, bo.solver = cut, 'DIFFERENCE', 'EXACT'; c.data.shade_flat(); cut.data.shade_flat()      # smooth normals over the cut face would shade it like a crack
            e = empty('scr', g, (x, 0, .083)); self.sc.append(e)       # the head's underside at the empty
            turned('sh', [(.0001, -.040), (.0004, -.0395), (.0016, -.034), (.0016, 0), (.0040, .0024), (.0040, .0030), (.0001, .0030)], self.steel, e, seg=36)
            v, f, N = [], [], 26 * 13
            for i in range(N + 1):
                a, z = 6.2832 * i / 26, -.038 + .034 * i / N; r = .0016 * min(1, (i + 4) / 40)
                for rr, dz in ((r, -.0006), (r + .0011 * min(1, i / 40), 0), (r, .0006)): v.append((rr * math.cos(a), rr * math.sin(a), z + dz))
            for i in range(N): f += [(3 * i, 3 * i + 3, 3 * i + 4, 3 * i + 1), (3 * i + 1, 3 * i + 4, 3 * i + 5, 3 * i + 2)]
            mesh('th', v, f, self.steel, e)
            for a in (0, 1): slab('ph', (-.0021, -.0005, .0024), (.0021, .0005, .00305), self.blk, 0, q := empty('q', e)); q.rotation_euler.z = a * math.pi / 2
        b = self.bar = empty('bar', g, (.030, 0, .083))      # a fork under both heads, turning on the one that holds
        for y in (-.0052, .0022): slab('fk', (-.110, y, -.0030), (.012, y + .0030, -.0002), self.steel, .0005, b)
        slab('fk', (-.135, -.0052, -.0030), (-.106, .0052, -.0002), self.steel, .0005, b); slab('gr', (-.25, -.010, -.0100), (-.130, .010, .0060), mat('grip', '#c21820', .5), .004, b)
        r = random.Random(3); self.bits = []
        for i in range(34): o = ball('bit', .0006 + .0010 * r.random(), (0, 0, 0), self.airy, g, (1, .7, .8), 8); self.bits.append((o, r.uniform(-.045, .045), r.uniform(-.09, -.01), r.uniform(.05, .32), r.uniform(0, .9)))

    def check(self):
        g = self.g_check; self.flat(g, -.13, .20, 0, .22, 0, fibre('mdfd'), self.navy); self.flat(g, -.17, .13, .004, .22, T + .010, self.core, self.navy)
        for x in (-.12, .10): slab('blk', (x - .012, .03, T), (x + .012, .10, T + .010), self.steel, .001, g)

    def care(self):
        g = self.g_care; slab('bd', (-.35, -.25, 0), (.35, .30, T), self.navy, .0012, g); z = T
        mk = mat('scr', '#c9d0d8', .7); r = random.Random(8); self.scr = []
        for i in range(120):
            x = -.060 + .110 * i / 120; y = -.004 + .010 * math.sin(i / 30); w = .00034 + .00016 * r.random(); self.scr.append(slab('s', (x, y - w, z), (x + .00100, y + w, z + .00008), mk, 0, g))
        k = self.knife = empty('knife', g); q = empty('kq', k); q.rotation_euler = (0, -.52, .25)
        f = [(0, 0, 0), (.004, 0, .009), (.060, 0, .009), (.052, 0, 0)]; v = [(x, y, z) for y in (-.00025, .00025) for x, _, z in f]
        mesh('bl', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], self.steel, q, False); slab('kh', (.040, -.006, -.004), (.170, .006, .014), mat('grip', '#c21820', .5), .003, q); slab('ks', (.075, -.0066, .003), (.120, .0066, .008), self.blk, .001, q)
        h = empty('iron', g, (.105, .110, z)); h.rotation_euler.z = -.16; hot = mat('hot', '#7a2c12', .4, emit=.9); hot.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = srgb('#ff5a1e')      # hair straighteners, still hot
        for s, a in ((0, 0), (1, .13)):
            e = empty('arm', h, (.15, 0, .009 + .012 * s)); e.rotation_euler.y = a; slab('am', (-.27, -.016, -.008), (.02, .016, .008), self.blk, .006, e); zz = (.008, .0095) if not s else (-.0095, -.008); slab('pl', (-.265, -.012, zz[0]), (-.160, .012, zz[1]), hot, .0006, e)

    def at(self, one, u):
        k = inout(u / SECS[one]); mix = lambda a, b, q=k: Vector(a).lerp(Vector(b), q); h = self.hand(u, .002)
        o = SET['edge' if one in ('board', 'core') else one]; cam = lambda c, at, lens, foc, f=8: self.look(Vector(c) + o, Vector(at) + o, lens, Vector(foc) + o, f)
        if one == 'board':
            show([self.run], False); cam(mix((-.34, -.52, .34), (-.19, -.36, .17)) + h, mix((-.01, .08, .02), (-.02, .03, .022)), 48, (-.02, 0, .02), 9)
        elif one == 'core':
            q = inout((u - .2) / 5.6); show([self.run], u > 3.7); s = max(0, u - 3.7); self.run.location = (-.004, -.0001, .0272 - .0112 * smooth(min(1, s / 2.0))); self.run.scale = (1, 1.15, 1) if s > .1 else (.6, .7, .8)
            cam(mix((-.050, -.100, .050), (.010, -.046, .027), q) + h * .12, mix((-.018, 0, .021), (-.002, 0, .0205), q), 50, mix((-.018, 0, .021), (-.002, 0, .021), q), 11)
        elif one == 'soak':
            self.swell(inout((u - .5) / 4.2)); v = np.empty(3 * 61 * 61); d = self.pool.data; d.vertices.foreach_get('co', v); p = v.reshape(-1, 3); p[:, 2] = .013 + .00018 * np.sin(p[:, 0] * 260 + u * 3) * np.sin(p[:, 1] * 210 - u * 2.3); d.vertices.foreach_set('co', v); d.update()
            cam(mix((-.075, -.36, .150), (.020, -.25, .095)) + h * .5, mix((0, 0, .058), (-.004, 0, .040)), 50, (0, 0, .05), 10)
        elif one == 'screw':
            a = .50 * inout((u - 1.9) / 1.9); self.bar.rotation_euler.y = a; self.sc[0].location = (-.030 + .004 * a, 0, .083 + .060 * math.tan(a)); self.sc[0].rotation_euler.y = a * .55 + .03 * math.sin(u * 20) * (0 < a < .45); self.sc[1].rotation_euler.y = .02 * a
            for b, vx, vy, vz, t0 in self.bits:
                t = u - 2.5 - t0; show([b], t > 0); z = .076 + vz * t - 4.9 * t * t; b.location = (-.030 + vx * t, -.003 + vy * t, max(.0008, z))
                if t > 0 and z < .0008: q = (vz + math.sqrt(vz * vz + 4 * 4.9 * .075)) / 9.8; b.location.x, b.location.y = -.030 + vx * q, -.003 + vy * q
            cam(mix((-.070, -.24, .135), (.012, -.225, .115)) + h * .4, mix((-.002, 0, .058), (-.006, 0, .066)), 50, (0, 0, .07), 11)
        elif one == 'check':
            cam(mix((-.13, -.20, .125), (.045, -.18, .110)) + h * .4, mix((-.015, 0, .022), (.004, 0, .021)), 50, (0, 0, .03), 11)
        elif one == 'care':
            q = inout((u - .5) / 2.0); x = -.060 + .110 * q; y = -.004 + .010 * math.sin(q * 4); lift_ = .02 * (1 - ease(u / .5)) + .03 * ease((u - 2.6) / .6); self.knife.location = (x, y, T + lift_)
            for i, s in enumerate(self.scr): show([s], i / 120 < q - .004)
            cam(mix((-.12, -.30, .26), (-.02, -.27, .235)) + h * .5, mix((0, .02, .02), (.006, .03, .02)), 46, (0, .01, .02), 9)


def thinwater():
    m = glass(); m = m.copy(); n = m.node_tree.nodes; next(q for q in n if q.type == 'BSDF_TRANSPARENT').inputs[0].default_value = (.80, .92, .95, 1); next(q for q in n if q.type == 'FRESNEL').inputs[0].default_value = 1.33; return m


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    c = bpy.context.scene.cycles; c.transparent_max_bounces = 16; c.max_bounces = max(c.max_bounces, 10); c.transmission_bounces = 10
    s = Bordium()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                s.at(one, f / FPS); render(p)
