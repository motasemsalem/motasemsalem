"""«أوضة واحدة و٤ إضاءات»: the film's finished living room at night under four kinds of light, one camera move for all.

    python3 scripts/film/lights.py <out dir> <pct> <samples> <shot[,shot]> [step]     shots 1..4; frames already there are skipped
"""
import sys
import room as R
from room import *

SEC = 3.0


class Lights(Room):
    def __init__(self):
        super().__init__()
        self.pose(20)
        for o in list(bpy.data.objects):  # the hanging lamps would compete with the four looks
            if o.name.startswith('modern_ceiling_lamp'):
                for q in [o, *o.children_recursive]:
                    q.hide_render = True
        for l in (*self.lights, self.sun, self.fill):
            l.data.energy = 0
        self.portal.data.color, self.portal.data.energy = (.35, .52, 1), 9
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .10
        black, z = mat('blk', '#101114', .35, .8), H - .22
        self.cove.inputs['Emission Color'].default_value = srgb('#ffdcb4')
        # 1: a bare bulb on its flex
        tube_ = lathe('flex', [(.004, 0), (.004, .42)], black, None, 12); tube_.location = (-.05, .75, z - .42)
        self.pendant = [tube_]
        cap = lathe('cap', [(.001, 0), (.022, 0), (.022, .06), (.001, .06)], black, None, 24); cap.location = (-.05, .75, z - .47)
        self.glass = mat('bulbm', '#f4f7ff', .4, emit=0)
        b = lathe('bulb', [(.001, -.10), (.022, -.095), (.036, -.07), (.036, -.045), (.020, -.01), (.018, 0)], self.glass, None, 32); b.location = (-.05, .75, z - .47); b.visible_shadow = False
        self.pendant += [cap, b]
        self.bulb = light('one', 'POINT', (-.05, .75, z - .54), (0, 0, 0), 0, .03, '#e9f0ff')
        # 3: recessed spots grazing the timber
        self.lens, self.spots = mat('lens', '#fff1d8', .4, emit=0), []
        for x in (.98, 1.50, 2.02):
            lathe('ring', [(.036, 0), (.050, 0), (.050, .006), (.036, .006)], black, None, 32).location = (x, BACK - .27, H - .177)
            lathe('lens', [(.001, .002), (.036, .002)], self.lens, None, 32).location = (x, BACK - .27, H - .178)
            q = light('spot', 'SPOT', (x, BACK - .27, H - .20), (x, BACK - .06, .6), 0, .02, '#ffe0bd')
            q.data.spot_size, q.data.spot_blend = math.radians(46), .55
            self.spots.append(q)
        # 4: a floor lamp by the sofa
        p = empty('floorlamp', None, (1.20, 2.28, .022))
        lathe('base', [(.001, 0), (.14, 0), (.14, .018), (.012, .024), (.009, .04), (.009, 1.42), (.001, 1.42)], black, p, 48)
        self.shade = mat('shade', '#f0dfc4', .8, emit=0)
        lathe('shade', [(.21, 1.30), (.155, 1.62)], self.shade, p, 64).visible_shadow = False
        self.lamp = light('lamp', 'POINT', (1.20, 2.28, 1.46), (0, 0, 0), 0, .07, '#ffc78e')

    def glow(self, m, v):
        q = m.node_tree.nodes['Principled BSDF'].inputs
        q['Emission Strength'].default_value = v

    def state(self, bulb, cove, spots, lamp):
        self.bulb.data.energy = 95 * bulb; self.glow(self.glass, 30 * bulb)
        self.cove.inputs['Emission Strength'].default_value = 13 * cove
        for s in self.spots:
            s.data.energy = 420 * spots
        self.glow(self.lens, 25 * spots)
        self.lamp.data.energy = 120 * lamp; self.glow(self.shade, 1.9 * lamp)
        self.fill.data.energy, self.fill.data.color = 9 * cove, (1, .93, .84)

    def look(self, k):
        c = Vector((.42 - .20 * k, -3.05 + .42 * k, 1.36))
        self.cam.location = c
        self.cam.rotation_euler = (Vector((.10 + .06 * k, 2.4, 1.32)) - c).to_track_quat('-Z', 'Y').to_euler()


# bulb, cove, spots, lamp: before the switch, then after it
LOOKS = {'1': ((0, 0, 0, 0), (1, 0, 0, 0)), '2': ((0, 0, 0, 0), (0, 1, 0, 0)), '3': ((0, 1, 0, 0), (0, .22, 1, 0)), '4': ((0, .22, 1, 0), (0, .30, .8, 1))}
ON = .22  # second of the switch


def frame(s, one, u):
    a, b = LOOKS[one]
    k = inout((u - ON) / (.10 if one == '1' else .55))
    s.state(*[p + (q - p) * k for p, q in zip(a, b)])
    for o in s.pendant:
        o.hide_render = one != '1'
    s.look(inout(u / SEC))


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    R.setup(pct, samples)
    s = Lights()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        for f in range(step - 1, round(SEC * FPS), step):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                frame(s, one, f / FPS)
                render(p)
