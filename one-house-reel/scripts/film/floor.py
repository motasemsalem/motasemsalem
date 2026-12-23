"""«قبل ما تعلّي دور»: a house as a cut model, footings and all, and what an extra floor does to it without and with an engineer.

    python3 scripts/film/floor.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots hook, base, crack, sink, paper, check, right, end
"""
import sys
from PIL import Image, ImageDraw, ImageFont
import room as R
from room import *

SH = 3.0                                      # storey
CX, CY = (-4.0, -1.35, 1.35, 4.0), (-3.0, 0, 3.0)
C = .19                                       # half a column
SECS = {'hook': 3.72, 'base': 5.05, 'crack': 3.10, 'sink': 1.65, 'paper': 2.95, 'check': 4.20, 'right': 3.90, 'end': 5.0}


def fading(m, name):
    """The same material with a 'seen' value, so walls can turn to glass and back."""
    m = m.copy(); m.name = name
    n, l = m.node_tree.nodes, m.node_tree.links
    out = next(q for q in n if q.type == 'OUTPUT_MATERIAL')
    src = out.inputs[0].links[0].from_socket
    k, tr, mx = n.new('ShaderNodeValue'), n.new('ShaderNodeBsdfTransparent'), n.new('ShaderNodeMixShader')
    k.outputs[0].default_value = 1
    l.new(k.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(src, mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    return m, k.outputs[0]


def crack(seed, x, y, z0, z1, wide, m, parent):
    """A jagged split running up a face at y; returned as strips so it can grow."""
    r, n = random.Random(seed), 26
    pts, px = [], x
    for i in range(n + 1):
        px += r.gauss(0, .030) - (px - x) * .12
        pts.append((px, z0 + (z1 - z0) * i / n + r.gauss(0, .012), wide * (.25 + .75 * math.sin(math.pi * min(.97, i / n + .06))) * r.uniform(.6, 1.3)))
    out = []
    for a, b in zip(pts, pts[1:]):
        out.append(mesh('crk', [(a[0] - a[2], y, a[1]), (a[0] + a[2], y, a[1]), (b[0] + b[2], y, b[1]), (b[0] - b[2], y, b[1])], [(0, 1, 2, 3)], m, parent, False))
        if r.random() < .28:
            s = r.choice((-1, 1)); q = (a[0] + s * r.uniform(.05, .11), a[1] + r.uniform(.03, .10))
            out.append(mesh('crb', [(a[0], y, a[1] - .004), (a[0], y, a[1] + .004), (q[0], y, q[1])], [(0, 1, 2)], m, parent, False))
    return out


class Site:
    def __init__(self):
        w = bpy.context.scene.world.node_tree.nodes['Background']
        w.inputs[0].default_value, w.inputs[1].default_value = srgb('#e6ecf5'), .85
        prof = [(-40, -3.4), (9, -3.4)] + [(9 + 9 * math.sin(a), 5.6 - 9 * math.cos(a)) for a in [math.pi / 2 * i / 14 for i in range(1, 15)]] + [(18, 60)]
        v = [(x, y, z) for x in (-70, 70) for y, z in prof]; n = len(prof)
        mesh('cyc', v, [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)], mat('cyc', '#d3dde6', .9))
        self.root = empty('house')
        conc, slabm = pbr('conc', 'concrete_wall_008', 2.4, value=1.25, sat=.5), pbr('slabm', 'concrete_wall_008', 3.0, value=1.5, sat=.3)
        self.conc = conc
        self.seen, self.walls = [], []
        def glassy(m, n):
            q, k = fading(m, n); self.seen.append(k); return q
        render_ = glassy(mat('render', '#f0dfc2', .75), 'wallf')
        stone = glassy(pbr('stone', 'concrete_wall_008', 1.6, value=.75, sat=.6), 'stonef')
        frame, gl, wood = mat('alub', '#15181c', .35, .6), mat('glz', '#6f8798', .05, coat=1), pbr('teak', 'walnut_veneer', 1.8, value=1.3)
        self.extras = []
        # soil, cut open along the front row of columns
        soil = pbr('soil', 'grey_plaster_02', 2.2, tint='#8a6242', value=1.6)
        soil2 = pbr('soil2', 'grey_plaster_02', 1.6, tint='#6b4a31', value=1.5)
        slab('soil', (-6.6, CY[0] + .02, -1.7), (6.6, 6.2, -.14), soil, .03); slab('soil2', (-6.6, CY[0] - .01, -3.4), (6.6, 6.2, -1.7), soil2, .03)
        slab('turf', (-6.62, CY[0] - .02, -.14), (6.62, 6.22, 0), pbr('grass', 'leafy_grass', 2.4, tint='#7f9f4c', value=1.4), .03)
        slab('pave', (-4.9, CY[0] - .03, -.05), (4.9, 4.2, .05), pbr('paving', 'concrete_pavement', 3, value=1.1, sat=.4), .02)
        r = random.Random(2)
        for i in range(70):  # stones in the cut
            x, z = r.uniform(-6.4, 6.4), r.uniform(-3.2, -.35)
            ball('st', r.uniform(.03, .11), (x, CY[0] + .01, z), pbr('pebble', 'concrete_wall_008', .8, value=1.0), None, (1.3, .5, .8), 12)
        H = self.root
        self.columns, self.footings, self.jackets, self.pads = [], [], [], []
        for y in CY:
            for x in CX:
                g = slab('foot', (x - .75, y - .55, -2.15), (x + .75, y + .55, -1.65), conc, .02, H); self.footings.append(g)
                self.columns.append(slab('col', (x - C, y - C, -1.65), (x + C, y + C, 3 * SH), conc, .012, H))
        slab('tie', (CX[0], CY[0] - .12, -.55), (CX[-1], CY[0] + .12, -.16), conc, .01, H)
        for i in range(3):
            z = i * SH
            slab('deck', (CX[0] - .38, CY[0] - (.38 if i != 1 else 1.0), z + SH - .24), (CX[-1] + .38, CY[2] + .38, z + SH), slabm, .015, H)
            self.storey(z, H, stone if i == 0 else render_, frame, gl, wood, i)
        for a, b in (((CX[0] - .38, CY[0] - .38, 0), (CX[-1] + .38, CY[0] - .26, .55)), ((CX[0] - .38, CY[0] - .38, 0), (CX[0] - .26, CY[2] + .38, .55)), ((CX[-1] + .26, CY[0] - .38, 0), (CX[-1] + .38, CY[2] + .38, .55))):
            self.parapet = [*getattr(self, 'parapet', []), slab('par', (a[0], a[1], 3 * SH), (b[0], b[1], 3 * SH + b[2]), render_, .01, H)]
        steel = mat('rebar', '#5d4a3e', .5, .8)
        self.bars = []
        for y in CY:  # starter bars waiting on the roof
            for x in CX:
                for a in (-.12, .12):
                    for b in (-.12, .12):
                        q = lathe('bar', [(.012, 0), (.012, .95)], steel, H, 8); q.location = (x + a, y + b, 3 * SH); self.bars.append(q)
        # the floor to be added: raw brick between new columns
        N = self.new = empty('new', H)
        z = 3 * SH
        brick = pbr('brk', 'red_brick_03', 1.35, value=2.0, sat=1.1)
        for y in CY:
            for x in CX:
                slab('ncol', (x - C, y - C, z), (x + C, y + C, z + SH), conc, .012, N)
        slab('ndeck', (CX[0] - .38, CY[0] - .38, z + SH - .24), (CX[-1] + .38, CY[2] + .38, z + SH), slabm, .015, N)
        self.rawwalls, self.finewalls = empty('raw', N), empty('fine', N)
        self.storey(z, self.rawwalls, brick, None, None, None, 3); self.storey(z, self.finewalls, render_, frame, gl, wood, 2)
        for a, b in (((CX[0] - .38, CY[0] - .38, 0), (CX[-1] + .38, CY[0] - .26, .55)), ((CX[0] - .38, CY[0] - .38, 0), (CX[0] - .26, CY[2] + .38, .55)), ((CX[-1] + .26, CY[0] - .38, 0), (CX[-1] + .38, CY[2] + .38, .55))):
            slab('npar', (a[0], a[1], z + SH), (b[0], b[1], z + SH + b[2]), render_, .01, self.finewalls)
        # splits in the ground-floor columns and the wall between them
        dark = mat('split', '#0d0a08', .9)
        self.cracks = [crack(3, CX[1] - .02, CY[0] - C - .003, .35, 2.45, .011, dark, H), crack(8, CX[2] + .03, CY[0] - C - .003, .15, 2.1, .009, dark, H), crack(5, CX[1] + .09, CY[0] - C - .003, 1.1, 2.7, .006, dark, H)]
        # strengthening: jackets round the columns, wider pads under them
        new = pbr('newconc', 'concrete_wall_008', 1.6, value=1.9, sat=.15)
        for y in CY:
            for x in CX:
                j = slab('jack', (-C - .10, -C - .10, 0), (C + .10, C + .10, SH - .24 + 1.65), new, .012, H); j.location = (x, y, -1.65); self.jackets.append(j)
                p = slab('pad', (-1.05, -.75, 0), (1.05, .75, .72), new, .02, H); p.location = (x, y, -2.30); self.pads.append(p)
        for o in self.jackets + self.pads:  # slab() leaves the origin mid-box: put it at the foot
            for v in o.data.vertices: v.co.z += (SH - .24 + 1.65) / 2 if o in self.jackets else .36
        tr = asset('jacaranda_tree', (-9.5, 9.5, -3.4), .4, .55)
        self.key = light('key', 'AREA', (-9, -13, 14), (0, 0, 3), 5600, 4, '#fff0dc')
        light('fil', 'AREA', (12, -11, 5), (0, 0, 3), 900, 8, '#dbe6ff'); light('rim', 'AREA', (7, 12, 13), (0, 0, 6), 1700, 5, '#ffe3c0')
        self.glow = [light('in', 'POINT', (x, -1.6, z + 2.2), (0, 0, 0), 0, .25, '#ffb96e') for z in (0, SH, 2 * SH, 3 * SH) for x in (-2.7, 2.7)]
        self.lit = mat('lamp', '#ffbe78', .5, emit=0).node_tree.nodes['Principled BSDF']
        self.lit.inputs['Emission Color'].default_value = srgb('#ffb060')
        self.cam = camera((0, -20, 3), (0, 0, 4), 40)
        self.paper()

    def storey(self, z, parent, wall, frame, gl, wood, kind):
        """Infill between the columns with openings; three bays in front, plain sides."""
        h, y = SH - .24, CY[0]
        t0, t1 = y - .10, y + .06
        for i, (a, b) in enumerate(zip(CX, CX[1:])):
            a, b, mid = a + C, b - C, (a + b) / 2
            door = kind == 0 and i == 1 or kind in (1,) and i == 1
            w, s, t = (.55 if kind == 0 else .85) if door else (.70 if i != 1 else .80), 0 if door else .85, 2.25
            for lo, hi in (((a, t0, z), (mid - w, t1, z + h)), ((mid + w, t0, z), (b, t1, z + h)), ((mid - w, t0, z + t), (mid + w, t1, z + h)), ((mid - w, t0, z), (mid + w, t1, z + s))):
                if hi[2] - lo[2] > .02:
                    slab('inf', lo, hi, wall, .004, parent)
            if frame:
                for lo, hi in (((mid - w, y - .06, z + s), (mid - w + .06, y, z + t)), ((mid + w - .06, y - .06, z + s), (mid + w, y, z + t)), ((mid - w, y - .06, z + t - .06), (mid + w, y, z + t)), ((mid - w, y - .06, z + s), (mid + w, y, z + s + .06)), ((mid - .03, y - .06, z + s), (mid + .03, y, z + t))):
                    slab('fr', lo, hi, frame, .004, parent)
                slab('gl', (mid - w + .05, y - .035, z + s + .05), (mid + w - .05, y - .025, z + t - .05), wood if kind == 0 and i == 1 else mat('lamp', '#7d8f9c', .12, coat=1), .001, parent)
        for x in (CX[0], CX[-1]):
            for a, b in zip(CY, CY[1:]):
                slab('sd', (x - .10, a + C, z), (x + .10, b - C, z + h), wall, .004, parent)
        slab('bk', (CX[0], CY[2] - .08, z), (CX[-1], CY[2] + .08, z + h), wall, .004, parent)
        if kind == 1:  # balcony rail on the first floor
            for i in range(41):
                x = CX[0] - .30 + i * (CX[-1] - CX[0] + .6) / 40
                slab('rl', (x - .012, y - .93, z), (x + .012, y - .905, z + .95), frame, .002, parent)
            slab('rt', (CX[0] - .33, y - .95, z + .93), (CX[-1] + .33, y - .885, z + .98), frame, .004, parent)

    def paper(self):
        """The structural drawing on a table, far off to the side."""
        p = f'{PH}/structure.png'
        W_, H_ = 2000, 2800
        im = Image.new('RGB', (W_, H_), '#f6f2e8'); d = ImageDraw.Draw(im)
        ink, f = '#17335c', ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 46)
        gx, gy = [300, 760, 1240, 1700], [560, 1180, 1800]
        for i, x in enumerate(gx):
            for y in range(330, 2040, 60): d.line((x, y, x, y + 34), fill=ink, width=3)
            d.ellipse((x - 46, 230, x + 46, 322), outline=ink, width=5); d.text((x, 276), 'ABCD'[i], font=f, fill=ink, anchor='mm')
        for i, y in enumerate(gy):
            for x in range(200, 1840, 60): d.line((x, y, x + 34, y), fill=ink, width=3)
            d.ellipse((96, y - 46, 188, y + 46), outline=ink, width=5); d.text((142, y), '123'[i], font=f, fill=ink, anchor='mm')
        for y in gy:
            d.rectangle((gx[0], y - 16, gx[-1], y + 16), outline=ink, width=4)
        for x in gx:
            d.rectangle((x - 16, gy[0], x + 16, gy[-1]), outline=ink, width=4)
            for y in gy:
                d.rectangle((x - 105, y - 88, x + 105, y + 88), outline=ink, width=6); d.rectangle((x - 40, y - 40, x + 40, y + 40), fill=ink)
        for a, b in zip(gx, gx[1:]):
            d.line((a, 2060, b, 2060), fill=ink, width=4)
            for q in (a, b): d.line((q - 16, 2076, q + 16, 2044), fill=ink, width=6)
        d.rectangle((60, 60, W_ - 60, H_ - 60), outline=ink, width=8)
        for i, x in enumerate((420, 1000, 1580)):  # footing sections
            d.rectangle((x - 190, 2540, x + 190, 2620), outline=ink, width=6); d.rectangle((x - 50, 2270, x + 50, 2540), outline=ink, width=6)
            for k in range(-3, 4): d.ellipse((x + k * 50 - 9, 2588, x + k * 50 + 9, 2606), fill=ink)
            for k in range(6): d.line((x - 42, 2300 + k * 42, x + 42, 2300 + k * 42), fill=ink, width=4)
        im.save(p)
        g = self.desk = empty('desk', None, (60, 0, 0))
        slab('top', (-3, -3, -.06), (3, 3, 0), pbr('walnut', 'walnut_veneer', 1.1, coat=.2, value=.9), .01, g)
        q = decal('dr', p, 1.0, 1.4, .7, g, (0, 0, .004), (0, 0, 0))
        slab('scale', (-.02, -.012, 0), (.30, .012, .010), mat('ruler', '#e9e6df', .4), .003, g).location = Vector((.10, -.47, .012))
        red = mat('redp', RED, .5)
        self.marks = []
        gxm, gym = [(x / W_ - .5) * 1.0 for x in gx], [(.5 - y / H_) * 1.4 for y in gy]
        for x, y in ((gxm[1], gym[1]), (gxm[2], gym[1]), (gxm[1], gym[2])):
            seg = []
            for i in range(40):
                a0, a1 = 1.2 + i / 40 * 6.6, 1.2 + (i + 1) / 40 * 6.6
                rr = .088 + .004 * math.sin(i * .5)
                pt = lambda a, r_: (x + math.cos(a) * r_ * 1.05, y + math.sin(a) * r_, .0062)
                seg.append(mesh('mk', [pt(a0, rr), pt(a0, rr + .006), pt(a1, rr + .006), pt(a1, rr)], [(0, 1, 2, 3)], red, g, False))
            self.marks.append((seg, x, y))
        pen = self.pen = empty('pen', g); pen.scale = (1.7,) * 3
        lathe('pn', [(.0004, 0), (.004, .020), (.0045, .021), (.0045, .19), (.001, .19)], red, pen, 6)
        lathe('pt', [(.0002, -.001), (.0016, .008)], mat('blk', '#101114', .35, .3), pen, 12)
        lathe('pw', [(.0012, .006), (.0042, .021)], mat('cedar', '#d9b07c', .7), pen, 6)
        light('dl', 'AREA', (58.4, 1.4, 2.0), (60, 0, 0), 55, 1.0, '#fff1dc')

    # ---- states ----
    def state(self, new=None, raw=True, seen=1, cracks=0, sink=0, jacket=0, lit=0):
        """new: metres the added floor hangs above its place (None: not there)."""
        for o in [self.new, *self.new.children_recursive]: o.hide_render = new is None
        if new is not None:
            for o in self.rawwalls.children_recursive: o.hide_render = not raw
            for o in self.finewalls.children_recursive: o.hide_render = raw
            self.new.location.z = new
        for o in self.bars: o.hide_render = new is not None and new < .02
        for o in self.parapet: o.hide_render = new is not None and new < .6
        for k in self.seen: k.default_value = seen
        for c in self.cracks:
            for i, o in enumerate(c): o.hide_render = i >= cracks * len(c)
        self.root.rotation_euler, self.root.location = (0, .040 * sink, 0), (0, 0, -.20 * sink)
        for i, (j, p) in enumerate(zip(self.jackets, self.pads)):
            a, b = inout(jacket * 1.6 - (i % 4) * .1), inout(jacket * 1.9)
            j.hide_render, p.hide_render = a <= 0 or cracks > 0, b <= 0
            j.scale, p.scale = (1, 1, max(.001, a)), (.72 + .28 * b, .74 + .26 * b, max(.001, b))
        for l in self.glow: l.data.energy = 60 * lit
        self.lit.inputs['Emission Strength'].default_value = 1.7 * lit
        self.key.data.energy = 5600 * (1 - .42 * lit)

    def look(self, c, at, lens):
        self.cam.location = c
        self.cam.rotation_euler = (Vector(at) - Vector(c)).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens = lens

    def at(self, one, u):
        k = inout(u / SECS[one])
        mix = lambda a, b: Vector(a).lerp(Vector(b), k)
        if one == 'hook':
            d = 7.0 - 4.6 * ease(u / 1.6)  # comes down and is stopped short
            self.state(new=d + .05 * math.sin(u * 2.4))
            self.look(mix((-10.5, -25, 6.5), (-9.2, -24, 6.8)), (0, 0, 5.7), 34)
        elif one == 'base':
            self.state(seen=1 - .93 * inout((u - 1.6) / .8))
            self.look(mix((-8.5, -21.5, 6.4), (-5.6, -17.0, 1.4)), mix((0, 0, 4.6), (0, 0, 1.7)), 34)
        elif one == 'crack':
            z = max(0, 5 * (1 - min(1, u / .62) ** 2))
            hit = math.exp(-max(0, u - .62) * 9) * .05 * math.sin((u - .62) * 60) if u > .62 else 0
            self.state(new=z, cracks=inout((u - 1.05) / 1.5))
            j = inout((u - .70) / .75)
            self.look(Vector((-8.6, -23, 7.2)).lerp(Vector((-2.2, -7.3, 1.55)), j) + Vector((0, 0, hit)), Vector((0, 0, 6.2 + hit)).lerp(Vector((-.70, CY[0], 1.45)), j), 34)
        elif one == 'sink':
            self.state(new=0, cracks=1, sink=inout((u - .10) / 1.1))
            self.look(mix((4.8, -13.5, -.1), (5.4, -14.3, .1)), mix((1.9, CY[0], .1), (1.7, CY[0], .3)), 34)
        elif one == 'paper':
            self.state()
            x0, y0 = 60, 0
            i = min(2, int(max(0, u - .35) / .8)); p = min(1, max(0, u - .35 - i * .8) / .58)
            for a, (seg, mx, my) in enumerate(self.marks):
                for b, o in enumerate(seg): o.hide_render = not (a < i or a == i and u > .35 and b < p * 40)
            seg, mx, my = self.marks[i]
            a = 1.2 + p * 6.6
            nx, ny = (self.marks[i + 1][1:] if i < 2 else (mx + .1, my - .1))
            g = inout((u - .35 - i * .8 - .58) / .22) if p >= 1 else 0
            tip = Vector((mx + math.cos(a) * .096, my + math.sin(a) * .091, .006)).lerp(Vector((nx + math.cos(1.2) * .096, ny + math.sin(1.2) * .091, .006)), g) + Vector((0, 0, .03 * math.sin(math.pi * g)))
            self.pen.location, self.pen.rotation_euler = tip, (.30, .62, 0)
            self.look(mix((x0 + .10, -.92, .95), (x0 + .02, -.74, .86)), mix((x0 - .0, .02, 0), (x0 - .01, .0, 0)), 34)
        elif one == 'check':
            self.state(seen=.07 + .0 * u, jacket=inout((u - 1.75) / 1.8))
            self.look(mix((7.4, -18.5, 2.6), (5.0, -16.6, 1.6)), mix((0, 0, 1.9), (0, 0, 1.4)), 34)
        elif one == 'right':
            z = 6.0 * (1 - ease((u - .15) / 1.5))
            self.state(new=z, raw=u < 2.25, seen=1, jacket=1, lit=inout((u - 2.5) / .8))
            self.look(mix((9.4, -24.5, 5.6), (8.4, -24.0, 6.6)), (0, 0, 5.9), 34)
        elif one == 'end':
            self.state(new=0, raw=False, jacket=1, lit=1)
            self.look(mix((-8.4, -25.5, 4.4), (-4.4, -26.6, 5.6)), (0, 0, 5.6), 34)


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    s = Site()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                s.at(one, f / FPS)
                render(p)
