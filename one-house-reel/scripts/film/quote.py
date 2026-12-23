"""«عرض السعر أبو سطر واحد»: a one-line offer against an itemized bill of quantities, with the materials standing beside their lines.

    python3 scripts/film/quote.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots one, items, measure, doc, end   (quote_papers.mjs draws the papers)
"""
import sys
import room as R
from room import *
from wall import corrugated, pipe, tape_picture

SECS = {'one': 8.05, 'items': 6.75, 'measure': 3.10, 'doc': 3.95, 'end': 4.9}
ROWS = [(.5 - y / 1754) * 1.414 for y in (502, 692, 882, 1072, 1262)]


class Desk:
    def __init__(self, shot):
        self.shot = shot
        w = bpy.context.scene.world.node_tree.nodes['Background']
        w.inputs[0].default_value, w.inputs[1].default_value = srgb('#dfe6f0'), .45
        slab('desk', (-4, -4, -.1), (4, 6, 0), pbr('deskw', 'walnut_veneer', 1.8, coat=.25, value=.72, sat=1.15), .01)
        self.key = light('key', 'AREA', (-1.9, 1.5, 2.4), (0, 0, 0), 120, 1.0, '#fff0dc')
        light('fil', 'AREA', (2.0, -1.8, 1.8), (0, 0, 0), 36, 2.0, '#dbe6ff')
        self.one, self.full = (self.sheet(n) for n in ('one', 'full'))
        self.things = []
        self.goods()
        self.ticks = []
        green = mat('tick', '#17a35f', .4, coat=.3)
        for y in ROWS:  # a tick lands beside each line
            g = empty('tk', None, (.545, y, .02))
            for a, b in (((-.030, .004), (-.008, -.022)), ((-.008, -.022), (.036, .030))):
                d = Vector((b[0] - a[0], b[1] - a[1], 0))
                q = capsule('t', .0075, d.length, green, g); q.location = (*a, 0); q.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
            self.ticks.append(g)
        pen = self.pen = empty('pen')
        navy, gold = mat('penb', '#0b2550', .2, coat=.8), mat('gold2', '#c9a04a', .22, 1)
        lathe('b', [(.0045, .042), (.0085, .05), (.0092, .12), (.0088, .215), (.004, .222), (.001, .222)], navy, pen, 40)
        lathe('t', [(.0006, 0), (.0016, .004), (.0050, .040), (.0072, .046)], gold, pen, 32); lathe('r', [(.0094, .130), (.0098, .131), (.0098, .138), (.0094, .139)], gold, pen, 40)
        slab('cl', (-.0018, -.0125, .150), (.0018, -.0095, .215), gold, .0006, pen)
        self.ink = [mesh('ink', [(0, 0, 0)], [], mat('inkm', '#0f2f6b', .4), None, False)]
        self.cam = camera((0, -1, 1), (0, 0, 0), 34)
        d = self.cam.data.dof
        d.use_dof, d.aperture_fstop = True, 5.6

    def sheet(self, n):
        """A page with a slight curl at its corners."""
        N, W_, H_ = 24, 1.0, 1.414
        v, f, uv = [], [], []
        for j in range(N + 1):
            for i in range(N + 1):
                a, b = i / N, j / N
                e = max(0, (a - .82) / .18) * max(0, (.16 - b) / .16)
                v.append(((a - .5) * W_, (b - .5) * H_, .003 + .05 * e ** 1.6 + .0025 * math.sin(a * 3.1) * math.sin(b * 3.1))); uv.append((a, b))
        for j in range(N):
            for i in range(N):
                q = j * (N + 1) + i; f.append((q, q + 1, q + N + 2, q + N + 1))
        ob = mesh('sheet', v, f, None, None, True)
        l = ob.data.uv_layers.new(name='u')
        for p in ob.data.polygons:
            for i in p.loop_indices: l.data[i].uv = uv[ob.data.loops[i].vertex_index]
        m = bpy.data.materials.new('sheet' + n); m.use_nodes = True
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{ROOT}/public/film/quote/{n}.png')
        b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .75
        m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        ob.data.materials.append(m)
        return ob

    def goods(self):
        x = .70
        def group(y, dx=0):
            g = empty('good', None, (x + dx, y, 0)); self.things.append(g); return g
        g = group(ROWS[0])  # plaster: two sacks and a heap
        sack = pbr('sack', 'poly_wool_herringbone', .3, '#c9b48d', value=1.6)
        cushion((.17, .115, .045), (.01, 0, .026), sack, g, .010, .018, (0, 0, .1)); cushion((.17, .115, .045), (0, .004, .070), sack, g, .010, .018, (0, 0, -.14))
        slab('sb', (-.05, -.022, .0955), (.05, .022, .0965), mat('navyl', NAVY, .6), .0004, g).rotation_euler.z = -.14
        g = group(ROWS[1])  # power: a coil of ribbed conduit and a box
        orange = mat('cond', '#e8861c', .45)
        pts = [(math.cos(a) * (.062 + .004 * math.sin(a * 1.7)), math.sin(a) * (.062 + .004 * math.sin(a * 1.7)), .012 + a * .0026) for a in [i * .3 for i in range(84)]]
        q = pipe('coil', .0085, pts, orange, .004); q.parent = g
        q = lathe('ring', [(.0092, -.01), (.0104, -.01), (.0104, .01), (.0092, .01)], mat('blk', '#101114', .35, .3), g, 24); q.location, q.rotation_euler = (.062, 0, .03), (math.pi / 2, 0, 0)
        g = group(ROWS[2])  # water: green pipe with an elbow and a tee
        ppr = mat('ppr', '#1f9d5a', .35, coat=.3)
        for a in (((-.09, -.035, .013), (.06, -.035, .013), (.06, .06, .013)), ((-.09, .012, .013), (.02, .012, .013))):
            q = pipe('p', .0115, a, ppr, .012); q.parent = g
        for at, rot in (((.038, -.035, .013), (0, math.pi / 2, 0)), ((.06, -.012, .013), (math.pi / 2, 0, 0)), ((-.03, -.035, .013), (0, math.pi / 2, 0)), ((-.03, .012, .013), (0, math.pi / 2, 0))):
            q = lathe('ft', [(.011, -.018), (.0155, -.018), (.0165, -.016), (.0165, .016), (.0155, .018), (.011, .018)], ppr, g, 32); q.location, q.rotation_euler = at, rot
        ball('eb', .0165, (.06, -.035, .013), ppr, g)
        g = group(ROWS[3])  # tiles
        glaze = [mat(f'gl{i}', c, .12, coat=1) for i, c in enumerate(('#e9e4da', '#d8d0c1', '#7fa39a'))]
        for i in range(7):
            q = slab('tile', (-.065, -.05, 0), (.065, .05, .0085), glaze[2 if i == 6 else i % 2], .0012, g)
            q.location, q.rotation_euler = (rnd.gauss(0, .003), rnd.gauss(0, .003), .0045 + i * .0092), (0, 0, rnd.gauss(0, .05))
        g = group(ROWS[4])  # paint
        lathe('bk', [(.001, 0), (.048, 0), (.050, .003), (.056, .098), (.059, .099), (.059, .104), (.054, .104), (.053, .088), (.001, .088)], mat('tin', '#f1efea', .3, coat=.4), g, 64)
        lathe('bl', [(.0522, .025), (.0556, .078)], mat('navyl', NAVY, .5), g, 64)
        lathe('pt', [(.001, .0885), (.0528, .0885)], mat('paintred', '#e5dcc8', .12, coat=1), g, 64)
        h = pipe('hd', .0016, [(math.cos(a) * .059, -.01 - math.sin(a) * .066, .095 - math.sin(a) * .035) for a in [math.pi * i / 14 for i in range(15)]], mat('steeln', '#b8bcc0', .25, 1), .002); h.parent = g
        # labour: trowel, roller and hammer on the other side
        steel, oak, red = mat('steeln', '#b8bcc0', .25, 1), pbr('oak', 'walnut_veneer', .5, rough=.45, value=1.7), mat('redh', RED, .4, coat=.4)
        self.tools = []
        g = empty('trowel', None, (-.70, ROWS[0] - .02, 0)); self.tools.append(g)
        mesh('bl', [(-.045, -.10, .004), (.045, -.10, .004), (.045, .08, .004), (-.045, .08, .004), (-.045, -.10, .006), (.045, -.10, .006), (.045, .08, .006), (-.045, .08, .006)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], steel, g, False)
        pipe('tg', .004, [(0, -.045, .006), (0, -.045, .036), (0, .05, .036), (0, .05, .006)], steel, .008).parent = g
        q = capsule('th', .0125, .075, oak, g); q.location, q.rotation_euler = (0, -.035, .038), (-math.pi / 2, 0, 0)
        g = empty('roller', None, (-.70, ROWS[2], 0)); self.tools.append(g)
        q = lathe('rl', [(.001, -.055), (.022, -.055), (.025, -.052), (.025, .052), (.022, .055), (.001, .055)], pbr('nap', 'poly_wool_herringbone', .1, '#f3ead6', value=1.8), g, 40); q.location, q.rotation_euler = (0, .07, .026), (0, math.pi / 2, 0)
        pipe('rg', .003, [(.056, .07, .026), (.075, .07, .026), (.075, .02, .02), (0, .0, .018), (0, -.03, .018)], steel, .01).parent = g
        q = capsule('rh', .0125, .085, red, g); q.location, q.rotation_euler = (0, -.03, .018), (math.pi / 2, 0, 0)
        g = empty('spirit', None, (-.70, ROWS[4], 0)); self.tools.append(g)
        slab('lv', (-.022, -.13, 0), (.022, .13, .026), mat('lvl', '#e9b714', .35, coat=.4), .003, g); slab('lg', (-.012, -.022, .0262), (.012, .022, .0275), mat('vial', '#b7e35a', .1, coat=1), .001, g)
        for s in (-1, 1): slab('le', (-.023, s * .13 - .006, -.0005), (.023, s * .13 + .006, .0268), mat('blk', '#101114', .35, .3), .002, g)

    def show(self, ob, on):
        for o in [ob, *ob.children_recursive]: o.hide_render = not on

    def write(self, pts):
        """Ink along the points, as a narrow ribbon."""
        o = self.ink[0]; o.data.clear_geometry()
        if len(pts) > 1:
            v, f = [], []
            for i, p in enumerate(pts):
                q = pts[min(i + 1, len(pts) - 1)]; r_ = pts[max(i - 1, 0)]
                d = Vector((q[0] - r_[0], q[1] - r_[1], 0)).normalized() * .0022
                v += [(p[0] - d.y, p[1] + d.x, .0062), (p[0] + d.y, p[1] - d.x, .0062)]
            f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pts) - 1)]
            o.data.from_pydata(v, [], f)
        o.data.update()

    def look(self, c, at, lens=34):
        self.cam.location = c
        self.cam.rotation_euler = (Vector(at) - Vector(c)).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens, self.cam.data.dof.focus_distance = lens, (Vector(at) - Vector(c)).length

    def at(self, one, u):
        k = inout(u / SECS[one])
        def path(keys):
            for a, b in zip(keys, keys[1:]):
                if u <= b[0] or b is keys[-1]:
                    q = inout((u - a[0]) / (b[0] - a[0]))
                    return Vector(a[1]).lerp(Vector(b[1]), q), Vector(a[2]).lerp(Vector(b[2]), q)
        self.show(self.one, one == 'one' or one == 'items' and u < .6)
        self.show(self.full, one != 'one')
        self.one.location = (0, 0, 0); self.one.rotation_euler = (0, 0, 0)
        self.write([])
        self.pen.hide_render = True
        for g in self.things + self.tools: self.show(g, one != 'one')
        for g in self.ticks: self.show(g, False)
        self.show(self.pen, one in ('one', 'doc'))
        if one == 'one':
            self.pen.location, self.pen.rotation_euler = (.36, -.42, .0105), (math.pi / 2 - .035, 0, .5)
            self.look(*path([(0, (.0, -1.25, 1.95), (0, .06, 0)), (4.1, (.02, -.80, 1.55), (0, .10, 0)), (5.0, (-.30, -.42, .72), (.02, .13, 0)), (8.05, (.22, -.40, .66), (.04, .12, 0))]))
        elif one == 'items':
            q = inout(u / .55)  # the one-line page slides away, the bill is under it
            self.one.location, self.one.rotation_euler = (-2.6 * q, .2 * q, .012), (0, 0, .5 * q)
            for i, g in enumerate(self.things):
                t = (u - .85 - i * .33) / .42
                g.location.z = .9 * (1 - ease(t)); self.show(g, t > 0)
            for i, g in enumerate(self.tools):
                t = (u - 4.95 - i * .28) / .42
                g.location.z = .9 * (1 - ease(t)); self.show(g, t > 0)
            self.look(*path([(0, (.10, -1.45, 2.02), (.10, .02, 0)), (2.7, (.24, -1.38, 1.92), (.20, .0, 0)), (3.4, (.52, -.98, .52), (.55, -.24, .03)), (4.5, (.46, -.94, .50), (.52, -.22, .03)), (5.2, (-.40, -1.12, 1.22), (-.40, .02, 0)), (6.75, (-.36, -1.06, 1.16), (-.38, .03, 0))]))
        elif one == 'doc':
            for i, g in enumerate(self.ticks):
                t = (u - .55 - i * .36) / .26
                s = inout(t) * (1 + .35 * math.sin(min(1, max(0, t)) * math.pi)); self.show(g, t > 0); g.scale = (max(.001, s),) * 3
            # then a signature on the engineer's line
            n, p = 60, min(1, max(0, (u - 2.75) / .85))
            sx, sy = .22, (.5 - 1440 / 1754) * 1.414 + .012
            pts = [(sx + .13 * (i / n) - .02 * math.sin(i / n * 14), sy + .024 * math.sin(i / n * 21) * (1 - .6 * i / n)) for i in range(n + 1)]
            m = int(p * n)
            self.write(pts[:m + 1])
            come = inout((u - 2.2) / .5)
            tip = pts[m] if p > 0 else pts[0]
            self.pen.location = Vector((.9, -1.1, .4)).lerp(Vector((tip[0], tip[1], .006)), come); self.pen.rotation_euler = (.55, .45, 0)
            self.look(*path([(0, (.16, -1.30, 1.86), (.11, .02, 0)), (2.1, (.14, -1.22, 1.78), (.10, -.02, 0)), (2.9, (.16, -1.02, .80), (.20, -.36, 0)), (3.95, (.16, -1.0, .78), (.20, -.36, 0))]))
        elif one == 'end':
            for g in self.ticks: self.show(g, True); g.scale = (1, 1, 1)
            self.look(Vector((-.30, -1.62, 1.90)).lerp(Vector((.34, -1.66, 1.94)), k), (.06, .10, 0))


