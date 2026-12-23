"""«الحيطة دي وراها إيه؟»: a finished wall opens to show the water, power and air-conditioning lines inside it.

    python3 scripts/film/wall.py <out dir> <pct> <samples> <shot[,shot]> [step]     shots open, close, nail, phone, half; frames already there are skipped
"""
import sys
from PIL import Image, ImageDraw, ImageFont
import room as R
from room import *
from mathutils import Quaternion
from mistakes import thin

Y = 0.0        # face of the paint; the brick starts 3.6 cm behind it
T = .036
CEIL = 2.86
NAIL = Vector((-.50, Y, 1.60))
SECS = {'open': 6.38, 'close': 2.6, 'nail': 3.5, 'phone': 4.65, 'half': 3.4}


def skin(kind):
    """Plaster and paint that open and close. 'z' and 'x' wipe along an axis with a troweled edge; 'r' opens a hole round the nail."""
    m = plastered('skin', {'z': 2, 'x': 0, 'r': 2}[kind], *{'z': (0, CEIL), 'x': (-1.0, 1.0), 'r': (0, 1)}[kind], '#ddd3c2')
    n, l = m.node_tree.nodes, m.node_tree.links
    clear = n.new('ShaderNodeBsdfTransparent')
    first = next(q for q in n if q.type == 'MIX_SHADER' and q.inputs[1].links[0].from_node.type == 'BSDF_PRINCIPLED')
    l.new(clear.outputs[0], first.inputs[1])
    if kind == 'r':  # distance from the nail in place of height
        d = n.new('ShaderNodeVectorMath'); d.operation = 'DISTANCE'
        d.inputs[1].default_value = NAIL
        l.new(n.new('ShaderNodeNewGeometry').outputs['Position'], d.inputs[0])
        sep = next(q for q in n if q.type == 'SEPXYZ')
        inv = n.new('ShaderNodeMath'); inv.operation, inv.inputs[0].default_value = 'SUBTRACT', 1
        l.new(d.outputs['Value'], inv.inputs[1])
        for k in list(sep.outputs[2].links):
            l.new(inv.outputs[0], k.to_socket)
    return m


def pipe(name, r, pts, m, bend=.05):
    """A pipe through the points with rounded corners, as a poly curve."""
    out = [Vector(pts[0])]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = map(Vector, (a, b, c))
        p, q = b + (a - b).normalized() * bend, b + (c - b).normalized() * bend
        out += [(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t) for t in [i / 8 for i in range(9)]]
    out.append(Vector(pts[-1]))
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', r, 6, True
    s = cu.splines.new('POLY'); s.points.add(len(out) - 1)
    for p, q in zip(s.points, out):
        p.co = (*q, 1)
    s.use_smooth = True
    return link(bpy.data.objects.new(name, cu), None, m)


def corrugated(name, r, pts, m, bend=.12):
    """Ribbed electrical conduit: the same path, with the radius going up and down."""
    ob = pipe(name, r, pts, m, bend)
    s = ob.data.splines[0]
    P = [Vector(p.co[:3]) for p in s.points]
    step, dense, carry = .0024, [], 0
    for a, b in zip(P, P[1:]):
        L = (b - a).length
        d = carry
        while d < L:
            dense.append(a + (b - a) * d / L); d += step
        carry = d - L
    ob.data.splines.clear()
    s = ob.data.splines.new('POLY'); s.points.add(len(dense) - 1)
    for i, (p, q) in enumerate(zip(s.points, dense)):
        p.co, p.radius = (*q, 1), (.86, 1, 1, .86)[i % 4]
    ob.data.bevel_resolution = 4
    return ob


