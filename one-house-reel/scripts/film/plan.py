"""The website's design studio: the plan drawn on a phone (a real capture of the editor, estimate hidden) grows into a furnished model, and the camera dives into the living room.

Same usage as room.py: plan.py <out dir> <pct> <samples> t=1,3 | <first> <last>. 24 fps, 5 s.
"""
import room as R
from room import *

LENGTH = 5.0
PX = .78 / 550            # one pixel of the capture (at 550 wide) in scene metres
S = 259 * PX / 6.1        # the living room is about 6.1 m wide
ROOMS = {'hall': (55, 206, 314, 421), 'master': (314, 206, 496, 378), 'bed': (314, 378, 496, 530), 'kitchen': (55, 421, 184, 551), 'bath': (184, 421, 271, 530), 'pass': (271, 421, 314, 530)}
WALLS = [  # x0, y0, x1, y1 in capture pixels, start
    (55, 206, 496, 206, .9), (55, 206, 55, 551, 1.0), (496, 206, 496, 530, 1.1), (314, 206, 314, 340, 1.2), (314, 366, 314, 500, 1.3), (314, 378, 496, 378, 1.35),
    (55, 421, 100, 421, 1.4), (130, 421, 205, 421, 1.45), (232, 421, 280, 421, 1.5), (184, 421, 184, 551, 1.5), (271, 421, 271, 480, 1.55), (271, 508, 271, 530, 1.55), (184, 530, 496, 530, 1.6), (55, 551, 104, 551, 1.65), (146, 551, 184, 551, 1.65)]


def P(x, y):
    return (x - 275) * PX, (595 - y) * PX


