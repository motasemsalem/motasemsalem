"""«رتّب الخطوات»: how a wall-hung toilet is put in, as four little cutaway blocks on a shelf, out of order. Usage: see games.py"""
from games import *
from wall import pipe

W2, HT, DP = .46, 1.02, .52         # half a block's width, its height, its depth
COL, ROW = .58, 1.23                # the shelf's pitch
SLOTS = [(COL, ROW), (-COL, ROW), (COL, 0), (-COL, 0)]     # read from the right: أ ب / ج د
SHUFFLED = [2, 0, 3, 1]             # which step stands in each slot
FROM = [SLOTS[SHUFFLED.index(i)] for i in range(4)]
SEAT = .42                          # rim height


def ring(w, d, back=0, n=40):
    """The plan of a toilet: straight sides from the wall, a round nose."""
    p = [(w, back)] + [(w * math.cos(a), -(d - w * .98) - w * .98 * math.sin(a)) for a in [math.pi * i / n for i in range(n + 1)]] + [(-w, back)]
    return p


def loft(name, rings, m, parent, cap=True):
    k = len(rings[0][0]); v = [(x, y, z) for r_, z in rings for x, y in r_]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rings) - 1) for j in range(k)]
    if cap: f += [tuple(range(k - 1, -1, -1)), tuple((len(rings) - 1) * k + j for j in range(k))]
    q = mesh(name, v, f, m, parent); w = q.modifiers.new('b', 'BEVEL'); w.width, w.segments, w.limit_method = .004, 3, 'ANGLE'
    return q


