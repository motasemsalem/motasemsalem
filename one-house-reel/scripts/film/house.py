"""A villa rising storey by storey at dusk: footings, columns, slabs, walls, glass, then the lights. Usage as room.py; 24 fps, 6 s."""
import room as R
from room import *

LENGTH = 6.0


class House:
    def __init__(self):
        sky('belfast_sunset_puresky', 120)
        self.t0 = {}
        conc, wh = pbr('conc', 'concrete_wall_008', 3.2, value=1.35, sat=.35), pbr('render', 'white_plaster_rough_01', 3, value=1.5, sat=.15)
        wood, stone = pbr('teak', 'walnut_veneer', 2.2, value=1.25), pbr('stone', 'concrete_wall_008', 1.8, value=.5)
        blk = mat('alu', '#121418', .35, .7)
        gl = mat('glass', '#9fb6c8', .02)
        q = gl.node_tree.nodes['Principled BSDF'].inputs
        q['Alpha'].default_value, q['Specular IOR Level'].default_value = .16, 1
        self.lit = [mat('lit', '#ff8a30', .6, emit=0).node_tree.nodes['Principled BSDF'], mat('strip', '#ffd3a0', .5, emit=0).node_tree.nodes['Principled BSDF']]
        self.lit[0].inputs['Base Color'].default_value = srgb('#1c0f06')
        self.lit[0].inputs['Emission Color'].default_value = srgb('#ff8420')
        lit, strip = bpy.data.materials['lit'], bpy.data.materials['strip']
        slab('ground', (-60, -40, -.3), (60, 60, -.02), pbr('grass', 'leafy_grass', 2.4, tint='#6f9a3c', value=1.5))
        slab('path', (-7, -30, -.1), (7.5, -7.2, .02), pbr('paving', 'concrete_pavement', 3, value=.8, sat=.3), .02)
        slab('path2', (.6, -7.2, -.1), (3.4, -3.4, .05), pbr('paving', 'concrete_pavement'), .02)
        pool = mat('pool', '#1d86b8', .03, coat=1, emit=.25)
        slab('poolr', (-6.2, -7.0, -.1), (-1.0, -4.4, .10), wh, .03); slab('pool', (-5.9, -6.7, 0), (-1.3, -4.7, .115), pool, .01)
        up, down = (0, 0, -3.6), (0, 0, 5)
        def add(lo, hi, m, t, off, dur=.7, bev=.015):
            return move(slab('h', lo, hi, m, bev), t, dur, off)
        add((-6.2, -4.2, -.1), (6.2, 4.6, .22), conc, .15, (0, 0, -.6))
        # x0, x1, y0, y1, base, solid side, solid material
        F = [(-5.6, 5.4, -3.2, 4.2, .22, 1, stone), (-4.4, 6.0, -3.9, 4.0, 3.52, -1, wh), (-2.6, 4.6, -2.4, 3.6, 6.82, 1, wood)]
        h = 3.0
        for i, (x0, x1, y0, y1, z, side, sm) in enumerate(F):
            t = .45 + i * .75
            w = x1 - x0
            for a in range(4):
                for b in (y0 + .35, y1 - .35):
                    x = x0 + .35 + (w - .7) * a / 3
                    add((x - .16, b - .16, z), (x + .16, b + .16, z + h), conc, t + a * .05, up, .55)
            ov = .75 if i < 2 else .95
            add((x0 - .35, y0 - ov, z + h), (x1 + .35, y1 + .3, z + h + .30), wh, t + .45, down, .6, .02)
            add((x0 - .2, y0 - ov + .15, z + h - .035), (x1 + .2, y1, z + h), wood, 2.9 + i * .1, (0, -6, 0), .5)
            tt = 2.5 + i * .22
            cut = x0 + w * (.40 if side < 0 else .62)
            sx0, sx1 = (x0, cut) if side < 0 else (cut, x1)
            gx0, gx1 = (cut, x1) if side < 0 else (x0, cut)
            add((x0, y1 - .25, z), (x1, y1, z + h), wh, tt, (0, 8, 0))
            add((sx0, y0, z), (sx1, y0 + .25, z + h), sm, tt + .1, (side * 9, 0, 0))
            for x in (x0, x1 - .22):
                near = (x == x0) == (side < 0)
                add((x, y0, z), (x + .22, y1 if near else y0 + (y1 - y0) * .5, z + h), sm if near else wh, tt + .15, ((-9 if x == x0 else 9), 0, 0)) if near else add((x, y0 + 3, z), (x + .22, y1, z + h), wh, tt + .15, ((-9 if x == x0 else 9), 0, 0))
            tg = 3.3 + i * .15
            n = 4
            for a in range(n + 1):
                x = gx0 + (gx1 - gx0 - .07) * a / n
                add((x, y0 + .28, z), (x + .07, y0 + .38, z + h), blk, tg + a * .04, (0, 0, 6), .5, .004)
            add((gx0, y0 + .31, z), (gx1, y0 + .33, z + h), gl, tg + .15, (0, -5, 0), .5, .002)
            # rooms behind the glass
            add((gx0 + .1, y0 + 4.4, z + .05), (gx1 - .1, y0 + 4.5, z + h - .1), lit, tg, (0, 0, 0), .1)
            add((gx0 + .1, y0 + .5, z + h - .10), (gx1 - .1, y0 + 4.4, z + h - .05), lit, tg, (0, 0, 0), .1)
            add((gx0 + .3, y0 + .45, z), (gx0 + 1.0, y0 + .55, z + h - .1), pbr('curt', 'poly_wool_herringbone', .8, '#f3e9da', value=1.8), tg + .2, (0, 0, 0), .1)
            if i:  # balcony
                bx0, bx1 = gx0 - .1, gx1 + .2
                add((bx0, y0 - .72, z + .28), (bx1, y0 - .69, z + 1.15), gl, 3.9 + i * .1, (0, -4, 0), .5, .003)
                add((bx0, y0 - .735, z + 1.13), (bx1, y0 - .675, z + 1.18), blk, 3.95 + i * .1, (0, -4, 0), .5, .004)
            add((x0 - .25, y0 - ov - .012, z + h + .02), (x1 + .25, y0 - ov + .01, z + h + .055), strip, 3.9, (0, 0, 0), .1, .002)
            # a punched window in the solid part
            wx = (sx0 + sx1) / 2
            if i != 0:
                add((wx - .55, y0 - .03, z + .7), (wx + .55, y0 + .02, z + 2.4), blk, tg + .2, (0, -4, 0), .5, .01)
                add((wx - .48, y0 - .045, z + .77), (wx + .48, y0 + .0, z + 2.33), lit, tg + .25, (0, -4, 0), .5, .004)
        for a in range(26):  # timber screen on the first floor
            x = -4.35 + a * .165
            add((x, -4.02, 3.55), (x + .07, -3.92, 6.5), wood, 3.4 + a * .02, (0, 0, 6), .5, .006)
        # entrance on the ground floor's solid side
        add((2.0, -3.30, .22), (3.2, -3.17, 2.75), wood, 3.6, (0, -4, 0), .5, .01)
        add((3.06, -3.36, 1.0), (3.09, -3.30, 2.0), mat('gold2', '#c9a04a', .2, 1), 3.75, (0, -3, 0), .4, .004)
        add((1.95, -3.2, 2.80), (3.25, -3.16, 2.84), strip, 3.9, (0, 0, 0), .1, .002)
        lg = decal('sign', f'{ROOT}/public/brand/icon-white.png', 1.15, 1.15 * 665 / 1578, .3, None, (4.45, -3.24, 2.3), (math.pi / 2, 0, 0))
        move(lg, 4.1, .5, (0, -2, 0))
        tree = None
        for x, y, s, a in ((-9.0, 1.5, .42, .4), (9.2, 4, .5, 2.2), (-13, 11, .5, 4), (3, 13, .55, 1), (13, 16, .6, 5)):
            if not tree:
                tree = asset('jacaranda_tree', (x, y, 0), a, s)
                continue
            g = empty('tree', None, (x, y, 0))  # the others share its meshes: the full tree is heavy
            g.rotation_euler, g.scale = (0, 0, a), (s,) * 3
            for o in tree.children_recursive:
                if o.type == 'MESH':
                    c = link(o.copy())
                    c.parent, c.matrix_parent_inverse, c.matrix_basis = g, o.matrix_parent_inverse, o.matrix_local
        rn = random.Random(1)
        leaf = [mat(f'leaf{a}', c, .7) for a, c in enumerate(('#2c4a1c', '#3c5f24', '#4c7430'))]
        def hedge(x0, x1, y, dy, ht, t):  # clipped planting along the plinth
            v, f = [[], [], []], [[], [], []]
            for _ in range(int(2600 * (x1 - x0) * (dy + .5) * .45)):
                a = rn.randrange(3)
                p = Vector((rn.uniform(x0, x1), y + rn.uniform(-dy, dy), rn.uniform(.05, ht)))
                side = rn.randrange(4)
                if side == 0: p.z = ht + rn.gauss(0, .035)
                elif side == 1: p.y = y - dy + rn.gauss(0, .03)
                d, e = Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized() * .055, Vector((rn.gauss(0, 1), rn.gauss(0, 1), rn.gauss(0, 1))).normalized() * .032
                b = len(v[a]); v[a] += [p - d, p + e, p + d, p - e]; f[a].append((b, b + 1, b + 2, b + 3))
            for a in range(3):
                move(mesh('hedge', v[a], f[a], leaf[a], None, False), t, .6, (0, 0, -1.2))
        hedge(3.9, 6.6, -4.9, .3, .75, 3.9); hedge(-6.5, .3, -4.0, .16, .5, 4.0); hedge(-7.2, -6.5, -5.6, 1.4, .7, 4.1)
        self.sun = light('sun', 'SUN', (-10, -8, 6), (0, 0, 3), 2.2, .04, '#ffd9bd')
        self.pts = [light('in', 'POINT', (x, y, z), (0, 0, 0), 0, .3, '#ffb568') for x, y, z in ((-2.5, -1.2, 2.2), (3.0, -1.5, 5.6), (-.8, -.6, 8.8), (2.6, -4.6, 2.6))]
        self.cam = camera((0, -20, 3), (0, 0, 4), 27)

    def pose(self, t):
        for ob, rest, rz, start, dur, off, spin in MOVES:
            k = ease((t - start) / dur)
            ob.location = rest + off * (1 - k)
            for o in [ob, *ob.children_recursive]:
                o.hide_render = t < start
        on = inout((t - 4.2) / .8)
        self.lit[0].inputs['Emission Strength'].default_value = .03 + .75 * on
        self.lit[1].inputs['Emission Strength'].default_value = 5 * on
        for p in self.pts:
            p.data.energy = 120 * on
        self.sun.data.energy = 2.4 - 1.7 * on
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .95 - .62 * on
        k = inout(t / LENGTH)
        a = math.radians(-34 + 24 * k)
        r = 21.5 - 3.6 * k
        c, q = Vector((r * math.sin(a), -r * math.cos(a), 1.7 + 3.0 * k)), Vector((.2, 0, 5.3 + .1 * k))
        self.cam.location, self.cam.rotation_euler = c, (q - c).to_track_quat('-Z', 'Y').to_euler()


if __name__ == '__main__':
    R.main(House)
