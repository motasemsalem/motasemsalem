"""«ضغط / ثابت»: the logo's house on a red set. Macro cuts, a fast pull back, ONE HOUSE, then a concrete block that breaks on the roof.

    python3 scripts/film/trend.py <out dir> <pct> <samples> [step | f=1,2]     frames already there are skipped
Everything is keyed first, so Cycles can blur the fast moves. Beats fall every half second (120 bpm).
"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
import room as R
from build import *
from door import timber
from water import sweep, turned, clear_glass
import bmesh
from mathutils import Euler, Matrix, Quaternion

LENGTH = 8.5
CUTS = (0, .75, 1.25)                   # where a new camera set-up begins
BOOM, ONE, HOUSE, DROP, HIT, BREAK, WORD = 1.75, 2.0, 2.5, 4.05, 4.5, 5.5, 6.5
RED = '#e0000e'
TYPE = json.load(open(f'{ROOT}/scripts/film/type.json'))
RIDGE = Vector((-.20, .55, 1.70))       # what the block lands on
BLOCK = Vector((2.10, .80, 1.10))       # its size
BIG = dict(x0=-.92, x1=.52, y0=0, y1=1.35, w=.94, rise=.72); SMALL = dict(x0=-.02, x1=.94, y0=-.52, y1=.75, w=.70, rise=.48)      # the two gables
SUB = 2                                 # keys per frame


def back(x, s=1.9):
    x = min(max(x, 0), 1) - 1; return x * x * ((s + 1) * x + s) + 1


def prism(name, tri, y0, y1, m, parent=None, bevel=.004):
    """A flat outline in x,z pushed along y."""
    n = len(tri); v = [(x, y0, z) for x, z in tri] + [(x, y1, z) for x, z in tri]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]
    ob = mesh(name, v, f, m, parent, smooth=False)
    if bevel: b = ob.modifiers.new('b', 'BEVEL'); b.width, b.segments, b.limit_method = bevel, 2, 'ANGLE'
    return ob


def letters(word, height, depth, m, side, bevel=.012):
    """One extruded object per shape; origin at the word's foot."""
    obs = []
    for g in TYPE[word]['shapes']:
        cu = bpy.data.curves.new(word, 'CURVE'); cu.dimensions, cu.fill_mode = '2D', 'BOTH'; cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = depth / 2, bevel, 2, -bevel
        xs = [x for p in g for x, _ in p['out']]; cx = (min(xs) + max(xs)) / 2
        for p in g:
            for r in [p['out']] + p['in']:
                s = cu.splines.new('POLY'); s.points.add(len(r) - 1); s.use_cyclic_u = True
                for q, (x, z) in zip(s.points, r): q.co = ((x - cx) * height, z * height, 0, 1)
        cu.materials.append(m)
        o = bpy.data.objects.new(word, cu); bpy.context.scene.collection.objects.link(o); o.rotation_euler.x = math.pi / 2; o['x'] = cx * height; obs.append(o)
    return obs