class Plan:
    def __init__(self):
        g = self.g = empty('phone')
        w, h = 550 * PX, 1191 * PX
        blk, steel = mat('glass', '#07090d', .12, coat=1), mat('frame', '#1a2434', .25, .9)
        box('body', (w + .035, h + .035, .045), (0, 0, -.028), steel, g, .02, 5)
        box('bezel', (w + .022, h + .022, .004), (0, 0, -.004), blk, g, .0018, 2)
        scr = decal('screen', f'{ROOT}/public/film/studio-plan.png', w, h, .25, g, (0, 0, .0004), (0, 0, 0))
        nt = scr.data.materials[0].node_tree
        b, t = nt.nodes['Principled BSDF'], next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        nt.links.new(t.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = .35
        t2, mx = nt.nodes.new('ShaderNodeTexImage'), nt.nodes.new('ShaderNodeMix')  # the studio's opening sheet, before the plan
        t2.image, mx.data_type = bpy.data.images.load(f'{ROOT}/public/film/studio-start.png'), 'RGBA'
        nt.links.new(t2.outputs[0], mx.inputs[6]); nt.links.new(t.outputs[0], mx.inputs[7])
        for s_ in ('Base Color', 'Emission Color'):
            nt.links.new(mx.outputs[2], b.inputs[s_])
        self.page = mx.inputs[0]
        self.walls, self.floors, self.items = [], [], []
        wm, cap = mat('wm', '#f5f2ec', .6), mat('capm', '#0b3468', .5)
        ht = 2.5 * S
        for x0, y0, x1, y1, t0 in WALLS:
            (ax, ay), (bx, by) = P(x0, y0), P(x1, y1)
            e = empty('wall', g, ((ax + bx) / 2, (ay + by) / 2, .001))
            th = .0095
            sz = (abs(bx - ax) + th, th) if ay == by else (th * .96, abs(by - ay) + th * .93)  # never share a face at a corner
            box('w', (*sz, ht), (0, 0, ht / 2), wm, e, .0008, 2)
            box('c', (*sz, .0022), (0, 0, ht + .0011), cap, e, .0005, 1)
            self.walls.append((e, t0))
        par, tile, tile2 = pbr('parq', 'herringbone_parquet', .11, coat=.3, value=1.25, sat=.75), pbr('tl', 'marble_01', .16, value=1.35, sat=.35), pbr('tl2', 'concrete_wall_008', .2, value=1.6)
        for i, (n, (x0, y0, x1, y1)) in enumerate(ROOMS.items()):
            (ax, ay), (bx, by) = P(x0, y0), P(x1, y1)
            f = slab('f', (ax, by, 0), (bx, ay, .0025), {'kitchen': tile, 'bath': tile2}.get(n, par), .0002, g)
            self.floors.append((f, 1.7 + i * .1))
        self.furnish()
        s = bpy.context.scene
        nt = s.world.node_tree
        nt.nodes['Background'].inputs[0].default_value, nt.nodes['Background'].inputs[1].default_value = srgb('#cfdcf0'), .5
        fl = pbr('desk', 'walnut_veneer', 1.6, coat=.2, value=.8, sat=.75)
        d = slab('desk', (-4, -4, -.12), (4, 5, -.052), fl, .001)
        light('key', 'AREA', (-1.5, 1.7, 1.9), (0, .3, 0), 80, .9, '#ffe2bd')
        light('fill', 'AREA', (1.9, -1.2, 1.7), (0, .2, 0), 20, 1.6, '#c4d9ff')
        light('rim', 'AREA', (1.4, 2.4, .8), (0, .4, 0), 26, .7, '#ffffff')
        self.cam = camera((0, -1.4, 1.5), (0, 0, 0), 40)
        self.cam.data.dof.use_dof, self.cam.data.dof.aperture_fstop = True, 2.4
        self.cam.data.clip_start = .005

    def put(self, ob, x, y, turn, t0, scale=1):
        px, py = P(x, y)
        ob.parent = self.g
        ob.location, ob.rotation_euler, ob.scale = (px, py, .003), (0, 0, turn), (S * scale,) * 3
        self.items.append((ob, Vector((px, py, .003)), t0))

    def bed(self, wide, color):
        g = empty('bed')
        lin, bl, wood = pbr('linen', 'poly_wool_herringbone', .5, '#fffaf2', value=2.2), pbr('bl' + color, 'poly_wool_herringbone', .4, color, value=1.4), mat('bw', '#6b4630', .5)
        cushion((wide + .1, 2.05, .22), (0, 0, .16), wood, g, 0, .03)
        cushion((wide, 1.95, .24), (0, 0, .38), lin, g, .03, .06)
        cushion((wide + .06, 1.25, .12), (0, -.36, .50), bl, g, .03, .05)
        cushion((wide + .3, .10, 1.05), (0, 1.03, .55), bl, g, .01, .04)
        for s in (-1, 1):
            cushion((wide * .42, .42, .16), (s * wide * .24, .68, .57), lin, g, .05, .06, (.2, 0, 0))
        return g

    def furnish(self):
        PI = math.pi
        rug = pbr('rug', 'poly_wool_herringbone', .9, '#fff4e4', value=2.2)
        e = empty('rug'); cushion((3.2, 2.3, .03), (0, 0, .02), rug, e, 0, .012)
        self.put(e, 180, 318, 0, 2.05)
        self.put(sofa(), 180, 268, 0, 2.15)
        self.put(asset('coffee_table_round_01'), 180, 322, .4, 2.3, .85)
        self.put(asset('mid_century_lounge_chair'), 246, 340, .7, 2.4)
        self.put(asset('modern_wooden_cabinet'), 74, 330, PI / 2, 2.45)
        self.put(asset('pachira_aquatica_01', pick='_d', dx=-4.0), 292, 230, 0, 2.55)
        self.put(self.bed(1.8, '#0b3468'), 412, 268, 0, 2.3)
        self.put(self.bed(1.3, '#c8202c'), 420, 432, 0, 2.45)
        dk, top, br = mat('kn', '#0b3468', .4), mat('kt', '#f2f0ea', .2, coat=.5), mat('kb', '#c99a45', .25, 1)
        k = empty('kit')
        for size, at in (((2.7, .6, .86), (0, 0, .43)), ((.6, 2.0, .86), (-1.05, -1.3, .43))):
            box('kb', size, at, dk, k, .01, 2)
            box('kt', (size[0] + .04, size[1] + .04, .05), (at[0], at[1], .885), top, k, .008, 2)
        box('fr', (.7, .66, 1.9), (1.0, 0, .95), mat('frg', '#b9bec6', .3, .8), k, .02, 3)
        self.put(k, 118, 437, 0, 2.4)
        u = empty('vanity')  # a bathroom unit like theirs: navy, brass strip, white basin
        box('v', (.9, .5, .5), (0, 0, .55), dk, u, .01, 2)
        box('vs', (.9, .012, .03), (0, -.252, .62), br, u, .002, 1)
        box('vt', (.94, .54, .05), (0, 0, .825), top, u, .008, 2)
        lathe('vb', [(.001, .85), (.14, .85), (.21, .98), (.20, .98), (.13, .87), (.001, .87)], top, u, 40)
        cushion((.45, .68, .40), (-.95, .0, .22), top, u, .02, .08)
        self.put(u, 236, 438, 0, 2.5)

    def pose(self, t):
        self.page.default_value = inout((t - .05) / .25)
        for e, t0 in self.walls:
            k = ease((t - t0) / .7)
            e.scale = (1, 1, max(.0001, k))
            for c in e.children:
                c.hide_render = t < t0
        for f, t0 in self.floors:
            f.hide_render = t < t0
            k = ease((t - t0) / .45)
            f.scale = (max(.001, k), max(.001, k), 1)
        for ob, rest, t0 in self.items:
            k = ease((t - t0) / .6)
            ob.location = rest + Vector((0, 0, .28 * (1 - k)))
            for o in [ob, *ob.children_recursive]:
                o.hide_render = t < t0
        a, d = inout((t + 1.7) / 5.0), inout((t - 3.3) / 1.7) ** 1.5
        hx, hy = P(180, 325)
        p0, q0 = Vector((.06, -.62, 2.30)), Vector((0, .02, 0))
        p1, q1 = Vector((.30, -.62, 1.22)), Vector((.02, .24, .04))
        p2, q2 = Vector((hx + .02, hy - .085, .118)), Vector((hx, hy + .12, .040))
        c, q = p0.lerp(p1, a).lerp(p2, d), q0.lerp(q1, a).lerp(q2, d)
        self.cam.location, self.cam.rotation_euler = c, (q - c).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.dof.focus_distance = (q - c).length
        self.cam.data.dof.aperture_fstop = 2.4 + 9 * d
        self.cam.data.lens = 40 - 17 * d


if __name__ == '__main__':
    R.main(Plan)
