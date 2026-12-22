"""Beeto («بيتو»), the One House mascot: the logo's gable house as a site engineer. Built and posed in code with Blender (pip install bpy).

build() makes the character, pose() sets one frame. Units are roughly metres; he stands on z=0 and faces -y.
"""
import math
import os
import bpy
import addon_utils  # comes with bpy, so it must follow it
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))


def srgb(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]


def mat(name, color, rough=.45, metal=0, coat=0, sss=0, emit=0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(color)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .08
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (.1, .06, .04)
    if emit:
        b.inputs['Emission Color'].default_value = srgb(color)
        b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = srgb(color)
    return m


NAVY, RED, WHITE, GOLD = '#0b3468', '#e0071a', '#f7f4ee', '#d9a441'


def reset(res=(1080, 1920), samples=32, pct=50):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable('cycles')
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    c = s.cycles
    c.device = 'CPU'
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .03
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_prefilter = 'FAST'
    c.max_bounces = 3
    c.diffuse_bounces = 1
    c.glossy_bounces = 2
    c.transmission_bounces = 4
    c.caustics_reflective = c.caustics_refractive = False
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = pct
    s.view_settings.view_transform = 'Standard'
    s.render.fps = 30
    w = bpy.data.worlds.new('w')
    s.world = w
    w.use_nodes = True
    return s


def world(color, strength):
    bg = bpy.context.scene.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = srgb(color)
    bg.inputs[1].default_value = strength


def link(ob, parent=None, m=None):
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    if m:
        ob.data.materials.append(m)
    return ob


def empty(name, parent=None, loc=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None), parent)
    e.location = loc
    return e


def mesh(name, verts, faces, m, parent=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if smooth:
        me.shade_smooth()
    return link(bpy.data.objects.new(name, me), parent, m)


def prism(name, poly, y0, y1, m, parent=None, bevel=.06, seg=5):
    """A polygon in x,z pushed from y0 to y1, with rounded edges."""
    n = len(poly)
    v = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    ob = mesh(name, v, f, m, parent)
    b = ob.modifiers.new('b', 'BEVEL')
    b.width, b.segments, b.limit_method, b.harden_normals = bevel, seg, 'NONE', False
    ob.modifiers.new('w', 'WEIGHTED_NORMAL').keep_sharp = False
    return ob


def box(name, size, loc, m, parent=None, bevel=.03, seg=4):
    x, y, z = (s / 2 for s in size)
    ob = prism(name, [(-x, -z), (x, -z), (x, z), (-x, z)], -y, y, m, parent, bevel, seg)
    ob.location = loc
    return ob


def ball(name, r, loc, m, parent=None, scale=(1, 1, 1), seg=40):
    v, f = [], []
    rings = seg // 2
    for i in range(1, rings):
        t = math.pi * i / rings
        for j in range(seg):
            p = 2 * math.pi * j / seg
            v.append((r * math.sin(t) * math.cos(p), r * math.sin(t) * math.sin(p), r * math.cos(t)))
    top, bot = len(v), len(v) + 1
    v += [(0, 0, r), (0, 0, -r)]
    for i in range(rings - 2):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            f.append((a, a + seg, b + seg, b))
    for j in range(seg):
        f.append((top, j, (j + 1) % seg))
        k = (rings - 2) * seg
        f.append((bot, k + (j + 1) % seg, k + j))
    ob = mesh(name, v, f, m, parent)
    ob.location, ob.scale = loc, scale
    return ob


def lathe(name, prof, m, parent=None, seg=48, scale=(1, 1, 1)):
    v = [(r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z) for r, z in prof for j in range(seg)]
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(prof) - 1) for j in range(seg)]
    ob = mesh(name, v, f, m, parent)
    ob.scale = scale
    return ob


def tube(name, r, m, parent=None, n=3):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = r, 8, 20, True
    sp = cu.splines.new('NURBS')
    sp.points.add(n - 1)
    sp.order_u, sp.use_endpoint_u = 3, True
    return link(bpy.data.objects.new(name, cu), parent, m)


def set_tube(ob, pts):
    for p, q in zip(ob.data.splines[0].points, pts):
        p.co = (*q, 1)


