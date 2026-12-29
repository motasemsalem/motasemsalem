"""«اكتشف الغلط: المطبخ»: one kitchen, three fitting mistakes from easy to hard, each searched for, then shown and put right.

    python3 scripts/film/kitchen.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     frames already there are skipped
    python3 scripts/film/kitchen.py track                                                      writes src/motion/kitchen-track.json (where each mistake is on screen)
"""
import json, sys
import room as R
from room import *
from bath import marble
from mistakes import thin

# back run along y=0 (fronts at y=-.60), right run along x=RX (fronts at x=RX-.60)
RX, D, TOP, PL = 1.50, .60, .90, .10
CEIL = 2.72
FR = RX - D                       # the right run's face
FIX = 2.35                        # second of a reveal when it starts being put right
GAP = .32                         # what the first mistake lacks
WX0, WX1, WZ0, WZ1 = -.36, .44, 1.08, 1.98   # window


class Kitchen:
    def __init__(self):
        sky()
        wall = mat('wallp', '#e9e1d4', .6)
        self.front = mat('front', '#5f7a68', .38, coat=.15)
        self.wood = pbr('oak', 'oak_veneer_01', 1.0, rough=.45, value=1.35)
        self.carc = mat('carc', '#e9e6e0', .5)
        self.stone = marble('quartz', '#ece7dd', '#b7a78e', .22, .6)
        self.brass = mat('brass', '#c39a4c', .24, 1)
        self.steel = mat('inox', '#b9bcbe', .26, 1)
        self.black = mat('blackg', '#0b0c0e', .10, coat=1)
        self.dark = mat('darkm', '#1a1c1f', .4)
        # room
        par = pbr('parq', 'herringbone_parquet', 1.6, coat=.25, value=1.3, sat=.75)
        slab('floor', (-3.4, -4.6, -.05), (RX + .1, .1, 0), par, .001)
        for a, b in (((-3.4, 0, 0), (WX0, .22, CEIL)), ((WX1, 0, 0), (RX + .1, .22, CEIL)), ((WX0, 0, 0), (WX1, .22, WZ0)), ((WX0, 0, WZ1), (WX1, .22, CEIL))):
            slab('back', a, b, wall, .001)
        slab('right', (RX, -4.6, 0), (RX + .15, .1, CEIL), wall)
        slab('left', (-3.5, -4.6, 0), (-3.4, .1, CEIL), wall)
        slab('ceil', (-3.5, -4.7, CEIL), (RX + .15, .22, CEIL + .1), mat('gyp', '#f4efe6', .75))
        # handmade tiles between worktop and shelf, on both walls, round the window
        tile, grout = mat('zell', '#efe7d8', .12, coat=.8), mat('grout', '#b9ad9b', .9)
        
        for lo, hi in (((-2.6, -.004, TOP + .03), (WX0, 0, 1.536)), ((WX1, -.004, TOP + .03), (RX, 0, 1.536)), ((WX0, -.004, TOP + .03), (WX1, 0, WZ0))): slab('gr', lo, hi, grout, .0003)
        slab('gr', (RX - .004, -2.6, TOP + .03), (RX, 0, 1.536), grout, .0003)
        q = .098
        for j in range(6):
            z = TOP + .034 + j * .1
            if z + q > 1.54: break
            for i in range(41):
                x = RX - .102 - i * .1
                if x + q > WX0 - .03 and x < WX1 + .03 and z + q > WZ0 - .03: continue
                o = slab('tl', (0, 0, 0), (q, .009, q), tile, .002); o.location, o.rotation_euler = (x, -.0095, z), (rnd.gauss(0, .006), 0, rnd.gauss(0, .006))
            for i in range(26):
                o = slab('tl', (0, 0, 0), (.009, q, q), tile, .002); o.location, o.rotation_euler = (RX - .0095, -.105 - i * .1, z), (0, rnd.gauss(0, .006), rnd.gauss(0, .006))
        self.window(); self.fridge(); self.backrun(); self.rightrun(); self.dressing()
        MOVES.clear()
        self.sun = light('sun', 'SUN', (-1.6, 3.4, 3.6), (.3, -1.0, .8), 3.2, .02, '#ffdcae')
        light('win', 'AREA', ((WX0 + WX1) / 2, .5, 1.6), (0, -1.6, .9), 60, 1.0, '#dfeaff')
        light('key', 'AREA', (-1.2, -4.2, 2.5), (0, -.3, .9), 125, 2.2, '#fff4e4')
        light('top', 'AREA', (-.1, -1.5, 2.66), (-.1, -1.4, 0), 34, 1.3, '#fff0da')
        bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .55
        self.cam = camera((0, -3, 1.5), (0, 0, 1.1), 26)
        self.cam.data.dof.use_dof = True

    # ---- pieces ----
    def handle(self, parent, a, b, along):
        """A slim brass bar standing 32 mm off the front between a and b (local, front at y=0 facing -y)."""
        lo, hi = (min(a[0], b[0]) - .006, -.034, min(a[1], b[1]) - .006), (max(a[0], b[0]) + .006, -.023, max(a[1], b[1]) + .006)
        slab('bar', lo, hi, self.brass, .003, parent)
        for t in (.08, .92):
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            slab('leg', (x - .005, -.028, z - .005), (x + .005, 0, z + .005), self.brass, .001, parent)

    def drawer(self, parent, x0, x1, z0, z1, m=None):
        """A drawer with a real box; slides along its own -y."""
        g = empty('drawer', parent, (0, 0, 0))
        g2 = .0015
        slab('df', (x0 + g2, -.020, z0 + g2), (x1 - g2, 0, z1 - g2), m or self.front, .0025, g)
        w = .016
        for lo, hi in (((x0 + .02, .001, z0 + .03), (x0 + .02 + w, .50, z1 - .04)), ((x1 - .02 - w, .001, z0 + .03), (x1 - .02, .50, z1 - .04)), ((x0 + .02, .484, z0 + .03), (x1 - .02, .50, z1 - .04)), ((x0 + .02, .001, z0 + .025), (x1 - .02, .50, z0 + .035))):
            slab('db', lo, hi, self.wood, .001, g)
        h = empty('h', g, (0, -.020, 0)); c = (x0 + x1) / 2; L = min(.16, (x1 - x0) * .36)
        self.handle(h, (c - L, z1 - .055), (c + L, z1 - .055), 0)
        return g

    def door(self, parent, x0, x1, z0, z1):
        g = empty('door', parent)
        slab('dr', (x0 + .0015, -.020, z0 + .0015), (x1 - .0015, 0, z1 - .0015), self.front, .0025, g)
        return g

    def box(self, parent, x0, x1):
        """An open-fronted carcass, so that a pulled drawer shows a cabinet behind it."""
        for lo, hi in (((x0, 0, PL), (x0 + .016, D - .02, TOP - .03)), ((x1 - .016, 0, PL), (x1, D - .02, TOP - .03)), ((x0, 0, PL), (x1, D - .02, PL + .016)), ((x0, D - .03, PL), (x1, D - .02, TOP - .03))):
            slab('cc', lo, hi, self.carc, .001, parent)
        slab('kick', (x0, .05, 0), (x1, .065, PL), self.dark, .001, parent)

    def top(self, parent, x0, x1, hole=None):
        a = [(x0, x1, -.02, D)]
        if hole:
            h0, h1, y0, y1 = hole
            a = [(x0, h0, -.02, D), (h1, x1, -.02, D), (h0, h1, -.02, y0), (h0, h1, y1, D)]
        for p, q, y0, y1 in a:
            slab('wt', (p, y0, TOP - .03), (q, y1, TOP), self.stone, .0008 if hole else .002, parent)

    def window(self):
        fr = mat('winf', '#22262b', .35, .4)
        for lo, hi in (((WX0, .05, WZ0), (WX0 + .035, .11, WZ1)), ((WX1 - .035, .05, WZ0), (WX1, .11, WZ1)), ((WX0, .05, WZ0), (WX1, .11, WZ0 + .035)), ((WX0, .05, WZ1 - .035), (WX1, .11, WZ1))):
            slab('wf', lo, hi, fr, .002)
        slab('sill', (WX0 - .02, -.03, WZ0 - .025), (WX1 + .02, .06, WZ0), self.stone, .002)
        glass = thin('wglass', '#e4f0ee', .04)
        def sash(w, at):
            g = empty('sash', None, at)
            h = WZ1 - WZ0 - .07
            for lo, hi in (((0, -.02, 0), (.045, .02, h)), ((w - .045, -.02, 0), (w, .02, h)), ((0, -.02, 0), (w, .02, .045)), ((0, -.02, h - .045), (w, .02, h))):
                slab('sa', lo, hi, fr, .003, g)
            slab('sg', (.04, -.003, .04), (w - .04, .003, h - .04), glass, .0003, g)
            return g
        W = WX1 - WX0 - .07
        # one leaf hinged on the left, opening into the room; and the sliding pair that replaces it
        self.leaf = sash(W, (WX0 + .035, .045, WZ0 + .035))
        slab('lv', (W - .030, -.05, .36), (W - .018, -.02, .39), self.brass, .002, self.leaf); slab('lv', (W - .030, -.056, .30), (W - .018, -.046, .39), self.brass, .003, self.leaf)
        self.slide = [sash(W / 2 + .025, (WX0 + .035, .062, WZ0 + .035)), sash(W / 2 + .025, (WX0 + .035 + W / 2 - .025, .098, WZ0 + .035))]
        # outside: morning sky and the garden's green
        m = mat('skyout', '#cfe4f2', .9, emit=1.6)
        o = mesh('skyp', [(-5, 6, -1), (5, 6, -1), (5, 6, 6), (-5, 6, 6)], [(0, 1, 2, 3)], m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        for i, x in enumerate((-1.3, -.5, .3, 1.1)):
            asset('pachira_aquatica_01', (x, 2.2 + .4 * (i % 2), .55), i * 1.7, 1.5, '_d', -4.0)

    def fridge(self):
        g = self.fr = empty('fridge')
        x0, x1, h = -1.98, -1.27, 1.88
        slab('fb', (x0, -.60, .03), (x1, -.03, h), self.dark, .006, g)
        for z0, z1 in ((.05, .70), (.708, h)):
            slab('fd', (x0, -.665, z0), (x1, -.602, z1), self.steel, .010, g)
        slab('fh', (x1 - .075, -.715, .86), (x1 - .055, -.695, 1.50), self.steel, .006, g); slab('fh', (x1 - .075, -.715, .36), (x1 - .055, -.695, .64), self.steel, .006, g)
        for z in (.88, 1.47, .38, .62): slab('fl', (x1 - .072, -.70, z), (x1 - .058, -.66, z + .02), self.steel, .002, g)

    def backrun(self):
        g = empty('run', None, (0, -D, 0))
        # hob with its oven, hard against the fridge
        self.box(g, -1.27, -.67); self.top(g, -1.27, -.67)
        o = empty('oven', g)
        slab('of', (-1.267, -.022, PL + .13), (-.673, 0, TOP - .035), self.black, .004, o)
        slab('oh', (-1.20, -.062, TOP - .175), (-.74, -.048, TOP - .160), self.brass, .004, o)
        for x in (-1.19, -.75): slab('ol', (x - .006, -.055, TOP - .173), (x + .006, -.02, TOP - .162), self.brass, .001, o)
        for i in range(5):
            k = lathe('kn', [(.001, 0), (.016, 0), (.016, .016), (.014, .020), (.001, .020)], self.brass, o, 24); k.location, k.rotation_euler = (-1.15 + i * .09, -.022, TOP - .085), (math.pi / 2, 0, 0)
        slab('od', (-1.267, -.020, PL + .002), (-.673, 0, PL + .127), self.front, .002, o)
        slab('hob', (-1.245, .06, TOP), (-.695, .53, TOP + .006), self.black, .003, g)
        iron = mat('iron', '#141414', .55, .4)
        flame = mat('flame', '#3f8cff', .5, emit=14)
        for x, y, r in ((-1.10, .18, .040), (-1.10, .40, .052), (-.84, .18, .052), (-.84, .40, .040)):
            lathe('bn', [(.001, .006), (r, .006), (r, .018), (r * .8, .024), (.001, .024)], iron, g, 32).location = (x, y, TOP)
            for a in range(4):
                b = slab('gr', (.02, -.004, .030), (.115, .004, .040), iron, .001, g); b.location, b.rotation_euler = (x, y, TOP), (0, 0, a * math.pi / 2)
            if (x, y) == (-1.10, .18):
                for a in range(18):
                    t = 2 * math.pi * a / 18
                    f = lathe('fl', [(.0001, 0), (.0040, .006), (.0030, .015), (.0001, .026)], flame, g, 8); f.location, f.rotation_euler = (x + math.cos(t) * (r + .006), y + math.sin(t) * (r + .006), TOP + .014), (0, .55, t)
        pot = lathe('pot', [(.001, .002), (.090, .002), (.096, .010), (.096, .115), (.100, .118), (.093, .118), (.090, .012), (.001, .010)], mat('potr', '#b3271e', .22, coat=.8), g, 64); pot.location = (-1.10, .18, TOP + .042)
        lid = lathe('lid', [(.001, .150), (.012, .150), (.014, .140), (.030, .130), (.094, .120), (.097, .117), (.001, .117)], mat('potr', '#b3271e', .22, coat=.8), g, 64); lid.location = pot.location
        # hood above it
        slab('hd', (-1.27, .13, 1.62), (-.67, D, 1.66), self.steel, .004, g); slab('hc', (-1.10, .30, 1.66), (-.84, D, CEIL), self.steel, .004, g)
        # what fixes the first mistake: a narrow cupboard with its own piece of worktop
        n = self.gap = empty('gap', None, (-1.27, -D, 0))
        self.box(n, -GAP, 0); self.top(n, -GAP, 0)
        self.drawer(n, -GAP, 0, TOP - .20, TOP - .035); self.drawer(n, -GAP, 0, TOP - .47, TOP - .20); self.drawer(n, -GAP, 0, PL, TOP - .47)
        # sink under the window
        self.box(g, -.67, .42)
        s0, s1, y0, y1 = -.26, .24, .10, .48
        self.top(g, -.67, .42, (s0, s1, y0, y1))
        for lo, hi in (((s0, y0, TOP - .20), (s1, y1, TOP - .19)), ((s0 - .006, y0 - .006, TOP - .20), (s0, y1 + .006, TOP - .012)), ((s1, y0 - .006, TOP - .20), (s1 + .006, y1 + .006, TOP - .012)), ((s0, y0 - .006, TOP - .20), (s1, y0, TOP - .012)), ((s0, y1, TOP - .20), (s1, y1 + .006, TOP - .012))):
            slab('sk', lo, hi, self.steel, .001, g)
        for x0, x1 in ((-.67, -.125), (-.125, .42)):
            d = self.door(g, x0, x1, PL, TOP - .035); h = empty('h', d, (0, -.020, 0)); e = x1 - .05 if x0 < -.2 else x0 + .05
            self.handle(h, (e, TOP - .38), (e, TOP - .10), 1)
        t = self.tap = empty('tap', g, (.05, .535, TOP))
        lathe('tb', [(.001, 0), (.026, 0), (.026, .010), (.015, .014), (.015, .20), (.001, .20)], self.brass, t, 40)
        p = tube('tn', .0115, self.brass, t, 4); set_tube(p, [(0, 0, .18), (0, 0, .30), (0, -.03, .395), (0, -.10, .425), (0, -.17, .395), (0, -.19, .32)])
        lv = capsule('tl', .006, .07, self.brass, t); lv.location, lv.rotation_euler = (.045, 0, .10), (0, 1.35, 0)
        # corner drawers: full width in the wrong job, narrower beside a filler in the right one
        self.box(g, .42, FR)
        self.top(g, .42, RX)
        self.cd = {}
        for k, x1 in (('w', FR), ('r', FR - .06)):
            c = empty('cd' + k, g)
            self.cd[k] = (c, [self.drawer(c, .42, x1, z0, z1) for z0, z1 in ((TOP - .235, TOP - .035), (TOP - .50, TOP - .235), (PL, TOP - .50))])
        slab('filler', (FR - .0585, -.020, PL + .0015), (FR, 0, TOP - .0365), self.front, .001, self.cd['r'][0])

    def rightrun(self):
        # built facing -y, then turned to face -x
        g = self.rr = empty('rrun', None, (FR, -D, 0)); g.rotation_euler = (0, 0, -math.pi / 2)
        L = 1.9
        slab('wt', (.0205, -.02, TOP - .03), (L, D, TOP), self.stone, .0008, g)
        self.rfix = {}
        for k, off in (('w', 0), ('r', .06)):
            c = empty('rr' + k, g); self.rfix[k] = c
            if off: slab('fl', (0, -.020, PL + .0015), (off - .0015, 0, TOP - .0365), self.front, .001, c)
            x = off + .02 if not off else off
            for w in (.60, .62, .62 - off + .0):
                for z0, z1 in ((TOP - .235, TOP - .035), (TOP - .50, TOP - .235), (PL, TOP - .50)):
                    self.drawer(c, x, x + w, z0, z1)
                x += w
        self.box(g, .0, L)
        # an open shelf above it, and tall wood at the end
        slab('shelf', (0, D - .24, 1.56), (L, D, 1.595), self.wood, .003, g)
        for i, x in enumerate((.35, .47, .60, 1.05, 1.16, 1.27, 1.55)):
            if i in (0, 1, 2): q = lathe('jar', [(.001, 0), (.045, 0), (.048, .004), (.048, .12 + .03 * i), (.036, .135 + .03 * i), (.036, .15 + .03 * i), (.001, .15 + .03 * i)], mat('jar' + str(i), ('#d9cfbd', '#a86b45', '#30463b')[i], .3, coat=.4), g, 40)
            elif i < 6: q = lathe('cup', [(.001, .002), (.030, .002), (.042, .02), (.046, .085), (.043, .085), (.036, .01), (.001, .008)], mat('cupw', '#f3eee4', .25, coat=.5), g, 40)
            else: q = lathe('bowl', [(.001, .002), (.05, .002), (.11, .06), (.107, .062), (.048, .010), (.001, .008)], mat('bwl', '#a86b45', .35, coat=.3), g, 48)
            q.location = (x, D - .12, 1.595)

    def dressing(self):
        for i, (x, y) in enumerate(((1.16, -.26), (1.27, -.20), (1.25, -.33))):
            lathe('cup2', [(.001, .002), (.030, .002), (.042, .02), (.046, .085), (.043, .085), (.036, .01), (.001, .008)], mat('cupc' + str(i), ('#f3eee4', '#a86b45', '#30463b')[i], .25, coat=.5), None, 40).location = (x, y, TOP)
        # board, fruit, oil
        b = slab('board', (-.17, -.012, 0), (.17, .012, .40), self.wood, .008); b.location, b.rotation_euler = (.74, -.075, TOP + .002), (-.14, 0, 0)
        o = lathe('oil', [(.001, 0), (.030, 0), (.032, .004), (.032, .16), (.012, .20), (.012, .25), (.001, .25)], mat('oilm', '#5b6a1e', .1, coat=1), None, 40); o.location = (.55, -.13, TOP)
        for i, (x, y, c) in enumerate(((-.50, -.20, '#e0871d'), (-.42, -.26, '#d8a21c'), (-.55, -.28, '#e0871d'))):
            ball('fr', .036, (x, y, TOP + .036), mat('fru' + c, c, .45), None, (1, 1, .94), 32)
        slab('rug', (-1.0, -1.85, .001), (.55, -1.0, .010), pbr('rug', 'poly_wool_herringbone', .5, '#f0c8a0', value=2.6), .004)

    # ---- states ----
    def state(self, fridge=0, leaf=0, slide=0, gone=0, corner=0, pull=0):
        """fridge 0 against the hob .. 1 with worktop between; leaf: degrees open; slide: None, or how far the sliding pair is open; corner False/True; pull: metres the corner drawer is out."""
        f = inout(min(1, fridge * 1.6))
        self.fr.location.x = -GAP * f
        n = inout((fridge - .45) / .55)
        self.gap.location = (-1.27, -D - .55 * (1 - n), 0)
        for o in [self.gap, *self.gap.children_recursive]: o.hide_render = fridge < .42
        self.leaf.rotation_euler.z = -math.radians(leaf)
        self.leaf.location.y = .045 + .10 * 0
        for o in [self.leaf, *self.leaf.children_recursive]: o.hide_render = gone > 0
        for i, s in enumerate(self.slide):
            for o in [s, *s.children_recursive]: o.hide_render = gone <= 0
        W = WX1 - WX0 - .07
        self.slide[0].location.x = WX0 + .035 + (W / 2 - .025) * slide
        for k in 'wr':
            on = (k == 'r') == bool(corner)
            for g in (self.cd[k][0], self.rfix[k]):
                for o in [g, *g.children_recursive]: o.hide_render = not on
            self.cd[k][1][0].location.y = -pull

    def look(self, c, q, lens, f=8, focus=None):
        c, q = Vector(c), Vector(q)
        self.cam.location, self.cam.rotation_euler = c, (q - c).to_track_quat('-Z', 'Y').to_euler()
        self.cam.data.lens, self.cam.data.dof.aperture_fstop, self.cam.data.dof.focus_distance = lens, f, focus or (q - c).length


def mix(a, b, k):
    return Vector(a).lerp(Vector(b), k)


def bump(u, hits, amp):
    """Closes on a hit at each time in hits, springing back a little."""
    v = 1.0
    for h in hits:
        if h - .45 < u <= h: return 1 - (1 - min(1, 1 - ((h - u) / .45) ** 2)) if h == hits[0] else 1 - amp * math.sin(math.pi * (h - u) / .45)
    return 0 if u < hits[0] else v


A = ((-.10, -4.15, 1.50), (-.16, -.3, 1.18))


def hook(s, u, n):
    s.state()
    k = u / n
    s.look(mix((-.55, -4.45, 1.55), A[0], k), mix((-.22, -.3, 1.20), A[1], k), 25, 9)


def easy(s, u, n):
    s.state()
    k = u / n
    s.look(mix((-.62, -3.35, 1.50), (-.84, -3.22, 1.46), k), mix((-1.02, -.3, 1.12), (-1.08, -.3, 1.10), k), 28, 8)


def easy_r(s, u, n):
    s.state(fridge=min(1, max(0, (u - FIX) / 1.15)))
    k, j = inout(u / 1.1), inout((u - FIX) / 1.2)
    s.look(mix(mix((-.84, -3.22, 1.46), (-.92, -2.42, 1.42), k), (-1.12, -2.85, 1.45), j), mix(mix((-1.08, -.3, 1.10), (-1.17, -.3, 1.02), k), (-1.30, -.3, 1.02), j), 28, 8)


def middle(s, u, n):
    s.state(fridge=1)
    k = u / n
    s.look(mix((.52, -2.75, 1.62), (.36, -2.62, 1.60), k), mix((.06, -.2, 1.26), (.05, -.2, 1.26), k), 28, 8)


def middle_r(s, u, n):
    # the leaf swings in, knocks the tap, tries again; then a sliding pair takes its place
    lim, a = 11.5, 0
    if u < .55: a = lim * inout(u / .55) ** 1.4
    elif u < 1.15: a = lim - 7 * abs(math.sin((u - .55) / .60 * math.pi))
    elif u < FIX - .25: a = lim - 4 * abs(math.sin((u - 1.15) / .5 * math.pi)) * (u < 1.65)
    else: a = lim * (1 - inout((u - FIX + .25) / .3))
    s.tap.rotation_euler = (.03 * sum(math.exp(-(u - h) * 9) * math.sin((u - h) * 55) for h in (.55, 1.15, 1.65) if u > h), 0, 0)
    s.state(fridge=1, leaf=max(0, a), gone=u > FIX + .08, slide=inout((u - FIX - .25) / .8))
    k = inout(u / 1.0)
    s.look(mix((.36, -2.62, 1.60), (.92, -1.75, 1.74), k), mix((.05, -.2, 1.26), (.08, -.15, 1.28), k), 28, 8)


def hard(s, u, n):
    s.state(fridge=1, gone=1, slide=0)
    k = u / n
    s.look(mix((-.52, -2.72, 1.66), (-.40, -2.62, 1.62), k), mix((.80, -.72, .72), (.80, -.72, .72), k), 28, 8)


def hard_r(s, u, n):
    lim, p = .133, 0
    fixed = u > FIX + .12
    if not fixed:
        p = lim * inout(u / .4) if u < .4 else lim * (1 - .5 * abs(math.sin((u - .4) / .42 * math.pi))) if u < 1.24 else lim
        p *= 1 - inout((u - FIX + .1) / .18)
    else: p = .40 * inout((u - FIX - .3) / .85)
    s.state(fridge=1, gone=1, slide=0, corner=fixed, pull=p)
    k = inout(u / 1.0); j = inout((u - FIX) / 1.0)
    s.look(mix(mix((-.40, -2.62, 1.62), (.12, -1.75, 1.50), k), (-.10, -2.05, 1.62), j), mix(mix((.80, -.72, .72), (.84, -.66, .76), k), (.76, -.72, .72), j), 28, 6)


def last(s, u, n):
    s.state(fridge=1, gone=1, slide=.0, corner=1)
    k = inout(u / n)
    s.look(mix((-.30, -3.95, 1.52), (-.55, -4.45, 1.55), k), mix((-.20, -.3, 1.16), (-.28, -.3, 1.20), k), 25, 9)


# name: seconds, move
SHOTS = {'hook': (3.0, hook), 'easy': (4.0, easy), 'easy_r': (4.0, easy_r), 'middle': (4.0, middle), 'middle_r': (4.0, middle_r), 'hard': (4.0, hard), 'hard_r': (4.0, hard_r), 'last': (3.5, last)}
SPOTS = {'easy_r': (-1.25, -.55, .98), 'middle_r': (.05, -.10, 1.24), 'hard_r': (FR - .02, -.745, .84)}

if __name__ == '__main__':
    if sys.argv[1] == 'track':
        from bpy_extras.object_utils import world_to_camera_view as seen
        R.setup(100, 1)
        s, out = Kitchen(), {}
        for name, at in SPOTS.items():
            sec, fn = SHOTS[name]; rows = []
            for f in range(round(sec * FPS)):
                fn(s, f / FPS, sec); bpy.context.view_layer.update()
                p = seen(bpy.context.scene, s.cam, Vector(at)); rows.append([round(p.x * 1080), round((1 - p.y) * 1920)])
            out[name] = rows
        json.dump(out, open(f'{ROOT}/src/motion/kitchen-track.json', 'w'))
    else:
        out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        arg = sys.argv[5] if len(sys.argv) > 5 else '1'
        R.setup(pct, samples)
        s = Kitchen()
        for one in names.split(','):
            sec, fn = SHOTS[one]
            os.makedirs(f'{out}/{one}', exist_ok=True)
            for f in (map(int, arg[2:].split(',')) if arg.startswith('f=') else range(0, round(sec * FPS), int(arg))):
                p = f'{out}/{one}/f{f:04d}.png'
                if not os.path.exists(p):
                    fn(s, f / FPS, sec); render(p)
