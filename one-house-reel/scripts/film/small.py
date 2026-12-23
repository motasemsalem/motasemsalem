"""«كبّر الأوضة من غير هدّ»: one small room, and the four moves that make it look bigger.

    python3 scripts/film/small.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots hook, curtain, legs, mirror, colour, after
"""
import sys
import room as R
from room import *

X, BACK_, FRONT_, H_ = 1.25, 1.35, -4.4, 2.7
WY0, WY1, WZ0, WZ1 = -.75, .65, .95, 2.10   # the window, in the left wall
SECS = {'hook': 4.55, 'curtain': 3.3, 'legs': 2.85, 'mirror': 2.9, 'colour': 3.5, 'after': 1 / 24}


def two_coats(name, before, after):
    """Paint that changes colour from the back of the room towards the camera, with a roller's uneven edge."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .62
    sep, geo, noi = n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeTexNoise')
    noi.inputs['Scale'].default_value = 3
    l.new(geo.outputs['Position'], sep.inputs[0]); l.new(geo.outputs['Position'], noi.inputs['Vector'])
    def op(kind, a, c, clamp=False):
        q = n.new('ShaderNodeMath'); q.operation, q.use_clamp = kind, clamp
        for i, v in enumerate((a, c)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: l.new(v, q.inputs[i])
        return q.outputs[0]
    k = n.new('ShaderNodeValue'); k.name = 'k'; k.outputs[0].default_value = -1  # metres painted from the left wall's foot, up and over
    way = op('ADD', op('MULTIPLY', sep.outputs[2], 1.0), op('MULTIPLY', noi.outputs[0], .5))
    mask = op('MULTIPLY', op('SUBTRACT', k.outputs[0], way), 9, True)
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    l.new(mask, mx.inputs[0]); mx.inputs[6].default_value, mx.inputs[7].default_value = srgb(before), srgb(after)
    l.new(mx.outputs[2], b.inputs['Base Color'])
    return m, k.outputs[0]


class Small:
    def __init__(self):
        sky()
        self.ks = []
        def coat(n, a, b='#e6dccb'):
            m, k = two_coats(n, a, b); self.ks.append(k); return m
        wall, ceil, trim = coat('wallp', '#8f8567'), coat('ceilp', '#f1efec'), coat('trimp', '#4a3524')
        slab('back', (-X - .15, BACK_, 0), (X + .15, BACK_ + .15, H_), wall)
        slab('right', (X, FRONT_, 0), (X + .15, BACK_, H_), wall)
        for a, b in (((-X - .15, FRONT_, 0), (-X, WY0, H_)), ((-X - .15, WY1, 0), (-X, BACK_, H_)), ((-X - .15, WY0, 0), (-X, WY1, WZ0)), ((-X - .15, WY0, WZ1), (-X, WY1, H_))):
            slab('left', a, b, wall)
        slab('ceil', (-X - .15, FRONT_, H_), (X + .15, BACK_ + .15, H_ + .15), ceil)
        # skirting and a dark cornice that cut the wall short
        for z0, z1, d in ((0, .10, .016), (H_ - .09, H_, .05)):
            slab('t', (-X, FRONT_, z0), (-X + d, BACK_, z1), trim, .003); slab('t', (X - d, FRONT_, z0), (X, BACK_, z1), trim, .003); slab('t', (-X, BACK_ - d, z0), (X, BACK_, z1), trim, .003)
        slab('floor', (-X, FRONT_, -.1), (X, BACK_, .002), pbr('parquet', 'herringbone_parquet', 1.6, coat=.25, value=1.35, sat=.7))
        fr = mat('winf', '#f4f2ee', .4)
        for y0, y1, z0, z1 in ((WY0, WY1, WZ0, WZ0 + .05), (WY0, WY1, WZ1 - .05, WZ1), (WY0, WY0 + .05, WZ0, WZ1), (WY1 - .05, WY1, WZ0, WZ1), ((WY0 + WY1) / 2 - .03, (WY0 + WY1) / 2 + .03, WZ0, WZ1)):
            slab('wf', (-X - .10, y0, z0), (-X - .04, y1, z1), fr, .003)
        slab('sill', (-X - .02, WY0 - .04, WZ0 - .03), (-X + .05, WY1 + .04, WZ0), fr, .004)
        # curtains: two pleated panels and a rod, remade each frame
        linen = mat('linen', '#efe6d6', .85)
        q = linen.node_tree.nodes['Principled BSDF'].inputs
        q['Transmission Weight'].default_value = 0; q['Subsurface Weight'].default_value = .0
        self.old = mat('oldc', '#7c4a2e', .85)
        self.panels = [mesh(f'cur{i}', [(0, 0, 0)], [], linen, None, True) for i in range(2)]
        self.oldp = [mesh(f'curo{i}', [(0, 0, 0)], [], self.old, None, True) for i in range(2)]
        blk = mat('blk', '#101114', .35, .8)
        self.rod = lathe('rod', [(.001, -.5), (.010, -.5), (.010, .5), (.001, .5)], blk, None, 24)
        self.rod.rotation_euler = (math.pi / 2, 0, 0)
        # heavy furniture that sits on the floor
        dk, dk2 = pbr('oldwool', 'poly_wool_herringbone', .35, '#7a5b40'), pbr('oldwood', 'walnut_veneer', 1.0, rough=.5, value=.55)
        g = self.heavy = empty('heavy')
        cushion((2.10, .92, .40), (0, 0, .20), dk, g, 0, .05)
        for s in (-1, 1):
            cushion((.28, .92, .66), (s * .94, 0, .33), dk, g, 0, .07)
            cushion((.80, .74, .18), (s * .405, -.09, .47), dk, g, .03, .06)
            cushion((.80, .28, .46), (s * .405, .27, .72), dk, g, .03, .09, (-.14, 0, 0))
        cushion((2.10, .22, .82), (0, .37, .41), dk, g, 0, .07)
        g.location = (0, BACK_ - .52, 0)
        t = self.cube = empty('cube')
        slab('cb', (-.42, -.30, 0), (.42, .30, .42), dk2, .012, t)
        t.location = (.05, -.42, 0)
        # the light, leggy pieces
        fab, red, cream = pbr('sand', 'poly_wool_herringbone', .35, '#efe2cb', value=1.5), pbr('redwool', 'poly_wool_herringbone', .35, '#ff2a35'), pbr('navywool', 'poly_wool_herringbone', .35, '#2f5b9c')
        oak = pbr('oak', 'walnut_veneer', .8, rough=.45, value=1.7)
        g = self.leggy = empty('leggy')
        cushion((1.90, .80, .09), (0, 0, .295), fab, g, 0, .03)
        for s in (-1, 1):
            cushion((.90, .70, .14), (s * .46, -.04, .40), fab, g, .025, .05)
            cushion((.90, .18, .40), (s * .46, .29, .62), fab, g, .025, .07, (-.15, 0, 0))
            for y in (-.32, .32):
                q = lathe('lg', [(.001, 0), (.011, 0), (.018, .25), (.001, .25)], oak, g, 24); q.location = (s * .86, y, .0)
        cushion((.42, .14, .40), (-.62, .08, .64), red, g, .05, .06, (-.26, .1, .1)); cushion((.42, .14, .40), (.60, .08, .64), cream, g, .05, .06, (-.26, -.1, -.1))
        g.location = (0, BACK_ - .46, .002)
        self.table = asset('coffee_table_round_01', (.08, -.38, .002), .4, .62)
        # the mirror facing the window
        m = self.mirror = empty('mirror', None, (X - .02, -.72, 1.18))
        slab('mf', (-.02, -.72, -.98), (.015, .72, .98), mat('gold2', '#c9a04a', .22, 1), .006, m)
        slab('mg', (-.024, -.70, -.96), (-.016, .70, .96), mat('mirrorg', '#f2f5f6', .008, 1), .001, m)
        self.plant = asset('pachira_aquatica_01', (-.98, 1.0, .30), .4, .62, '_d', -4.0)
        lathe('potx', [(.001, 0), (.13, 0), (.15, .02), (.17, .32), (.155, .32), (.14, .29), (.001, .29)], mat('pot', '#e9e6e0', .5), None, 48).location = (-.98, 1.0, .002)
        self.sun = light('sun', 'SUN', (-4, -1.2, 3.4), (0, .2, .4), 5, .02, '#ffdcb0')
        self.win = light('win', 'AREA', (-X - .20, (WY0 + WY1) / 2, 1.55), (0, -.05, 1.35), 40, 1.25, '#dfeaff')
        self.fill = light('fill', 'AREA', (0, FRONT_ + .15, 1.7), (0, 1, 1.2), 14, 2.0, '#fff4e6')
        self.bounce = light('bounce', 'AREA', (X - .10, -.72, 1.35), (-X, 0, 1.2), 0, 1.4, '#eef3ff')
        self.cam = camera((0, -3.6, 1.4), (0, 1, 1.3), 24)
        d = self.cam.data.dof
        d.use_dof, d.focus_distance, d.aperture_fstop = True, 4.0, 8

    def curtain(self, objs, z0, z1, open_, reach):
        """Panels hang from z1 to z0 on both sides of the window; `reach` is how far each runs past the frame."""
        mid = (WY0 + WY1) / 2
        half = (WY1 - WY0) / 2
        for s, ob in zip((-1, 1), objs):
            a, b = mid + s * half * open_, mid + s * (half + reach)
            n, r, v, f = 120, 16, [], []
            for j in range(r + 1):
                z = z1 + (z0 - z1) * j / r
                for i in range(n + 1):
                    p = i / n
                    d = .030 * math.sin(p * math.pi * 2 * 7 + .5 * math.sin(j * .35)) * (.55 + .45 * j / r)
                    v.append((-X + .085 + d, a + (b - a) * p, z))
            for j in range(r):
                for i in range(n):
                    q = j * (n + 1) + i
                    f.append((q, q + 1, q + n + 2, q + n + 1))
            ob.data.clear_geometry(); ob.data.from_pydata(v, [], f); ob.data.update(); ob.data.shade_smooth()

    def show(self, ob, on):
        for o in [ob, *ob.children_recursive]:
            o.hide_render = not on

    def state(self, curtain=0, legs=0, mirror=0, colour=0):
        up, down = inout(curtain / .45), inout((curtain - .35) / .65)
        self.curtain(self.panels, .9 - .885 * down, 2.20 + .42 * up, .80, .12 + .22 * up)
        for o in self.panels: o.hide_render = curtain <= 0
        self.curtain(self.oldp, WZ0 - .06, 2.20, .62, .05)
        for o in self.oldp: o.hide_render = curtain > 0
        self.rod.location = (-X + .085, (WY0 + WY1) / 2, 2.215 + .43 * up)
        self.rod.scale = (1, 1, 1.62 + .5 * up)
        # the heavy pieces lift out, the light ones come down
        a, b = legs / .42, (legs - .30) / .70
        k = min(1, max(0, a)) ** 2
        for o, y in ((self.heavy, BACK_ - .52), (self.cube, -.42)):
            o.location.z = 3.4 * k; self.show(o, a < 1)
        self.leggy.location.z = .002 + 2.9 * (1 - ease(b)); self.show(self.leggy, b > 0)
        self.table.location.z = .002 + 2.9 * (1 - ease((legs - .42) / .58)); self.show(self.table, legs > .42)
        m = ease(mirror)
        self.mirror.location.y = -.72 - 3.2 * (1 - m); self.show(self.mirror, mirror > 0)
        self.bounce.data.energy = 16 * inout((mirror - .5) / .5)
        for k in self.ks:
            k.default_value = -.6 + 4.0 * colour
        self.fill.data.energy = 14 + 8 * inout((mirror - .5) / .5) + 5 * colour
        self.win.data.energy = 40 + 14 * inout(curtain)
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = 1.3

    def look(self, c, at, lens=24, focus=4.0):
        self.cam.location, at = Vector(c), Vector(at)
        self.cam.rotation_euler = (at - self.cam.location).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens, self.cam.data.dof.focus_distance = lens, focus

    def at(self, one, u):
        k = inout(u / SECS[one])
        mix = lambda a, b: Vector(a).lerp(Vector(b), k)
        if one in ('hook', 'after'):
            k = inout(u / SECS['hook']) if one == 'hook' else 1
            self.state(**({} if one == 'hook' else dict(curtain=1, legs=1, mirror=1, colour=1)))
            self.look(Vector((.10, -3.95, 1.42)).lerp(Vector((.0, -3.75, 1.40)), k), (0, 1, 1.28))
        elif one == 'curtain':
            self.state(curtain=min(1, max(.001 if u > .25 else 0, (u - .25) / 1.9)))
            self.look(mix((.80, -2.75, 1.30), (.86, -2.60, 1.22)), mix((-.70, .25, 1.42), (-.70, .25, 1.40)))
        elif one == 'legs':
            self.state(curtain=1, legs=(u - .10) / 1.35)
            self.look(mix((.35, -2.75, 1.05), (.25, -2.55, .62)), mix((0, .8, .72), (0, .8, .62)))
        elif one == 'mirror':
            self.state(curtain=1, legs=1, mirror=(u - .10) / 1.05)
            self.look(mix((-.92, -2.62, 1.45), (-.98, -2.42, 1.45)), mix((1.0, -.28, 1.30), (1.0, -.52, 1.30)))
        elif one == 'colour':
            self.state(curtain=1, legs=1, mirror=1, colour=inout((u - .15) / 2.1))
            self.look(mix((.0, -3.35, 1.25), (.0, -3.55, 1.35)), mix((0, 1, 1.55), (0, 1, 1.42)))


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    s = Small()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                s.at(one, f / FPS)
                render(p)
