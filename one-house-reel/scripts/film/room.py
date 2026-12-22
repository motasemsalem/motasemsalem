"""One flat, from bare brick to handover, in a single camera move. Real scanned materials and furniture (Poly Haven, CC0; run fetch.py first).

    python3 scripts/film/room.py <out dir> <pct> <samples> t=1.5,4,8        stills at those seconds
    python3 scripts/film/room.py <out dir> <pct> <samples> <first> <last>   frames at 24 fps, skipping ones already there
"""
import math, os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../mascot'))
from beeto import *
from mathutils import Euler

PH = f'{ROOT}/assets/ph'
FPS, LENGTH = 24, 9.0
W, BACK, FRONT, H = 2.4, 3.2, -4.6, 3.1  # half width, back wall, open end behind the camera, slab height
rnd = random.Random(4)
MOVES = []  # (object, rest, start, duration, offset, kind)


def ease(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 4


def inout(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def move(ob, start, dur, off, spin=0):
    MOVES.append((ob, ob.location.copy(), ob.rotation_euler.z, start, dur, Vector(off), spin))
    return ob


def tex(nt, folder, scale, uv):
    """Poly Haven colour, roughness and normal wired to a Principled shader; returns the shader."""
    n, l = nt.nodes, nt.links
    b = n.new('ShaderNodeBsdfPrincipled')
    mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1 / scale,) * 3
    l.new(uv, mp.inputs[0])
    for f, sock, cs in (('diff', 'Base Color', 'sRGB'), ('rough', 'Roughness', 'Non-Color'), ('nor', None, 'Non-Color')):
        p = f'{PH}/{folder}/{f}.jpg'
        if not os.path.exists(p):
            continue
        i = n.new('ShaderNodeTexImage')
        i.image = bpy.data.images.load(p, check_existing=True)
        i.image.colorspace_settings.name = cs
        l.new(mp.outputs[0], i.inputs[0])
        if sock:
            l.new(i.outputs[0], b.inputs[sock])
        else:
            nm = n.new('ShaderNodeNormalMap')
            l.new(i.outputs[0], nm.inputs['Color'])
            l.new(nm.outputs[0], b.inputs['Normal'])
    return b


def pbr(name, folder, scale=1, tint=None, coat=0, rough=None, value=1, sat=1):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    b = tex(nt, folder, scale, nt.nodes.new('ShaderNodeTexCoord').outputs['UV'])
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .12
    src = b.inputs['Base Color'].links[0].from_socket
    hs = nt.nodes.new('ShaderNodeHueSaturation')
    hs.inputs['Value'].default_value = value
    hs.inputs['Saturation'].default_value = sat
    if tint:  # keep the weave, change the colour
        hs.inputs['Saturation'].default_value = 0
        mx = nt.nodes.new('ShaderNodeMix')
        mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
        mx.inputs[0].default_value = 1
        nt.links.new(src, hs.inputs['Color'])
        nt.links.new(hs.outputs[0], mx.inputs[6])
        mx.inputs[7].default_value = srgb(tint)
        nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    else:
        nt.links.new(src, hs.inputs['Color'])
        nt.links.new(hs.outputs[0], b.inputs['Base Color'])
    if rough is not None:
        for k in list(b.inputs['Roughness'].links):
            nt.links.remove(k)
        b.inputs['Roughness'].default_value = rough
    nt.links.new(b.outputs[0], nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m


def plastered(name, axis, lo, hi, paint):
    """Brick that is plastered and painted as its 'k' value goes 0..1 along an axis, with a troweled, uneven edge and a grey wet band ahead of the paint."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n, l = nt.nodes, nt.links
    n.clear()
    uv = n.new('ShaderNodeTexCoord').outputs['UV']
    brick, wet = tex(nt, 'red_brick_03', 1.35, uv), tex(nt, 'grey_plaster_02', 2, uv)
    hs = n.new('ShaderNodeHueSaturation')
    hs.inputs['Value'].default_value, hs.inputs['Saturation'].default_value = 2.1, 1.12
    l.new(brick.inputs['Base Color'].links[0].from_socket, hs.inputs['Color'])
    l.new(hs.outputs[0], brick.inputs['Base Color'])
    fin = n.new('ShaderNodeBsdfPrincipled')
    fin.inputs['Base Color'].default_value, fin.inputs['Roughness'].default_value = srgb(paint), .62
    pos = n.new('ShaderNodeSeparateXYZ')
    at = n.new('ShaderNodeNewGeometry').outputs['Position']
    l.new(at, pos.inputs[0])
    noise = n.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = 2.2, 5
    l.new(at, noise.inputs['Vector'])

    def math_(op, a, b, clamp=False):
        q = n.new('ShaderNodeMath')
        q.operation, q.use_clamp = op, clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                l.new(v, q.inputs[i])
        return q.outputs[0]
    k = n.new('ShaderNodeValue')
    k.name = 'k'
    span = hi - lo
    edge = math_('ADD', math_('MULTIPLY', math_('SUBTRACT', pos.outputs[axis], lo), 1 / span), math_('MULTIPLY', math_('SUBTRACT', noise.outputs[0], .5), .55))
    def mask(lead):
        front = math_('ADD', math_('MULTIPLY', k.outputs[0], 2.0), -.4 + lead)
        return math_('MULTIPLY', math_('SUBTRACT', front, edge), 28, True)
    a, b = n.new('ShaderNodeMixShader'), n.new('ShaderNodeMixShader')
    l.new(mask(.16), a.inputs[0]); l.new(brick.outputs[0], a.inputs[1]); l.new(wet.outputs[0], a.inputs[2])
    l.new(mask(-.10), b.inputs[0]); l.new(a.outputs[0], b.inputs[1]); l.new(fin.outputs[0], b.inputs[2])
    l.new(b.outputs[0], n.new('ShaderNodeOutputMaterial').inputs[0])
    return m


def slab(name, lo, hi, m, bevel=.004, parent=None):
    """A box between two corners, with UVs in metres taken from where it finally stands, so neighbouring pieces continue one texture."""
    c, s = [(a + b) / 2 for a, b in zip(lo, hi)], [b - a for a, b in zip(lo, hi)]
    ob = box(name, s, c, m, parent, bevel, 2)
    me = ob.data
    u = me.uv_layers.new(name='u')
    for p in me.polygons:
        ax = max(range(3), key=lambda i: abs(p.normal[i]))
        for i in p.loop_indices:
            q = me.vertices[me.loops[i].vertex_index].co + Vector(c)
            u.data[i].uv = (q.y, q.z) if ax == 0 else (q.x, q.z) if ax == 1 else (q.x, q.y)
    return ob


def cushion(size, at, m, parent, puff=.018, r=.05, rot=(0, 0, 0)):
    """A soft upholstered block: rounded, slightly crowned, with a hint of creasing."""
    n = 14
    v, f, uv = [], [], []
    X, Y, Z = (s / 2 for s in size)
    idx = {}
    def vert(p):
        key = tuple(round(c, 4) for c in p)
        if key not in idx:
            q = Vector((p[0] * X, p[1] * Y, p[2] * Z))
            inner = Vector((max(-X + r, min(X - r, q.x)), max(-Y + r, min(Y - r, q.y)), max(-Z + r, min(Z - r, q.z))))
            d = q - inner
            if d.length > 1e-6:
                q = inner + d.normalized() * r
            a, b, c = p
            q.z += (1 if c > 0 else -1) * puff * (1 - a * a) * (1 - b * b) * abs(c)
            q.y += (1 if b > 0 else -1) * puff * .6 * (1 - a * a) * (1 - c * c) * abs(b)
            idx[key] = len(v)
            v.append(q)
        return idx[key]
    g = [math.sin((2 * i / n - 1) * math.pi / 2) for i in range(n + 1)]
    for ax in range(3):
        for sgn in (-1, 1):
            for i in range(n):
                for j in range(n):
                    q = []
                    for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                        p = [0, 0, 0]
                        p[ax], p[(ax + 1) % 3], p[(ax + 2) % 3] = sgn, g[a], g[b]
                        q.append(vert(p))
                    f.append(tuple(q if sgn > 0 else reversed(q)))
    ob = mesh('cushion', v, f, m, parent)
    u = ob.data.uv_layers.new(name='u')
    for p in ob.data.polygons:
        ax = max(range(3), key=lambda i: abs(p.normal[i]))
        for i in p.loop_indices:
            q = v[ob.data.loops[i].vertex_index]
            u.data[i].uv = (q.y, q.z) if ax == 0 else (q.x, q.z) if ax == 1 else (q.x, q.y)
    ob.modifiers.new('s', 'SUBSURF').render_levels = 1
    t = bpy.data.textures.get('crease') or bpy.data.textures.new('crease', 'CLOUDS')
    t.noise_scale = .22
    d = ob.modifiers.new('d', 'DISPLACE')
    d.texture, d.strength, d.mid_level = t, .012, .5
    ob.location, ob.rotation_euler = at, rot
    return ob


def sofa():
    g = empty('sofa')
    fab, red = pbr('navywool', 'poly_wool_herringbone', .35, '#2f5b9c'), pbr('redwool', 'poly_wool_herringbone', .35, '#ff2a35')
    cream = pbr('creamwool', 'poly_wool_herringbone', .35, '#fff3e2')
    steel = mat('blk', '#101114', .35, .8)
    cushion((2.56, .92, .17), (0, 0, .185), fab, g, .0, .03)
    for i in range(3):
        cushion((.80, .74, .19), ((i - 1) * .81, -.09, .355), fab, g, .028, .055)
        cushion((.80, .24, .46), ((i - 1) * .81, .27, .61), fab, g, .03, .08, (-.17, 0, 0))
    cushion((2.56, .14, .60), (0, .43, .42), fab, g, 0, .05)
    for s in (-1, 1):
        cushion((.15, .94, .50), (s * 1.30, 0, .36), fab, g, 0, .055)
        for y in (-.38, .40):
            box('leg', (.05, .05, .11), (s * 1.2, y, .055), steel, g, .006, 2)
    cushion((.46, .15, .44), (-.90, .06, .66), red, g, .05, .06, (-.28, .10, .10))
    cushion((.46, .15, .44), (.92, .06, .66), cream, g, .05, .06, (-.28, -.12, -.12))
    cushion((.40, .13, .30), (.60, -.02, .60), red, g, .04, .05, (-.32, .06, -.05))
    return g


def asset(n, at=(0, 0, 0), turn=0, scale=1, pick=None, dx=0):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{PH}/{n}/{n}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    if pick is not None:
        for o in list(new):
            if o.type == 'MESH' and not o.name.endswith(pick):
                new.remove(o)
                bpy.data.objects.remove(o)
    g = empty(n)
    for o in new:
        if o.parent is None or o.parent not in new:
            o.parent = g
            o.location.x += dx
    g.location, g.rotation_euler, g.scale = at, (0, 0, turn), (scale,) * 3
    return g


def sky():
    w = bpy.context.scene.world.node_tree
    e = w.nodes.new('ShaderNodeTexEnvironment')
    e.image = bpy.data.images.load(f'{PH}/sunset_jhbcentral.hdr')
    mp, tc = w.nodes.new('ShaderNodeMapping'), w.nodes.new('ShaderNodeTexCoord')
    mp.name = 'sky'
    w.links.new(tc.outputs['Generated'], mp.inputs[0])
    w.links.new(mp.outputs[0], e.inputs[0])
    w.links.new(e.outputs[0], w.nodes['Background'].inputs[0])
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(float(os.environ.get('SKY', 180))))


class Room:
    def __init__(self):
        self.lights, self.k = [], {}
        self.shell()
        self.finish()
        self.furnish()
        sky()
        self.sun = light('sun', 'SUN', (-3, 8, 4.2), (.4, .2, .3), 0, .03, '#ffc58a')
        self.fill = light('fill', 'AREA', (0, FRONT + .3, 2.0), (0, 2, 1.2), 0, 3.4, '#f4f2ff')
        self.portal = light('win', 'AREA', (-.75, BACK + .15, 1.5), (-.6, 0, 1.0), 0, 2.4, '#cfe0ff')
        self.cam = camera((0, -3.4, 1.4), (0, 2, 1.3), 21)
        d = self.cam.data.dof
        d.use_dof, d.focus_distance, d.aperture_fstop = True, 4.4, 4

    def wall(self, name, axis, lo, hi, paint, t):
        m = plastered(name, axis, lo, hi, paint)
        self.k[name] = (m.node_tree.nodes['k'].outputs[0], *t)
        return m

    def shell(self):
        conc, rough = pbr('conc', 'concrete_wall_008', 2.4, value=1.15), pbr('screed', 'concrete_floor_worn_001', 2.2, value=1.9)
        slab('screed', (-W - .2, FRONT, -.12), (W + .2, BACK + .25, 0), rough)
        slab('soffit', (-W - .2, FRONT, H), (W + .2, BACK + .25, H + .2), conc)
        L, R = self.wall('wallL', 1, FRONT + 1, BACK, '#e9e4db', (1.7, 1.9)), self.wall('wallR', 1, FRONT + 1, BACK, '#e9e4db', (1.9, 1.9))
        B = self.wall('wallB', 2, 0, H, '#e9e4db', (2.0, 1.6))
        slab('L', (-W - .2, FRONT, 0), (-W, BACK + .22, H), L)
        slab('R', (W, FRONT, 0), (W + .2, BACK + .22, H), R)
        x0, x1, z0, z1 = -2.05, .62, .10, 2.72
        slab('b1', (-W, BACK, 0), (x0, BACK + .22, H), B)
        slab('b2', (x1, BACK, 0), (W, BACK + .22, H), B)
        slab('b3', (x0, BACK, z1), (x1, BACK + .22, H), B)
        slab('b4', (x0, BACK, 0), (x1, BACK + .22, z0), B)
        beam = pbr('beam', 'concrete_wall_008', 1.6, value=1.1)
        for y in (-1.1, 1.1):  # structure, boxed in later by the ceiling
            slab('beam', (-W, y - .11, H - .13), (W, y + .11, H), beam)
        blk = mat('alu', '#14161a', .35, .7)
        def fr(lo, hi, t):
            move(slab('fr', lo, hi, blk, .004), t, .7, (0, 0, 3.0))
        for i, x in enumerate((x0, (x0 * 2 + x1) / 3, (x0 + 2 * x1) / 3, x1 - .05)):
            fr((x, BACK + .07, z0), (x + .05, BACK + .14, z1), 1.0 + i * .12)
        for z in (z0, z1 - .05, 2.18):
            fr((x0, BACK + .075, z), (x1, BACK + .135, z + .045), 1.45)
        ld = asset('ladder_sectioned_01', (-1.75, 2.35, 0), .5, 1)
        move(ld, 0, 0, (0, 0, 0))
        self.site = [ld]
        bag = pbr('bag', 'poly_wool_herringbone', .5, '#cfc6b4')
        for i, (x, y, z, r) in enumerate(((1.25, 1.9, .08, .1), (1.30, 1.94, .22, -.15), (1.22, 1.88, .36, .22), (1.75, 1.35, .08, 1.2))):
            self.site.append(cushion((.62, .40, .14), (x, y, z), bag, None, .02, .05, (0, 0, r)))
        br = pbr('brk', 'red_brick_03', .5, value=2.1)
        for i in range(26):
            q = slab('brick', (0, 0, 0), (.24, .115, .065), br, .004)
            q.location = (-.55 + (i % 4) * .26, 1.5 + (i // 4 % 2) * .13, .033 + (i // 8) * .068)
            q.rotation_euler = (0, 0, rnd.gauss(0, .05))
            self.site.append(q)

    def finish(self):
        par = pbr('parquet', 'herringbone_parquet', 1.6, coat=.3, value=1.25, sat=.72)
        s = .4
        for j in range(int((BACK - FRONT) / s) + 1):
            for i in range(12):
                x, y = -W + i * s, BACK - (j + 1) * s
                ob = slab('fl', (x, y, .002), (x + s, y + s, .022), par, .0008)
                move(ob, 3.0 + j * .085 + abs(i - 5.5) * .035 + rnd.random() * .05, .55, (0, 0, .55), .5)
        gyp, glow = mat('gyp', '#f3efe8', .7), mat('cove', '#ffc88c', .5, emit=0)
        self.cove = glow.node_tree.nodes['Principled BSDF']
        self.cove.inputs['Emission Color'].default_value = srgb('#ffb469')
        # ceiling: a border tray, then a floating panel with light behind its edge
        z = H - .17
        for lo, hi in (((-W, FRONT, z), (-W + .32, BACK, z + .02)), ((W - .32, FRONT, z), (W, BACK, z + .02)), ((-W + .32, BACK - .36, z), (W - .32, BACK, z + .02))):
            move(slab('tray', lo, hi, gyp, .003), 2.3, .8, (0, 0, .165))
        g = slab('panel', (-W + .52, FRONT, z - .05), (W - .52, BACK - .56, z - .02), gyp, .004)
        move(g, 2.5, .9, (0, 0, .21))
        for lo, hi in (((-W + .31, FRONT, z + .045), (-W + .54, BACK - .35, z + .05)), ((W - .54, FRONT, z + .045), (W - .31, BACK - .35, z + .05)), ((-W + .31, BACK - .58, z + .045), (W - .31, BACK - .35, z + .05))):
            move(slab('led', lo, hi, glow, .001), 2.75, .5, (0, 0, .04))
        # walnut slats beside the window, one after another
        wal, dark = pbr('walnut', 'walnut_veneer', 1.1, coat=.15, value=.9), mat('back', '#17120f', .7)
        move(slab('backing', (.68, BACK - .022, 0), (W, BACK - .002, z), dark), 3.2, .5, (0, 0, -3.1))
        n = 23
        for i in range(n):
            x = .70 + i * (W - .72) / n
            move(slab('slat', (x, BACK - .062, .02), (x + .042, BACK - .022, z), wal, .004), 3.5 + i * .045, .6, (0, 0, 3.1))
        skirt = mat('skirt', '#f6f2ec', .5)
        for s_ in (-1, 1):
            a, b = sorted((s_ * W, s_ * (W - .014)))
            move(slab('sk', (a, FRONT, .022), (b, BACK, .11), skirt, .003), 4.6, .5, (0, -4, 0))
        # a large framed piece over the cabinet, drawn from the logo's gable
        art = empty('art', None, (-W + .02, .45, 1.72))
        slab('af', (0, -.62, -.44), (.03, .62, .44), mat('blk', '#101114', .35, .8), .003, art)
        slab('ap', (.03, -.60, -.42), (.034, .60, .42), mat('paper', '#efe9df', .8), .001, art)
        for i, (c, y, w_, h_) in enumerate((('#0b3468', -.12, .74, .46), ('#e0071a', .20, .46, .30), ('#d9a441', .36, .20, .14))):
            q = .0345 + i * .0006
            mesh('g', [(q, y - w_ / 2, -.34), (q, y + w_ / 2, -.34), (q, y + w_ / 2, -.34 + h_ * .55), (q, y, -.34 + h_ * 1.35), (q, y - w_ / 2, -.34 + h_ * .55)], [(0, 1, 2, 3, 4)], mat(f'g{i}', c, .8), art, False)
        move(art, 5.5, .6, (0, 0, 1.6))
        # the name on the wall
        lg = decal('sign', f'{ROOT}/public/brand/icon-white.png', .74, .74 * 665 / 1578, .3, None, (1.36, BACK - .075, 2.12), (math.pi / 2, 0, 0))
        move(lg, 5.6, .5, (0, 0, 0))
        self.sign = lg

    def furnish(self):
        rug = pbr('rug', 'poly_wool_herringbone', .9, '#fff4e4', value=2.2)
        r = cushion((3.0, 2.1, .02), (-.10, .55, .032), rug, None, 0, .009)
        move(r, 4.7, .6, (0, -3.2, 0))
        so = sofa()
        so.location, so.rotation_euler = (-.42, 1.95, .02), (0, 0, 0)
        move(so, 5.0, .8, (0, 0, 2.2))
        move(asset('coffee_table_round_01', (-.25, .70, .04), .4, .78), 5.35, .7, (0, 0, 2.4), .8)
        move(asset('mid_century_lounge_chair', (1.38, .62, .02), 1.0, 1), 5.55, .75, (0, 0, 2.6), 1.2)
        move(asset('modern_wooden_cabinet', (-W + .26, .30, .02), math.pi / 2, 1), 5.2, .7, (-1.4, 0, 0))
        move(asset('ceramic_vase_03', (-W + .26, .95, .70), .3, 1), 5.9, .6, (0, 0, 1.8), .8)
        self.plant = move(asset('pachira_aquatica_01', (1.92, 2.45, .33), .4, .95, '_d', -4.0), 5.7, .8, (0, 0, 2.6), .8)
        pot = mat('pot', '#e9e6e0', .5)
        move(lathe('potx', [(.001, 0), (.15, 0), (.17, .02), (.20, .36), (.185, .36), (.17, .32), (.001, .32)], pot, None, 48), 5.65, .75, (0, 0, 2.6))
        MOVES[-1][0].location = (1.92, 2.45, .02)
        MOVES[-1] = (MOVES[-1][0], Vector((1.92, 2.45, .02)), 0, *MOVES[-1][3:])
        for i, (x, y, dz) in enumerate(((1.72, 1.15, .0), (1.42, 1.45, .28))):
            p = asset('modern_ceiling_lamp_01', (x, y, 1.75 + dz), 0, 1)
            move(p, 5.2 + i * .15, .7, (0, 0, 1.6))
            l = light('bulb', 'POINT', (x, y, 1.9 + dz), (x, y, 0), 0, .06, '#ffbd7a')
            self.lights.append(l)

    def pose(self, t):
        for ob, rest, rz, start, dur, off, spin in MOVES:
            k = ease((t - start) / dur) if dur else 1
            ob.location = rest + off * (1 - k)
            ob.rotation_euler.z = rz + spin * (1 - k)
            for o in [ob, *ob.children_recursive]:
                o.hide_render = bool(dur) and t < start
        for i, ob in enumerate(self.site):  # the site clears itself before the finishes come in
            k = inout((t - 1.15 - i * .012) / .3)
            ob.scale = (max(.001, 1 - k),) * 3
            for o in [ob, *ob.children_recursive]:
                o.hide_render = k >= 1
        for s, start, dur in self.k.values():
            s.default_value = inout((t - start) / dur)
        on = inout((t - 6.1) / .9)
        self.cove.inputs['Emission Strength'].default_value = 9 * on
        for l in self.lights:
            l.data.energy = 22 * on
        day = inout(t / 7)
        self.sun.data.energy = 4.5 + 1.5 * day
        self.fill.data.energy = 75 + 25 * day
        self.portal.data.energy = 110
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1.6 - .5 * on
        k = inout(t / LENGTH)
        c = Vector((.95 - .55 * k, -3.75 + .85 * k, 1.02 + .38 * k))
        self.cam.location = c
        self.cam.rotation_euler = (Vector((-.18 + .04 * k, 2.0, 1.22 - .12 * k)) - c).to_track_quat('-Z', 'Y').to_euler()


def main(Scene):
    out, pct, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    s = reset(samples=samples, pct=pct)
    c = s.cycles
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 5, 4, 3, 8
    c.sample_clamp_indirect, c.adaptive_threshold = 4, .04
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = float(os.environ.get('EXP', 0))
    s.render.film_transparent = False
    r = Scene()
    os.makedirs(out, exist_ok=True)
    if sys.argv[4].startswith('t='):
        for t in map(float, sys.argv[4][2:].split(',')):
            r.pose(t)
            render(f'{out}/t{t:.1f}.png')
    else:
        for f in range(int(sys.argv[4]), int(sys.argv[5])):
            p = f'{out}/f{f:04d}.png'
            if not os.path.exists(p):
                r.pose(f / FPS)
                render(p)


if __name__ == '__main__':
    main(Room)
