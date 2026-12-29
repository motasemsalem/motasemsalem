"""«اكتشف الغلط: الكهربا»: three pairs of the same wall, one wrong and one right, seen one above the other.

    python3 scripts/film/power.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     frames already there are skipped

Shots are 1080 wide: '<round><w|r>' at 1080x790 (half the screen) and '<round>_show' at full height.
"""
import sys
import room as R
from room import *
from wall import pipe, corrugated, spray
from build import boxmap, bumpy, sweep, copy, tie

T = .036            # plaster over brick
CEIL = 2.75
ORANGE, BLUE = '#ee7f16', '#2467c4'
SEARCH, SHOW = 4.0, 4.5


def coat_skin():
    """Plaster and paint with a hole that opens round a point ('k' 1.4 whole .. 0 open)."""
    import wall
    return wall.skin('r')


class Power:
    """kind: 'line' (runs on the bare wall), 'box' (junction box in a finished wall), 'earth' (a socket box with its wires)."""
    def __init__(self, kind, wrong, show=False):
        self.kind, self.wrong, self.show = kind, wrong, show
        sky('hilltop_construction' if kind == 'line' else 'sunset_jhbcentral')
        self.white = mat('plate', '#fbfbf9', .3, coat=.2)
        getattr(self, 'make_' + kind)()
        self.cam = camera((0, -2.6, 1.5), (0, 0, 1.5), 30)
        self.cam.data.dof.use_dof = True
        MOVES.clear()

    def shell(self, raw):
        brick = pbr('brickw', 'red_brick_03', 1.35, value=2.0, sat=1.1)
        slab('brick', (-2.4, .055 if self.kind == 'earth' else T, 0), (2.4, .22, CEIL + .3), brick)
        side = pbr('sidep', 'grey_plaster_02', 2, value=1.25) if raw else mat('paint', '#e6dece', .65)
        slab('R', (2.0, -4.6, 0), (2.2, .1, CEIL), side)
        for a, b in (((-2.2, -4.6, 0), (-2.0, -2.35, 3)), ((-2.2, -.75, 0), (-2.0, .1, 3)), ((-2.2, -2.35, 0), (-2.0, -.75, .85)), ((-2.2, -2.35, 2.45), (-2.0, -.75, 3))): slab('L', a, b, side)
        slab('ceil', (-2.2, -4.6, CEIL), (2.2, .1, CEIL + .2), pbr('conc', 'concrete_wall_008', 2.4, value=1.15) if raw else mat('gyp', '#f3efe8', .7))
        slab('floor', (-2.2, -4.6, -.1), (2.2, .1, 0), pbr('screed', 'concrete_floor_worn_001', 2.2, value=1.9) if raw else pbr('parquet', 'herringbone_parquet', 1.6, coat=.3, value=1.25, sat=.72))
        light('sun', 'SUN', (-4, -3.0, 3.4), (0, .2, .9), 3.4, .02, '#ffd9ad')
        light('win', 'AREA', (-1.95, -1.55, 1.7), (0, 0, 1.4), 70 if raw else 50, 1.5, '#dbe7ff')
        light('fill', 'AREA', (.6, -4.2, 2.2), (0, 0, 1.3), 150 if raw else 75, 2.6, '#fff3e4')
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .7

    def steelbox(self, at, w=.040, h=.040, parent=None):
        """An open flush box: four sides and a back, set in mortar."""
        g = empty('sb', parent, at)
        m, dark = mat('boxb', '#e2ded2', .55), mat('boxin', '#bdb8ac', .7)
        for lo, hi in (((-w, 0, -h), (-w + .003, .045, h)), ((w - .003, 0, -h), (w, .045, h)), ((-w, 0, -h), (w, .045, -h + .003)), ((-w, 0, h - .003), (w, .045, h))): slab('b', lo, hi, m, .0006, g)
        slab('bk', (-w, .042, -h), (w, .045, h), dark, .0005, g)
        for x in (-w + .008, w - .008): 
            q = lathe('lug', [(.0015, 0), (.005, 0), (.005, .006), (.0015, .006)], m, g, 16); q.location, q.rotation_euler = (x, .006, 0), (math.pi / 2, 0, 0)
        return g

    # ---- 1: straight runs or slanting ones ----
    def make_line(self):
        self.shell(True)
        cut = pbr('chase', 'grey_plaster_02', 1.2, value=.78)
        y = .024
        self.box_ = Vector((-.62, y, 2.30)); self.sw = Vector((-.62, y, 1.25)); self.so = Vector((.66, y, .42))
        o, b = mat('cdo', ORANGE, .42), mat('cdb', BLUE, .42)
        cuts = []
        def groove(p, q, w=.052):
            p, q = Vector(p), Vector(q); d = q - p; L = d.length
            s = slab('ch', (-L / 2 - w / 2, 0, -w / 2), (L / 2 + w / 2, .05, w / 2), cut, .001)
            s.location, s.rotation_euler = ((p.x + q.x) / 2, T + .022 - .0004 * len(cuts), (p.z + q.z) / 2), (0, -math.atan2(d.z, d.x), 0); cuts.append(s)
        def run(pts, m, off=0):
            for p, q in zip(pts, pts[1:]): groove(p, q)
            corrugated('cd', .0135, [Vector(p) for p in pts], m, .07)
        B, S, K = self.box_, self.sw, self.so
        if self.wrong:
            run([(B.x, y, CEIL + .1), (B.x, y, B.z + .04)], o)
            run([(B.x + .03, y, B.z - .03), (.10, y, 1.42), (K.x, y, K.z + .04)], o)
            run([(B.x - .02, y, B.z - .04), (S.x - .34, y, 1.80), (S.x, y, S.z + .04)], b)
            run([(1.72, y, CEIL + .1), (K.x + .05, y, K.z + .03)], b)
        else:
            run([(B.x, y, CEIL + .1), (B.x, y, B.z + .04)], o)
            run([(B.x + .04, y, B.z), (K.x, y, B.z), (K.x, y, K.z + .04)], o)
            run([(B.x, y, B.z - .04), (S.x, y, S.z + .04)], b)
            run([(1.45, y, CEIL + .1), (1.45, y, K.z), (K.x + .04, y, K.z)], b)
        for p in (B, S, K):
            self.steelbox((p.x, .004, p.z), .055 if p is B else .045, .055 if p is B else .040)
            slab('mort', (p.x - .085, T - .006, p.z - .08), (p.x + .085, T + .05, p.z + .08), cut, .004)
        cols = ('#c62828', '#1a1a1a', '#2f9e5b')
        self.leads = []
        for p, dz in ((S, -.02), (K, -.02)):
            for i, c in enumerate(cols):
                self.leads.append(pipe('w', .0020, [(p.x - .015 + i * .015, .03, p.z + .03), (p.x - .022 + i * .02, -.012, p.z + .004), (p.x - .03 + i * .028, -.030, p.z + dz - .012 * i)], mat('w' + c, c, .4), .01))
        # the job around it
        asset('ladder_sectioned_01', (-1.45, -.52, 0), .35, 1)
        for i, (x, y_, z, t) in enumerate(((1.35, -.42, 0, .2), (1.30, -.40, .13, .1))): asset('cement_bag', (x, y_, z), t, 1)
        asset('wooden_bucket_01', (.95, -.55, 0), 1.2, .8)
        c = mat('cdo', ORANGE, .42)
        for k in range(5):
            r_ = .21 - .004 * (k % 2)
            pts = [(-.35 + r_ * math.cos(a), -.55 + r_ * math.sin(a), .012 + k * .021) for a in [i / 48 * 2 * math.pi for i in range(49)]]
            pipe('coil', .0105, pts, c if k < 3 else mat('cdb', BLUE, .42), .01)
        if self.show:  # the wall gets its plaster, then a nail for a picture finds the wire
            import wall
            m = wall.skin('z'); self.k = m.node_tree.nodes['k'].outputs[0]
            v = [(-2.0, 0, 0), (2.0, 0, 0), (2.0, 0, CEIL), (-2.0, 0, CEIL)]
            q = mesh('skin', v, [(0, 1, 2, 3)], m, None, False); u = q.data.uv_layers.new(name='u')
            for i, p in enumerate(v): u.data[i].uv = (p[0], p[2])
            self.nail = lathe('nl', [(.0002, 0), (.0045, .014), (.0045, .085), (.0125, .087), (.0125, .092), (.001, .0925)], mat('steeln', '#8f9498', .25, 1), None, 24)
            self.nail.rotation_euler = (math.pi / 2, 0, 0)
            self.plates = []
            for p, w in ((S, .043), (K, .043)):
                self.plates += [slab('pl', (p.x - w, -.012, p.z - w), (p.x + w, -.0005, p.z + w), self.white, .003), slab('ky', (p.x - w + .009, -.016, p.z - w + .009), (p.x + w - .009, -.010, p.z + w - .009), self.white, .002)]

    # ---- 2: a junction box under the plaster, or behind a lid ----
    def make_box(self):
        self.shell(False)
        import wall
        wall.NAIL.xyz = (.0, 0, 1.92)
        m = coat_skin(); self.k = m.node_tree.nodes['k'].outputs[0]; self.k.default_value = 1.45
        c = Vector((0, 0, 1.92))
        v = [(-2.2, 0, 0), (2.2, 0, 0), (2.2, 0, CEIL), (-2.2, 0, CEIL)]
        if self.wrong:
            q = mesh('skin', v, [(0, 1, 2, 3)], m, None, False)
        else:
            w = .062
            v += [(c.x - w, 0, c.z - w), (c.x + w, 0, c.z - w), (c.x + w, 0, c.z + w), (c.x - w, 0, c.z + w)]
            q = mesh('skin', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, None, False)
        u = q.data.uv_layers.new(name='u')
        for l in q.data.loops: p = q.data.vertices[l.vertex_index].co; u.data[l.index].uv = (p.x, p.z)
        cut = pbr('chase', 'grey_plaster_02', 1.2, value=.70); y = .022
        for lo, hi in (((-.05, T - .003, c.z), (.05, T + .05, CEIL)), ((-1.2, T - .003, c.z - .04), (1.25, T + .05, c.z + .04)), ((-.05, T - .003, 0), (.05, T + .05, c.z)), ((c.x - .10, T - .006, c.z - .10), (c.x + .10, T + .05, c.z + .10))): slab('ch', lo, hi, cut, .001)
        o, b = mat('cdo', ORANGE, .42), mat('cdb', BLUE, .42)
        for pts, m_ in (([(-.015, y, CEIL), (-.015, y, c.z + .06)], o), ([(-1.2, y, c.z), (-.06, y, c.z)], b), ([(1.25, y, c.z), (.06, y, c.z)], o), ([(0, y, .45), (0, y, c.z - .06)], b)): corrugated('cd', .0105, pts, m_, .05)
        g = self.steelbox((c.x, .002, c.z), .058, .058)
        r = random.Random(4)
        for i, cc in enumerate(('#c62828', '#1a1a1a', '#2f9e5b', '#c62828', '#1a1a1a', '#2f9e5b')):
            a = -.036 + i * .0145
            pipe('w', .0021, [(a, .030, c.z + (.052 if i % 2 else -.052)), (a + r.uniform(-.01, .01), .010, c.z + .02), (.015 * (i % 3 - 1), .008, c.z - .004)], mat('w' + cc, cc, .4), .012)
        for i, cc in enumerate(('#c62828', '#1a1a1a', '#2f9e5b')):
            x = .022 * (i - 1); slab('conn', (x - .009, .004, c.z - .020), (x + .009, .018, c.z + .006), mat('wago', '#d9dee0', .2, coat=.6), .002); slab('lev', (x - .007, .0025, c.z - .012), (x + .007, .005, c.z + .002), mat('wagoo', '#ef7d1a', .4), .001)
        if not self.wrong:
            l = self.lid = empty('lid', None, (c.x, 0, c.z))
            slab('ld', (-.075, -.008, -.075), (.075, -.0005, .075), self.white, .003, l)
            for x in (-.055, .055):
                q = lathe('scr', [(.001, 0), (.0042, 0), (.0042, .0012), (.001, .0012)], mat('screw', '#a9adb0', .3, 1), l, 24); q.location, q.rotation_euler = (x, -.0078, 0), (math.pi / 2, 0, 0)
        # a furnished corner below, so the wall reads as a finished home
        for z in (1.25,):
            slab('pl', (.95 - .043, -.009, z - .043), (.95 + .043, -.0005, z + .043), self.white, .003); slab('ky', (.95 - .034, -.013, z - .034), (.95 + .034, -.008, z + .034), self.white, .002)
        asset('modern_wooden_cabinet', (-.15, -.27, 0), 0, .92)
        asset('ceramic_vase_03', (-.62, -.27, .64), .3, .9)
        lathe('lampb', [(.001, 0), (.07, 0), (.07, .012), (.012, .02), (.010, .26), (.001, .26)], mat('gold', '#c9a04a', .2, 1), None, 40).location = (.42, -.27, .64)
        lathe('shade', [(.13, .22), (.095, .42), (.093, .42), (.128, .22)], mat('shade', '#f6e2bd', .8, emit=1.4), None, 48).location = (.42, -.27, .64)
        slab('sk', (-2.0, -.014, 0), (2.0, 0, .09), mat('skirt', '#f6f2ec', .5), .003)

    # ---- 3: a socket with no earth, or with it ----
    def make_earth(self):
        self.shell(False)
        z = 1.0
        paint = mat('wallc', '#dfd6c6', .7)
        w = .046
        v = [(-2.2, 0, 0), (2.2, 0, 0), (2.2, 0, CEIL), (-2.2, 0, CEIL), (-w, 0, z - .042), (w, 0, z - .042), (w, 0, z + .042), (-w, 0, z + .042)]
        mesh('skin', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], bumpy(paint, 120, .15, .0008), None, False)
        slab('brk', (-.2, T + .012, z - .2), (.2, T + .05, z + .2), mat('mort', '#8d887f', .9), .001)
        self.steelbox((0, .001, z), .045, .040)
        # the socket hangs forward and to one side on its wires, back to the light
        s = self.sock = empty('sock', None, (.014, -.088, z - .105)); s.rotation_euler = (2.25, 0, .10)
        body, metal = mat('sockb', '#efece4', .4), mat('brs', '#c8a14e', .28, 1)
        slab('pl', (-.043, -.012, -.043), (.043, -.002, .043), self.white, .004, s)      # the face, turned away
        q = lathe('bd', [(.001, 0), (.0265, 0), (.0265, .024), (.001, .024)], body, s, 48); q.location, q.rotation_euler = (0, 0, 0), (-math.pi / 2, 0, 0)
        slab('fr', (-.036, -.003, -.030), (.036, .0005, .030), mat('zinc', '#aeb3b5', .35, 1), .001, s)
        term = {}
        for n, x, zz in (('l', -.0155, -.008), ('n', .0155, -.008), ('e', 0, .013)):
            slab('t', (x - .006, .016, zz - .005), (x + .006, .0275, zz + .005), metal, .001, s)
            q = lathe('sc', [(.001, 0), (.0034, 0), (.0034, .002), (.001, .002)], mat('screw', '#a9adb0', .3, 1), s, 20); q.location, q.rotation_euler = (x, .0275, zz), (-math.pi / 2, 0, 0)
            term[n] = Vector((x, .024, zz))
        # earth clips on the socket's face side
        bpy.context.view_layer.update()
        M = s.matrix_world
        cop = mat('copper', '#c8743a', .25, 1)
        def wire(n, c, x0, z0, bulge):
            e = M @ term[n]; d = (M.to_3x3() @ Vector((0, 1, -.55 if n != 'e' else -.15))).normalized()
            a = Vector((x0, .036, z + z0)); b = a + Vector((0, -.045, .004)); g_ = e + d * .036
            P = [a.lerp(b, i / 6) for i in range(6)]
            p0, p1, p2, p3 = b, b + Vector((bulge, -.050, .012)), g_ + d * .030, g_ - d * .020
            P += [(1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t * t * p2 + t ** 3 * p3 for t in [i / 24 for i in range(25)]]
            sweep('wire', P, .00235, mat('w' + c, c, .38, coat=.2), sides=14)
            sweep('cu', [g_ - d * .018, e - d * .004], .0012, cop, sides=10)
            return P
        wire('l', '#c62828', -.016, .012, -.030); wire('n', '#18191b', .016, .012, .030)
        self.earth = None
        if not self.wrong:
            P = wire('e', '#3f9b2f', 0, -.012, -.004)
            yel = mat('ye', '#f2cf1d', .38, coat=.2)   # green with a yellow stripe
            for i in range(0, len(P) - 1):
                if i % 2: 
                    d = P[i + 1] - P[i]; sweep('st', [P[i] + d * .1, P[i] + d * .75], .00245, yel, sides=14)
        # a screwdriver and a counter below
        slab('ct', (-2.0, -.62, .76), (2.0, -.001, .80), pbr('oak', 'oak_veneer_01', 1.0, rough=.45, value=1.35), .003)
        asset('flathead_screwdriver', (-.13, -.20, .812), .9, 1)
        light('spot', 'AREA', (-.35, -.7, 1.55), (0, -.05, .93), 5, .30, '#fff2df')

    def look(self, c, q, lens, f=8, focus=None):
        c, q = Vector(c), Vector(q)
        self.cam.location, self.cam.rotation_euler = c, (q - c).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens, self.cam.data.dof.aperture_fstop, self.cam.data.dof.focus_distance = lens, f, focus or (q - c).length


def mix(a, b, k):
    return Vector(a).lerp(Vector(b), k)


def line(s, u, n):
    k = u / n
    s.look(mix((.16, -3.25, 1.42), (.08, -3.10, 1.42), k), (.08, 0, 1.24), 28)


def box(s, u, n):
    k = u / n
    s.look(mix((.20, -2.75, 1.55), (.10, -2.60, 1.55), k), (.04, 0, 1.50), 30)


def earth(s, u, n):
    k = u / n
    s.look(mix((.10, -.66, 1.10), (.05, -.63, 1.09), k), (.012, -.05, .925), 40, 8, .56)


def box_show(s, u, n):
    s.k.default_value = 1.45 - 1.08 * inout((u - .9) / 1.1)
    k = inout(u / n)
    s.look(mix((.10, -2.55, 1.62), (.07, -1.55, 1.80), k), mix((.02, 0, 1.55), (.0, 0, 1.84), k), 30)


def line_show(s, u, n):
    k = inout(u / n)
    s.k.default_value = -.25 + 1.55 * inout((u - .75) / 1.35)
    d = .030 * sum(ease((u - h) / .06) for h in (2.75, 3.25)); d = -.10 * (1 - inout((u - 2.25) / .3)) + d
    s.nail.location = (.10, d - .012, 1.42); s.nail.hide_render = u < 2.2
    for o in s.plates: o.hide_render = u < 1.9
    for o in s.leads: o.hide_render = u >= 1.9
    s.look(mix((.20, -3.35, 1.45), (.42, -1.75, 1.52), k), mix((.08, 0, 1.30), (.10, 0, 1.38), k), 30)


def earth_show(s, u, n):
    k = inout(u / n)
    s.look(mix((.12, -.78, 1.13), (.03, -.52, 1.07), k), mix((.012, -.05, .985), (.016, -.07, .968), k), 40, 7, .50)


# name: kind, wrong, seconds, move, half height?
SHOTS = {f'{k}{"w" if w else "r"}': (k, w, SEARCH, fn, True) for k, fn in (('line', line), ('box', box), ('earth', earth)) for w in (True, False)}
SHOTS.update({'line_show': ('line', True, SHOW, line_show, False), 'box_show': ('box', True, SHOW, box_show, False), 'earth_show': ('earth', False, SHOW, earth_show, False)})

if __name__ == '__main__' and sys.argv[1] == 'track':
    import json
    from bpy_extras.object_utils import world_to_camera_view as seen
    out = {}
    for one, pts in (('line_show', ((-.59, 0, 2.27), (.10, 0, 1.42), (.66, 0, .46))), ('box_show', ((0, 0, 1.92),)), ('earth_show', ((.004, -.05, .955),)),
                     ('linew', ((.10, 0, 1.42),)), ('boxr', ((0, 0, 1.92),)), ('earthw', ((.014, -.11, .905),))):
        kind, wrong, sec, fn, half = SHOTS[one]
        R.setup(100, 1); bpy.context.scene.render.resolution_y = 790 if half else 1920
        s, rows = Power(kind, wrong, not half), []
        for f in range(round(sec * FPS)):
            fn(s, f / FPS, sec); bpy.context.view_layer.update()
            q = [seen(bpy.context.scene, s.cam, Vector(p)) for p in pts]; rows.append([[round(p.x * 1080), round((1 - p.y) * (790 if half else 1920))] for p in q])
        out[one] = rows
    json.dump(out, open(f'{ROOT}/src/motion/power-track.json', 'w'))
elif __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    for one in names.split(','):
        kind, wrong, sec, fn, half = SHOTS[one]
        os.makedirs(f'{out}/{one}', exist_ok=True)
        todo = [f for f in (map(int, arg[2:].split(',')) if arg.startswith('f=') else range(0, round(sec * FPS), int(arg))) if not os.path.exists(f'{out}/{one}/f{f:04d}.png')]
        if not todo: continue
        R.setup(pct, samples)
        if half: bpy.context.scene.render.resolution_y = 790
        bpy.context.scene.cycles.transparent_max_bounces = 12
        s = Power(kind, wrong, not half)
        for f in todo:
            fn(s, f / FPS, sec); render(f'{out}/{one}/f{f:04d}.png')
