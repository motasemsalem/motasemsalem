"""The factory line: the company's navy bathroom unit comes together panel by panel in a marble bathroom, then changes colour. Usage as room.py; 24 fps, 8 s."""
import room as R
from room import *

LENGTH = 8.0
W, D, HH, Z = .62, .46, .50, .40  # the unit, metres; it hangs at Z


def marble(name, base, vein, rough, scale=1.0, tile=(.9, .9)):
    """Polished stone with crackling veins, in large tiles."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Roughness'].default_value, b.inputs['Coat Weight'].default_value = rough, .4
    pos = n.new('ShaderNodeNewGeometry').outputs['Position']
    ns = n.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value, ns.inputs['Detail'].default_value = 2.2 * scale, 6
    l.new(pos, ns.inputs['Vector'])
    add = n.new('ShaderNodeVectorMath')
    add.operation = 'MULTIPLY_ADD'
    l.new(ns.outputs['Color'], add.inputs[0]); add.inputs[1].default_value = (.55,) * 3; l.new(pos, add.inputs[2])
    prev = None
    for sc, wide, amt in ((1.15, .012, 1), (2.9, .008, .45)):
        v = n.new('ShaderNodeTexVoronoi')
        v.feature = 'DISTANCE_TO_EDGE'
        v.inputs['Scale'].default_value = sc * scale
        l.new(add.outputs[0], v.inputs['Vector'])
        r = n.new('ShaderNodeMapRange')
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = 0, wide, amt, 0
        l.new(v.outputs['Distance'], r.inputs[0])
        if prev:
            q = n.new('ShaderNodeMath'); q.operation = 'MAXIMUM'
            l.new(prev, q.inputs[0]); l.new(r.outputs[0], q.inputs[1]); prev = q.outputs[0]
        else:
            prev = r.outputs[0]
    fade = n.new('ShaderNodeMath'); fade.operation = 'MULTIPLY'  # veins thin out here and there
    l.new(prev, fade.inputs[0]); l.new(ns.outputs[0], fade.inputs[1])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    l.new(fade.outputs[0], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = srgb(base), srgb(vein)
    l.new(mx.outputs[2], b.inputs['Base Color'])
    return m


class Bath:
    def __init__(self):
        sky()
        stone, light_ = marble('dark', '#1c1a1a', '#e9dccb', .16), marble('pale', '#e6e0d6', '#8d8172', .14, .8)
        joint = mat('joint', '#0c0b0b', .8)
        slab('jb', (-1.7, .02, 0), (1.5, .12, 2.9), joint)
        for i in range(4):
            for j in range(3):
                x, z = -1.7 + i * .8, j * .97
                move(slab('tile', (x + .0015, 0, z + .0015), (x + .7985, .02, z + .9685), stone, .0012), .0 + i * .07 + j * .10, .7, (0, -.9, 0))
        slab('floor', (-1.7, -3.2, -.05), (1.5, .1, 0), light_)
        slab('left', (-1.8, -3.2, 0), (-1.7, .1, 2.9), light_)
        slab('ceil', (-1.8, -3.2, 2.7), (1.6, .1, 2.8), mat('gyp', '#efeae2', .7))
        for z0, z1 in ((0, .55), (2.35, 2.9)):
            slab('rw', (1.5, -3.2, z0), (1.62, .1, z1), light_)
        slab('rw', (1.5, -.42, .55), (1.62, .1, 2.35), light_); slab('rw', (1.5, -3.2, .55), (1.62, -1.75, 2.35), light_)
        blk = mat('alu', '#14161a', .35, .7)
        for y in (-1.75, -1.10, -.45):
            slab('wf', (1.53, y, .55), (1.57, y + .035, 2.35), blk)
        self.glow = mat('ledw', '#ffd9a8', .5, emit=0).node_tree.nodes['Principled BSDF']
        slab('led', (-1.68, -.035, 2.66), (1.48, -.012, 2.675), mat('ledw', ''), .001)
        self.unit()
        # mirror with a lit edge
        self.ring = mat('ledm', '#dcefff', .5, emit=0).node_tree.nodes['Principled BSDF']
        g = empty('mirror', None, (0, -.012, 1.62))
        slab('mg', (-.335, -.012, -.435), (.335, 0, .435), mat('ledm', ''), .003, g)
        slab('mm', (-.315, -.020, -.415), (.315, -.010, .415), mat('mirror', '#e8eef2', .015, 1), .002, g)
        move(g, 3.7, .7, (0, -.8, .3))
        # tap, soap, towel, plant
        ch = mat('chrome', '#d8dde2', .08, 1)
        t = empty('tap', None, (0, -.085, Z + HH + .035))
        lathe('tb', [(.001, 0), (.026, 0), (.026, .006), (.020, .010), (.020, .125), (.018, .132), (.001, .134)], ch, t, 40)
        sp = tube('ts', .0095, ch, t, 4); set_tube(sp, [(0, -.01, .092), (0, -.05, .108), (0, -.09, .108), (0, -.125, .088)])
        lv = capsule('tl', .0055, .06, ch, t)
        lv.location, lv.rotation_euler = (0, .005, .142), (1.25, 0, 0)
        move(t, 3.2, .5, (0, 0, .7))
        b = empty('soap', None, (.235, -.10, Z + HH + .035))
        lathe('sb', [(.001, 0), (.028, 0), (.030, .004), (.030, .085), (.012, .100), (.012, .118), (.001, .118)], mat('amber', '#5a2c0e', .12, coat=1), b, 40)
        lathe('sl', [(.0305, .020), (.0305, .062)], mat('label', '#f1e8d8', .7), b, 40); lathe('sp', [(.001, .118), (.014, .118), (.014, .130), (.004, .132), (.004, .150), (.001, .150)], blk, b, 24)
        move(b, 3.9, .5, (0, 0, .7))
        move(asset('pachira_aquatica_01', (-1.32, -.38, .30), 1.2, .62, '_b', 0), 4.1, .7, (0, 0, 1.8))
        pot = lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#e9e6e0', .5), None, 48)
        pot.location = (-1.32, -.38, 0); move(pot, 4.0, .7, (0, 0, 1.8))
        self.win = light('win', 'AREA', (2.6, -1.4, 1.9), (0, -.3, .8), 85, 1.5, '#ffe9cf')
        self.fill = light('fill', 'AREA', (-1.0, -3.0, 2.2), (0, 0, .9), 26, 1.6, '#e4ecff')
        self.spot = light('spot', 'AREA', (0, -.55, 2.6), (0, -.15, .8), 0, .25, '#ffd9ae')
        self.under = light('under', 'AREA', (0, -.2, Z - .02), (0, -.2, 0), 0, .4, '#ffb870')
        self.cam = camera((0, -2, 1.2), (0, 0, .9), 35)
        self.cam.data.dof.use_dof, self.cam.data.dof.aperture_fstop = True, 3.2

    def unit(self):
        """The real one: navy board, a gold strip under the top band, one long gold handle at the doors' meeting line, the name plate top right, one-piece white basin."""
        body = mat('board', '#0b2a55', .34, coat=.3)
        self.body = body.node_tree.nodes['Principled BSDF'].inputs['Base Color']
        ply, gold = mat('bordw', '#e9ecec', .55), mat('gold2', '#c9a04a', .2, 1)
        y0, y1, z1 = -D, -.004, Z + HH
        t = .016
        def pc(lo, hi, m, start, off, spin=0, bev=.0015):
            return move(slab('pc', lo, hi, m, bev), start, .75, off, spin)
        pc((-W / 2, y1 - t, Z), (W / 2, y1, z1), ply, .9, (0, 0, 1.4))
        pc((-W / 2, y0 + .02, Z), (-W / 2 + t, y1, z1), body, 1.15, (-1.3, 0, 0), -.5)
        pc((W / 2 - t, y0 + .02, Z), (W / 2, y1, z1), body, 1.25, (1.3, 0, 0), .5)
        pc((-W / 2, y0 + .02, Z), (W / 2, y1, Z + t), body, 1.4, (0, 0, -.38))
        pc((-W / 2 + t, y0 + .04, Z + .24), (W / 2 - t, y1, Z + .24 + t), ply, 1.55, (0, -1.4, 0))
        band = z1 - .115
        pc((-W / 2, y0, band), (W / 2, y0 + .02, z1), body, 1.75, (0, -1.4, .3))
        pc((-W / 2 + .001, y0 + .012, band - .036), (W / 2 - .001, y0 + .024, band), gold, 1.95, (-1.5, 0, 0))
        for s in (-1, 1):
            a, b = sorted((s * .0012, s * W / 2))
            pc((a, y0, Z), (b, y0 + .019, band - .036), body, 2.1 + .1 * (s > 0), (s * .5, -1.3, 0), s * .9)
        h = empty('handle', None, (0, y0 - .022, Z + .165))
        for s in (-1, 1):
            slab('hb', (s * .0075 - .0055, -.004, -.105), (s * .0075 + .0055, .004, .105), gold, .002, h)
            slab('hw', (min(s * .002, s * .021), -.005, -.045), (max(s * .002, s * .021), .005, .045), gold, .003, h)
            for z in (-.08, .08):
                slab('hp', (s * .0075 - .004, 0, z - .004), (s * .0075 + .004, .023, z + .004), gold, .001, h)
        move(h, 2.5, .5, (0, -.9, 0))
        p = empty('plate', None, (W / 2 - .062, y0 - .003, z1 - .034))
        slab('pl', (-.036, -.003, -.011), (.036, .003, .011), mat('brass2', '#d9ae52', .3, .8), .002, p)
        decal('pll', f'{ROOT}/public/brand/wordmark-white.png', .058, .058 * 180 / 1578, .5, p, (0, -.0036, 0), color='#1a1206')
        move(p, 2.7, .5, (0, -.9, 0))
        self.basin()

    def basin(self):
        """One piece of ceramic: a slim slab with a soft rectangular bowl sunk in it."""
        cer = mat('ceramic', '#fbfbf9', .07, coat=1)
        x, y0, y1, z = W / 2 + .012, -D - .022, -.002, Z + HH
        n, k = 64, 44
        v, f = [], []
        for j in range(k + 1):
            for i in range(n + 1):
                a, b = -x + 2 * x * i / n, y0 + (y1 - y0) * j / k
                u, w = abs(a) / .245, abs(b - (y0 + .185)) / .145
                r = (u ** 5 + w ** 4) ** .22
                dip = inout((1.02 - r) / .34)
                v.append((a, b, z + .034 - .098 * dip))
        for j in range(k):
            for i in range(n):
                q = j * (n + 1) + i
                f.append((q, q + 1, q + n + 2, q + n + 1))
        top = mesh('btop', v, f, cer)
        s = top.modifiers.new('s', 'SOLIDIFY'); s.thickness, s.offset = .012, -1
        rim = slab('brim', (-x, y0, z + .001), (x, y0 + .012, z + .0365), cer, .003)
        g = empty('basin')
        for o in (top, rim, slab('bl', (-x, y0, z + .001), (-x + .012, y1, z + .0365), cer, .003), slab('br', (x - .012, y0, z + .001), (x, y1, z + .0365), cer, .003)):
            o.parent = g
        lathe('drain', [(.001, .002), (.016, .002), (.020, 0)], mat('chrome', '#d8dde2', .08, 1), g, 32).location = (0, y0 + .185, z - .063)
        move(g, 2.9, .65, (0, 0, 1.0))

    def pose(self, t):
        for ob, rest, rz, start, dur, off, spin in MOVES:
            k = ease((t - start) / dur)
            ob.location, ob.rotation_euler.z = rest + off * (1 - k), rz + spin * (1 - k)
            for o in [ob, *ob.children_recursive]:
                o.hide_render = t < start
        on = inout((t - 4.3) / .6)
        self.ring.inputs['Emission Strength'].default_value = 5 * on
        self.glow.inputs['Emission Strength'].default_value = 7 * on
        self.spot.data.energy, self.under.data.energy = 14 * on, 5 * on
        cols = [(0, '#0b2a55'), (5.1, '#101113'), (6.0, '#eceae5')]
        a = srgb(cols[0][1])
        for t0, c in cols[1:]:
            u = inout((t - t0) / .35)
            a = [p + (q - p) * u for p, q in zip(a, srgb(c))]
        self.body.default_value = a
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .9
        k = inout(t / LENGTH)
        c, q = Vector((-.95 + 1.35 * k, -2.0 - .25 * math.sin(math.pi * k), 1.28 - .04 * k)), Vector((.02, -.1, .93 + .10 * k))
        self.cam.location, self.cam.rotation_euler = c, (q - c).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens = 33
        self.cam.data.dof.focus_distance = (Vector((0, -D, .7)) - c).length


if __name__ == '__main__':
    R.main(Bath)
