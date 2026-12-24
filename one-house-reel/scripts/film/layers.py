"""«أرضية الحمّام طبقة طبقة»: one corner of a bathroom floor from bare concrete to the last tile, close enough to see the grit.

    python3 scripts/film/layers.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots: see SECS; frames already there are skipped
"""
import sys
import numpy as np
import room as R
import mistakes as M_
import wall as W_
from build import *
from bath import marble
from mistakes import thin

LX, RX, BY, FY = -1.25, 1.35, 0.0, -2.5      # left wall, open right, back wall, open front
DR = Vector((.10, -.9195, 0))                  # the floor drain
TW, TL, GAP, TT = .30, .60, .0055, .010       # tile and joint
SECS = {'hook': 3.8, 'clean': 3.4, 'pipes': 4.2, 'cove': 3.6, 'coat': 4.8, 'water': 5.0, 'screed': 4.4, 'glue': 4.0, 'tile': 5.0, 'grout': 4.2, 'drain': 3.6, 'end': 4.8}


def fall(x, y):
    """Top of the screed: four flat planes that fall to the drain and meet on the tile joints."""
    return .060 + .014 * np.abs(y - DR.y) + .007 * np.abs(x - DR.x)


def terrazzo(name, base, chips, scale):
    """Polished terrazzo: stone chips of a few colours in a pale binder. The pattern belongs to the tile, so it travels with it."""
    m = mat(name, base, .22, coat=.25)
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    co, oi, ad = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeObjectInfo'), n.new('ShaderNodeVectorMath')
    k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 90
    l.new(oi.outputs['Random'], k.inputs[0]); l.new(co.outputs['Object'], ad.inputs[0]); l.new(k.outputs[0], ad.inputs[1])
    prev = None
    for i, (sc, need, edge) in enumerate(((scale * 2.6, .62, .12), (scale, .60, .08))):
        c, e = n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeTexVoronoi')
        e.feature = 'DISTANCE_TO_EDGE'
        for v in (c, e): v.inputs['Scale'].default_value = sc; l.new(ad.outputs[0], v.inputs['Vector'])
        sp = n.new('ShaderNodeSeparateColor'); l.new(c.outputs['Color'], sp.inputs[0])
        rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; els = rp.color_ramp.elements
        for j, h in enumerate(chips):
            q = els[j] if j < 2 else els.new(j / len(chips)); q.position, q.color = j / len(chips), srgb(h)
        l.new(sp.outputs[0], rp.inputs[0])
        a, d, t = n.new('ShaderNodeMath'), n.new('ShaderNodeMath'), n.new('ShaderNodeMath')
        a.operation, d.operation, t.operation = 'GREATER_THAN', 'GREATER_THAN', 'MULTIPLY'
        a.inputs[1].default_value, d.inputs[1].default_value = need, edge
        l.new(sp.outputs[1], a.inputs[0]); l.new(e.outputs['Distance'], d.inputs[0]); l.new(a.outputs[0], t.inputs[0]); l.new(d.outputs[0], t.inputs[1])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
        l.new(t.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = srgb(base); l.new(rp.outputs[0], mx.inputs[7])
        if prev: l.new(prev, mx.inputs[6])
        prev = mx.outputs[2]
    l.new(prev, b.inputs['Base Color'])
    return m


class Layers:
    def __init__(self):
        sky(turn=200)
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .5
        self.mats(); self.shellwork(); self.drains(); self.cove(); self.coats(); self.pond(); self.bed(); self.tiles(); self.tools(); self.stack(); self.dressing()
        self.sun = light('sun', 'AREA', (2.8, -2.6, 2.6), (-.3, -.7, 0), 105, .5, '#ffe6c6')
        self.sun.data.spread = 1.7
        light('fill', 'AREA', (-.4, -3.4, 2.4), (0, -.6, .2), 24, 1.6, '#e2ebff')
        self.cam = camera((0, -3, 1.2), (0, 0, .3), 35)
        self.cam.data.dof.use_dof = True

    def mats(self):
        self.conc = bumpy(boxmap('conc', 'gravel_concrete_03', 1.1, 1.9, .3), 45, .7, .006)
        self.wallm = bumpy(speckled('rend', '#a19c94', '#99948c', '#a9a49c', 30, .92, 0, .8, .003), 120, .6, .0016)
        self.mortar = speckled('mortar', '#8f8a82', '#77726b', '#a8a399', 26, .92, .04, .9, .006)
        self.steel = bumpy(mat('steelt', '#b9bdc0', .25, .95), 60, .08)
        self.white, self.grey = bumpy(mat('pprw', '#e6e8e3', .35), 40, .05), bumpy(mat('pvc', '#8b9298', .38), 60, .06)
        self.rubber = mat('gasket', '#17181a', .6)
        self.woodh = boxmap('handle', 'plywood', .3, .95, 1.1, rough=.45)
        self.tilem = terrazzo('terrazzo', '#c9c1b4', ('#8a5843', '#39443f', '#efe9dd', '#a8865e', '#6b6862', '#a9a297'), 42)

    def shellwork(self):
        r = self.r = random.Random(4)
        self.floor, x, y = field('slab', (330, 320), LX, RX, FY, BY, self.conc)
        self.fx, self.fy = x, y
        self.fz = rough_(x, y, 2.2, 3) * .005 + rough_(x, y, 16, 8) * .0035 - .004
        lift(self.floor, x, y, self.fz)
        slab('mass', (LX, FY, -.16), (RX, BY, -.02), self.conc, .004)
        self.walls = [slab('back', (LX - .12, BY, -.16), (RX, BY + .12, 2.9), self.wallm, .003), slab('left', (LX - .12, FY, -.16), (LX, BY + .12, 2.9), self.wallm, .003)]
        # crumbs and dust left by the plasterers
        self.crumbs = []
        p = []
        for i in range(4):
            o = ball('cr', .01, (0, 0, -20), self.mortar, None, (1, 1, .7), 8)
            for v in o.data.vertices: v.co *= 1 + .6 * noise.noise(v.co * 110 + Vector((i * 5, 0, 0)))
            p.append(o)
        for i in range(900):
            s = r.choice((.12, .18, .25, .35, .5, .9))
            x_, y_ = r.uniform(LX + .03, RX), r.uniform(FY + .2, BY - .03)
            self.crumbs.append((copy(r.choice(p), (x_, y_, .002), (r.random() * 6,) * 3, None, (s, s, s)), x_, y_, r.random()))

    def drains(self):
        """Waste pipes falling to the trap, water pipes along the wall: collars, seals, clips and all."""
        z = .030
        g = self.pvc = []
        def run(name, a, b, rad):
            a, b = Vector(a), Vector(b)
            o = sweep(name, [a, b], rad, self.grey, sides=28); g.append(o)
            d = (b - a).normalized()
            for q, s in ((a, 1), (b, -1)):
                g.append(sweep('collar', [q, q + d * s * .052], rad * 1.16, self.grey, sides=28)); g.append(sweep('lip', [q + d * s * .046, q + d * s * .056], rad * 1.25, self.grey, sides=28)); g.append(sweep('seal', [q + d * s * .056, q + d * s * .060], rad * 1.08, self.rubber, sides=28))
        run('w1', (DR.x, DR.y + .10, z - .002), (DR.x, -.13, z + .010), .0245)
        run('w2', (-.752, -.415, z + .008), (DR.x - .08, -.42, z + .002), .0245)
        run('w3', (-.78, -.09, z + .012), (-.78, -.372, z + .008), .0245)
        for p in ((-.78, -.40, z + .008), (DR.x, -.42, z + .002)):
            g.append(ball('bend', .032, p, self.grey, None, (1.15, 1.15, 1), 28))
        g.append(W_.pipe('up', .0245, [(-.78, -.10, z + .012), (-.78, -.035, z + .012), (-.78, -.035, .46), (-.78, -.09, .46)], self.grey, .035))
        g.append(W_.pipe('out', .0245, [(DR.x, -.14, z + .01), (DR.x, .02, z + .012)], self.grey, .01))
        # the trap: a cup with a flange, its throat dark
        t = self.trap = empty('trap', None, (DR.x, DR.y, 0))
        lathe('cup', [(.001, .004), (.058, .004), (.062, .010), (.062, .050), (.078, .054), (.078, .0585), (.050, .0585), (.050, .020), (.001, .018)], self.grey, t, 48)
        lathe('well', [(.001, .0215), (.0495, .0215)], mat('dark', '#0a0b0c', .15), t, 40)
        for a in range(4):
            q = lathe('screw', [(.001, .0605), (.004, .0605), (.0045, .058)], self.steel, t, 12); q.location = (.066 * math.cos(a * 1.571 + .78), .066 * math.sin(a * 1.571 + .78), 0)
        # supply
        s = self.ppr = []
        for y, k, band in ((-.030, 0, '#c1272d'), (-.062, 1, '#2458a6')):
            zz = .018 + .004 * k
            s.append(W_.pipe('sup', .0105, [(RX, y - .17, zz), (-.42 - .16 * k, y - .17, zz), (-.42 - .16 * k, -.016, zz), (-.42 - .16 * k, -.016, .50), (-.42 - .16 * k, -.055, .50)], self.white, .014))
            s.append(sweep('band', [(-.42 - .16 * k, -.016, .30), (-.42 - .16 * k, -.016, .312)], .0113, mat('b' + str(k), band, .4), sides=20))
            for p in ((-.42 - .16 * k, y - .17, zz), (-.42 - .16 * k, -.016, .50)): s.append(ball('el', .0175, p, self.white, None, (1, 1, 1), 20))
            s.append(sweep('brass', [(-.42 - .16 * k, -.050, .50), (-.42 - .16 * k, -.074, .50)], .0135, mat('brassf', '#c49a48', .3, .9), sides=6))
        for x in (-.1, .45, 1.0):
            s.append(sweep('clip', arc([(x, -.165, .002), (x, -.18, .038), (x, -.25, .038), (x, -.268, .002)], .02), .003, self.steel, sides=8))

    def cove(self):
        """A mortar fillet where the floor meets the walls."""
        self.fil = []
        n = 240
        for kind in (0, 1):
            v, f = [], []
            for i in range(n + 1):
                a = i / n
                for j in range(13):
                    t = math.pi / 2 * j / 12
                    e = .055 * (1 + .05 * math.sin(a * 90)); q = noise.noise(Vector((a * 60, j * .6, kind * 9))) * .0035
                    u, w = e - e * math.sin(t) * .999, e - e * math.cos(t)   # hollow quarter round
                    u, w = u + q, w + q
                    if kind == 0: v.append((LX + (RX - LX) * a, BY - max(.0005, u), max(-.004, w)))
                    else: v.append((LX + max(.0005, u), BY + (FY - BY) * a, max(-.004, w)))
            for i in range(n):
                for j in range(12): f.append((i * 13 + j, i * 13 + j + 1, (i + 1) * 13 + j + 1, (i + 1) * 13 + j))
            m, k = coating(f'fil{kind}', 0 if kind == 0 else 1, *((LX, RX) if kind == 0 else (BY, FY)), self.mortar, None, 14, wet=3)
            self.fil.append((mesh('fillet', v, f, m), k))

    def coats(self):
        """Two coats of waterproofing, brushed across each other, turned up the walls."""
        self.coat = []
        for c, col in enumerate(('#6d8790', '#2f6672')):
            base = bumpy(mat(f'wp{c}', col, .42), 9, .3, .004)
            n, l = base.node_tree.nodes, base.node_tree.links  # brush marks: noise stretched along the stroke
            b = n['Principled BSDF']
            t, mp, q = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeMapping'), n.new('ShaderNodeBump')
            mp.inputs['Scale'].default_value = (3, 260, 40) if c == 0 else (260, 3, 40)
            q.inputs['Strength'].default_value, q.inputs['Distance'].default_value = .8, .0022
            l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], mp.inputs[0]); l.new(mp.outputs[0], t.inputs['Vector']); l.new(t.outputs[0], q.inputs['Height']); l.new(b.inputs['Normal'].links[0].from_socket, q.inputs['Normal']); l.new(q.outputs[0], b.inputs['Normal'])
            ax, lo, hi = (1, BY, FY) if c == 0 else (0, LX, RX)
            m, k = coating(f'wpk{c}', ax, lo, hi, base, None, 7, wet=4)
            d = .0014 * (c + 1)
            fl, x, y = field('wpf', (330, 320), LX, RX, FY, BY, m); lift(fl, x, y, self.fz + d + .0006)
            obs = [fl]
            for (o, _), kind in zip(self.fil, (0, 1)):
                q = copy(o, (0, -d, d) if kind == 0 else (d, 0, d)); q.data = o.data.copy(); q.data.materials.clear(); q.data.materials.append(m); obs.append(q)
            top = .30
            obs.append(slab('wpw', (LX, BY - d, .045), (RX, BY - .0001, top), m, .0003)); obs.append(slab('wpw', (LX + .0001, FY, .045), (LX + d, BY, top), m, .0003))
            self.coat.append((obs, k))

    def pond(self):
        self.pool, self.px, self.py = field('pool', (260, 240), LX, RX, FY + .02, BY, thin('water', '#cfe4ea', .06))
        next(n for n in self.pool.data.materials[0].node_tree.nodes if n.type == 'LAYER_WEIGHT').inputs[0].default_value = .14
        # a dam at the open sides so the water has somewhere to stop
        self.dam = [slab('dam', (LX, FY, -.01), (RX, FY + .05, .075), self.mortar, .006), slab('dam', (RX - .05, FY, -.01), (RX, BY, .075), self.mortar, .006)]
        g = self.tapehose = W_.pipe('hose', .011, [(1.7, -1.9, .9), (1.05, -1.75, .42), (.72, -1.55, .30), (.62, -1.45, .22)], mat('hosegreen', '#2d7a4f', .4), .12)
        self.flow = self.tube_mesh('flow', 40, 18, thin('stream', '#d6ebf2', .12))

    def tube_mesh(self, name, nz, na, m):
        o = mesh(name, [(0, 0, 0)] * (nz * na), [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nz - 1) for j in range(na)], m)
        o['nz'], o['na'] = nz, na
        return o

    def bed(self):
        """Screed to falls, then combed adhesive."""
        fine = bumpy(speckled('screedm', '#98938a', '#8c877e', '#a39e94', 34, .9, 0, .7, .003), 190, 1.0, .002)
        self.scr, self.sx, self.sy = field('screed', (330, 330), LX, RX, FY, BY, fine)
        self.sn, self.sn2 = rough_(self.sx, self.sy, 9, 12, 5), rough_(self.sx, self.sy, 34, 15, 4)
        self.top = fall(self.sx, self.sy)
        glue = bumpy(mat('gluem', '#b9b5ad', .55), 90, .5, .0012)
        # a macro patch with real ridges: 6 mm teeth
        self.gx0, self.gx1, self.gy0, self.gy1 = LX + .01, .45, -.68, -.02
        self.comb, self.cx, self.cy = field('comb', (420, 640), self.gx0, self.gx1, self.gy0, self.gy1, glue)
        self.cn, self.cn2 = rough_(self.cx, self.cy, 7, 5, 4), rough_(self.cx, self.cy, 40, 6, 4)

    def tiles(self):
        self.tl, self.ctl = [], []
        z = lambda x, y: float(fall(x, y)) + .005
        n = 0
        rows = [DR.y + GAP / 2 + j * (TL / 2 + GAP) for j in (2, 1, 0, -1, -2, -3, -4, -5)]
        for j, y0 in enumerate(rows):
            y1 = y0 + TL / 2
            for i in range(-3, 2):
                x0 = DR.x + GAP / 2 + i * (TL + GAP)
                a, b = max(x0, LX + .012), min(x0 + TL, RX - .004)
                if b - a < .02: continue
                cx, cy, e = (a + b) / 2, (y0 + y1) / 2, .056
                parts = [((a, y0), (b, y1))]
                if min(abs(a - DR.x), abs(b - DR.x)) < .01 and min(abs(y0 - DR.y), abs(y1 - DR.y)) < .01:
                    xi, yi = (DR.x + e, DR.x - e)[b < DR.x + .01], (DR.y + e, DR.y - e)[y1 < DR.y + .01]
                    parts = [((xi, y0), (b, y1)) if xi > DR.x else ((a, y0), (xi, y1)), ((a, yi), (xi, y1)) if xi > DR.x and yi > DR.y else ((xi, yi), (b, y1)) if yi > DR.y else ((a, y0), (xi, yi)) if xi > DR.x else ((xi, y0), (b, yi))]
                g = empty('tl', None, (cx, cy, z(cx, cy)))
                for (p, q), (r_, s) in parts:
                    if s - q < .002 or r_ - p < .002: continue
                    slab('t', (p - cx, q - cy, 0), (r_ - cx, s - cy, TT), self.tilem, .0009, g)
                slope = Vector((float(fall(cx + .1, cy) - fall(cx - .1, cy)) / .2, float(fall(cx, cy + .1) - fall(cx, cy - .1)) / .2))
                g.rotation_euler = (slope.y, -slope.x, 0)
                self.tl.append((g, n, g.location.copy(), Vector(g.rotation_euler), j)); n += 1
        # levelling clips and wedges
        red, cl = mat('wedge', '#d9331f', .4), mat('clip', '#e9ece8', .4)
        self.clips = []
        for g, i, p, _, j in self.tl:
            for dx in (-.2, .2):
                x, y = p.x + dx, p.y - TL / 4 - GAP / 2
                if j > 2 or not LX + .05 < x < RX - .05: continue
                c = empty('cl', None, (x, y, z(x, y) + TT))
                slab('c', (-.011, -.0009, 0), (.011, .0009, .026), cl, .0004, c); slab('c', (-.011, -.004, .022), (.011, .004, .027), cl, .0006, c)
                w = prism('w', [(-.020, .001), (.030, .001), (.030, .017), (-.020, .005)], -.006, .006, red, c, .0008, 2)
                self.clips.append((c, i))
        gm = speckled('groutm', '#4d4943', '#45413c', '#57524b', 40, .9, 0, .5, .001)
        self.gm, self.gk = coating('groutk', 0, LX, RX, gm, None, 6, wet=3)
        self.grout, x, y = field('grout', (121, 161), LX, RX - .006, FY + .06, BY - .002, self.gm); lift(self.grout, x, y, fall(x, y) + .005 + TT - .0012)
        hz = mat('hazeb', '#a99f90', .85)
        self.hm, self.hk = coating('hazek', 0, LX, RX, bumpy(hz, 50, .6, .001), 5.5, 6)
        self.haze_, x, y = field('hz', (420, 420), LX, RX - .006, FY + .06, BY - .002, self.hm); lift(self.haze_, x, y, fall(x, y) + .005 + TT + .0012)
        # chrome grate
        c = mat('chrome', '#d8dde2', .10, 1)
        self.grate = empty('grate', None, (DR.x, DR.y, .0655))
        e = .053
        for lo, hi in (((-e, -e, 0), (e, -e + .008, .010)), ((-e, e - .008, 0), (e, e, .010)), ((-e, -e, 0), (-e + .008, e, .010)), ((e - .008, -e, 0), (e, e, .010))): slab('gr', lo, hi, c, .001, self.grate)
        for i in range(9): slab('gb', (-e + .008, -.040 + i * .010 - .0028, .003), (e - .008, -.040 + i * .010 + .0028, .0092), c, .0008, self.grate)

    def tools(self):
        h = self.woodh
        self.broom = asset('plastic_broom', (0, 0, -20), 0, 1)
        self.trowel = asset('trowel_01', (0, 0, -20), 0, 1)
        b = self.brush = empty('brush')
        slab('head', (-.085, -.022, .058), (.085, .022, .095), h, .006, b)
        r = random.Random(3); br = mat('bristle', '#2b2622', .7)
        proto = sweep('bs', [(0, 0, 0), (.001, .003, .030), (0, 0, .060)], .0008, br, sides=4); proto.location = (0, 0, -20)
        for i in range(520): copy(proto, (r.uniform(-.080, .080), r.uniform(-.019, .019), 0), (r.gauss(0, .10), r.gauss(0, .10), r.random() * 6), b)
        sweep('bh', arc([(0, 0, .09), (0, .05, .16), (0, .52, .62)], .05), .013, h, sides=16, parent=b)
        a = self.rule = empty('rule')
        alu = mat('alu', '#c9ccce', .25, .95)
        slab('ru', (-.75, -.020, 0), (.75, .020, .085), alu, .004, a)
        for x in (-.55, .55):
            for i in range(5): slab('rg', (x - .10, -.0215, .015 + i * .013), (x + .10, .0215, .019 + i * .013), self.rubber, .001, a)
        r2 = random.Random(8)
        for i in range(46):
            ball('lump', r2.uniform(.007, .020), (r2.uniform(-.72, .72), -.026 - r2.random() * .012, .006), self.mortar, a, (1.6, .9, .8), 10)
        c = self.combt = empty('combt')
        n = 24
        prof = []
        for i in range(n):
            x = -.14 + i * .28 / n; w = .28 / n
            prof += [(x, .008), (x + w * .5, .008), (x + w * .5, 0), (x + w, 0)]
        prof += [(.14, .115), (-.14, .115)]
        o = prism('plate', prof, -.0007, .0007, self.steel, c, .0002, 1)
        sweep('ch', arc([(-.05, 0, .10), (-.05, .035, .125), (.05, .035, .125), (.05, 0, .10)], .02), .005, self.steel, sides=10, parent=c); q = lathe('grip', [(.001, -.062), (.014, -.062), (.017, -.03), (.016, .02), (.017, .058), (.001, .062)], h, c, 24); q.rotation_euler, q.location = (0, math.pi / 2, 0), (0, .037, .128)
        m = self.mallet = empty('mallet')
        q = lathe('mh', [(.001, -.050), (.030, -.050), (.034, -.044), (.034, .044), (.030, .050), (.001, .050)], bumpy(mat('rub', '#1d1e20', .75), 60, .4), m, 36)
        sweep('mhd', [(0, 0, 0), (0, -.30, .035)], .0125, h, sides=16, parent=m)
        f = self.float_ = empty('float')
        slab('pad', (-.13, -.05, 0), (.13, .05, .014), mat('pad', '#2f7d4d', .8), .003, f); slab('bk', (-.128, -.048, .014), (.128, .048, .022), mat('padb', '#e4e4df', .4), .003, f)
        sweep('fh', arc([(-.05, 0, .02), (-.05, 0, .06), (.05, 0, .06), (.05, 0, .02)], .02), .010, mat('padb', ''), sides=14, parent=f)
        sp = bumpy(mat('sponge', '#e7b93c', .95), 90, 1.0, .010)
        self.sponge = slab('sp', (-.075, -.05, 0), (.075, .05, .045), sp, .012)
        self.props = [self.broom, self.trowel, self.brush, self.rule, self.combt, self.mallet, self.float_, self.sponge]

    def stack(self):
        """The floor cut out as a block, its layers apart, far from the room."""
        g = self.block = empty('block', None, (20, 0, 0))
        r = random.Random(12)
        S = .50
        self.lay = []
        def layer(z0): e = empty('layer', g, (0, 0, z0)); self.lay.append((e, z0)); return e
        a = layer(0)
        slab('c', (-S, -S, -.13), (S, S, 0), bumpy(boxmap('cutconc', 'gravel_concrete_03', .55, 2.1, .4), 60, .8, .006), .004, a)
        bar = sweep('rb', [(-S - .03, 0, 0), (S + .03, 0, 0)], .006, mat('reb', '#6b4630', .6, .5), True, 10, parent=a); bar.location = (0, -.42, -.095)
        for i in range(1, 7): copy(bar, (0, -.42 + i * .14, -.095), (0, 0, 0), a)
        for i in range(7): copy(bar, (-.42 + i * .14, 0, -.083), (0, 0, math.pi / 2), a)
        b = layer(.001)
        slab('w', (-S, -S, 0), (S, S, .005), bumpy(mat('membr', '#2f6672', .42), 60, .5, .002), .002, b)
        c = layer(.007)
        slab('s', (-S, -S, 0), (S, S, .055), bumpy(speckled('scrb', '#a39c91', '#8a847a', '#bab4a9', 14, .92, 0, .8, .004), 120, .9, .003), .003, c)
        d = layer(.063)
        n = 700
        v, f = [], []
        for i in range(n + 1):
            y = -S + 2 * S * i / n; z = .0015 + .0065 * max(0, min(1, .5 + 1.2 * math.sin(y * 2 * math.pi / .0125)))
            for j in range(41):
                x = -S + 2 * S * j / 40; v.append((x, y, z + .0006 * noise.noise(Vector((x * 30, y * 30, 0)))))
        for i in range(n):
            for j in range(40): q = i * 41 + j; f.append((q, q + 1, q + 42, q + 41))
        mesh('ridges', v, f, bumpy(mat('gluem', ''), 90, .5, .0012), d); slab('gl', (-S, -S, -.0005), (S, S, .0022), mat('gluem', ''), .0005, d)
        e = layer(.072)
        for y0, y1, cuts in ((-S, -.168, (-S, .1, S)), (-.165, .165, (-S, -.2, S)), (.168, S, (-S, .1, S))):
            for x0, x1 in zip(cuts, cuts[1:]): slab('t', (x0 + .0015, y0, 0), (x1 - .0015, y1, .011), self.tilem, .001, e)
        slab('g', (-S + .001, -S + .001, 0), (S - .001, S - .001, .0098), bpy.data.materials['groutm'], .0005, e)
        self.stage = slab('stage', (-8, -6, -.55), (8, 8, -.45), mat('stage', '#c9b69c', .8), .01, g)
        slab('stageb', (-9, 4, -.55), (9, 4.1, 7), mat('stageb', '#cdbca4', .85), .01, g)
        light('sk', 'AREA', (18.2, -2.4, 3.0), (20, 0, .2), 190, .9, '#ffedd6'); light('sr', 'AREA', (22.6, 1.4, 1.8), (20, 0, .2), 55, .8, '#dfe9ff')

    def dressing(self):
        """What stands on it when it is done."""
        g = self.done = empty('done')
        glaze = mat('glaze', '#2f5a4c', .20, coat=.5)
        n, l = glaze.node_tree.nodes, glaze.node_tree.links
        t, rp = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB'); t.inputs['Scale'].default_value = 7
        rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = .38, srgb('#2c4a41'), .64, srgb('#587668')
        l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], t.inputs['Vector']); l.new(t.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], n['Principled BSDF'].inputs['Base Color'])
        q = M_.fingers(LX, RX, .07, 2.5, BY - .001, glaze); q.parent = g
        q = M_.fingers(0, BY - FY, .07, 2.5, 0, glaze); q.parent, q.location, q.rotation_euler = g, (LX + .001, FY, 0), (0, 0, math.pi / 2)
        slab('wj', (LX, BY - .004, .06), (RX, BY - .0005, 2.52), mat('wjm', '#a9a698', .9), .0003, g); slab('wj', (LX + .0005, FY, .06), (LX + .004, BY, 2.52), mat('wjm', ''), .0003, g)
        c = mat('chrome', '#d8dde2', .10, 1)
        # rain shower on the left wall
        sweep('arm', arc([(LX + .01, -.95, 2.06), (LX + .40, -.95, 2.06), (LX + .40, -.95, 2.0)], .05), .011, c, sides=16, parent=g); q = lathe('rain', [(.001, 0), (.12, 0), (.125, .004), (.125, .010), (.02, .018), (.001, .02)], c, g, 48); q.location = (LX + .40, -.95, 1.98)
        sweep('bar', [(LX + .035, -.95, .95), (LX + .035, -.95, 2.06)], .010, c, sides=16, parent=g)
        q = slab('mix', (LX + .01, -1.07, 1.02), (LX + .06, -.83, 1.07), c, .010, g)
        for y in (-1.05, -.85): q = lathe('knob', [(.001, 0), (.024, 0), (.026, .004), (.026, .040), (.001, .042)], c, g, 32); q.rotation_euler, q.location = (0, math.pi / 2, 0), (LX + .055, y, 1.045)
        # niche of timber: stool, towel, plant
        q = asset('pachira_aquatica_01', (.98, -.34, .09), .75, .62, '_b', 0); q.parent = g
        s = empty('stool', g, (.46, -.34, float(fall(.46, -.34)) + .015)); tk = pbr('teak', 'walnut_veneer', .6, value=1.4)
        for i in range(6): slab('sl', (-.20 + i * .067, -.15, .40), (-.20 + i * .067 + .060, .15, .422), tk, .003, s)
        for x in (-.17, .17):
            for y in (-.12, .12): slab('lg', (x - .017, y - .017, 0), (x + .017, y + .017, .40), tk, .003, s)
            slab('rl', (x - .010, -.12, .12), (x + .010, .12, .15), tk, .003, s)
        tw = pbr('towel', 'poly_wool_herringbone', .5, tint='#f1ece2', value=1.7)
        for i in range(3): cushion((.34, .24, .05), (0, 0, .449 + i * .050), tw, s, .006, .022)

    # ---------- state ----------
    def state(self, crumbs=0, pipes=1, cove=0, c1=0, c2=0, water=None, screed=0, glue=0, tiles=0, clips=0, grout=0, haze=0, grate=0, done=0):
        for o in self.props: o.location = (0, 0, -20)
        show([o for o, *_ in self.crumbs], crumbs > 0)
        show(self.pvc + self.ppr + tree(self.trap), pipes > 0)
        for o, k in self.fil: k.default_value = cove; o.hide_render = cove <= 0
        for (obs, k), v in zip(self.coat, (c1, c2)): k.default_value = v; show(obs, v > 0)
        show([self.pool] + self.dam, water is not None); show([self.tapehose, self.flow], False)
        self.scr.hide_render, self.comb.hide_render = screed <= 0, glue <= 0
        for g, i, p, rot, j in self.tl: show(tree(g), tiles > i); g.location, g.rotation_euler = p, rot
        for c, i in self.clips: show(tree(c), clips and tiles > i)
        self.gk.default_value = grout; self.grout.hide_render = grout <= 0
        self.hk.default_value = haze; self.haze_.hide_render = haze <= 0
        show(self.pvc + self.ppr, pipes > 0 and not done); show(tree(self.grate), grate > 0); show(tree(self.done), done > 0)
        show(self.walls, True)
        if screed >= 1: self.lay_screed(9)

    def lay_screed(self, front, u=0):
        """front: how far the bed has come from the back wall, metres."""
        t = front - (-self.sy) + self.sn * .10
        h = smooth(t / .16)
        loose = np.exp(-((t - .02) / .12) ** 2)
        hole = np.hypot(self.sx - DR.x, self.sy - DR.y) < .055
        z = self.fz_at() * (1 - h) + (self.top + self.sn2 * .0006) * h + loose * (self.sn * .030 + self.sn2 * .014 + .012)
        z = np.where(h < .02, -.03, z); z = np.where(hole, .0, z)
        lift(self.scr, self.sx, self.sy, z)

    def fz_at(self):
        return np.full(len(self.sx), -.006)

    look = Build.look; hand = Build.hand

    def stream(self, a, b, u, r0=.010):
        """A falling thread of water between two points."""
        nz, na = self.flow['nz'], self.flow['na']; co = []
        for i in range(nz):
            t = i / (nz - 1); p = Vector(a).lerp(Vector(b), t); p.z = a[2] + (b[2] - a[2]) * t * t * .6 + (b[2] - a[2]) * t * .4
            for j in range(na):
                q = 2 * math.pi * j / na; n = noise.noise(Vector((math.cos(q) * .8, math.sin(q) * .8, t * 9 - u * 16)))
                w = r0 * (1 - .35 * t) * (1 + .45 * n * t)
                co += [p.x + math.cos(q) * w, p.y + math.sin(q) * w, p.z]
        self.flow.data.vertices.foreach_set('co', co); self.flow.data.update(); self.flow.hide_render = False

    def at(self, one, u):
        k = inout(u / SECS[one]); mix = lambda a, b, q=k: Vector(a).lerp(Vector(b), q)
        h = self.hand(u, .006)
        if one in ('hook', 'end'):
            self.state()
            if one == 'hook': o = 1 - inout((u - 1.7) / 1.3)
            else: o = inout((u - 1.9) / 1.4)
            for i, (e, z) in enumerate(self.lay): e.location.z = z + [0, .16, .30, .50, .66][i] * o + .006 * math.sin(u * 2 + i) * o
            self.block.rotation_euler.z = .45 + .22 * u / SECS[one] if one == 'hook' else .62 + .16 * u / SECS[one]
            if one == 'hook': self.look(mix((20, -2.65, 1.30), (20, -2.35, 1.05)), mix((20, 0, .28), (20, 0, .02)), 34, (20, -.45, .2), 9)
            elif u < 1.9:
                self.state(screed=1, tiles=99, grout=1, grate=1, done=1)
                self.look(mix((1.05, -3.1, 1.50), (.85, -2.9, 1.38), u / 1.9) + h, (.02, -.55, .50), 25, (-.2, -.7, .4), 8)
            else: self.look(mix((20, -2.45, 1.10), (20, -2.8, 1.35)), mix((20, 0, .10), (20, 0, .28)), 34, (20, -.45, .3), 9)
        elif one == 'clean':
            self.state(crumbs=1, pipes=0)
            fx = -.95 + 1.9 * inout((u - .15) / 3.0) + .10 * math.sin(u * 6)
            for o, x, y, q in self.crumbs:
                a = fx + .06 + .10 * q; near = -1.5 < y < -.35
                o.location = (max(x, a) if near else x, y, .002 + (.03 * abs(math.sin(u * 19 + q * 9)) * max(0, 1 - abs(max(x, a) - a) * 30) if near and x < a else 0))
            big_ = self.broom; big_.location = (fx, -.92, .0); big_.rotation_euler = (0, -.32, math.pi / 2)
            self.look(mix((.95, -2.15, .85), (1.15, -2.0, .75)) + h, mix((-.35, -.75, .06), (.05, -.80, .05)), 29, (fx, -.92, .05), 4)
        elif one == 'pipes':
            self.state(pipes=1)
            n = len(self.pvc)
            for i, o in enumerate(self.pvc): o.hide_render = u < .15 + 1.7 * i / n
            show(tree(self.trap), u > .1)
            for i, o in enumerate(self.ppr): o.hide_render = u < 1.9 + 1.0 * i / len(self.ppr)
            self.look(mix((.75, -1.95, .70), (.42, -1.62, .42)) + h, mix((-.20, -.50, .06), (-.05, -.62, .04)), 30, mix((DR.x, DR.y, .05), (DR.x, DR.y, .05)), 4.5)
        elif one == 'cove':
            q = .20 + .48 * min(1, u / 3.5)   # from beside the corner to well short of the open edge
            self.state(cove=q)
            x = LX + (1.4 * q - .2) * (RX - LX)
            self.trowel.location = (x + .06, BY - .055, .065); self.trowel.rotation_euler = (.75, .15 + .06 * math.sin(u * 8), 1.45)
            self.look(Vector((x + .40, -.62, .32)) + h * .5, (x - .02, -.05, .055), 33, (x + .02, -.05, .05), 3.2)
        elif one == 'coat':
            a, b = inout(u / 2.2), inout((u - 2.4) / 2.2)
            self.state(cove=1, c1=max(.01, a), c2=b)
            if u < 2.35: x, y, z = -.15 + .52 * math.sin(u * 5.5), BY + (1.4 * a - .2) * (FY - BY), math.pi / 2
            else: x, y, z = LX + (1.4 * b - .2) * (RX - LX), -.95 + .52 * math.sin(u * 5.5), 0
            y = min(-.06, max(FY + .2, y)); x = max(LX + .1, min(RX - .1, x))
            self.brush.location = (x, y, .004); self.brush.rotation_euler = (-.12, .10 * math.cos(u * 5.5), z + .2)
            self.look(mix((.85, -2.35, 1.05), (.65, -2.10, .82)) + h, mix((-.25, -.62, .04), (-.28, -.62, .05)), 28, (x, y, .02), 5)
        elif one == 'water':
            lv = .052 * inout(u / 3.0)
            self.state(cove=1, c1=1, c2=1, water=lv)
            fx, fy = .62, -1.45
            d = np.hypot(self.px - fx, self.py - fy); on = 1 - inout((u - 2.9) / .3)
            z = lv + .0035 * np.sin(d * 70 - u * 20) * np.exp(-d * 3.2) * on + .0012 * np.sin(self.px * 17 + u * 3) * np.sin(self.py * 21 - u * 2.4) * (.3 + on)
            lift(self.pool, self.px, self.py, z)
            if on > .05: self.tapehose.hide_render = False; self.stream((.62, -1.45, .22), (fx, fy, lv), u, .010 * on)
            self.look(mix((1.0, -2.25, .82), (.78, -2.05, .62)) + h, mix((-.10, -.82, .02), (-.22, -.70, .02)), 29, mix((.3, -1.2, .05), (-.1, -.8, .05)), 5)
        elif one == 'screed':
            q = min(1, u / 3.9)
            self.state(cove=1, c1=1, c2=1, screed=.5)
            fr = .05 + 1.75 * q; self.lay_screed(fr)
            y = -fr + .14
            self.rule.location = (.02 + .05 * math.sin(u * 9), y, float(fall(.0, y)) + .001); self.rule.rotation_euler = (0, .010 * math.sin(u * 4.5), .05 * math.sin(u * 4.5))
            self.look(mix((.98, -2.55, .92), (.85, -2.75, 1.02)) + h, mix((-.18, -.60, .05), (-.15, -1.05, .05)), 28, (-.1, y, .08), 5)
        elif one == 'glue':
            q = min(1, u / 3.6); self.state(screed=1, glue=1)
            x = self.gx0 + .08 + (self.gx1 - self.gx0 - .10) * q
            behind = smooth((x - self.cx) / .010)
            wave = np.clip(.5 + 1.25 * np.sin((self.cy + .010 * np.sin(self.cx * 5)) * 2 * np.pi / .0175), 0, 1)
            ridge = .0018 + .0095 * wave + self.cn2 * .0008
            edge = np.clip(np.minimum((self.cy - self.gy0) / .02, 1) + self.cn * .5, 0, 1)
            smear = np.clip((.050 + self.cn * .06 - np.maximum(self.cx - x, 0)) / .03, 0, 1) * .013 + self.cn2 * .0025
            lane = (self.cy > -.40) & (self.cy < -.12)
            inlane = np.where(lane, 1, 0)
            blade = np.exp(-((self.cx - x - .012) / .014) ** 2) * .012 * inlane
            flat = np.clip(.006 + self.cn * .006 + self.cn2 * .003, .001, .02) * np.clip((x + .34 + self.cn * .2 - self.cx) / .04, 0, 1)
            done_ = np.where(self.cy >= -.12, 1, np.where(lane, behind, 0))
            zz = np.where(done_ > 0, ridge * done_ + flat * (1 - done_), flat) + blade
            lift(self.comb, self.cx, self.cy, fall(self.cx, self.cy) + .0005 + np.where(zz * edge < .0012, -.004, zz * edge))
            self.combt.location = (x, -.26, float(fall(x, -.26)) + .002); self.combt.rotation_euler = (.55, 0, math.pi / 2)
            self.look(Vector((x + .16, -.70, .33)) + h * .4, (x - .10, -.24, .065), 34, (x - .03, -.28, .075), 3.4)
        elif one == 'tile':
            t = u / .62; n0 = 4
            self.state(screed=1, tiles=99, clips=1)
            for g, i, p, rot, j in self.tl:
                a = t - (i - n0)
                vis = a > 0; show(tree(g), vis)
                if vis:
                    e = ease(a / .8); g.location = p + Vector((0, -.05 * (1 - e), .24 * (1 - e) + (.0015 * abs(math.sin(a * 22)) * math.exp(-(a - .8) * 5) if a > .8 else 0))); g.rotation_euler = Vector((rot.x + .35 * (1 - e), rot.y, 0))
            for c, i in self.clips: show(tree(c), t - (i - n0) > 1.3)
            i = int(t) - 1 + n0
            q = [x for x in self.tl if x[1] == min(max(i, 0), len(self.tl) - 1)][0]
            p = q[2]; s = abs(math.sin(u * 10.1))
            self.mallet.location = (p.x + .05, p.y, p.z + TT + .036 + .10 * s); self.mallet.rotation_euler = (-.30 * s, 0, .35)
            self.adhesive_all(t, n0)
            self.look(mix((.62, -1.55, .78), (.70, -1.80, .82)) + h, mix((-.22, -.26, .06), (-.10, -.42, .06)), 29, mix((.0, -.45, .07), (.0, -.7, .07)), 5)
        elif one == 'grout':
            a, b = min(1, u / 2.0), inout((u - 2.2) / 1.7)
            self.state(screed=1, tiles=99, grout=max(.01, a), haze=max(.01, a), grate=1)
            wipe = LX + (1.4 * b - .2) * (RX - LX)
            if u < 2.15:
                x = LX + (1.4 * a - .2) * (RX - LX); y = -.72 + .30 * math.sin(u * 7)
                self.float_.location = (x, y, float(fall(x, y)) + .020); self.float_.rotation_euler = (.0, -.22, .75)
            else:
                y = -.72 + .30 * math.sin(u * 8); self.sponge.location = (wipe + .02, y, float(fall(wipe, y)) + .0165 + .0225); self.sponge.rotation_euler = (0, 0, .4 + .2 * math.sin(u * 8))
            # the sponge takes the haze off from the same side
            x, y = self.hz_xy(); lift(self.haze_, x, y, np.where(x < wipe + rough_edge(y, u), -.2, fall(x, y) + .005 + TT + .0012))
            self.look(mix((.60, -1.62, .62), (.50, -1.55, .52)) + h, mix((-.18, -.74, .06), (-.06, -.78, .06)), 30, mix((-.2, -.7, .07), (.0, -.75, .07)), 4.5)
        elif one == 'drain':
            self.state(screed=1, tiles=99, grout=1, grate=1)
            self.grate.location.z = .0655 + .12 * (1 - ease(u / .6))
            self.rivulet(u)
            self.look(mix((.58, -1.62, .42), (.44, -1.48, .33)) + h * .6, mix((.06, -.86, .07), (.09, -.92, .07)), 33, (DR.x, DR.y - .02, .075), 3.6)

    def adhesive_all(self, t, n0):
        """Combed bed showing ahead of the next tile."""
        self.comb.hide_render = False
        wave = np.clip(.5 + 1.25 * np.sin(self.cy * 2 * np.pi / .0117), 0, 1)
        z = np.where(self.cn * .1 + self.cy > self.gy0 + .03, .001 + .0045 * wave + self.cn2 * .0006, -.004)
        lift(self.comb, self.cx, self.cy, fall(self.cx, self.cy) + np.minimum(z, .0048))

    def hz_xy(self):
        if not hasattr(self, '_hz'):
            c = np.empty(len(self.haze_.data.vertices) * 3); self.haze_.data.vertices.foreach_get('co', c); self._hz = (c[0::3].copy(), c[1::3].copy())
        return self._hz

    def rivulet(self, u):
        """Water poured on the tiles finds the drain."""
        if not hasattr(self, 'riv'):
            self.riv, self.rx, self.ry = field('riv', (300, 300), -.75, .50, -1.30, -.12, thin('film', '#dcebf0', .06))
            self.rn = rough_(self.rx, self.ry, 5, 44, 4)
        self.riv.hide_render = False
        next(n for n in self.riv.data.materials[0].node_tree.nodes if n.type == 'LAYER_WEIGHT').inputs[0].default_value = .18
        s = np.array([-.62, -.22]); e = np.array([DR.x, DR.y]); d = e - s; L = np.hypot(*d); d = d / L
        along = (self.rx - s[0]) * d[0] + (self.ry - s[1]) * d[1]; across = -(self.rx - s[0]) * d[1] + (self.ry - s[1]) * d[0] + .05 * np.sin(along * 9) + self.rn * .05
        head = -.05 + 1.15 * inout((u - .5) / 1.6)
        w = .050 + .020 * np.sin(along * 14 - u * 5)
        body = np.clip(1 - (np.abs(across) / w) ** 2, 0, 1) * smooth((head - along) / .05) * smooth((along + .02) / .05)
        pit = np.hypot(self.rx - DR.x, self.ry - DR.y)
        body *= smooth((pit - .035) / .03) * smooth((L + .01 - along) / .04)
        z = fall(self.rx, self.ry) + .005 + TT + np.where(body > .03, .0004 + .0032 * body ** .5 + .0007 * np.sin(along * 90 - u * 38) * body, -.006)
        lift(self.riv, self.rx, self.ry, z)


def rough_edge(y, u):
    return .025 * np.sin(y * 31) + .012 * np.sin(y * 83 + 2)


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    s = Layers()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                if hasattr(s, 'riv'): s.riv.hide_render = True
                s.at(one, f / FPS)
                render(p)
