"""«أبو الهول مناخيره اتكسرت إزاي؟»: a joke story at Giza. A bathroom unit that does not fit, a door, a nose.

    python3 scripts/film/sphinx.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]
Scans (CC BY 4.0, see CREDITS.md) sit in assets/ph/sphinx: sphinx.blend comes from scripts/film/sphinx_prep.py, giza.glb as downloaded.
"""
from garden import *
from games import main
import vanity
from water import clear_glass
from mathutils.bvhtree import BVHTree

A = f'{R.PH}/sphinx'
NX, NY, NZ = -.15, 4.07, 5.90          # the tip of the nose
HIT = 2.08                             # seconds into 'bang'
HX, HYY = -.15, 2.0                    # the hinge of the tall door
NAVY = '#0a2146'


def stone(m):
    """The scan's own light and dark on desert sandstone, with the beds of the rock and a fine grain."""
    im = next(q.image for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'); m = mat('sphm', '#d2a873', .92); n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; img = n.new('ShaderNodeTexImage'); img.image = im
    bw, r = n.new('ShaderNodeRGBToBW'), n.new('ShaderNodeValToRGB'); l.new(img.outputs[0], bw.inputs[0]); l.new(bw.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].position, e[0].color = .03, (.10, .058, .026, 1); e[1].position, e[1].color = .42, (.66, .46, .25, 1)
    co = n.new('ShaderNodeTexCoord').outputs['Object']; mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.10, .10, 2.6); l.new(co, mp.inputs[0])
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 1.1, 7; l.new(mp.outputs[0], t.inputs[0])
    b = n.new('ShaderNodeValToRGB'); l.new(t.outputs[0], b.inputs[0]); q = b.color_ramp.elements; q[0].position, q[0].color = .34, (.66, .60, .54, 1); q[1].position, q[1].color = .62, (1.06, 1.02, .97, 1)
    x = n.new('ShaderNodeMix'); x.data_type, x.blend_type = 'RGBA', 'MULTIPLY'; x.inputs[0].default_value = .5; l.new(r.outputs[0], x.inputs[6]); l.new(b.outputs[0], x.inputs[7]); at = n.new('ShaderNodeAttribute'); at.attribute_name = 'brk'; v = n.new('ShaderNodeMath'); v.name, v.operation = 'broke', 'MULTIPLY'; l.new(at.outputs['Fac'], v.inputs[0]); v.inputs[1].default_value = 0
    c = n.new('ShaderNodeTexNoise'); c.inputs['Scale'].default_value, c.inputs['Detail'].default_value = 9, 8; l.new(co, c.inputs[0]); cr = n.new('ShaderNodeValToRGB'); l.new(c.outputs[0], cr.inputs[0]); w = cr.color_ramp.elements; w[0].position, w[0].color = .35, (.25, .165, .085, 1); w[1].position, w[1].color = .66, (.56, .41, .235, 1)
    y = n.new('ShaderNodeMix'); y.data_type = 'RGBA'; l.new(v.outputs[0], y.inputs[0]); l.new(x.outputs[2], y.inputs[6]); l.new(cr.outputs[0], y.inputs[7]); l.new(y.outputs[2], p.inputs['Base Color'])
    return bumpy(bumpy(m, 5, .8, .06, 10), 48, .55, .010)