class Trend:
    def __init__(self, out):
        self.out = out; w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value, w.inputs[1].default_value = srgb('#4a2a28'), .35
        self.mats(); self.set_(); self.house(); self.type_(); self.block(); self.lights()
        self.cam = camera((0, -8, 1.5), (0, 0, 1.4), 50); self.cam.data.dof.use_dof = True; self.cam.data.clip_start = .01

    def mats(self):
        self.red = self.setmat(); self.white = bumpy(mat('wall', '#f1ece2', .75), 90, .35, .0025); self.trim = mat('trim', '#fbf9f4', .4)
        self.navy = bumpy(mat('tile', '#0a2347', .34, coat=.35), 160, .22, .0012); self.navy2 = bumpy(mat('tile2', '#0e2b55', .40, coat=.25), 160, .22, .0012); self.dark = mat('dark', '#0b1524', .5, .3)
        self.brass = bumpy(mat('brass', '#d9a94c', .22, 1), 300, .06, .0003); self.stone = pbr('plinth', 'concrete_wall_008', .9, value=.75, sat=.3)
        self.wood = timber('leaf', .75, 1.05, .35, .4, folder='walnut_veneer', scale=.5)
        self.lit = mat('lit', '#ffa53a', .6, emit=1); self.glass = mat('pane', '#ffd9a0', .06, coat=1); q = self.glass.node_tree.nodes['Principled BSDF'].inputs; q['Alpha'].default_value = .22
        self.lamp = mat('lampg', '#ffd08a', .4, emit=1)
        self.ivory = bumpy(mat('letters', '#f6f0e4', .5), 220, .12, .0008)

    def setmat(self):
        """Red to the eye, much greyer to bounced light, so the white house does not turn pink."""
        m = mat('set', RED, .5); n, l = m.node_tree.nodes, m.node_tree.links; lp, mx = n.new('ShaderNodeLightPath'), n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value, mx.inputs[7].default_value = srgb('#4a1a18'), srgb(RED)
        mt = n.new('ShaderNodeMath'); mt.operation = 'MAXIMUM'; l.new(lp.outputs['Is Camera Ray'], mt.inputs[0]); l.new(lp.outputs['Is Glossy Ray'], mt.inputs[1]); l.new(mt.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], n['Principled BSDF'].inputs['Base Color']); n['Principled BSDF'].inputs['Specular IOR Level'].default_value = .2
        return m

    def set_(self):
        """A seamless red sweep."""
        pr = [(-14, 0), (5.0, 0)] + [(5.0 + 2.5 * math.sin(a), 2.5 - 2.5 * math.cos(a)) for a in np.linspace(.1, math.pi / 2, 14)] + [(7.5, 16)]
        v = [(x, y, z) for y, z in pr for x in (-22, 22)]; mesh('sweep', v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)], self.red, None)

    # ---------- the house: two gables, as in the logo ----------
    def house(self):
        g = self.h = empty('house'); self.tiles = []; self.lit_in = []
        slab('pl', (-1.02, -.10, 0), (.98, 1.42, .07), self.stone, .008, g); slab('pl', (-.10, -.62, 0), (1.04, .6, .07), self.stone, .008, g); slab('st', (-.80, -.34, 0), (-.28, -.09, .035), self.stone, .006, g); slab('st', (-.76, -.24, 0), (-.32, -.09, .068), self.stone, .006, g)
        for B in (BIG, SMALL):
            c = (B['x0'] + B['x1']) / 2; prism('wall', [(B['x0'], .07), (B['x1'], .07), (B['x1'], B['w']), (c, B['w'] + B['rise']), (B['x0'], B['w'])], B['y0'], B['y1'], self.white, g)
            self.roof(B, g)
        # openings: front window with four panes, the little gable window from the logo, the door
        self.window(.46, -.52, .40, .40, .34, g); self.window(.46, -.52, .885, .17, .17, g); self.window(-.20, 0, 1.18, .22, .22, g)
        self.window2(.94, .10, .42, .34, .34, g)
        self.door(g)
        # rain pipe and gutter ends
        sweep('pipe', arc([(-.955, -.035, .86), (-.955, -.035, .10), (-.955, -.10, .075)], .03, 6), .017, self.brass, sides=20, parent=g)
        for z in (.30, .66): turned('clip', [(.017, -.008), (.023, -.008), (.023, .008), (.017, .008)], self.brass, g, seg=28).location = (-.955, -.035, z)

    def roof(self, B, g):
        c, r, half = (B['x0'] + B['x1']) / 2, B['rise'], (B['x1'] - B['x0']) / 2; L = math.hypot(half, r); a = math.atan2(r, half); over, eave = .085, .10; y0, y1 = B['y0'] - over, B['y1'] + over; big = B['w'] > .8
        if not hasattr(self, 'tm'):
            n = 8; W, D, T = .078, .125, .011; v, f = [], []       # one tile: flat, its foot rounded; x runs down the slope
            pr = [(0, -W / 2 + .001), (D - .030, -W / 2 + .001)] + [(D - .030 + .030 * math.sin(t), -(W / 2 - .001) * math.cos(t)) for t in np.linspace(.15, math.pi - .15, n)] + [(D - .030, W / 2 - .001), (0, W / 2 - .001)]
            k = len(pr); v = [(x, y, 0) for x, y in pr] + [(x, y, T) for x, y in pr]; f = [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]
            self.tm = []
            for m in (self.navy, self.navy2):
                me = bpy.data.meshes.new('tile'); me.from_pydata(v, [], f); me.materials.append(m); self.tm.append(me)
        for s in (-1, 1):
            e = empty('slope', g, (c, 0, B['w'] + r + .012)); e.rotation_euler = Euler((0, a, 0) if s > 0 else (0, a, math.pi)); dn = L + eave      # local x: down the slope
            p0, p1 = (y0, y1) if s > 0 else (-y1, -y0)
            slab('deck', (0, p0, -.030), (dn, p1, 0), self.dark, .002, e)
            for yy in (p0, p1): slab('verge', (-.004, yy - .012, -.050), (dn + .006, yy + .012, .024), self.trim, .003, e)
            slab('fascia', (dn - .004, p0, -.05), (dn + .012, p1, .006), self.trim, .003, e)
            rows, cols = int(round((dn - .03) / .088)), int(round((p1 - p0 - .03) / .079))
            for i in range(rows):
                for j in range(cols + (i % 2)):
                    y = p0 + .015 + (j + (.5 if i % 2 == 0 else 0)) * (p1 - p0 - .03) / cols
                    y = min(max(y, p0 + .04), p1 - .04); o = bpy.data.objects.new('t', self.tm[rnd.random() < .3]); bpy.context.scene.collection.objects.link(o); o.parent = e
                    o.location = (.002 + i * .088, y, .0125 + rnd.random() * .0012); o.rotation_euler = (0, -.088 - .006 * rnd.random(), rnd.uniform(-.012, .012))
                    if not big and s > 0 or big and s < 0: self.tiles.append((o, i, j, o.location.copy(), o.rotation_euler.copy(), big))
        for yy in (y0, y1): k = empty('apex', g, (c, yy, B['w'] + r - .012)); k.rotation_euler.y = math.pi / 4; slab('ax', (-.042, -.0135, -.042), (.042, .0135, .042), self.trim, .003, k)
        n = int((y1 - y0) / .13); q = (y1 - y0) / n
        for i in range(n): u = turned('cap', [(.0001, 0), (.046, 0), (.050, .004), (.044, q + .012), (.036, q + .012)], self.navy, g, seg=24); u.rotation_euler.x = -math.pi / 2; u.location = (c, y0 + i * q, B['w'] + r + .002)

    def frame_(self, e, w, h):
        """A window facing -y: reveal, light behind, four panes."""
        t = .026; slab('lit', (-w / 2, .030, -h / 2), (w / 2, .034, h / 2), self.lit, 0, e); slab('gl', (-w / 2, -.002, -h / 2), (w / 2, .001, h / 2), self.glass, 0, e)
        for lo, hi in (((-w / 2 - t, -.024, h / 2), (w / 2 + t, .03, h / 2 + t)), ((-w / 2 - t, -.024, -h / 2 - t), (w / 2 + t, .03, -h / 2)), ((-w / 2 - t, -.024, -h / 2), (-w / 2, .03, h / 2)), ((w / 2, -.024, -h / 2), (w / 2 + t, .03, h / 2)), ((-.008, -.016, -h / 2), (.008, .02, h / 2)), ((-w / 2, -.016, -.008), (w / 2, .02, .008))): slab('fr', lo, hi, self.trim if 0 else self.dark, .003, e)
        slab('sill', (-w / 2 - t - .02, -.055, -h / 2 - t - .022), (w / 2 + t + .02, .02, -h / 2 - t), self.stone, .004, e)

    def window(self, x, y, z, w, h, g): self.frame_(empty('win', g, (x, y - .002 - .03, z)), w, h)

    def window2(self, x, y, z, w, h, g): e = empty('win', g, (x + .012, y, z)); e.rotation_euler.z = math.pi / 2; self.frame_(e, w, h)

    def door(self, g):
        e = empty('door', g, (-.54, -.03, .07)); w, h = .32, .66
        slab('leaf', (-w / 2, 0, 0), (w / 2, .02, h), self.wood, .003, e)
        for a, b in ((-.13, -.02), (.02, .13)):
            for c, d in ((.05, .24), (.29, .61)): slab('pn', (a, -.006, c), (b, .004, d), self.wood, .005, e)
        for lo, hi in (((-w / 2 - .035, -.012, 0), (-w / 2, .03, h + .035)), ((w / 2, -.012, 0), (w / 2 + .035, .03, h + .035)), ((-w / 2, -.012, h), (w / 2, .03, h + .035))): slab('df', lo, hi, self.dark, .003, e)
        slab('rose', (.108, -.010, .27), (.134, -.004, .37), self.brass, .003, e); sweep('lev', arc([(.121, -.006, .335), (.121, -.034, .335), (.050, -.034, .333)], .012, 6), .0052, self.brass, sides=24, parent=e)
        q = turned('kh', [(.0001, 0), (.0075, 0), (.0066, .003), (.0001, .0036)], self.brass, e, seg=32); q.rotation_euler.x, q.location = math.pi / 2, (.121, -.010, .292); slab('ks', (.1200, -.0142, .287), (.1220, -.0132, .297), self.dark, 0, e)
        slab('can', (-w / 2 - .09, -.17, h + .085), (w / 2 + .09, .03, h + .105), self.dark, .004, e)
        l = empty('lamp', g, (-.25, -.03, .60)); slab('lb', (-.018, -.006, -.05), (.018, .03, .05), self.brass, .004, l); turned('lg', [(.0001, -.045), (.020, -.045), (.022, .040), (.0001, .040)], self.lamp, l, seg=32).location.y = -.038; turned('lc', [(.0001, .040), (.028, .040), (.024, .052), (.0001, .056)], self.brass, l, seg=32).location.y = -.038
        self.spot = light('lampl', 'POINT', (-.25, -.13, .60), (0, 0, 0), 1, 1, '#ffb866'); self.spot.data.shadow_soft_size = .03

    # ---------- the words ----------
    def type_(self):
        self.w1, self.w2 = letters('ONE', 1.70, .30, self.ivory, None), letters('HOUSE', 1.02, .30, self.ivory, None); self.w3 = letters('ثابت', 1.42, .30, self.ivory, None)

    # ---------- the block ----------
    def block(self):
        B = BLOCK; px = 1600; W, H = px, int(px * B.z / B.x); im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im); k = .70 * H; w = TYPE['ضغط']
        for g in w['shapes']:
            for p in g:
                T = lambda r: [(W / 2 + x * k, H / 2 + k / 2 - z * k) for x, z in r]; d.polygon(T(p['out']), fill=255); [d.polygon(T(h), fill=0) for h in p['in']]
        path = f'{self.out}/mask.png'; im.save(path)
        out = pbr('blockc', 'concrete_wall_008', 1.3, value=.34, sat=.25); n, l = out.node_tree.nodes, out.node_tree.links; b = next(q for q in n if q.type == 'BSDF_PRINCIPLED')
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'CLIP'; uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'word'; l.new(uv.outputs[0], t.inputs[0])
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = srgb('#f6f0e4'); l.new(t.outputs[0], mx.inputs[0]); l.new(b.inputs['Base Color'].links[0].from_socket, mx.inputs[6]); l.new(mx.outputs[2], b.inputs['Base Color'])
        inn = bumpy(pbr('blocki', 'gravel_concrete_03', .8, value=.62, sat=.3), 60, .8, .008)
        rs = np.random.RandomState(4); foot = Vector((RIDGE.x * 0 - .1, 0, -B.z / 2))       # where the ridge meets it, in the block's own space
        pts = []
        for i in range(150):       # finer pieces near the ridge
            p = Vector((rs.uniform(-B.x / 2, B.x / 2), rs.uniform(-B.y / 2, B.y / 2), rs.uniform(-B.z / 2, B.z / 2)))
            if i % 2: q = Vector((foot.x + rs.normal(0, .34), rs.uniform(-B.y / 2, B.y / 2), -B.z / 2 + abs(rs.normal(0, .26)))); p = q if abs(q.x) < B.x / 2 and q.z < B.z / 2 else p
            pts.append(p)
        self.sh = []; self.bk = empty('block')
        for i, p in enumerate(pts):
            bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=B, verts=bm.verts)
            for f in bm.faces: f.material_index = 0
            for q in sorted((q for j, q in enumerate(pts) if j != i), key=lambda q: (q - p).length_squared)[:45]:
                n_ = (q - p).normalized(); m_ = (p + q) / 2
                r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=m_, plane_no=n_, clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]
                if e:
                    nf = bmesh.ops.contextual_create(bm, geom=e)['faces']
                    for f in nf: f.material_index = 1
            if len(bm.verts) < 4: bm.free(); continue
            c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts); ul = bm.loops.layers.uv.new('word')
            for f in bm.faces:
                front = f.material_index == 0 and f.calc_center_median().y < -B.y / 2 + 1e-4
                for lp in f.loops: v = lp.vert.co; lp[ul].uv = (v.x / B.x + .5, v.z / B.z + .5) if front else (-1, -1)
            size = max((v.co - c).length for v in bm.verts); bmesh.ops.translate(bm, vec=-c, verts=bm.verts); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('sh'); bm.to_mesh(me); bm.free(); me.materials.append(out); me.materials.append(inn)
            o = bpy.data.objects.new('sh', me); bpy.context.scene.collection.objects.link(o); self.sh.append(self.fly(o, c, foot, size, rs))
        # grit that comes loose with it
        me = bpy.data.meshes.new('grit'); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
        for v in bm.verts: v.co *= rs.uniform(.7, 1.25)
        bm.to_mesh(me); bm.free(); me.materials.append(inn)
        for i in range(170):
            o = bpy.data.objects.new('grit', me); bpy.context.scene.collection.objects.link(o); s = rs.uniform(.006, .022); o.scale = (s, s * rs.uniform(.6, 1), s)
            self.sh.append(self.fly(o, Vector((rs.uniform(-.7, .7), rs.uniform(-B.y / 2, B.y / 2), -B.z / 2 + rs.uniform(.02, .5))), foot, s, rs, 1.5, True))

    def fly(self, o, c, foot, size, rs, boost=1, grit=False):
        """The whole flight, worked out ahead: thrown away from the ridge, gravity, two bounces on the floor."""
        d = c - foot + Vector((0, 0, .10)); r = d.length; d.normalize(); sp = boost * (5.6 / (1 + 1.1 * r)) * rs.uniform(.75, 1.25)
        v = Vector((d.x * 1.35 * sp + rs.normal(0, .3), d.y * 1.3 * sp + rs.normal(-.25, .6), abs(d.z) * sp * .75 + rs.uniform(.6, 1.8)))
        p = Vector((RIDGE.x + .1, RIDGE.y, RIDGE.z + BLOCK.z / 2)) + c; p0 = p.copy(); ax = Vector(rs.normal(0, 1, 3)).normalized(); w = rs.uniform(1.5, 7) * (1 if size > .15 else 1.8); ang = 0; path = [(p.copy(), 0.)]; dt = 1 / 120
        for _ in range(int(2.6 / dt)):
            v.z -= 9.8 * dt; p = p + v * dt; ang += w * dt; fl = size * .5
            if p.z < fl and v.z < 0: p.z = fl; v.z *= -.28; v.x *= .55; v.y *= .55; w *= .4; v.z = 0 if v.z < .25 else v.z
            # a piece coming down on the roof slides off it
            for x0, x1, ya, yb, wl, ri in ((-.92, .52, -.09, 1.44, .94, .72), (-.02, .94, -.61, .75, .70, .48)):
                cx, hf = (x0 + x1) / 2, (x1 - x0) / 2; h = wl + ri * (1 - abs(p.x - cx) / hf) + .05 + size * .55
                if abs(p.x - cx) < hf + .1 and ya < p.y < yb and p.z < h and p.z > .3: p.z = h; sd = 1 if p.x >= cx else -1; v.x += sd * 9.8 * .5 * dt * 2; v.z = max(v.z, -abs(v.x) * ri / hf)
            path.append((p.copy(), ang))
        return dict(o=o, p0=p0, ax=ax, path=path, grit=grit, jit=Vector(rs.normal(0, 1, 3)), k=rs.uniform(.3, 1))

    def lights(self):
        self.key = light('key', 'AREA', (-4.2, -4.6, 6.2), (0, 0, 1.2), 680, 1.1, '#fff1e2'); self.rimr = light('rim', 'AREA', (4.4, 2.6, 4.2), (0, .3, 1.2), 300, 1.2, '#ffd9cf'); self.fill = light('fill', 'AREA', (4.5, -6, 2.0), (0, 0, 1.2), 130, 2.5, '#ffe6df')
        self.wash = light('wash', 'AREA', (0, 1.5, 9.0), (0, 6.8, 3.0), 260, 3, '#ffece6'); self.mk = light('macro', 'AREA', (2.2, -1.6, 2.6), (.6, 0, .9), 0, .5, '#fff0dd')

    # ---------- every moment ----------
    def sim(self, t):
        """Real time to flight time: a burst, slow motion, then let go."""
        u = max(0, t - BREAK); return u * 1.0 if u < .10 else .10 + (u - .10) * .24 if u < 1.0 else .316 + (u - 1.0) * .24 + 1.0 * max(0, u - 1.0) ** 2 * .55

    def turn(self, t): return -.10 + .05 * (t - BOOM)

    def behind(self, o, t, y, z, lean):
        """Keeps a word square to the camera and centred behind the house."""
        a = self.turn(t); o.location = (o['x'] * 1.03 * math.cos(a) - (y - .3) * math.sin(a), .3 + (y - .3) * math.cos(a) + o['x'] * math.sin(a), z); o.rotation_euler = Euler((math.pi / 2 - lean, 0, a))

    def pose(self, t):
        cut = max(i for i, c in enumerate(CUTS) if t >= c - 1e-6); u = t - CUTS[cut]; mix = lambda a, b, q: Vector(a).lerp(Vector(b), q); on = cut == 2 and t >= BOOM
        # tiles drop into place in the first cut
        for o, i, j, loc, rot, big in self.tiles:
            q = 1 if cut or big else ease((t - .02 - i * .045 - (j % 5) * .012) / .22); o.location = loc + Vector((-.05 * (1 - q), 0, .30 * (1 - q))); o.rotation_euler = Euler((rot.x + .5 * (1 - q), rot.y - .9 * (1 - q), rot.z)); o.hide_render = q <= 0
        glow = 0 if t < 1.33 else (.8 if t < 1.40 else .15 if t < 1.46 else 1); lamp = 1 if t > .92 else 0; hit = max(0, t - HIT)
        self.lit.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .02 + 1.25 * glow; self.lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .05 + 9 * lamp; self.spot.data.energy = 3.2 * lamp
        # the house gives a little under the load, and stands
        press = 0 if t < HIT else (.020 * math.exp(-hit * 9) * math.cos(hit * 40) + .010 * min(1, hit / .1)) if t < BREAK else .010 * math.exp(-(t - BREAK) * 14) * math.cos((t - BREAK) * 45); bump = .05 * math.exp(-(t - BOOM) * 11) * math.cos((t - BOOM) * 30) if t > BOOM else 0; self.h.scale = (1 + press * .5, 1 + press * .5, 1 - press - bump * .5)
        # ONE HOUSE comes up from behind the house and goes back down
        dn = inout((t - DROP + .10) / .30)
        for obs, t0, z in ((self.w1, ONE, 2.80), (self.w2, HOUSE, 1.64)):
            for k, o in enumerate(obs):
                q = back((t - t0 - k * .055) / .34) * (1 - dn); self.behind(o, t, 2.15 + (.25 if obs is self.w1 else 0), z - 4.6 * (1 - q), .5 * (1 - min(1, q))); o.hide_render = t < t0 - .05 or dn >= 1
        q = back((t - WORD) / .42, 1.6)
        for o in self.w3: self.behind(o, t, 2.0, 1.78 - 3.6 * (1 - q), .6 * (1 - min(1, q))); o.hide_render = t < WORD - .05
        # the block falls, leans on the ridge, cracks, goes
        fall = max(0, HIT - t); z = 9.8 * .9 * fall ** 2 * 2.2 + fall * 3.0; shake = 0 if not HIT <= t < BREAK else .004 + .010 * ((t - HIT) / 1.0) ** 2; ck = 0 if t < HIT else .004 + .030 * inout((t - HIT - .15) / .85); r = np.random.RandomState(int(round(t * 48))); j = Vector((r.normal(), 0, r.normal() * .4)) * shake; tilt = .035 * math.sin(6 * hit) * math.exp(-3 * hit) if t >= HIT else .05 * min(1, fall * 3)
        S = Matrix.Translation(Vector((RIDGE.x + .1, RIDGE.y, RIDGE.z))) @ Euler((0, tilt, 0)).to_matrix().to_4x4() @ Matrix.Translation(-Vector((RIDGE.x + .1, RIDGE.y, RIDGE.z))); st = self.sim(t) * 120
        for s in self.sh:
            o = s['o']; o.hide_render = t < HIT - .75 or (s['grit'] and t < BREAK)
            if t < BREAK: near = 1 / (1 + 2.2 * (s['p0'] - RIDGE).length); m = Matrix.Translation(Vector((0, 0, z)) + j) @ S; o.location = m @ (s['p0'] + s['jit'] * ck * near * .42); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Euler((0, tilt, 0)).to_quaternion() @ Quaternion(s['ax'], ck * near * s['k'] * 1.2)
            else: i = min(int(st), len(s['path']) - 2); f = min(1, st - i); (p, a), (p2, a2) = s['path'][i], s['path'][i + 1]; o.location = p.lerp(p2, f); o.rotation_quaternion = Quaternion(s['ax'], a + (a2 - a) * f + .03 * s['k'])
        # camera
        c = self.cam; self.mk.data.energy = 60 if cut == 0 else 0; h = Vector((math.sin(t * 1.3) * .012, 0, math.sin(t * 1.7 + 1) * .010))
        if cut == 0: q = u / .75; look = (mix((1.62, -1.10, 1.66), (1.48, -.86, 1.50), q), mix((.62, -.16, .98), (.60, -.02, .96), q), 62, (.64, -.22, .95), 2.2)
        elif cut == 1: q = u / .5; look = (mix((-.20, -.62, .52), (-.30, -.58, .47), q), mix((-.40, -.04, .47), (-.42, -.04, .43), q), 50, (-.43, -.06, .40), 2.0)
        elif t < BOOM: q = u / .5; look = (mix((.40, -1.45, .44), (.44, -1.22, .42), q), mix((.46, -.5, .42), (.46, -.5, .41), q), 50, (.46, -.55, .4), 2.4)
        else:
            q = 1 - (1 - min(1, (t - BOOM) / .42)) ** 4; a = self.turn(t); far = 8.3 - .12 * (t - BOOM); at = Vector((0, .3, 2.20)); near = inout((t - DROP) / .5); far = far - .75 * near; at = at.lerp(Vector((-.02, .3, 1.72)), near)
            low = inout((t - BREAK) / .5) * .5; far += .35 * inout((t - BREAK) / .25); wd = inout((t - WORD + .2) / 1.0); at = at.lerp(Vector((0, .3, 1.66)), wd)
            kick = Vector((r.normal(), 0, r.normal())) * (.055 * math.exp(-hit * 9) if HIT <= t < BREAK else .075 * math.exp(-(t - BREAK) * 7) if t >= BREAK else .03 * math.exp(-(t - BOOM - .2) * 9) if t > BOOM + .2 else 0)
            p = Vector((math.sin(a) * far, .3 - math.cos(a) * far, 1.55 - .55 * low)); look = (mix((.44, -1.22, .42), p, q) + kick * .6 + h, mix((.46, -.5, .41), at, q) + kick, 50 + 0 * q, (0, -.3, 1), 2.4 + 5 * q)
        p, at, lens, foc, stop = look; p, at = Vector(p), Vector(at); c.location = p; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = (at - p).to_track_quat('-Z', 'Y'); c.data.lens = lens; c.data.dof.focus_distance = (Vector(foc) - p).length if t < BOOM + .1 else (Vector((0, -.2, 1)) - p).length; c.data.dof.aperture_fstop = stop if t < BOOM else 1.2

    def keys(self):
        """Bake the poses, two to a frame. The key just before a cut is held, so nothing smears across it."""
        T = [k / SUB / FPS for k in range(int(LENGTH * FPS) * SUB + 1)]; rec, moved = [], [o for o, *_ in self.tiles] + self.w1 + self.w2 + self.w3 + [s['o'] for s in self.sh] + [self.cam, self.h, self.spot]
        soc = [m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'] for m in (self.lit, self.lamp)]
        for t in T:
            self.pose(t); rec.append([tuple(o.location) + (tuple(o.rotation_quaternion) if o.rotation_mode == 'QUATERNION' else tuple(o.rotation_euler)) + tuple(o.scale) + (float(o.hide_render),) for o in moved] + [(self.cam.data.lens, self.cam.data.dof.focus_distance, self.cam.data.dof.aperture_fstop), (self.spot.data.energy,), (self.mk.data.energy,)] + [(s.default_value,) for s in soc])
        fr = np.array([t * FPS + 1 for t in T]); jump = {int(round(c * FPS * SUB)) for c in CUTS[1:]}
        def curve(owner, path, i, ys, hold=False):
            ys = np.array(ys)
            if np.ptp(ys) < 1e-7: return
            owner.keyframe_insert(path, index=i, frame=1) if i >= 0 else owner.keyframe_insert(path, frame=1)
            ad = owner.id_data.animation_data; full = path if isinstance(owner, bpy.types.ID) else owner.path_from_id(path)
            fc = next(f for f in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves if f.data_path == full and f.array_index == max(i, 0))
            keep = [k for k in range(len(ys)) if k in (0, len(ys) - 1) or k in jump or k + 1 in jump or abs(ys[k] - ys[k - 1]) > 1e-7 or abs(ys[k + 1] - ys[k]) > 1e-7]
            fc.keyframe_points.clear(); fc.keyframe_points.add(len(keep)); fc.keyframe_points.foreach_set('co', np.array([(fr[k], ys[k]) for k in keep]).ravel())
            for p, k in zip(fc.keyframe_points, keep): p.interpolation = 'CONSTANT' if hold or k + 1 in jump else 'LINEAR'
            fc.update()
        for n, o in enumerate(moved):
            a = np.array([r[n] for r in rec]); rp, rn = ('rotation_quaternion', 4) if o.rotation_mode == 'QUATERNION' else ('rotation_euler', 3)
            if rn == 4:
                for k in range(1, len(a)):
                    if np.dot(a[k, 3:7], a[k - 1, 3:7]) < 0: a[k, 3:7] *= -1
            for i in range(3): curve(o, 'location', i, a[:, i]); curve(o, 'scale', i, a[:, 3 + rn + i])
            for i in range(rn): curve(o, rp, i, a[:, 3 + i])
            curve(o, 'hide_render', -1, np.round(a[:, -1]), True)
        k = len(moved); c = self.cam.data
        curve(c, 'lens', -1, [r[k][0] for r in rec]); curve(c.dof, 'focus_distance', -1, [r[k][1] for r in rec]); curve(c.dof, 'aperture_fstop', -1, [r[k][2] for r in rec], True); curve(self.spot.data, 'energy', -1, [r[k + 1][0] for r in rec], True); curve(self.mk.data, 'energy', -1, [r[k + 2][0] for r in rec], True)
        for i, s in enumerate(soc): curve(s, 'default_value', -1, [r[k + 3 + i][0] for r in rec], True)


if __name__ == '__main__':
    out, pct, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); arg = sys.argv[4] if len(sys.argv) > 4 else '1'
    os.makedirs(out, exist_ok=True); R.setup(pct, samples); sc = bpy.context.scene; sc.render.fps = FPS; sc.view_settings.view_transform, sc.view_settings.look = 'Khronos PBR Neutral', 'None'
    sc.render.use_motion_blur, sc.render.motion_blur_shutter, sc.render.motion_blur_position = True, .5, 'START'
    import time; t0 = time.time(); s = Trend(out); print('built', round(time.time() - t0, 1), len(bpy.data.objects)); s.keys(); print('keyed', round(time.time() - t0, 1), flush=True)
    N = int(LENGTH * FPS)
    for f in ([int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else range(int(arg) - 1, N, int(arg))):
        p = f'{out}/f{f:04d}.png'
        if not os.path.exists(p): sc.frame_set(f + 1); render(p)