class Order:
    def __init__(self, kind):
        sky('carpentry_shop_01', 60); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .55
        self.world(); self.cubes = [self.block(i) for i in range(4)]
        self.at_ = [Vector((x, 0, z)) for x, z in FROM]

    def world(self):
        oak = pbr('oakv', 'oak_veneer_01', 1.4, rough=.5, value=1.1); T = .035
        top = 2 * ROW + .02
        slab('wall', (-4, .62, -2), (4, .75, 5), pbr('bw', 'white_plaster_rough_01', 2.2, tint='#2f6690', value=1.0))
        slab('back', (-2 * COL, .56, -.02), (2 * COL, .58, top), mat('backp', '#eee3cf', .7), .002)
        for x in (-2 * COL - T, -T / 2, 2 * COL): slab('v', (x, 0, -.02 - T), (x + T, .57, top + T), oak, .002)
        for z in (-.02 - T, ROW - .02 - T, top): slab('h', (-2 * COL - T, 0, z), (2 * COL + T, .565, z + T), oak, .002)
        strip = mat('led', '#ffe4bd', .5, emit=9)
        for z in (ROW - .02 - T, top):
            for s in (-1, 1): slab('led', (s * COL - .45, .06, z - .008), (s * COL + .45, .075, z - .001), strip, .001); light('ledl', 'AREA', (s * COL, .08, z - .02), (s * COL, .30, z - 1), 3.2, .5, '#ffe4bd')
        # round about: a side table's worth of site things on top and beneath
        for a, x, s, t in (('wooden_bucket_02', -.95, .9, .2), ('plastic_crate_01', .55, 1, .1), ('pachira_aquatica_01', -.35, .5, 0)): asset(a, (x, .28, top + T), t, s, *(('_a', 2) if 'pach' in a else ()))
        slab('floor', (-4, -4, -.62), (4, .62, -.52), pbr('of', 'herringbone_parquet', 1.6, coat=.3, value=1.1)); 
        for x in (-1.1, 1.1): slab('ft', (x - .05, .06, -.52), (x + .05, .5, -.02 - T), oak, .003)
        light('key', 'AREA', (-2.2, -3.0, 3.6), (0, 0, 1.2), 210, 1.0, '#fff0da'); light('fill', 'AREA', (2.4, -3.0, 1.2), (0, 0, 1.0), 70, 2.2, '#d5e4ff')

    def block(self, step):
        g = empty('cube%d' % step); r = random.Random(8); box_ = lambda n, lo, hi, m, b=.002: slab(n, lo, hi, m, b, g)
        brick, conc, white = pbr('cb', 'red_brick_03', .9, value=1.9, sat=1.1), speckled('cs', '#a9a69f', '#918e88', '#c0bdb6', 26, .9), mat('china', '#fbfbf8', .06, coat=1)
        blue, zinc, chrome = mat('chas', '#1d62b8', .35, coat=.4), mat('zinc', '#b8bec3', .3, .95), mat('chrome', '#dfe3e6', .06, 1)
        by = DP - .10                                       # face of the brick wall
        box_('base', (-W2, 0, 0), (W2, DP, .07), conc, .004); box_('bk', (-W2, by, .07), (W2, DP, HT), brick, .002)
        fz = .07 + (.014 if step >= 2 else 0)
        if step >= 2:
            tile = [mat('ft%d' % i, c, .25, coat=.4) for i, c in enumerate(('#7a8790', '#828f98', '#74818a'))]
            for i in range(4):
                for j in range(2): box_('fl', (-W2 + i * .23 + .002, j * .215 + .001, .07), (-W2 + (i + 1) * .23 - .002, min(.43, (j + 1) * .215 - .003), .084), tile[(i * 2 + j) % 3], .0008)
        FY = by - .13                                       # front of the frame
        # the steel frame with its cistern, waste bend, water and studs
        if step < 3:
            for x in (-.25, .25): box_('post', (x - .02, FY, .07), (x + .02, FY + .04, .98), blue, .003); box_('foot', (x - .045, FY - .03, .07), (x + .045, FY + .07, .078), zinc, .001)
            for z in (.24, .53, .95): box_('rail', (-.25, FY + .004, z - .018), (.25, FY + .036, z + .018), blue, .003)
            for x in (-.25, .25): q = sweep('brace', [(x, FY + .03, .86), (x, by, .86)], .006, zinc, sides=12, parent=g)
            box_('cist', (-.20, FY + .012, .60), (.20, FY + .10, .92), mat('cistm', '#eceae3', .4), .018); box_('cistl', (-.09, FY - .002, .74), (.09, FY + .012, .87), mat('cwin', '#2a2f35', .5), .004)
            q = sweep('bend', arc([(0, FY + .06, .60), (0, FY + .06, .36), (0, FY - .03, .36)], .04, 8), .024, mat('cistm', '#eceae3', .4), sides=28, parent=g)
            q = sweep('waste', arc([(0, FY - .03, .235), (0, FY + .07, .235), (0, FY + .07, .075)], .05, 8), .047, mat('pvc', '#2b2e33', .4), sides=32, parent=g)
            q = sweep('wat', arc([(W2 - .02, FY + .06, .075), (W2 - .06, FY + .06, .68), (.20, FY + .06, .68)], .04, 6), .009, mat('ppr', '#2f9e5b', .45), sides=16, parent=g)
        for x in (-.09, .09): sweep('stud', [(x, FY - (.11 if step < 3 else .0), .325), (x, FY + .03, .325)], .006, zinc, sides=12, parent=g)
        face = FY - .003
        if step >= 1:   # board, cut back on one side so what it hides can still be seen
            gm = mat('gboard', '#7fb58f', .85); cut = -.30 if step == 1 else -W2
            holes = ((0, .36, .030), (0, .235, .054), (-.09, .325, .010), (.09, .325, .010))
            top = HT; box_('bd', (cut, face - .013, .07), (W2, face, top), gm, .001)
            dark = mat('holeb', '#0d0e10', .9)
            for x, z, a in holes[:2]: q = lathe('hole', [(.001, 0), (a, 0)], dark, g, 40); q.location, q.rotation_euler = (x, face - .0137, z), (math.pi / 2, 0, 0)
            for x, z, a in holes[:2]: q = lathe('stub', [(a * .86, 0), (a * .86, .035), (a * .72, .035), (a * .72, 0)], mat('pvc', '#2b2e33', .4) if a > .04 else mat('cistm', '#eceae3', .4), g, 40); q.location, q.rotation_euler = (x, face - .012, z), (math.pi / 2, 0, 0)
            if step == 1:
                pap = mat('ptape', '#e9e6da', .9); box_('jt', (.16, face - .0145, .07), (.21, face - .013, top), pap, .0003)
                for z in np.arange(.13, 1.0, .11):
                    for x in (-.25, .13, .24, .42): q = lathe('scr', [(.001, .0012), (.005, .0012), (.006, 0)], zinc, g, 14); q.location, q.rotation_euler = (x, face - .0132, z), (math.pi / 2, 0, 0)
        if step >= 2:
            tf = face - .013; glue = speckled('glu', '#cfcac0', '#c0bbb0', '#dcd8cf', 60, .95); box_('gl', (-W2, tf - .004, .084), (W2, tf, HT if step == 3 else .86), glue, .001)
            tw, th = .23, .155; col = [mat('wt%d' % i, c, .12, coat=.7) for i, c in enumerate(('#e9efe9', '#e2eae4', '#eef3ee', '#dfe8e2'))]; acc = mat('wta', '#1f7a74', .12, coat=.7)
            for j in range(7):
                for i in range(5):
                    if step == 2 and (j == 6 or j == 5 or (j == 4 and i > 2)): continue
                    x0 = -W2 + (i - (.5 if j % 2 else 0)) * tw; a, b, z = max(-W2, x0 + .002), min(W2, x0 + tw - .002), .086 + j * (th - .021)
                    if b - a > .02: box_('wt', (a, tf - .014, z), (b, tf - .004, min(HT, z + th - .025)), acc if j == 3 else col[r.randrange(4)], .001)
            tf -= .014
            if step == 2:
                for x, z, a in holes[:2]: q = lathe('hole', [(.001, 0), (a, 0)], dark, g, 40); q.location, q.rotation_euler = (x, tf - .0007, z), (math.pi / 2, 0, 0); q = lathe('stub', [(a * .86, 0), (a * .86, .03), (a * .72, .03), (a * .72, 0)], mat('pvc', '#2b2e33', .4) if a > .04 else mat('cistm', '#eceae3', .4), g, 40); q.location, q.rotation_euler = (x, tf, z), (math.pi / 2, 0, 0)
                red = mat('sprd', '#d5202b', .5)
                for j in range(1, 5):
                    for i in range(1, 4): x = -W2 + i * tw - (0 if j % 2 else tw / 2) + tw / 2; z = .086 + j * (th - .021) - .002; box_('sp', (x - .012, tf - .006, z - .002), (x + .012, tf + .006, z + .001), red, .0003); box_('sp', (x - .0015, tf - .006, z - .012), (x + .0015, tf + .006, z + .012), red, .0003)
                q = asset('trowel_01', (.20, .10, fz + .015), .9, .8); q.parent = g
            else:
                gx = loft('bowl', [(ring(.12, .17), .13), (ring(.135, .23), .17), (ring(.155, .29), .23), (ring(.172, .325), .31), (ring(.178, .335), .37), (ring(.178, .335), .385)], white, g); gx.location = (0, tf, 0); gx.scale = (1, .86, 1)
                lid = loft('seat', [(ring(.180, .338, -.035), .388), (ring(.182, .340, -.035), .398), (ring(.180, .337, -.035), .404)], white, g); lid.location = (0, tf, 0); lid.scale = (1, .86, 1)
                lid = loft('lid', [(ring(.179, .336, -.03), .407), (ring(.180, .337, -.03), .418), (ring(.170, .325, -.035), .424)], white, g); lid.location = (0, tf, 0); lid.scale = (1, .86, 1)
                box_('plate', (-.085, tf - .010, .70), (.085, tf, .81), chrome, .003); box_('k1', (-.075, tf - .014, .712), (.018, tf - .008, .798), chrome, .003); box_('k2', (.024, tf - .014, .712), (.075, tf - .008, .798), chrome, .003)
                h = sweep('rh', [(.29, tf - .055, .50), (.40, tf - .055, .50)], .006, chrome, sides=16, parent=g); q = lathe('rp', [(.018, 0), (.045, 0), (.045, .09), (.018, .09)], mat('paper', '#ffffff', .9), g, 40); q.location, q.rotation_euler = (.30, tf - .055, .49), (0, math.pi / 2, 0); box_('rb', (.40, tf - .06, .49), (.41, tf, .51), chrome, .001)
                q = asset('pachira_aquatica_01', (-.34, .11, fz), .4, .30, '_a', 2); q.parent = g
        return g


