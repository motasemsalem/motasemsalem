"""«الحمام ده فيه ٥ غلطات»: one bathroom with five fitting mistakes, each shown up close and put right.

    python3 scripts/film/mistakes.py <out dir> <pct> <samples> <shot> [step]     frames already there are skipped
    python3 scripts/film/mistakes.py track                                       writes src/motion/mistakes-track.json (where each mistake is on screen)
"""
import json, sys
import bath
import room as R
from room import *
from bath import marble, D, HH, Z

UX = -.40            # the unit's middle
LX, RX, BY = -1.30, 1.25, 0
CEIL = 2.62
HINGE, DOOR = (-1.30, -.74), .74
GLASS = .30
DRAIN = Vector((.80, -.42, 0))
POOL = Vector((.50, -1.42, 0))


def thin(name, tint, gloss):
    """Clear glass or water that keeps shadows clean: see-through, with a reflection that grows at grazing angles."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    tr, gl, mx, lw, mr, out = (n.new(k) for k in ('ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeMixShader', 'ShaderNodeLayerWeight', 'ShaderNodeMapRange', 'ShaderNodeOutputMaterial'))
    tr.inputs[0].default_value, gl.inputs['Roughness'].default_value, lw.inputs[0].default_value = srgb(tint), .01, .4
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = gloss, 1
    l.new(lw.outputs['Fresnel'], mr.inputs[0]); l.new(mr.outputs[0], mx.inputs[0])
    l.new(tr.outputs[0], mx.inputs[1]); l.new(gl.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], out.inputs[0])
    return m


def fingers(x0, x1, z0, z1, y, m, w=.030, h=.235, g=.0028):
    """Slim vertical tiles, each a touch out of plane so the light breaks on them."""
    v, f = [], []
    i, x = 0, x0
    while x < x1 - .004:
        xe, z = min(x + w, x1), z0 - (h / 2 if i % 2 else 0)
        while z < z1:
            a, b = max(z, z0), min(z + h, z1)
            if b - a > .01:
                d, k = y - .009 - rnd.random() * .0012, len(v)
                tilt = (rnd.random() - .5) * .0012
                e = .003
                for px, pz, py in ((x, a, y), (xe - g, a, y), (xe - g, b - g, y), (x, b - g, y), (x + e, a + e, d + tilt), (xe - g - e, a + e, d - tilt), (xe - g - e, b - g - e, d - tilt), (x + e, b - g - e, d + tilt)):
                    v.append((px, py, pz))
                f += [(k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
            z += h
        x, i = x + w, i + 1
    return mesh('fingers', v, f, m, None, False)


class Mistakes(bath.Bath):
    def __init__(self):
        sky()
        stone = marble('travertine', '#d9cdbb', '#a8947a', .32, .55)
        floor = marble('floor', '#8f897f', '#5f5a52', .30, .7)
        paint, joint = mat('paint', '#e9e1d4', .6), mat('joint', '#6d6558', .8)
        self.gold = mat('gold2', '#c9a04a', .2, 1)
        slab('fj', (LX - .1, -4.6, -.06), (RX + .1, .1, -.003), joint)
        for i in range(5):
            for j in range(8):
                x, y = LX + i * .6, -.6 * (j + 1)
                slab('ft', (x + .001, y + .001, -.05), (min(x + .599, RX), y + .599, 0), floor, .001)
        slab('bj', (LX, .006, 0), (RX, .12, CEIL + .2), joint)
        for i in range(3):
            for j in range(3):
                x, z = GLASS - .8 * (i + 1), .9 * j
                slab('bt', (max(LX, x) + .001, 0, z + .001), (x + .799, .02, min(CEIL, z + .899)), stone, .001)
        sage = mat('sage', '#6f8573', .16, coat=.6)
        fingers(GLASS, RX, 0, CEIL, .004, sage)
        # side walls; a doorway on the left
        y1, y0, top = HINGE[1], HINGE[1] - DOOR, 2.10
        slab('l1', (LX - .12, y1, 0), (LX, .12, CEIL + .1), paint)
        slab('l2', (LX - .12, -4.6, 0), (LX, y0, CEIL + .1), paint)
        slab('l3', (LX - .12, y0, top), (LX, y1, CEIL + .1), paint)
        wood = pbr('walnut', 'walnut_veneer', 1.1, rough=.42, value=1.25)
        for a, b in (((LX - .13, y1, 0), (LX + .012, y1 + .05, top + .05)), ((LX - .13, y0 - .05, 0), (LX + .012, y0, top + .05)), ((LX - .13, y0 - .05, top), (LX + .012, y1 + .05, top + .05))):
            slab('frame', a, b, wood, .003)
        slab('hall', (LX - 1.5, -3.2, -.06), (LX - .12, 1.0, 0), floor)
        slab('hallw', (LX - 1.6, -3.2, 0), (LX - 1.5, 1.0, CEIL + .1), paint)
        slab('r', (RX, -4.6, 0), (RX + .12, .12, CEIL + .1), paint)
        slab('front', (LX - .1, -4.7, 0), (RX + .1, -4.6, CEIL + .1), paint)
        gyp = mat('gyp', '#f3eee5', .75)
        slab('ceil', (LX - 1.6, -4.7, CEIL + .10), (RX + .12, .12, CEIL + .2), gyp)
        slab('drop', (LX, -4.6, CEIL), (RX, -.16, CEIL + .10), gyp)
        slab('cove', (LX, -.155, CEIL + .075), (RX, -.13, CEIL + .09), mat('cove', '#ffdcb0', .5, emit=16), .001)
        # the company's unit, moved off to the left
        before = set(bpy.data.objects)
        self.unit()
        self.unit_ = empty('unitg')
        for o in set(bpy.data.objects) - before - {self.unit_}:
            if o.parent is None:
                o.parent = self.unit_
        self.unit_.location = (UX, 0, 0)
        ch = self.gold
        t = self.tap = empty('tap', self.unit_, (0, -.085, Z + HH + .035))
        lathe('tb', [(.001, 0), (.026, 0), (.026, .006), (.020, .010), (.020, .165), (.018, .172), (.001, .174)], ch, t, 40)
        sp = tube('ts', .0095, ch, t, 4); set_tube(sp, [(0, -.01, .125), (0, -.05, .142), (0, -.10, .142), (0, -.135, .118)])
        lv = capsule('tl', .0055, .06, ch, t); lv.location, lv.rotation_euler = (0, .005, .182), (1.25, 0, 0)
        b = empty('soap', self.unit_, (-.250, -.09, Z + HH + .035))
        lathe('sb', [(.001, 0), (.028, 0), (.030, .004), (.030, .085), (.012, .100), (.012, .118), (.001, .118)], mat('amber', '#5a2c0e', .12, coat=1), b, 40)
        lathe('sl', [(.0305, .020), (.0305, .062)], mat('label', '#f1e8d8', .7), b, 40)
        lathe('sp', [(.001, .118), (.014, .118), (.014, .130), (.004, .132), (.004, .150), (.001, .150)], mat('alu', '#14161a', .35, .7), b, 24)
        # round-cornered mirror with a light behind it
        g = self.mirror = empty('mirror', None, (UX, -.03, 1.5))
        slab('glow', (-.27, .008, -.40), (.27, .014, .40), mat('halo', '#ffdcb0', .5, emit=9), .002, g)
        slab('mf', (-.31, -.012, -.44), (.31, .006, .44), self.gold, .004, g)
        slab('mm', (-.302, -.016, -.432), (.302, -.008, .432), mat('mirrorg', '#eef2f4', .012, 1), .001, g)
        # shower
        glass = thin('glass', '#eef7f4', .035)
        slab('gl', (GLASS - .005, -1.0, .02), (GLASS + .005, -.002, 2.05), glass, .001)
        slab('gf', (GLASS - .010, -1.0, 0), (GLASS + .010, 0, .022), self.gold, .001); slab('gt', (GLASS - .010, -1.0, 2.045), (GLASS + .010, 0, 2.065), self.gold, .001)
        slab('gv', (GLASS - .010, -1.012, 0), (GLASS + .010, -.998, 2.065), self.gold, .001)
        s = empty('shower', None, (DRAIN.x, 0, 0))
        arm = tube('arm', .011, ch, s, 4); set_tube(arm, [(0, 0, 2.12), (0, -.14, 2.12), (0, -.28, 2.12), (0, -.38, 2.12)])
        lathe('rose', [(.001, 0), (.02, 0), (.022, .02), (.13, .026), (.135, .036), (.001, .037)], ch, s, 64).location = (0, -.38, 2.075)
        for z, r in ((1.10, .038), (1.27, .026)):
            k = lathe('knob', [(.001, 0), (r * 1.5, 0), (r * 1.5, .008), (r, .010), (r, .045), (r * .92, .05), (.001, .05)], ch, s, 48)
            k.location, k.rotation_euler = (0, -.008, z), (math.pi / 2, 0, 0)
        # niche shelf with bottles
        slab('shelf', (GLASS + .06, -.12, 1.30), (GLASS + .27, -.006, 1.318), self.gold, .002)
        for x, h_, c in ((.10, .17, '#e8dfcf'), (.165, .14, '#2b3a33'), (.225, .19, '#c9b79a')):
            lathe('bottle', [(.001, 0), (.026, 0), (.028, .004), (.028, h_ - .03), (.012, h_ - .018), (.012, h_), (.001, h_)], mat('bt' + c, c, .35), None, 32).location = (GLASS + x, -.065, 1.318)
        # floor drain
        dr = empty('drain', None, DRAIN)
        steel, dark = mat('steel', '#b9b4a8', .25, 1), mat('hole', '#060606', .8)
        slab('d0', (-.075, -.075, .0005), (.075, .075, .003), steel, .001, dr)
        for i in range(7):
            slab('d1', (-.055, -.054 + i * .017, .0028), (.055, -.045 + i * .017, .0036), dark, .0005, dr)
        # socket: plate, dish and two holes
        g = self.socket = empty('socket')
        white = mat('plate', '#fafafa', .3, coat=.4)
        slab('s0', (-.043, -.011, -.043), (.043, 0, .043), white, .004, g)
        for r, y, m, h_ in ((.022, -.0112, mat('dish', '#d3d3d0', .5), .0008),):
            q = lathe('s1', [(.001, 0), (r, 0), (r, h_), (.001, h_)], m, g, 48); q.location, q.rotation_euler = (0, y, 0), (math.pi / 2, 0, 0)
        for x in (-.0095, .0095):
            q = lathe('s2', [(.001, 0), (.0034, 0), (.0034, .0008), (.001, .0008)], dark, g, 24); q.location, q.rotation_euler = (x, -.0122, 0), (math.pi / 2, 0, 0)
        # door
        d = self.door = empty('door', None, (HINGE[0], HINGE[1], 0))
        slab('leaf', (-.02, -DOOR + .006, .008), (.02, -.004, 2.09), wood, .003, d)
        for sx in (-1, 1):
            for z in (.55, 1.55):
                a_ = sorted((sx * .0195, sx * .0215))
                slab('inlay', (a_[0], -DOOR + .10, z - .004), (a_[1], -.10, z + .004), self.gold, .0005, d)
            r = lathe('rose', [(.001, 0), (.025, 0), (.025, .007), (.001, .007)], self.gold, d, 32); r.location, r.rotation_euler = (sx * .02, -DOOR + .06, 1.02), (0, sx * math.pi / 2, 0)
            a_ = sorted((sx * .045, sx * .056)); slab('lever', (a_[0], -DOOR + .05, 1.012), (a_[1], -DOOR + .18, 1.028), self.gold, .003, d)
            a_ = sorted((sx * .02, sx * .05)); slab('neck', (a_[0], -DOOR + .053, 1.013), (a_[1], -DOOR + .067, 1.027), self.gold, .003, d)
        self.water = thin('water', '#c4c8c6', .05)
        self.pool = None
        pot = lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#e9e6e0', .5), None, 48)
        pot.location = (-1.02, -.20, 0)
        asset('pachira_aquatica_01', (-1.02, -.20, .30), 1.2, .55, '_b', 0)
        MOVES.clear()
        self.key = light('key', 'AREA', (.4, -3.6, 2.45), (-.1, -.3, .9), 95, 1.8, '#fff6ea')
        light('low', 'AREA', (-.9, -4.4, 1.3), (.2, 0, 1.0), 34, 1.6, '#eaf0ff')
        light('sh', 'AREA', (DRAIN.x, -.55, 2.58), (DRAIN.x, -.40, 0), 26, .22, '#ffeacb')
        light('sp', 'AREA', (UX, -.60, 2.58), (UX, -.25, .8), 24, .18, '#ffeacb')
        light('ha', 'AREA', (LX - .8, -1.1, 2.4), (LX - .6, -1.1, 0), 40, .7, '#ffeacf')
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .5
        self.cam = camera((0, -3, 1.4), (0, 0, 1.1), 24)
        self.cam.data.dof.use_dof = True

    def puddle(self, k):
        """A shallow pool that runs to the drain as k goes 0..1."""
        if self.pool:
            bpy.data.objects.remove(self.pool)
            self.pool = None
        if k >= 1:
            return
        n, rings = 96, 6
        head, tail = POOL.lerp(DRAIN, inout(k * 1.35)), POOL.lerp(DRAIN, inout(k * 1.35 - .35))
        ax = (DRAIN - POOL).normalized()
        size = (1 - inout((k - .45) / .55)) ** .5
        v, f = [(*((head + tail) / 2).xy, .0032)], []
        for r in range(1, rings + 1):
            u = r / rings
            for i in range(n):
                a = 2 * math.pi * i / n
                wob = 1 + (.16 * math.sin(2 * a + .6) + .10 * math.sin(3 * a + 2.1) + .05 * math.sin(5 * a)) * (1 - k * .5)
                d = Vector((math.cos(a) * .36, math.sin(a) * .25, 0)) * wob * size
                c = head if d.dot(ax) > 0 else tail
                p = (head + tail) / 2 * (1 - u) + (c + d) * u
                v.append((p.x, p.y, .0005 + .0027 * (1 - u ** 6)))
        for i in range(n):
            f.append((0, 1 + i, 1 + (i + 1) % n))
            for r in range(rings - 1):
                a, b = 1 + r * n, 1 + (r + 1) * n
                f.append((a + i, b + i, b + (i + 1) % n, a + (i + 1) % n))
        self.pool = mesh('pool', v, f, self.water)
        self.pool.visible_shadow = self.pool.visible_diffuse = False

    def state(self, door, sock, pool, tap, mirror, hit=0):
        """Each 0 (wrong) .. 1 (right). The door: 0 against the unit, 1 opened out of the room."""
        a = math.radians(108 - 200 * door - hit)
        self.door.rotation_euler.z = a
        s = abs(1 - 2 * sock)
        self.socket.location = (1.10, -.006, 1.27) if sock < .5 else (.13, 0, 1.13)
        self.socket.scale = (max(.001, ease(s)),) * 3
        self.puddle(pool)
        self.tap.location.x = .17 * (1 - tap)
        self.mirror.location.z = 2.12 - .62 * mirror

    def look(self, c, q, lens, f=5.6, focus=None):
        c, q = Vector(c), Vector(q)
        self.cam.location, self.cam.rotation_euler = c, (q - c).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens, self.cam.data.dof.aperture_fstop, self.cam.data.dof.focus_distance = lens, f, focus or (q - c).length


def mix(a, b, k):
    return Vector(a).lerp(Vector(b), k)


A0, A1 = ((.32, -3.90, 1.50), (-.04, -.3, 1.02)), ((-.02, -3.42, 1.46), (-.03, -.3, 1.03))
FIX = 1.25  # seconds into a reveal when it starts being put right


def fixing(u, dur=.7):
    return inout((u - FIX) / dur)


def wide(s, u, n):
    s.state(0, 0, 0, 0, 0)
    k = u / n
    s.look(mix(A0[0], A1[0], k), mix(A0[1], A1[1], k), 25, 8)


def door(s, u, n):
    # swings in, knocks the unit, springs back a little; then it is hung the other way
    swing = 62 * (1 - min(1, u / .42) ** 2)
    back = 9 * abs(math.sin((u - .42) * 7)) * math.exp(-(u - .42) * 5) if u > .42 else 0
    s.state(fixing(u, .85), 0, 0, 0, 0, swing + back)
    s.unit_.location.x = UX + (.006 * math.exp(-(u - .42) * 9) * math.sin((u - .42) * 60) if .42 < u < 1.1 else 0)
    k = inout(u / n)
    s.look(mix((.40, -2.75, 1.42), (.28, -2.60, 1.40), k), (-.72, -.62, .98), 25, 5.6)


def socket(s, u, n):
    s.state(1, fixing(u, .75), 0, 0, 0)
    k = inout(u / n)
    p = inout((u - FIX + .1) / .9)
    s.look(mix((.62 - .08 * k, -2.05, 1.42), (.02, -2.05, 1.38), p), mix((.76, 0, 1.36), (.36, 0, 1.26), p), 27, 4)


def water(s, u, n):
    s.state(1, 1, min(1, max(0, (u - FIX) / 1.05)), 0, 0)
    k = inout(u / n)
    s.look(mix((.30, -3.05, 1.50), (.36, -2.90, 1.55), k), (.60, -.98, .05), 30, 5.6)


def tap(s, u, n):
    s.state(1, 1, 1, fixing(u, .6), 0)
    k = inout(u / n)
    s.look(mix((UX + .30, -1.45, 1.42), (UX + .06, -1.42, 1.42), k), (UX + .02, -.20, .97), 30, 4)


def mirror(s, u, n):
    s.state(1, 1, 1, 1, fixing(u, .75))
    k = inout(u / n)
    s.look(mix((UX + .42, -2.55, 1.42), (UX + .30, -2.45, 1.42), k), (UX + .02, 0, 1.55), 27, 5.6)


def last(s, u, n):
    s.state(1, 1, 1, 1, 1)
    k = inout((u + 1 / FPS) / n)
    s.look(mix((.10, -3.60, 1.47), A0[0], k), mix((-.03, -.3, 1.03), A0[1], k), 25, 8)


# name: seconds, move, the point to circle before and after
SHOTS = {
    'wide': (7.8, wide), 'door': (2.5, door), 'socket': (2.3, socket), 'water': (2.5, water), 'tap': (2.3, tap), 'mirror': (2.2, mirror), 'last': (2.8, last),
}


def spots(s):
    return {'door': (UX - .31, -D, .86), 'socket': tuple(s.socket.location), 'water': tuple(POOL if s.pool else DRAIN),
            'tap': (UX + s.tap.location.x, -.12, 1.03), 'mirror': (UX, -.03, s.mirror.location.z)}


if __name__ == '__main__':
    if sys.argv[1] == 'track':
        from bpy_extras.object_utils import world_to_camera_view as seen
        R.setup(100, 1)
        s, out = Mistakes(), {}
        for name, (sec, fn) in SHOTS.items():
            if name in ('wide', 'last'):
                continue
            rows = []
            for f in range(round(sec * FPS)):
                fn(s, f / FPS, sec)
                bpy.context.view_layer.update()
                p = seen(bpy.context.scene, s.cam, Vector(spots(s)[name]))
                rows.append([round(p.x * 1080), round((1 - p.y) * 1920)])
            out[name] = rows
        json.dump(out, open(f'{ROOT}/src/motion/mistakes-track.json', 'w'))
    else:
        out, pct, samples, name = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
        R.setup(pct, samples)
        s = Mistakes()
        for one in name.split(','):
            sec, fn = SHOTS[one]
            os.makedirs(f'{out}/{one}', exist_ok=True)
            for f in range(0, round(sec * FPS), step):
                p = f'{out}/{one}/f{f:04d}.png'
                if not os.path.exists(p):
                    fn(s, f / FPS, sec)
                    render(p)