def capsule(name, r, length, m, parent=None):
    """Along +z from the origin."""
    prof = [(max(1e-4, r * math.sin(a)), -r * math.cos(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]]
    prof += [(max(1e-4, r * math.cos(a)), length + r * math.sin(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]]
    return lathe(name, prof, m, parent, 24)


def decal(name, path, w, h, m_rough, parent, loc, rot=(math.pi / 2, 0, 0), color=None):
    """A flat picture with alpha. `color` paints the picture's shape in one colour."""
    ob = mesh(name, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], None, parent, False)
    uv = ob.data.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = m_rough
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    if color:
        b.inputs['Base Color'].default_value = srgb(color)
    else:
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    ob.data.materials.append(m)
    ob.location, ob.rotation_euler = loc, rot
    return ob


FACE_Y = -.56  # the front wall
MOUTH_Z = 1.72


class Beeto:
    def __init__(self):
        self.root = empty('beeto')
        self.body = empty('body', self.root)
        self.head = empty('head', self.body, (0, 0, 1.36))
        self._body()
        self._head()
        self.arms = {}
        for side in (-1, 1):
            self.arms[side] = (tube(f'arm{side}', .105, mat('shirt', WHITE, .7), self.body), self._hand(side))
        self.legs = {s: (tube(f'leg{s}', .13, mat('navy', NAVY, .55), self.root), self._shoe(s)) for s in (-1, 1)}
        self.pose()

    # ---- parts ----

    def _body(self):
        navy, shirt = mat('navy', NAVY, .55), mat('shirt', WHITE, .7)
        prof = [(.001, .46), (.25, .46), (.38, .5), (.45, .6), (.47, .75), (.45, .95), (.40, 1.12), (.32, 1.26), (.22, 1.34), (.001, 1.36)]
        # smooth the profile
        out = []
        for i in range(len(prof) - 1):
            p0, p1, p2, p3 = prof[max(i - 1, 0)], prof[i], prof[i + 1], prof[min(i + 2, len(prof) - 1)]
            for k in range(6):
                t = k / 6
                out.append(tuple(max(1e-4, .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for a, b, c, d in zip(p0, p1, p2, p3)))
        out.append(prof[-1])
        lathe('torso', out, navy, self.body, 64, (1, .82, 1))
        # reflective band and red belt line, like the logo's two waves
        for name, z, r, h, m in (('band', .80, .474, .10, shirt), ('belt', .69, .478, .035, mat('red', RED, .35, coat=.4))):
            lathe(name, [(r - .02, z - h / 2 - .01), (r, z - h / 2), (r + .004, z), (r - .002, z + h / 2), (r - .02, z + h / 2 + .01)], m, self.body, 64, (1, .82, 1))
        lathe('collar', [(.2, 1.27), (.31, 1.25), (.33, 1.30), (.27, 1.37), (.2, 1.37)], shirt, self.body, 48, (1, .85, 1))
        # brass name plate, the same one that goes on the bathroom units
        plate = empty('plate', self.body, (-.0, -.375, 1.0))
        plate.rotation_euler = (-.12, 0, 0)
        box('plate-b', (.40, .03, .13), (0, 0, 0), mat('brass', '#e3b04b', .38, .55), plate, .012, 3)
        decal('plate-l', f'{ROOT}/public/brand/wordmark-white.png', .34, .34 * 180 / 1578, .5, plate, (0, -.0165, 0), color='#1a1206')

    def _head(self):
        h = self.head
        wall, red, navy = mat('wall', '#fbf6ec', .5, sss=.08), mat('roof', RED, .3, coat=.6), mat('trim', '#062448', .4, coat=.3)
        W, E, P, D = .74, .98, 1.62, .52  # half width, eaves, peak, half depth
        prism('walls', [(-W, .02), (W, .02), (W, E), (0, P - .02), (-W, E)], -D, D, wall, h, .13, 8)
        k = (P - E) / W

        def chevron(name, inner, thick, over, y0, y1, m, bevel):
            x = W + over
            zi = lambda q: P + inner - k * abs(q)
            t = thick * math.sqrt(1 + k * k)
            prism(name, [(-x, zi(x)), (0, zi(0)), (x, zi(x)), (x, zi(x) + t), (0, zi(0) + t), (-x, zi(x) + t)], y0, y1, m, h, bevel, 5)
        chevron('trim', -.10, .1, .02, -D - .06, -D + .06, navy, .025)
        chevron('roof', 0, .15, .2, -D - .16, D + .14, red, .05)
        # the logo's window on the gable
        for i in (-1, 1):
            for j in (-1, 1):
                box(f'pane{i}{j}', (.085, .03, .085), (i * .052, -D - .005, 1.13 + j * .052), red, h, .012, 3)
        # face
        self.eyes, self.brows = {}, {}
        for s in (-1, 1):
            e = empty(f'eye{s}', h, (s * .27, FACE_Y + .06, .73))
            ball('eyeball', .125, (0, 0, 0), mat('eye', '#071a33', .08, coat=1), e, (.86, .5, 1.22))
            ball('glint', .036, (-.035, -.058, .06), mat('glint', '#ffffff', .3, emit=1.2), e, (1, .5, 1.1), 20)
            ball('glint2', .017, (.035, -.062, -.05), mat('glint', '#ffffff', .3, emit=1.2), e, (1, .5, 1), 16)
            self.eyes[s] = e
            b = empty(f'brow{s}', h, (s * .27, FACE_Y - .0, .955))
            c = capsule('browc', .027, .17, mat('trim', '#062448', .4), b)
            c.rotation_euler, c.location, c.scale = (0, math.pi / 2, 0), (-.085, 0, 0), (1, .7, 1)
            self.brows[s] = b
            ball(f'cheek{s}', .1, (s * .47, FACE_Y + .032, .47), mat('cheek', '#f3a08f', .7), h, (1, .18, .66))
        self.mouth = []
        for name, color, y in (('mouth', '#5a0a16', 0), ('tongue', '#e8566a', -.003), ('teeth', '#ffffff', -.006)):
            me = bpy.data.meshes.new(name)
            ob = link(bpy.data.objects.new(name, me), h, mat(name, color, .5))
            ob.location = (0, FACE_Y + .036 + y, .36)
            self.mouth.append(ob)

    def _hand(self, side):
        glove = mat('glove', '#ffffff', .6, sss=.05)
        w = empty(f'hand{side}', self.body)
        # the hand points along -z from the wrist, palm facing -y, thumb towards the body's middle
        lathe('cuff', [(.09, .05), (.125, .04), (.132, 0), (.125, -.04), (.09, -.05)], mat('red', RED, .35, coat=.4), w, 32)
        ball('palm', .135, (0, 0, -.13), glove, w, (1, .72, 1.05), 32)
        fingers = []
        for i in (-1, 0, 1):
            a = empty('f', w, (i * .078, 0, -.21))
            capsule('f1', .046, .075, glove, a).rotation_euler = (math.pi, 0, 0)
            b = empty('f2', a, (0, 0, -.08))
            capsule('f3', .044, .07, glove, b).rotation_euler = (math.pi, 0, 0)
            fingers.append((a, b, i))
        t = empty('thumb', w, (-side * .10, -.03, -.10))
        capsule('t1', .046, .10, glove, t).rotation_euler = (math.pi, 0, 0)
        return w, fingers, t

    def _shoe(self, side):
        e = empty(f'shoe{side}', self.root)
        ball('shoe', .17, (0, -.05, .12), mat('red', RED, .35, coat=.4), e, (.86, 1.28, .72))
        ball('sole', .18, (0, -.05, .045), mat('shirt', WHITE, .7), e, (.88, 1.3, .26))
        return e

    # ---- one frame ----

    def pose(self, loc=(0, 0, 0), turn=0, lean=(0, 0), bob=0, squash=0, head=(0, 0, 0), blink=0, look=(0, 0), brow=(0, 0), brow_tilt=0,
             smile=.6, open_=0, wide=1, left=None, right=None, feet=None):
        """head = pitch, roll, yaw. left/right are his hands as they look on screen: dict(at, rot, curl, point, thumb)."""
        self.root.location, self.root.rotation_euler = loc, (0, 0, turn)
        self.body.location = (0, 0, bob)
        self.body.rotation_euler = (lean[0], lean[1], 0)
        self.body.scale = (1 + squash * .5, 1 + squash * .5, 1 - squash)
        self.head.rotation_euler = head
        self.head.scale = (1 - squash * .5, 1 - squash * .5, 1 + squash)
        for s in (-1, 1):
            e = self.eyes[s]
            e.scale = (1 + .12 * blink, 1, max(.13, 1 - blink))
            for g in e.children[1:]:
                g.hide_render = blink > .55
            e.location = (s * .27 + look[0] * .05, FACE_Y + .06, .73 + look[1] * .05)
            b = self.brows[s]
            b.location = (s * .27, FACE_Y + .0, .955 + (brow[0] if s < 0 else brow[1]) * .07)
            b.rotation_euler = (0, s * (.12 + brow_tilt), 0)
        self._mouth(smile, open_, wide)
        rest = {-1: dict(at=(-.62, -.10, .62), rot=(0, .15, 0)), 1: dict(at=(.62, -.10, .62), rot=(0, -.15, 0))}
        for s, h in ((-1, left), (1, right)):
            h = {**rest[s], **(h or {})}
            sh = Vector((s * .27, 0, 1.10))
            at = Vector(h['at'])
            d = (at - sh).length
            L = 1.12
            bend = math.sqrt(max(0, L * L - d * d)) * .62
            out = Vector(h.get('elbow', (s * 1, .25, -.55))).normalized()
            arm, (w, fingers, thumb) = self.arms[s]
            mid = (sh + at) / 2 + out * bend
            set_tube(arm, [sh, mid, at])
            w.location, w.rotation_euler = at, h['rot']
            curl = h.get('curl', .25)
            for a, b, i in fingers:
                c = 0 if h.get('point') and i == s * -1 else curl
                a.rotation_euler = (-c * 1.45, -i * (.16 * (1 - c)), 0)
                b.rotation_euler = (-c * 1.7, 0, 0)
            th = h.get('thumb', .5)
            thumb.rotation_euler = (-.3 + .3 * th, s * (.2 + 1.35 * th), 0)
        for s in (-1, 1):
            fx, fy, fz = (feet or {}).get(s, (s * .2, 0, 0))
            leg, shoe = self.legs[s]
            shoe.location, shoe.rotation_euler = (fx, fy, fz), (0, 0, s * .22)
            hip = Vector((s * .18, 0, .58 + bob))
            ank = Vector((fx, fy + .02, fz + .16))
            set_tube(leg, [hip, (hip + ank) / 2 + Vector((s * .02, -.05, 0)), ank])

    def _mouth(self, smile, o, wide):
        n = 28
        w = .20 * wide
        up, lo = [], []
        for i in range(n + 1):
            u = -1 + 2 * i / n
            curve = smile * .085 * (u * u - .45)
            r = math.sqrt(max(0, 1 - abs(u) ** 2.4))
            up.append((u * w, curve + r * (.016 + .035 * o)))
            lo.append((u * w, curve - r * (.016 + .19 * o)))
        floor = min(z for _, z in lo)
        roof = max(z for _, z in up)
        teeth_z = roof - (.02 + .055 * min(1, o * 1.6))
        cx = lambda x: floor + .10 * o * math.sqrt(max(0, 1 - (x / (w * .72)) ** 2)) - .0
        strips = [
            [(x, z, lo[i][1]) for i, (x, z) in enumerate(up)],
            [(x, min(z, max(cx(x), lo[i][1])), lo[i][1]) for i, (x, z) in enumerate(up)],
            [(x, z - .006, min(z - .006, max(teeth_z + smile * .05 * (x / w) ** 2, lo[i][1] + .004))) for i, (x, z) in enumerate(up)],
        ]
        for ob, st in zip(self.mouth, strips):
            if ob is not self.mouth[0] and o < .12:
                st = [(x, 0, 0) for x, _, _ in st]
            v = [(x, 0, a) for x, a, _ in st] + [(x, 0, b) for x, _, b in st]
            m = len(st)
            ob.data.clear_geometry()
            ob.data.from_pydata(v, [], [(i, m + i, m + i + 1, i + 1) for i in range(m - 1)])
            ob.data.update()


def light(name, kind, loc, target, energy, size=2, color='#ffffff'):
    l = bpy.data.lights.new(name, kind)
    l.energy, l.color = energy, srgb(color)[:3]
    if kind == 'AREA':
        l.size = size
    ob = link(bpy.data.objects.new(name, l))
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def camera(loc, target, lens=50):
    s = bpy.context.scene
    if not s.camera:
        s.camera = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam')))
    c = s.camera
    c.data.lens = lens
    c.location = loc
    c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return c


def studio(color='#0b3468', floor=None):
    """Seamless backdrop: floor curving up into a wall."""
    prof = [(-14, 0), (3.2, 0)] + [(3.2 + 3 * math.sin(a), 3 - 3 * math.cos(a)) for a in [math.pi / 2 * i / 12 for i in range(1, 13)]] + [(6.2, 16)]
    v = [(x, y, z) for x in (-16, 16) for y, z in prof]
    n = len(prof)
    mesh('cyc', v, [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)], mat('cyc', color, .75))
    light('key', 'AREA', (-3.2, -4.6, 5.2), (0, 0, 1.4), 420, 2.6, '#fff1e0')
    light('fill', 'AREA', (4.2, -3.6, 2.6), (0, 0, 1.3), 130, 4, '#cfe2ff')
    light('rim', 'AREA', (2.6, 2.8, 4.4), (0, 0, 1.8), 330, 1.6, '#bcd8ff')
    world('#9dbbe6', .32)


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