# ---------- shots ----------
CAM, LOOK = (0, -3.62, 1.36), (0, .1, 1.24)


def place(s, at=None, dy=None):
    for i, g in enumerate(s.cubes): g.location = (at or s.at_)[i] + Vector((0, 0, 0 if not dy else dy[i])); g.rotation_euler = (0, 0, 0)


def swap(a, b, k, side):
    """Two blocks trade places, one passing in front of the other."""
    q = inout(k); p = a.lerp(b, q); p.y -= side * math.sin(math.pi * q); return p


def s_mix(s, u, n):
    """Everything is already moving: two quick swaps, then they stand still to be looked at."""
    G = [Vector((x, 0, z)) for x, z in SLOTS]; now = [G[2], G[1], G[0], G[3]]   # where each step stands at the start; two swaps later: FROM
    end = s.at_
    k1, k2 = (u + .25) / .9, (u - .75) / .9
    mid = [end[0], end[1], end[2], end[3]]
    start = [end[3], end[2], end[1], end[0]]
    p = []
    for i in range(4):
        a, b = start[i], end[i]
        first = i in (0, 3); k = k1 if first else k2
        p.append(swap(a, b, min(1, max(0, k)), (.62 if i in (0, 1) else 1.15)))
    place(s, p)
    aim(Vector(CAM) + hand(u, .003), LOOK, 28, (0, .1, 1.2), 9)