class Giza(vanity.Vanity):
    def __init__(self):
        sky('belfast_sunset_puresky', float(os.environ.get('SUN', 120))); self.bg = bpy.context.scene.world.node_tree.nodes['Background'].inputs[1]; self.bg.default_value = .9
        bpy.context.scene.cycles.transparent_max_bounces = 40; w = bpy.context.scene.world.node_tree; b = w.nodes['Background'].inputs[0]; e = b.links[0].from_socket; h, g = w.nodes.new('ShaderNodeHueSaturation'), w.nodes.new('ShaderNodeGamma'); h.inputs['Saturation'].default_value, h.inputs['Hue'].default_value, g.inputs[1].default_value = 1.45, .5, 1.3; w.links.new(e, h.inputs['Color']); w.links.new(h.outputs[0], g.inputs[0]); w.links.new(g.outputs[0], b)
        self.mats(); self.sand(); self.pyramids(); self.statue(); self.small(); self.giant(); self.dust(); self.tape()
        s = bpy.data.lights.new('sun', 'SUN'); s.energy, s.angle, s.color = 4.6, .012, (1, .84, .60); self.sun = bpy.data.objects.new('sun', s); bpy.context.scene.collection.objects.link(self.sun); self.sun.rotation_euler = (Vector((0, 0, 0)) - Vector((8, -9, 7.5))).to_track_quat('-Z', 'Y').to_euler()
        self.cam = camera((0, -20, 3), (0, 0, 4), 35); self.cam.data.dof.use_dof = True; self.cam.data.clip_end = 2000

    # ---------- the place ----------
    def sand(self):
        m = bumpy(boxmap('sand', 'coast_sand_01', 2.2, 1.35, .95, tint='#dcb987'), 30, .5, .012); f = field('sand', (760, 760), -34, 34, -34, 34, m); o, x, y = f
        d = np.maximum(np.abs(x) - 2.9, np.maximum(-y, y - 18.2)); z = .55 * rough_(x, y, .05, 3, 3) + .10 * rough_(x, y, .35, 8, 3) + .018 * np.sin((x * .8 + y * .45) * 5.5 + 3 * rough_(x, y, .25, 5, 2))
        near = np.exp(-np.maximum(d, 0) / 1.6); z = z * (1 - .7 * near) + .34 * near + .16 * near * rough_(x, y, .7, 12, 3); edge = smooth((np.hypot(x, y) - 24) / 10); lift(o, x, y, np.where(d < -.25, -.6, z) * (1 - edge) - .1 * edge)
        slab('far', (-900, -900, -1.2), (900, 900, -.14), boxmap('sandf', 'coast_sand_01', 14, 1.25, .9, tint='#dcb987'), 0)
        st = bumpy(boxmap('rk', 'sandy_gravel_02', .8, 1.2, .5, tint='#c7a679'), 14, .8, .02); rnd = random.Random(4)
        for i in range(110):
            a, b = rnd.uniform(-14, 14), rnd.uniform(-15, 5)
            if abs(a) < 3.2 and b > -.5: continue
            k = rnd.uniform(.03, .13) * (1 if i % 9 else 2.3); ball('rk', k, (a, b, .03 + .2 * k), st, None, (1, rnd.uniform(.6, 1), rnd.uniform(.4, .7)), 8)

    def pyramids(self):
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{A}/giza.glb'); new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == 'MESH']; m = ms[0].data.materials[0]; self.pyr = []
        im = next(q.image for q in m.node_tree.nodes if q.type == 'TEX_IMAGE'); m = mat('pyrm', '#c9a06a', .95); n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; img = n.new('ShaderNodeTexImage'); img.image = im
        h = n.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value, h.inputs['Saturation'].default_value = 1.75, .85; l.new(img.outputs[0], h.inputs['Color']); l.new(h.outputs[0], p.inputs['Base Color']); p.inputs['Emission Color'].default_value = (.62, .60, .60, 1); p.inputs['Emission Strength'].default_value = .07      # the air between
        t, mp, q = n.new('ShaderNodeTexNoise'), n.new('ShaderNodeMapping'), n.new('ShaderNodeBump'); mp.inputs['Scale'].default_value = (.35, .35, 2.2); t.inputs['Detail'].default_value = 5; l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], t.inputs[0]); q.inputs['Distance'].default_value = .9; l.new(t.outputs[0], q.inputs['Height']); l.new(q.outputs[0], p.inputs['Normal'])
        for cx, cy, z0 in ((-1.05, 2.2, 1.20), (-1.2, -1.5, 1.18)):
            V, F, U, M = [], [], [], 0
            for o in ms:
                me, w = o.data, np.array(o.matrix_world); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; t = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get('vertices', t); t = t.reshape(-1, 3)
                uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); c = v[t].mean(1); ok = (np.abs(c[:, 0] - cx) < 1.5) & (np.abs(c[:, 1] - cy) < 1.5) & (c[:, 2] > z0 - .12); V.append(v); F.append(t[ok] + M); U.append(uv[ok]); M += len(v)
            V, F, U = np.vstack(V), np.vstack(F), np.vstack(U); ids, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); V = (V[ids] - (cx, cy, z0)) * 30
            me = bpy.data.meshes.new('pyr'); me.from_pydata(V.tolist(), [], F.tolist()); u = me.uv_layers.new(name='u'); u.data.foreach_set('uv', U.reshape(-1)); me.materials.append(m); o = bpy.data.objects.new('pyr', me); bpy.context.scene.collection.objects.link(o); self.pyr.append(o)
        for o in new: bpy.data.objects.remove(o)

    def place(self, *at):
        for o, (x, y, t, s) in zip(self.pyr, at): o.location, o.rotation_euler.z, o.scale = (x, y, -1.2), t, (s,) * 3

    # ---------- the statue ----------
    def statue(self):
        with bpy.data.libraries.load(f'{A}/sphinx.blend') as (a, b): b.objects = ['sphinx']
        o = self.sph = b.objects[0]; bpy.context.scene.collection.objects.link(o); me = o.data; me.materials[0] = stone(me.materials[0])
        v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); self.v0 = v.copy(); P = v.reshape(-1, 3).copy(); x, y, z = P.T
        r = np.sqrt(((x - NX) / .41) ** 2 + ((z - 5.97) / .36) ** 2); near = np.where((r < 1.15) & (y < 4.75))[0]; n = np.array([noise.fractal(Vector((a * 4.2, 1.3, c * 4.2)), 1, 2, 6) for a, c in zip(x[near], z[near])]); e = np.array([noise.noise(Vector((a * 9, 7, c * 9))) for a, c in zip(x[near], z[near])])
        cut = 4.455 + .05 * (z[near] - 5.75) + .060 * n + .025 * e; k = smooth((1.04 + .10 * e - r[near]) / .07); ny = np.maximum(y[near], cut); gone = y[near] < cut - .03; P[near, 1] = y[near] * (1 - k) + ny * k; self.v1 = P.reshape(-1); self.broken = False; w = np.zeros(len(x), np.float32); w[near] = k * (gone | (r[near] < .85)); q = me.attributes.new('brk', 'FLOAT', 'POINT'); q.data.foreach_set('value', w); self.bk = me.materials[0].node_tree.nodes['broke'].inputs[1]
        # what comes off: the nose itself, closed at the back, and crumbs
        piece = set(near[gone & (r[near] < 1.0)].tolist()); g = self.nose = empty('nose', None, (NX, 4.25, 6.0)); idx = {q: i for i, q in enumerate(sorted(piece))}; t = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get('vertices', t); t = t.reshape(-1, 3); isin = np.zeros(len(x), bool); isin[list(piece)] = True; t = t[isin[t].all(1)]
        q = self.v0.reshape(-1, 3)[sorted(piece)] - (NX, 4.25, 6.0); back = q.copy(); back[:, 1] = .11 + .05 * np.array([noise.fractal(Vector((a * 5, 3, c * 5)), 1, 2, 5) for a, _, c in q]); f = [[idx[i] for i in s] for s in t.tolist()]; N = len(q)
        self.raw = bumpy(mat('raw', '#d2a873', .95), 22, .8, .02); mesh('nz', np.vstack([q, back]).tolist(), f + [[i + N for i in s[::-1]] for s in f], self.raw, g); rnd = random.Random(7); self.bits = []
        for i in range(46):
            s = rnd.choice((.02, .03, .04, .06, .09)) * rnd.uniform(.7, 1.3); b = ball('bit', s, (0, 0, 0), self.raw, None, (1, rnd.uniform(.6, 1), rnd.uniform(.5, .9)), 7); c = np.array([w.co for w in b.data.vertices]); c *= 1 + .5 * np.array([[noise.noise(Vector(w * (1.6 / s)) + Vector((i, 0, 0)))] for w in c]); b.data.vertices.foreach_set('co', c.reshape(-1))
            self.bits.append((b, Vector((NX + rnd.uniform(-.2, .3), 4.15 + rnd.uniform(-.1, .15), 6.0 + rnd.uniform(-.3, .3))), Vector((rnd.uniform(.3, 4.2), rnd.uniform(-2.6, .6), rnd.uniform(-.4, 3.4))), rnd.uniform(-9, 9)))
        # the plaster, laid over what is left
        ids = np.where((np.abs(x - NX) < 1.5) & (np.abs(z - 6.0) < 1.5) & (y < 5.6))[0]; keep = np.zeros(len(x), bool); keep[ids] = True; t = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get('vertices', t); t = t.reshape(-1, 3); t = t[keep[t].all(1)]; mp = np.full(len(x), -1); mp[ids] = np.arange(len(ids)); bv = BVHTree.FromPolygons(P[ids].tolist(), mp[t].tolist())
        pl = bumpy(mat('plaster', '#e39f78', .75), 420, .35, .002); pad = bumpy(mat('pad', '#f1e6d6', .9), 260, .6, .003); hole = mat('hole', '#a87850', .9); g = self.aid = empty('aid')
        def strip(ang, L_, w_, off, m, ends=True):
            n1, n2 = 60, 16; V = []; ca, sa = math.cos(ang), math.sin(ang)
            for i in range(n1 + 1):
                for j in range(n2 + 1):
                    a, b = (i / n1 - .5) * L_, (j / n2 - .5) * w_; o_ = max(0, abs(a) - (L_ - w_) / 2) / (w_ / 2)
                    if ends: b *= math.sqrt(max(.02, 1 - min(1, o_) ** 2))
                    X, Z_ = NX + a * ca - b * sa, 6.02 + a * sa + b * ca; h = [bv.ray_cast(Vector((X + dx, 0, Z_ + dz)), Vector((0, 1, 0)))[0] for dx in (-.07, 0, .07) for dz in (-.07, 0, .07)]; h = [q.y for q in h if q]; V.append((X, (sum(h) / len(h) if h else 4.5) - off, Z_))
            F = [(i * (n2 + 1) + j, i * (n2 + 1) + j + 1, (i + 1) * (n2 + 1) + j + 1, (i + 1) * (n2 + 1) + j) for i in range(n1) for j in range(n2)]; o = mesh('str', V, F, m, g); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .018; s = o.modifiers.new('b', 'SMOOTH'); s.iterations = 6; return V
        for a, o_ in ((.55, .035), (-.55, .065)):
            V = strip(a, 1.75, .40, o_, pl)
            for i in (6, 10, 14, 46, 50, 54):
                for j in (5, 8, 11): X, Y, Z_ = V[i * 17 + j]; ball('hl', .014, (X, Y - .012, Z_), hole, g, (1, .4, 1), 10)
        strip(0, .52, .46, .085, pad, False)

    # ---------- the two units ----------
    def small(self):
        """The company's unit as the studio on the site shows it (black, two doors, long gold handles) at the width of the gap between the paws."""
        self.navy = bumpy(mat('blackb', '#16171a', .34, coat=.3), 420, .12, .0004); super().unit(); self.U.scale = (1.92, 1.85, 2.2); self.U.location = (-.05, 1.75, 1.06); self.nice = tree(self.U); self.U.name = 'good'
        for k in ('trap',): show(tree(self.P[k][0]), False); self.nice = [o for o in self.nice if o not in tree(self.P[k][0])]

    def giant(self):
        g = self.big = empty('big', None, (0, 0, 0)); keep = dict(self.P), self.U; self.navy, self.gold = bumpy(mat('mint', '#8fc4b0', .3, coat=.3), 300, .1, .0006), self.chrome; super().unit()   # somebody's ready-made one: not our colours, no name on it
        self.U.parent = g; self.U.rotation_euler.z = math.pi; self.U.scale = (7.5, 4.9, 3.7); self.U.location = (-.15, .60, 2.12); trap = tree(self.P['trap'][0]) + tree(self.P['plate'][0]); show(trap, False); self.P, self.U = keep; slab('bb', (-2.38, .585, 2.14), (2.08, .60, 3.92), self.navy, .005, g)
        n, go = self.navy, self.gold; x0, x1, z0, z1, y0 = -2.45, HX, 3.98, 7.25, .55
        slab('tb', (x0, y0, z0), (x1, y0 + .08, z1), n, .01, g); slab('ts', (x0, y0, z0), (x0 + .08, HYY, z1), n, .01, g); slab('ts', (x1 - .08, y0, z0), (x1, HYY, z1), n, .01, g); [slab('tf', (x0, y0, z), (x1, HYY, z + .08), n, .01, g) for z in (z0, 5.05, 6.15, z1 - .08)]
        tw = bumpy(mat('towel', '#f3eee4', .95), 90, .8, .01); [slab('tw', (x0 + .5 + .0 * k, .9, 5.14 + k * .19), (x1 - .5, 1.8, 5.31 + k * .19), tw, .07, g) for k in range(3)]; am = clear_glass('amb', 1.45, '#b5651d'); [setattr(lathe('bt', [(.001, 0), (.15, 0), (.15, .42), (.05, .5), (.05, .6), (.001, .6)], am, g, 32), 'location', (x0 + .5 + k * .5, 1.5, 6.24)) for k in range(3)]
        d = self.door = empty('door', g, (HX, HYY, 0)); W_ = x1 - x0; slab('dr', (-W_, 0, z0 + .02), (0, .07, z1 - .02), n, .012, d); slab('di', (-W_ + .02, -.006, z0 + .04), (-.02, 0, z1 - .04), self.ply, 0, d)
        slab('gs', (-W_, .066, z0 + .55), (0, .078, z0 + .62), go, .003, d); slab('hb', (-W_ + .20, .16, 5.1), (-W_ + .28, .22, 6.3), go, .012, d); [slab('hp', (-W_ + .22, .07, z), (-W_ + .26, .17, z + .05), go, .004, d) for z in (5.2, 6.15)]
        m = slab('mr', (.10, .62, 4.35), (2.05, .70, 7.1), mat('ledm', '#ffe3bd', .5, emit=3), .01, g); slab('mm', (.16, .69, 4.41), (1.99, .715, 7.04), mat('mirr', '#e8eef2', .015, 1), .004, g); slab('mk', (.06, .55, 4.31), (2.09, .63, 7.14), n, .01, g)
        self.bigs = [o for o in tree(g) if o not in trap]

    def tape(self):
        """A joiner's tape across the gap: the right unit is exactly as wide."""
        g = self.tp = empty('tp', None, (0, 0, 0)); y = mat('tpy', '#f0c419', .45); k = mat('tpk', '#191919', .6); slab('t', (-.66, -.06, 2.34), (.48, .0, 2.345), y, 0, g)
        for i in range(39): slab('m', (-.645 + i * .029, -.0605, 2.3455), (-.641 + i * .029, -.03 if i % 5 else -.005, 2.3460), k, 0, g)

    # ---------- dust ----------
    def dust(self):
        m = bpy.data.materials.new('dust'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); co = n.new('ShaderNodeTexCoord').outputs['UV']; inf = n.new('ShaderNodeObjectInfo')
        t = n.new('ShaderNodeTexNoise'); t.noise_dimensions = '4D'; t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = 2.6, 8; l.new(co, t.inputs['Vector']); w = n.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = 30; l.new(inf.outputs['Random'], w.inputs[0]); l.new(w.outputs[0], t.inputs['W'])
        mp = n.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-1, -1, 0); mp.inputs['Scale'].default_value = (2, 2, 0); l.new(co, mp.inputs[0]); g = n.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'; l.new(mp.outputs[0], g.inputs[0])
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .36, .72; l.new(t.outputs[0], r.inputs[0]); a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; l.new(g.outputs[1], a.inputs[0]); l.new(r.outputs[0], a.inputs[1])
        b = n.new('ShaderNodeMath'); b.operation = 'MULTIPLY'; l.new(a.outputs[0], b.inputs[0]); sp = n.new('ShaderNodeSeparateColor'); l.new(inf.outputs['Color'], sp.inputs[0]); l.new(sp.outputs[0], b.inputs[1])
        d, tr, x, o = n.new('ShaderNodeBsdfDiffuse'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader'), n.new('ShaderNodeOutputMaterial'); d.inputs[0].default_value = (.86, .66, .42, 1); ts = n.new('ShaderNodeBsdfTranslucent'); ts.inputs[0].default_value = (.86, .66, .42, 1); ad = n.new('ShaderNodeAddShader'); l.new(d.outputs[0], ad.inputs[0]); l.new(ts.outputs[0], ad.inputs[1]); l.new(b.outputs[0], x.inputs[0]); l.new(tr.outputs[0], x.inputs[1]); l.new(ad.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); self.puffs = []
        for i in range(26): p = mesh('puff', [(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [(0, 1, 2, 3)], m); u = p.data.uv_layers.new(name='u'); [setattr(u.data[k], 'uv', c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; p.visible_shadow = False; self.puffs.append(p)

    def puff(self, t, kind):
        """kind 'land': out sideways from under the unit; 'nose': a burst off the face."""
        rnd = random.Random(kind)
        for i, p in enumerate(self.puffs):
            a, k, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(.5, 1), rnd.random(); p.hide_render = t < 0 or t > 3.2
            if p.hide_render: continue
            g = 1 - math.exp(-t * 3.2)
            if kind == 'land': s = (.5 + 1.5 * g) * k; p.location = (math.cos(a) * (2.2 + 2.6 * g * k), 1.6 + math.sin(a) * (1.3 + 1.8 * g * k), 2.15 - 1.0 * g * r + .35 * g); f = .75
            else: s = (.25 + 1.05 * g) * k; p.location = (NX + .15 + 1.5 * g * k * (.2 + r), 4.05 + math.cos(a) * .9 * g * k - .5 * g, 6.0 + math.sin(a) * .9 * g * k - .22 * t * t); f = .9
            p.scale = (s,) * 3; p.color = (f * math.exp(-t * 1.25), 0, 0, 1); p.rotation_euler = self.cam.rotation_euler; p.rotation_euler.rotate_axis('Z', a + t * .3 * (r - .5))

    # ---------- one moment ----------
    def go(self, broken=False, big=None, door=0, fit=None, aid=False, t=None, land=None, tape=0):
        if broken != self.broken: self.sph.data.vertices.foreach_set('co', self.v1 if broken else self.v0); self.sph.data.update(); self.broken = broken; self.bk.default_value = float(broken)
        show(self.bigs, big is not None); self.big.location.z = big or 0; self.door.rotation_euler.z = -door; show(self.nice, fit is not None); show(tree(self.tp), tape > 0); show(tree(self.aid), aid)
        if fit is not None: self.U.location.z = 1.06 + fit
        fly = t is not None and t >= 0; show(tree(self.nose), fly); show([b for b, *_ in self.bits], fly)
        if fly:
            z = 6.0 + .9 * t - 4.6 * t * t; self.nose.location = (NX + 1.35 * t, 4.1 - 1.0 * t, z); self.nose.rotation_euler = (2.6 * t, -3.4 * t, 1.9 * t)
            for b, p, v, w in self.bits: b.location = p + v * t + Vector((0, 0, -4.6 * t * t)); b.rotation_euler = (w * t, w * .7 * t, 0)
        if land is not None: self.puff(land, 'land')
        else: self.puff(-1 if t is None else t, 'nose')

    def shoot(self, u, n, c0, c1, a0, a1, lens, focus=None, f=9, shake=0, k=None): k = inout(u / n) if k is None else k; h = self.hand(u, .03) + self.hand(u * 22, .30) * shake; self.look(mixv(c0, c1, k) + h, mixv(a0, a1, k) + h * .6, lens, focus or a1, f)


def s_hook(s, u, n): s.place((-26, 92, .5, 1.05), (34, 128, .2, 1.1)); s.go(); s.shoot(u, n, (6.6, -14.5, 1.5), (4.2, -10.2, 2.0), (-.3, 2, 5.3), (-.2, 2.5, 5.5), 28, (0, 3, 5), 11)
def s_buy(s, u, n):
    T = .62; k = min(1, u / T); z = 9 * (1 - k * k) if k < 1 else .10 * abs(math.sin((u - T) * 13)) * math.exp(-(u - T) * 7); s.place((-96, 62, .9, 1.1), (-52, 120, .3, 1)); s.go(big=z, land=u - T)
    s.shoot(u, n, (10.8, -6.4, 4.1), (9.4, -4.4, 5.2), (-.2, 2.6, 4.4), (-.2, 2.9, 4.9), 31, (0, 3, 5), 11, shake=.9 * math.exp(-(u - T) * 5) if u > T else 0)
def s_bang(s, u, n):
    t = u - HIT; k = min(1, max(0, (u - 1.0) / (HIT - 1.0))); a = math.radians(84) * (.10 * k + .90 * k ** 3.2)
    if t > 0: a = math.radians(84 - 26 * (1 - math.exp(-t * 3)) + 9 * math.sin(t * 7) * math.exp(-t * 2.4))
    slow = t if t < 0 else t * .62; s.place((-170, 62, .7, 1.25), (-150, 8, .1, .7)); s.go(broken=t >= 0, big=0, door=a, t=slow if t >= 0 else None)
    s.shoot(u, n, (9.6, 1.0, 6.2), (8.2, .9, 6.1), (-.1, 3.7, 5.7), (-.1, 3.95, 5.85), 52, (NX, 4, 6), 7, shake=1.0 * math.exp(-t * 4.5) if t >= 0 else 0, k=inout(u / HIT) if t < 0 else 1)
def s_sad(s, u, n): s.place((-32, 110, .5, 1.1), (30, 130, .2, 1)); s.go(broken=True); s.shoot(u, n, (1.6, -8.5, 5.5), (.5, -4.6, 5.9), (-.15, 4.3, 5.75), (-.15, 4.3, 5.95), 44, (NX, 4.3, 6), 6)
def s_fit(s, u, n):
    k = min(1, u / .55); z = 2.6 * (1 - k) ** 2 if k < 1 else 0; s.place((-30, 100, .5, 1.05), (32, 130, .2, 1.1)); s.go(broken=True, fit=z, aid=True, tape=0); s.shoot(u, n, (2.9, -8.6, 2.9), (1.2, -5.3, 2.5), (-.1, 2, 3.9), (-.1, 1.6, 3.15), 29, (-.1, .9, 2), 8)
def s_near(s, u, n): s.place((-32, 110, .5, 1.1), (30, 130, .2, 1)); s.go(broken=True, fit=0, aid=True); s.shoot(u, n, (-1.9, -6.6, 5.3), (-.9, -3.6, 5.8), (-.15, 4.3, 5.6), (-.15, 4.3, 5.9), 42, (NX, 4.3, 6), 6)
def s_still(s, u, n): s.go(broken=True, aid=True); show([o for o in bpy.data.objects if o.name.startswith(('sand', 'far', 'rk', 'pyr'))], False); bpy.context.scene.render.film_transparent = True; s.shoot(0, 1, (-1.2, -9, 5.2), (-1.2, -9, 5.2), (-.1, 4.3, 5.7), (-.1, 4.3, 5.7), 62, (NX, 4.3, 6), 16)


SHOTS = {'hook': (2.71, '', s_hook), 'buy': (3.21, '', s_buy), 'bang': (3.58, '', s_bang), 'sad': (2.92, '', s_sad), 'fit': (2.29, '', s_fit), 'near': (3.33, '', s_near), 'still': (.05, 'still', s_still)}

if __name__ == '__main__': main('sphinx', SHOTS, lambda k: Giza())