class Measure:
    """The site: a bare room, and a tape run along its wall."""
    def __init__(self):
        sky()
        brick, conc = pbr('brickw', 'red_brick_03', 1.35, value=2.0, sat=1.1), pbr('conc', 'concrete_wall_008', 2.4, value=1.15)
        slab('b', (-3, 0, 0), (3, .2, 3), brick)
        slab('s', (2.55, -5, 0), (2.8, 0, 3), brick)
        slab('f', (-3, -5, -.1), (3, .1, 0), pbr('screed', 'concrete_floor_worn_001', 2.2, value=1.9))
        slab('c', (-3, -5, 2.85), (3, .2, 3.1), conc)
        for x in (.9,): slab('col', (x, -.06, 0), (x + .35, .1, 2.9), conc)
        light('sun', 'SUN', (-4, -3.2, 3.4), (0, .2, .9), 3.8, .02, '#ffd9ad'); light('w', 'AREA', (-2.8, -2, 1.7), (0, 0, 1), 60, 1.6, '#dbe7ff'); light('fl', 'AREA', (.5, -4.6, 2.2), (0, 0, 1), 45, 2.4, '#fff3e4')
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .7
        p = f'{PH}/tape.png'; tape_picture(p)
        self.strip = [decal('strip', p, .034, 2.5, .4, None, (0, 0, 0)) for _ in range(2)]
        c = self.case = empty('case')
        prism('cs', [(-.045, -.041), (.045, -.041), (.045, .042), (-.045, .042)], -.028, .028, mat('casey', '#e9b714', .4, coat=.2), c, .012, 4)
        prism('c2', [(-.029, -.026), (.029, -.026), (.029, .027), (-.029, .027)], -.031, -.026, mat('blk', '#101114', .35, .3), c, .010, 4)
        slab('hook', (-1.905, -.036, 1.03), (-1.898, -.008, 1.075), mat('steeln', '#b8bcc0', .25, 1), .0004)
        self.cam = camera((0, -2, 1.3), (0, 0, 1), 30)
        d = self.cam.data.dof; d.use_dof, d.aperture_fstop = True, 4

    def at(self, one, u):
        x = -1.9 + .25 + 2.45 * inout((u - .15) / 2.3)  # the case runs along; the tape stays behind it
        z = 1.055
        # the picture's zero is at its foot; laid along the wall from the hook
        self.strip[0].location, self.strip[0].rotation_euler = (-1.9 + 1.25, -.024, z), (math.pi / 2, 0, 0)
        self.strip[0].rotation_euler = Euler((math.pi / 2, -math.pi / 2, 0)).to_quaternion().to_euler()
        self.strip[0].rotation_euler = (math.pi / 2, math.pi / 2, 0)
        self.strip[1].hide_render = True
        me = self.strip[0].data  # cut to length: move the far edge and its picture with it
        L = x - .04 + 1.9
        for i, (vx, vy) in enumerate(((-.017, -1.25), (.017, -1.25), (.017, -1.25 + L), (-.017, -1.25 + L))): me.vertices[i].co = (vx, vy, 0)
        for i, (a, b) in enumerate(((0, 0), (1, 0), (1, L / 2.5), (0, L / 2.5))): me.uv_layers[0].data[i].uv = (a, b)
        me.update()
        self.case.location = (x, -.036, z + .012)
        c = Vector((x - .55, -1.12, 1.34)); at = Vector((x - .16, 0, 1.08))
        self.cam.location = c; self.cam.rotation_euler = (at - c).to_track_quat('-Z', 'Y').to_euler(); self.cam.data.dof.focus_distance = (at - c).length


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        todo = [f for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))) if not os.path.exists(f'{out}/{one}/f{f:04d}.png')]
        if not todo:
            continue
        R.setup(pct, samples)
        s = Measure() if one == 'measure' else Desk(one)
        for f in todo:
            s.at(one, f / FPS)
            render(f'{out}/{one}/f{f:04d}.png')
