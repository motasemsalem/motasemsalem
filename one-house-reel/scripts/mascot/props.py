"""The bathroom unit Beeto shows off, modelled on the company's own 60 cm unit (navy, brass strip, name plate), and water for it."""
import random
from beeto import *

VX, VY = .98, .95  # the unit's middle, and the face of the wall it hangs on


def unit(color='#0b2a55', x=VX, y=VY, z=.55, parent=None):
    g = empty('unit', parent, (x, y, z))
    body, gold = mat('unit' + color, color, .32, coat=.35), mat('gold', GOLD, .22, 1)
    W, H, D = 1.62, .98, .82
    box('carcass', (W, D, H), (0, -D / 2, H / 2), body, g, .025)
    box('strip', (W + .01, .02, .075), (0, -D - .006, H - .27), gold, g, .008, 3)
    for s in (-1, 1):
        box(f'door{s}', (W / 2 - .02, .05, H - .35), (s * W / 4, -D - .022, (H - .35) / 2 + .015), body, g, .018)
        h = capsule('handle', .022, .26, gold, g)
        h.location = (s * .075, -D - .10, .24)
        for k in (.27, .47):
            box('post', (.02, .07, .02), (s * .075, -D - .07, k), gold, g, .004, 2)
    # brass plate with the name, top right like the real one
    box('uplate', (.32, .018, .10), (W / 2 - .24, -D - .012, H - .115), mat('brass', '#e3b04b', .38, .55), g, .008, 3)
    decal('uplate-l', f'{ROOT}/public/brand/wordmark-white.png', .26, .26 * 180 / 1578, .5, g, (W / 2 - .24, -D - .0225, H - .115), color='#1a1206')
    # basin: slab with a bowl standing on it
    cer = mat('ceramic', '#ffffff', .12, coat=1)
    box('slab', (W + .08, D + .06, .07), (0, -D / 2 - .02, H + .035), cer, g, .025)
    lathe('bowl', [(.001, .10), (.20, .10), (.34, .14), (.44, .24), (.47, .32), (.485, .33), (.50, .32), (.47, .20), (.38, .10), (.28, .07), (.001, .07)], cer, g, 64, (1.15, .68, .85)).location = (0, -D / 2 - .03, H + .005)
    # tap
    t = tube('tap', .03, gold, g, 4)
    set_tube(t, [(0, -.10, H + .07), (0, -.10, H + .72), (0, -.18, H + .72), (0, -.36, H + .60)])
    capsule('lever', .018, .12, gold, g).location = (.09, -.10, H + .12)
    return g


def wall(x=VX, y=VY, w=2.5, h=3.5, color='#e9e2d4'):
    """A tiled panel with a round lit mirror."""
    g = empty('wall', None, (x, y, 0))
    box('panel', (w, .14, h), (0, .09, h / 2), mat('grout', '#cfc6b4', .8), g, .05)
    tile = mat('tile', color, .25, coat=.5)
    n, m = 4, 6
    tw, th = (w - .08) / n, (h - .08) / m
    for i in range(n):
        for j in range(m):
            box('t', (tw - .02, .03, th - .02), (-w / 2 + .04 + tw * (i + .5), .012, .04 + th * (j + .5)), tile, g, .01, 2)
    lathe('ring', [(.50, 0), (.50, .06), (.56, .06), (.56, 0)], mat('gold', GOLD, .22, 1), g, 64)
    r = bpy.data.objects['ring']
    r.rotation_euler, r.location = (math.pi / 2, 0, 0), (0, -.02, 2.72)
    lathe('glass', [(.001, .03), (.5, .03)], mat('mirror', '#e6eef8', .04, 1), g, 64)
    q = bpy.data.objects['glass']
    q.rotation_euler, q.location = (math.pi / 2, 0, 0), (0, -.02, 2.72)
    return g


class Water:
    """A splash thrown at the unit's doors: it hits, breaks up and falls off."""

    def __init__(self, n=170, seed=4):
        rnd = random.Random(seed)
        m = mat('water', '#e6f4ff', 0, coat=.6)
        q = m.node_tree.nodes['Principled BSDF'].inputs
        q['Transmission Weight'].default_value, q['IOR'].default_value = 1, 1.33
        bpy.context.scene.cycles.max_bounces = 6
        bpy.context.scene.cycles.transmission_bounces = 6
        bead = mat('bead', '#bcdcff', .05, coat=1)
        bead.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .5
        self.d = []
        first = None
        for i in range(n):
            if first is None:
                o = first = ball('drop', 1, (0, 0, -5), m, None, seg=14)
            else:
                o = link(bpy.data.objects.new('drop', first.data))
            hit = Vector((VX + rnd.gauss(0, .34), VY - .90, 1.02 + rnd.gauss(0, .17)))
            src = Vector((1.9 + rnd.gauss(0, .1), -3.6 + rnd.gauss(0, .15), .9 + rnd.gauss(0, .12)))
            delay = rnd.random() ** .8 * .34
            fly = .42 + rnd.random() * .06
            out = Vector((rnd.gauss(0, 1.1) + (hit.x - VX) * 2.4, -rnd.uniform(.25, 1.9), rnd.uniform(-.2, 2.6)))
            r = rnd.choice((.014, .02, .03, .045, .07))
            stick = rnd.random() < .16
            if stick:  # beads left on the door
                r = min(r, .02)
                o.material_slots[0].link = 'OBJECT'
                o.material_slots[0].material = bead
            self.d.append((o, hit, src, delay, fly, out, r, stick))

    def pose(self, t):
        """t = seconds since the water was thrown."""
        for o, hit, src, delay, fly, out, r, stick in self.d:
            a = t - delay
            if a <= 0 or t > 3:
                o.location = (0, 0, -5)
                continue
            if a < fly:
                u = a / fly
                p = src.lerp(hit, u) + Vector((0, 0, 1.0 * u * (1 - u)))
                v = (hit - src) / fly + Vector((0, 0, (1 - 2 * u) / fly))
            elif stick:
                b = a - fly
                slide = max(0, b - .25) * .16
                o.location = (hit.x, VY - .873, max(.62, hit.z - slide))
                o.rotation_euler = (0, 0, 0)
                o.scale = (r * .8, r * .35, r * 1.15)
                continue
            else:
                b = a - fly
                p = hit + out * b + Vector((0, 0, -4.9 * b * b))
                v = out + Vector((0, 0, -9.8 * b))
                if p.z < r:
                    o.location = (0, 0, -5)
                    continue
            o.location = p
            o.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
            st = min(1.2, v.length * .11)
            o.scale = (r * (1 - .25 * st), r * (1 - .25 * st), r * (1 + 1.1 * st))