def tape_picture(path):
    im = Image.new('RGB', (150, 10000), '#f2c21a')
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(next(p for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(p)), 44)
    for mm in range(0, 2500, 5):  # 4 px a millimetre
        y = 10000 - mm * 4
        w = 70 if mm % 50 == 0 else 34 if mm % 10 == 0 else 20
        d.rectangle((0, y - 1, w, y + 2), fill='#15120a')
        if mm % 50 == 0 and mm:
            d.text((146, y - 6), str(mm // 10), font=f, fill='#c3131a' if mm % 100 == 0 else '#15120a', anchor='rb')
    im.save(path)


def spray():
    """Water in the air: tiny drops that scatter the light, so they read white and half see-through on any background."""
    m = bpy.data.materials.new('spray')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    tr, df, gl, em, a, b, c, out = (n.new('ShaderNode' + k) for k in ('BsdfTransparent', 'BsdfDiffuse', 'BsdfGlossy', 'Emission', 'MixShader', 'MixShader', 'MixShader', 'OutputMaterial'))
    df.inputs[0].default_value, em.inputs[0].default_value = (.93, .96, 1, 1), (.90, .95, 1, 1)
    em.inputs[1].default_value, gl.inputs['Roughness'].default_value = .75, .08
    a.inputs[0].default_value, b.inputs[0].default_value, c.inputs[0].default_value = .45, .25, .62
    l.new(df.outputs[0], a.inputs[1]); l.new(em.outputs[0], a.inputs[2])
    l.new(a.outputs[0], b.inputs[1]); l.new(gl.outputs[0], b.inputs[2])
    l.new(tr.outputs[0], c.inputs[1]); l.new(b.outputs[0], c.inputs[2]); l.new(c.outputs[0], out.inputs[0])
    return m


class Wall:
    def __init__(self, shot):
        self.shot = shot
        raw = shot == 'phone'
        sky()
        brick, conc = pbr('brickw', 'red_brick_03', 1.35, value=2.0, sat=1.1), pbr('conc', 'concrete_wall_008', 2.4, value=1.15)
        slab('brick', (-2.2, Y + T, 0), (2.2, Y + .2, CEIL + .3), brick)
        if not raw:
            kind = {'open': 'z', 'close': 'z', 'nail': 'r', 'half': 'x'}[shot]
            m = skin(kind)
            self.k = m.node_tree.nodes['k'].outputs[0]
            v = [(-2.2, Y, 0), (2.2, Y, 0), (2.2, Y, CEIL + .1), (-2.2, Y, CEIL + .1)]
            q = mesh('skin', v, [(0, 1, 2, 3)], m, None, False)
            u = q.data.uv_layers.new(name='u')
            for i, p in enumerate(v):
                u.data[i].uv = (p[0], p[2])
        side = pbr('sidep', 'grey_plaster_02', 2, value=1.2) if raw else mat('paint', '#e6dece', .65)
        slab('R', (1.75, -4.5, 0), (1.95, .1, CEIL + .1), side)
        # a window in the left wall lets the sun rake across
        for a, b in (((-2.0, -4.5, 0), (-1.8, -2.35, 3)), ((-2.0, -.75, 0), (-1.8, .1, 3)), ((-2.0, -2.35, 0), (-1.8, -.75, .85)), ((-2.0, -2.35, 2.55), (-1.8, -.75, 3)), ((-1.93, -1.57, .85), (-1.88, -1.53, 2.55))):
            slab('L', a, b, side)
        slab('ceil', (-2.0, -4.5, CEIL), (1.95, Y + (T if raw else 0), CEIL + .2), conc if raw else mat('gyp', '#f3efe8', .7))
        slab('screed', (-2.0, -4.5, -.12), (1.95, .1, 0), pbr('screed', 'concrete_floor_worn_001', 2.2, value=1.9))
        self.lines()
        if not raw:
            self.finished()
        self.sun = light('sun', 'SUN', (-4, -3.0, 3.6), (0, .2, .9), 3.6, .02, '#ffd9ad')
        self.win = light('win', 'AREA', (-1.75, -1.55, 1.7), (0, 0, 1.4), 46, 1.5, '#dbe7ff')
        self.fill = light('fill', 'AREA', (.4, -4.2, 2.2), (0, 0, 1.4), 60, 2.6, '#fff3e4')
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .7
        self.cam = camera((0, -2.6, 1.6), (0, 0, 1.6), 30)
        self.dof = self.cam.data.dof
        self.dof.use_dof, self.dof.focus_distance, self.dof.aperture_fstop = True, 2.5, 5.6
        getattr(self, 'set_' + shot, lambda: None)()

    def lines(self):
        """What the wall hides: water, power, air conditioning."""
        cut = pbr('chase', 'grey_plaster_02', 1.2, value=.62)
        def chase(x0, x1, z0, z1, d=.003):
            slab('ch', (x0, Y + T - d, z0), (x1, Y + T + .05, z1), cut, .001)
        y = Y + .021
        cold, hot = mat('ppr', '#1f9d5a', .38, coat=.2), mat('ppr', '#1f9d5a', .38, coat=.2)
        # polypropylene water lines: up from the floor, across to the bathroom behind
        chase(-.60, -.33, 0, 2.02); chase(-1.8, -.33, 1.88, 2.14, .002)
        pipe('cold', .0125, [(-.50, y, -.1), (-.50, y, 1.95), (-1.8, y, 1.95)], cold, .016)
        pipe('hot', .0125, [(-.42, y, -.1), (-.42, y, 2.06), (-1.8, y, 2.06)], hot, .016)
        def ring(at, rot, r=.0175, h=.034):
            q = lathe('fit', [(.012, -h / 2), (r - .001, -h / 2), (r, -h / 2 + .002), (r, h / 2 - .002), (r - .001, h / 2), (.012, h / 2)], cold, None, 32)
            q.location, q.rotation_euler = at, rot
        for x, top in ((-.50, 1.95), (-.42, 2.06)):
            ring((x, y, top - .022), (0, 0, 0)); ring((x - .022, y, top), (0, math.pi / 2, 0)); ball('elb', .0182, (x, y, top), cold)
            ring((x, y, .92), (0, 0, 0))
        stripe = mat('hotline', '#d8232a', .5)
        slab('hl', (-.4222, y - .0129, 0), (-.4178, y - .012, 2.03), stripe, .0002)
        clip = mat('clip', '#d9dcdd', .5)
        for z in (.45, 1.28, 1.74):
            slab('clip', (-.535, y - .016, z), (-.385, y - .0125, z + .022), clip, .001)
        # ribbed conduits from the ceiling to the switch and the sockets
        chase(.50, .74, 1.30, CEIL); chase(.56, .68, .50, 1.22)
        for i, (x, c, end) in enumerate(((.55, '#e8861c', 1.33), (.60, '#2a63b8', 1.33), (.65, '#e8861c', 1.33), (.70, '#2a63b8', 1.33))):
            corrugated('cd', .0105, [(x + .01 * (i - 1.5), y, CEIL + .1), (x, y, 1.9), (.585 + i * .022, y, end)], mat('cd' + c, c, .45), .10)
        for x, c in ((.60, '#e8861c'), (.64, '#2a63b8')):
            corrugated('cd2', .0105, [(x, y, 1.24), (x + .006, y, .9), (x, y, .52)], mat('cd' + c, c, .45), .10)
        bx, dark = mat('boxb', '#dfe3e6', .5), mat('hole', '#0a0a0a', .8)
        for z, w in ((1.28, .075), (.47, .075)):
            slab('bx', (.62 - w, Y + .005, z - .045), (.62 + w, Y + .05, z + .045), bx, .004)
            slab('bh', (.62 - w + .006, Y + .004, z - .039), (.62 + w - .006, Y + .006, z + .039), dark, .001)
            for i, c in enumerate(('#c62828', '#1c3f94', '#2e8b57', '#111111')):
                pipe('wire', .0022, [(.62 - .04 + i * .027, Y + .006, z - .03), (.62 - .045 + i * .03, Y + .0035, z), (.62 - .035 + i * .024, Y + .006, z + .028)], mat('w' + c, c, .4), .02)
        # insulated copper pair and the drain, down from the indoor unit
        chase(.02, .27, .0, 2.24)
        foam, white, cop = mat('foam', '#1b1d20', .85), mat('foamw', '#eef0ee', .8), mat('copper', '#c8743a', .25, 1)
        a = pipe('ac1', .0165, [(.08, y - .001, -.1), (.08, y - .001, 2.24)], white)
        b = pipe('ac2', .0165, [(.13, y - .001, -.1), (.13, y - .001, 2.24)], foam)
        pipe('dr', .0115, [(.20, y, -.1), (.20, y, 2.24)], mat('pvc', '#c9ced2', .4, coat=.3))
        for x, r in ((.08, .006), (.13, .009)):
            pipe('cu', r, [(x, y, 2.22), (x, y, 2.32), (x + .14, y, 2.36)], cop, .04)
        for z in (.55, 1.12, 1.70):
            slab('band', (.055, y - .0185, z), (.222, y - .0155, z + .03), mat('strap', '#b9bec2', .35, .8), .001)

    def finished(self):
        white = mat('acw', '#f6f6f4', .32, coat=.3)
        g = empty('ac', None, (.36, Y, 2.24))
        prism('ab', [(-.42, -.14), (.42, -.14), (.42, .14), (-.42, .14)], -.20, -.001, white, g, .035, 6)
        slab('av', (-.37, -.196, -.128), (.37, -.10, -.106), mat('acd', '#2b2f33', .5), .002, g)
        slab('af', (-.38, -.206, -.105), (.38, -.196, -.098), mat('acg', '#c4c8ca', .4), .001, g)
        plate = mat('plate', '#fbfbf9', .3, coat=.2)
        for z in (1.28, .47):
            slab('pl', (.62 - .065, Y - .009, z - .042), (.62 + .065, Y - .0005, z + .042), plate, .003)
            for i in range(3 if z > 1 else 0):
                slab('ky', (.62 - .056 + i * .038, Y - .013, z - .032), (.62 - .056 + i * .038 + .035, Y - .008, z + .032), plate, .002)
            if z < 1:
                for s in (-.018, .018):
                    q = lathe('ho', [(.001, 0), (.0045, 0)], mat('hole', '#0a0a0a', .8), None, 16)
                    q.location, q.rotation_euler = (.62 + s, Y - .0095, z), (math.pi / 2, 0, 0)
        slab('sk', (-1.8, Y - .014, 0), (1.75, Y, .09), mat('skirt', '#f6f2ec', .5), .003)
        par = pbr('parquet', 'herringbone_parquet', 1.6, coat=.3, value=1.25, sat=.72)
        slab('fl', (-1.8, -4.5, .001), (1.75, Y, .012), par, .0005)
        if self.shot != 'nail':
            asset('modern_wooden_cabinet', (-.10, -.25, .012), 0, .92)
            asset('ceramic_vase_03', (-.62, -.25, .65), .3, .9)
            asset('pachira_aquatica_01', (1.22, -.55, .30), .4, .8, '_d', -4.0)
            lathe('potx', [(.001, 0), (.15, 0), (.17, .02), (.20, .33), (.185, .33), (.17, .30), (.001, .30)], mat('pot', '#e9e6e0', .5), None, 48).location = (1.22, -.55, .012)

    # ---- the nail ----
    def set_nail(self):
        steel, wood = mat('steeln', '#b8bcc0', .25, 1), pbr('walnut', 'walnut_veneer', .6, rough=.4, value=1.5)
        self.nail = empty('nail', None, NAIL)
        q = lathe('nl', [(.0002, 0), (.0030, .010), (.0030, .068), (.0075, .069), (.0075, .0715), (.001, .072)], steel, self.nail, 24)
        q.rotation_euler = (math.pi / 2, 0, 0)
        h = self.hammer = empty('hammer')  # pivot at the grip's end; the face lands on the nail's head
        # built standing: handle along -x from the head at x=0, face towards +y
        k = lathe('face', [(.001, .046), (.0125, .046), (.0135, .044), (.0135, .030), (.010, .022), (.012, .012), (.014, -.012), (.010, -.026), (.004, -.062), (.001, -.063)], steel, h, 40)
        k.rotation_euler = (-math.pi / 2, 0, 0)
        d = lathe('han', [(.001, -.018), (.008, -.018), (.0085, .0), (.0085, .10), (.0125, .17), (.0135, .26), (.012, .30), (.001, .302)], wood, h, 32, (1, 1, 1))
        d.rotation_euler = (0, math.radians(118), 0)
        water = spray()
        self.drops = []
        r = random.Random(7)
        jets = [Vector((r.uniform(-.75, .55), -r.uniform(1.2, 2.3), r.uniform(.2, 1.5))) for _ in range(6)]  # it leaves as a few hard jets and breaks up
        N = 1700
        for i in range(N):
            v = jets[i % 6] * r.uniform(.86, 1.08) + Vector([r.gauss(0, .09) for _ in range(3)]) if i % 5 else Vector((r.gauss(0, .6), -r.uniform(.6, 2.4), r.uniform(-.2, 1.5)))
            o = ball('dr', 1, (0, 0, 0), water, None, (1, 1, 1), 8)
            self.drops.append((o, v, r.random(), min(.0026, .0005 + r.expovariate(1700))))
        self.dof.aperture_fstop = 4

    def nail_at(self, u):
        hits = (.70, 1.22, 1.70)
        depth = sum((.014, .014, .016)[i] * ease((u - h) / .05) for i, h in enumerate(hits))
        self.nail.location = NAIL + Vector((0, depth - .004, 0))
        head = NAIL.y + depth - .004 - .072
        # the hammer draws back and falls on each hit, then leaves
        ang = 0
        for a, h in zip((.12, .78, 1.30), hits):
            if a <= u < h:
                k = (u - a) / (h - a)
                ang = .95 * (math.sin(k / .72 * math.pi / 2) if k < .72 else 1 - ((k - .72) / .28) ** 2)
        if u < .12:
            ang = 0
        off = inout((u - 1.78) / .35)
        grip = Vector((.265, 0, -.141))  # from the head; the swing turns about it
        q = Quaternion((.47, 0, .883), ang * .8)
        self.hammer.rotation_euler = q.to_euler()
        self.hammer.location = Vector((NAIL.x, head - .046, NAIL.z)) + grip - q @ grip + Vector((.40, -.40, -.45)) * off
        self.k.default_value = 1.4 - .92 * inout((u - 1.72) / .5)
        t0 = 1.95
        for o, v, ph, rad in self.drops:
            life = .55
            t = u - t0 - ph * life
            o.hide_render = t < 0
            if t < 0:
                continue
            t %= life
            o.location = NAIL + Vector((0, -.012, 0)) + v * t * .8 + Vector((0, 0, -4.9)) * t * t
            vv = v * .8 + Vector((0, 0, -9.8)) * t
            o.rotation_euler = vv.to_track_quat('Z', 'Y').to_euler()
            q = rad * min(1, .5 + t * 4)
            o.scale = (q, q, q * (1 + vv.length * 2.2))
        k = inout(u / 3.35)
        shake = sum(math.exp(-(u - h) * 16) * .004 for h in hits if u >= h)
        c = Vector((NAIL.x + .34 - .10 * k, -.92 + .06 * k, NAIL.z + .13 + shake))
        self.look(c, Vector((NAIL.x + .015, 0, NAIL.z + .035 + shake)), 34)
        self.dof.focus_distance = (NAIL - c).length

    # ---- filming the wall ----
    def set_phone(self):
        body, scr = mat('phone', '#15171b', .25, .9, coat=.4), mat('bezel', '#050506', .15, coat=1)
        g = self.phone = empty('phone')
        w, h, b = .078, .163, .0042
        def ringed(n, w, h, r, t, y0, y1, m):
            v, f = [], []
            def loop(w, h, r):
                return [(sx * (w / 2 - r) + r * math.cos(a), sz * (h / 2 - r) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in [math.pi / 2 * (a0 + i / 8) for i in range(9)]]
            o, i_ = loop(w, h, r), loop(w - 2 * t, h - 2 * t, r - t)
            N = len(o)
            for y in (y0, y1):
                v += [(x, y, z) for x, z in o] + [(x, y, z) for x, z in i_]
            for i in range(N):
                j = (i + 1) % N
                f += [(i, j, N + j, N + i), (2 * N + i, 3 * N + i, 3 * N + j, 2 * N + j), (i, 2 * N + i, 2 * N + j, j), (N + i, N + j, 3 * N + j, 3 * N + i)]
            q = mesh(n, v, f, m, g, False)
            q.modifiers.new('b', 'BEVEL').width = .0006
        ringed('body', w, h, .0125, .0022, -.0040, .0040, body)
        ringed('bez', w - .004, h - .004, .0108, .0034, -.0042, -.0030, scr)
        dim = bpy.data.materials.new('dim')  # everything outside the phone falls back a little
        dim.use_nodes = True
        dn = dim.node_tree; dn.nodes.clear()
        dt = dn.nodes.new('ShaderNodeBsdfTransparent'); dt.inputs[0].default_value = (.30, .32, .36, 1)
        dn.links.new(dt.outputs[0], dn.nodes.new('ShaderNodeOutputMaterial').inputs[0])
        x, z, B = w / 2 - .002, h / 2 - .002, .6
        self.dim = mesh('dim', [(-B, 0, -B), (B, 0, -B), (B, 0, B), (-B, 0, B), (-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], dim, g, False)
        self.dim.visible_shadow = self.dim.visible_diffuse = False
        for z, l_ in ((.030, .016), (.006, .010), (-.010, .010)):
            slab('btn', (w / 2 - .0005, -.0016, z), (w / 2 + .0009, .0016, z + l_), body, .0004, g)
        p = f'{ROOT}/assets/ph/tape.png'
        tape_picture(p)
        self.tape = empty('tape', None, (.36, Y - .004, 0))
        self.strip = decal('strip', p, .036, 2.5, .4, None, (0, 0, 0))
        self.strip.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
        case = empty('case', None, (.36, Y - .030, .035))
        prism('cs', [(-.036, -.033), (.036, -.033), (.036, .034), (-.036, .034)], -.022, .022, mat('casey', '#e9b714', .4, coat=.2), case, .010, 4)
        prism('cs2', [(-.024, -.021), (.024, -.021), (.024, .022), (-.024, .022)], -.0245, -.020, mat('blk', '#101114', .35, .3), case, .008, 4)
        slab('hook', (-.013, -.004, -.001), (.013, .002, .001), mat('steeln', '#b8bcc0', .25, 1), .0003, self.tape)

    def phone_at(self, u):
        k, up = inout(u / 4.65), ease((u - 3.05) / .8)
        top = .06 + 2.10 * up
        self.strip.location = (.36, Y - .004, top - 1.25)
        self.tape.location.z = top
        self.strip.rotation_euler = (math.pi / 2, 0, 0)
        c = Vector((-.10 + .26 * k, -2.70 + .55 * k, 1.50))
        self.look(c, Vector((-.06 + .24 * k, 0, 1.40)), 29)
        come = 1 - ease((u - .05) / .8)
        a = inout((u - 1.5) / 1.8)
        d = Vector((-.040 + .052 * a + .003 * math.sin(u * 1.7), .235, -.012 + .002 * math.sin(u * 2.3) - .30 * come))
        q = self.cam.rotation_euler.to_quaternion()
        self.phone.location = c + q @ Vector((d.x, d.z, -d.y))
        self.phone.rotation_euler = (q @ Euler((-math.pi / 2, 0, 0)).to_quaternion() @ Euler((0, .02 * math.sin(u * 1.3), .06 * (1 - a) - .03)).to_quaternion()).to_euler()
        self.dof.focus_distance, self.dof.aperture_fstop = 2.6, 9

    def look(self, c, at, lens):
        self.cam.location = c
        self.cam.rotation_euler = (at - c).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens = lens

    # ---- the wide shots ----
    def open_at(self, u):
        self.k.default_value = 1.25 - 1.45 * inout((u - 1.25) / 1.15)
        # wide, then along the lines as each is named: water, power, air conditioning
        keys = [(0, (.10, -2.72, 1.62), (.02, 0, 1.55), 27), (1.9, (.06, -2.62, 1.62), (0, 0, 1.55), 27), (2.75, (-.30, -1.30, 1.50), (-.42, 0, 1.52), 27),
                (3.65, (-.22, -1.24, 1.55), (-.40, 0, 1.56), 27), (4.15, (.42, -1.18, 1.52), (.60, 0, 1.55), 27), (4.80, (.44, -1.14, 1.55), (.60, 0, 1.58), 27), (5.3, (.22, -1.42, 1.58), (.16, 0, 1.72), 27), (5.95, (.18, -1.40, 1.60), (.16, 0, 1.74), 27)]
        for a, b in zip(keys, keys[1:]):
            if a[0] <= u <= b[0] or b is keys[-1]:
                k = inout((u - a[0]) / (b[0] - a[0]))
                c, at = Vector(a[1]).lerp(Vector(b[1]), k), Vector(a[2]).lerp(Vector(b[2]), k)
                self.look(c, at, 27)
                self.dof.focus_distance = -c.y
                break

    def close_at(self, u):
        self.k.default_value = -.2 + 1.45 * inout(u / 2.0)
        k = inout(u / 2.55)
        self.look(Vector((.20 - .12 * k, -2.55 - .15 * k, 1.60)), Vector((.02, 0, 1.55)), 27)
        self.dof.focus_distance = 2.6

    def half_at(self, u):
        self.k.default_value = .50 + .10 * inout(u / 3.5)
        k = inout(u / 3.5)
        self.look(Vector((-.12 + .22 * k, -2.70, 1.62)), Vector((.0, 0, 1.55)), 27)
        self.dof.focus_distance = 2.7

    def at(self, u):
        getattr(self, self.shot + '_at')(u)


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    only = [int(x) for x in sys.argv[5][2:].split(',')] if len(sys.argv) > 5 and sys.argv[5].startswith('f=') else None
    step = int(sys.argv[5]) if len(sys.argv) > 5 and not only else 1
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        todo = [f for f in (only or range(step - 1, round(SECS[one] * FPS), step)) if not os.path.exists(f'{out}/{one}/f{f:04d}.png')]
        if not todo:
            continue
        R.setup(pct, samples)
        bpy.context.scene.cycles.transparent_max_bounces = 12
        s = Wall(one)
        for f in todo:
            s.at(f / FPS)
            render(f'{out}/{one}/f{f:04d}.png')