def close(i):
    def f(s, u, n):
        place(s); c = s.at_[i]; out = .30 * ease(u / .5); s.cubes[i].location.y -= out
        k = inout(u / n); sx = -1 if c.x > 0 else 1
        aim(c + mixv((sx * .42, -1.95, .92), (sx * .16, -1.72, .80), k), c + Vector((0, -.15, .60)), 30, c + Vector((0, 0, .5)), 4)
        s.cubes[i].rotation_euler.z = sx * .10 * math.sin(u * 1.2)
    return f


def s_end(s, u, n):
    G = [Vector((x, 0, z)) for x, z in SLOTS]; p = []
    for i in range(4):
        k = (u - .05 - .28 * i) / .8; p.append(swap(s.at_[i], G[i], min(1, max(0, k)), .55 + .55 * (i % 4) * .6))
    place(s, p)
    q = inout(u / n); aim(mixv(CAM, (0, -3.52, 1.34), q) + hand(u, .003), LOOK, 28, (0, .1, 1.2), 9)


SHOTS = {'mix': (2, '', s_mix), 'look': (7, '', lambda s, u, n: s_mix(s, u + 2, n)), 'one': (3, '', close(0)), 'two': (3, '', close(1)), 'three': (3, '', close(2)), 'four': (3, '', close(3)), 'end': (4.5, '', s_end)}
SPOTS = {'end': {str(i + 1): (lambda s, i=i: s.cubes[i].matrix_world @ Vector((W2 - .10, 0, HT - .08))) for i in range(4)}, 'look': {str(i): (SLOTS[i][0] + W2 - .10, 0, SLOTS[i][1] + HT - .08) for i in range(4)}}
if __name__ == '__main__': main('order', SHOTS, Order, SPOTS)
