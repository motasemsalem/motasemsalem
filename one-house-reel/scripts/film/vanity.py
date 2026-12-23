"""«وحدة الحمام من جوه»: the company's navy bathroom unit, taken apart and put back. Built from photos of the finished unit; it says nothing about how the factory works.

    python3 scripts/film/vanity.py <out dir> <pct> <samples> <shot[,shot]> [step | f=1,2]     shots: see SECS; frames already there are skipped
"""
import sys
import numpy as np
import room as R
from build import *
from bath import marble
from mistakes import thin
from water import sweep, turned, ring, clear_glass

SECS = {'hook': 3.4, 'apart': 4.4, 'box': 4.2, 'drops': 4.0, 'hinge': 5.4, 'handle': 3.0, 'basin': 3.8, 'trap': 4.0, 'hang': 4.4, 'end': 4.4}
W, D, HH, Z, T = .60, .46, .50, .42, .016      # the unit in metres; it hangs at Z
LAB = Vector((0, -40, 0)); DESK = Vector((0, -80, 0))


class Vanity:
    look = Build.look; hand = Build.hand

    def __init__(self):
        sky(); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .55
        self.mats(); self.room(); self.unit(); self.hingeset(); self.dropset()
        self.cam = camera((0, -2, 1), (0, 0, .8), 35); self.cam.data.dof.use_dof = True; self.cam.data.clip_start = .004

    def mats(self):
        self.navy = bumpy(mat('board', '#0a2146', .38, coat=.2), 420, .12, .0004); self.ply = bumpy(mat('plyw', '#e6e8e8', .5), 300, .1, .0003)
        self.gold, self.chrome = bumpy(mat('gold2', '#f0d49a', .28, 1), 300, .08, .0003), mat('chrome', '#d8dde2', .07, 1); self.steel = bumpy(mat('hsteel', '#b9bdc0', .28, 1), 200, .1, .0004)
        self.cer = mat('ceramic', '#fbfbf9', .07, coat=1); self.pvc = mat('pvcw', '#f2f3f1', .3); self.blk = mat('blk', '#17181a', .45)

    def room(self):
        stone, pale = marble('pale', '#e4ddd1', '#8a7a66', .14, .8), marble('dark', '#23201f', '#cfc0ac', .14)
        slab('jb', (-1.8, .02, 0), (1.8, .12, 2.9), mat('joint', '#a59c8e', .8))
        for i in range(5):
            for j in range(3): slab('tile', (-1.9 + i * .76 + .001, 0, j * .97 + .001), (-1.9 + (i + 1) * .76 - .001, .02, (j + 1) * .97 - .001), stone, .0012)
        slab('fb', (-1.9, -3.6, -.06), (1.9, .1, -.004), mat('jointd', '#0d0c0c', .8))
        for i in range(5):
            for j in range(5): slab('fl', (-1.9 + i * .76 + .001, -3.6 + j * .74 + .001, -.03), (-1.9 + (i + 1) * .76 - .001, -3.6 + (j + 1) * .74 - .001, 0), pale, .0012)
        slab('left', (-2.0, -3.6, 0), (-1.9, .1, 2.9), stone); slab('right', (2.6, -3.6, 0), (2.7, .1, 2.9), stone); slab('rear', (-2, -3.75, 0), (2.7, -3.6, 2.9), bumpy(mat('rearw', '#cdbfa9', .8), 40, .2)); slab('drw', (-.55, -3.61, 0), (.40, -3.57, 2.15), mat('doorw', '#5b4030', .5), .006); slab('fl2', (1.88, -3.6, -.03), (2.7, .1, -.001), pale, 0); slab('ce2', (1.9, -3.6, 2.8), (2.7, .1, 2.9), mat('gyp', '#efeae2', .7), 0); slab('ceil', (-2, -3.6, 2.8), (2, .1, 2.9), mat('gyp', '#efeae2', .7))
        self.led = mat('ledw', '#ffd9a8', .5, emit=6)
        m = self.mirror = empty('mirror', None, (0, -.012, 1.68)); slab('mg', (-.32, -.012, -.42), (.32, 0, .42), mat('ledm', '#ffe3bd', .5, emit=5), .003, m); slab('mm', (-.305, -.020, -.405), (.305, -.010, .405), mat('mirr', '#e8eef2', .015, 1), .002, m)
        p = asset('pachira_aquatica_01', (-1.30, -.42, .30), 1.2, .62, '_b', 0); q = lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#3a3632', .6), None, 48); q.location = (-1.30, -.42, 0)
        light('win', 'AREA', (2.4, -1.9, 1.9), (0, -.3, .7), 88, 1.2, '#ffe6c8'); light('fill', 'AREA', (-1.6, -2.8, 2.2), (0, 0, .8), 40, 1.4, '#dfe9ff'); light('top', 'AREA', (0, -.7, 2.7), (0, -.2, .8), 12, .4, '#ffe0b8')
        self.under = light('under', 'AREA', (0, -.22, Z - .02), (0, -.22, 0), 3, .4, '#ffb870'); self.inl = light('inl', 'AREA', (.0, -D + .06, Z + .36), (0, -.1, Z + .1), 0, .2, '#fff4e4')

    def unit(self):
        """Navy board, a gold strip under the top band, the gold handle where the doors meet, the name plate, a one-piece white basin. Every piece is its own empty, so it can leave its place."""
        P = self.P = {}; U = self.U = empty('unit', None, (0, 0, Z)); y0, y1 = -D, -.004
        def part(k, rest=(0, 0, 0)): e = empty(k, U, rest); P[k] = (e, Vector(rest)); return e
        b = .0012; band = HH - .115
        slab('back', (-W / 2 + T, y1 - .012, T), (W / 2 - T, y1, HH), self.ply, b, part('back'))
        for k, s in (('l', -1), ('r', 1)):
            e = part(k); a, c = sorted((s * W / 2, s * (W / 2 - T))); slab('s', (a, y0 + .020, 0), (c, y1, HH), self.navy, b, e); a, c = sorted((s * (W / 2 - T), s * (W / 2 - T - .0006))); slab('si', (a, y0 + .021, T), (c, y1 - .013, HH - .001), self.ply, 0, e)
        e = part('floor'); slab('f', (-W / 2 + T, y0 + .020, 0), (W / 2 - T, y1, T - .0006), self.navy, b, e); slab('fi', (-W / 2 + T, y0 + .021, T - .0006), (W / 2 - T, y1 - .013, T), self.ply, 0, e)
        e = part('rail'); slab('rl', (-W / 2 + T, y1 - .030, HH - .09), (W / 2 - T, y1 - .013, HH - .002), self.ply, b, e); slab('rl', (-W / 2 + T, y0 + .021, HH - .09), (W / 2 - T, y0 + .037, HH - .002), self.ply, b, e)
        slab('band', (-W / 2, y0, band), (W / 2, y0 + .019, HH), self.navy, b, part('band')); slab('strip', (-W / 2 + .001, y0 + .012, band - .036), (W / 2 - .001, y0 + .019, band), self.gold, .0006, part('strip'))
        for k, s in (('dl', -1), ('dr', 1)):
            e = part(k, (s * (W / 2 - .001), y0 + .001, 0)); a, c = sorted((0, -s * (W / 2 - .0022))); slab('d', (a, -.001, .001), (c, .017, band - .038), self.navy, b, e); slab('di', (a + .001, .017, .002), (c - .001, .0176, band - .039), self.ply, 0, e)
            x = -s * (W / 2 - .0095); h = empty('h', e, (x, -.024, .165))        # its half of the handle
            slab('hb', (-.0055, -.004, -.110), (.0055, .004, .110), self.gold, .002, h); a, c = sorted((0, s * .0150)); slab('hw', (a, -.005, -.046), (c, .005, .046), self.gold, .003, h)
            for z in (-.08, .08): slab('hp', (-.004, 0, z - .004), (.004, .024, z + .004), self.gold, .001, h)
            for z in (.07, .27):        # cups let into the door, arms on the side
                q = turned('cup', [(.0001, 0), (.0172, 0), (.0172, .0014), (.0140, .0014), (.0140, .0006), (.0001, .0006)], self.steel, e, seg=40); q.rotation_euler.x, q.location = -math.pi / 2, (-s * .0225, .0178, z); f = P[k[1]][0]
                a, c = sorted((s * (W / 2 - T - .001), s * (W / 2 - T - .012))); slab('arm', (a, y0 + .030, z - .008), (c, y0 + .100, z + .008), self.steel, .002, f)
        e = part('plate', (W / 2 - .062, y0 - .003, HH - .036)); slab('pl', (-.036, -.003, -.011), (.036, .003, .011), mat('brass2', '#d9ae52', .3, .8), .002, e); decal('pll', f'{ROOT}/public/brand/wordmark-white.png', .058, .058 * 180 / 1578, .5, e, (0, -.0036, 0), color='#1a1206')
        self.basin(part('basin', (0, 0, HH))); t = part('tap', (0, -.075, HH + .036)); ch = self.chrome
        lathe('tb', [(.0001, 0), (.026, 0), (.026, .005), (.0205, .009), (.0205, .118), (.0185, .124), (.0001, .125)], ch, t, 56); sweep('ts', arc([(0, 0, .085), (0, -.115, .108), (0, -.118, .094)], .012, 6), .0100, ch, sides=28, parent=t)
        lathe('tc', [(.0001, .150), (.016, .149), (.0203, .144), (.0205, .127), (.0001, .127)], ch, t, 56); sweep('tl', [(0, .006, .150), (0, -.040, .160), (0, -.085, .163)], .0052, ch, sides=18, parent=t)
        r = part('trap', (0, 0, 0)); pv = self.pvc; y = y0 + .185; z = HH - .066       # waste, bottle trap, the way into the wall
        lathe('wt', [(.0001, 0), (.030, 0), (.030, -.010), (.018, -.016), (.018, -.095), (.0001, -.095)][::-1], pv, r, 40).location = (0, y, z)
        for zz in (.028, .086): turned('nut', ring(.017, .0255, -.013, .008), pv, r, seg=14).location = (0, y, z - zz)
        turned('btl', [(.0001, -.210), (.026, -.210), (.034, -.200), (.034, -.108), (.029, -.098), (.0001, -.098)], pv, r, seg=48).location = (0, y, z); turned('cap', ring(.0001, .0365, -.214, -.190), pv, r, seg=20).location = (0, y, z)
        sweep('out', arc([(0, y + .03, z - .125), (0, -.0005, z - .125)], .02), .016, pv, sides=28, parent=r); q = turned('rose', [(.016, 0), (.036, .001), (.033, .007), (.016, .011)], self.chrome, r, seg=48); q.rotation_euler.x, q.location = math.pi / 2, (0, y1 - .012, z - .125); q = turned('nt', ring(.0155, .0235, 0, .022), pv, r, seg=14); q.rotation_euler.x, q.location = -math.pi / 2, (0, y + .034, z - .125)
        for s, c in ((-1, '#b7272c'), (1, '#2458a6')):      # braided hoses down from the tap to their stop valves
            pts = [(s * .012, -.075, HH + .03), (s * .020, -.075, HH - .05), (s * .075, -.090, HH - .16), (s * .115, -.075, HH - .26), (s * .12, -.050, HH - .235), (s * .12, -.040, HH - .20)]
            C = [Vector(p) for p in pts]; Q = [C[0]] + [sum((a * w for a, w in zip((C[i - 1], C[i], C[i + 1], C[min(i + 2, 5)]), ((-u**3 + 2*u*u - u) / 2, (3*u**3 - 5*u*u + 2) / 2, (-3*u**3 + 4*u*u + u) / 2, (u**3 - u*u) / 2))), Vector()) for i in range(1, 5) for u in [k / 10 for k in range(11)]]
            sweep('hose', Q, .0058, bumpy(mat('braid', '#aeb3b6', .35, .9), 900, 1, .001), sides=14, parent=r)
            q = turned('vb', ring(.0001, .010, 0, .036), self.chrome, r, seg=28); q.rotation_euler.x, q.location = math.pi / 2, (s * .12, y1 - .012, HH - .195); q = turned('vr', [(.010, 0), (.024, .001), (.021, .006), (.010, .008)], self.chrome, r, seg=36); q.rotation_euler.x, q.location = math.pi / 2, (s * .12, y1 - .012, HH - .195)
            q = turned('vh', [(.0001, 0), (.012, 0), (.014, .004), (.014, .014), (.011, .018), (.0001, .018)], self.chrome, r, seg=8); q.rotation_euler.x, q.location = math.pi / 2, (s * .12, y1 - .048, HH - .195); slab('vd', (s * .12 - .003, y1 - .0672, HH - .198), (s * .12 + .003, y1 - .0660, HH - .192), mat('vd' + c[1:], c, .4), 0, r)

    def basin(self, g):
        cer = self.cer; x, y0, y1 = W / 2 + .010, -D - .020, -.002; n, k = 120, 90; v, f = [], []; L = lambda a, b, m, o: slab('bl', a, b, m, .003, o)
        for j in range(k + 1):
            for i in range(n + 1):
                a, b = -x + 2 * x * i / n, y0 + (y1 - y0) * j / k; u, w = abs(a) / .245, abs(b - (y0 + .185)) / .145; r = (u ** 5 + w ** 4) ** .22; v.append((a, b, .034 - .098 * inout((1.02 - r) / .34) - (.0035 if i in (0, n) or j in (0, k) else 0)))
        for j in range(k):
            for i in range(n): q = j * (n + 1) + i; f.append((q, q + 1, q + n + 2, q + n + 1))
        top = mesh('btop', v, f, cer, g); s = top.modifiers.new('s', 'SOLIDIFY'); s.thickness, s.offset = .012, -1
        for lo, hi in (((-x, y0, .001), (x, y0 + .012, .0290)), ((-x, y0, .001), (-x + .012, y1, .0290)), ((x - .012, y0, .001), (x, y1, .0290)), ((-x, y1 - .012, .001), (x, y1, .0290))): L(lo, hi, cer, g)
        lathe('drain', [(.0001, .004), (.017, .0035), (.022, .001), (.022, 0)], self.chrome, g, 40).location = (0, y0 + .185, -.0635)
        q = turned('ovf', [(.006, 0), (.0115, 0), (.0115, .0025), (.006, .0025)], self.chrome, g, seg=32); q.rotation_euler.x, q.location = math.pi / 2 - .5, (0, y0 + .322, .012); q = turned('ovh', ring(.0001, .0062, 0, .001), self.blk, g, seg=24); q.rotation_euler.x, q.location = math.pi / 2 - .5, (0, y0 + .322, .012)

    # ---------- the hinge, seen from inside the cabinet ----------
    def hingeset(self):
        g = self.gh = empty('gh', None, LAB); y = .020
        slab('sd', (-T, y, -.20), (0, .42, .14), self.ply, .001, g); slab('fl', (-T, y, -.216), (.56, .42, -.20), self.ply, .001, g); slab('bk', (-T, .42, -.216), (.56, .432, .14), self.ply, .001, g)
        d = self.door = empty('door', g, (-T + .002, 0, 0)); slab('d', (0, 0, -.214), (.294, .017, .16), self.navy, .0012, d); slab('di', (.001, .017, -.213), (.293, .0178, .159), self.ply, 0, d)
        q = turned('cup', [(.0001, -.010), (.0165, -.010), (.0175, -.009), (.0175, 0), (.0215, 0), (.0215, .0016), (.0168, .0016), (.0160, .0004), (.0001, .0004)], self.steel, d, seg=72); q.rotation_euler.x, q.location = -math.pi / 2, (.0225, .0178, 0)
        for s in (-1, 1): slab('ear', (.012, .0178, s * .0245 - .009), (.033, .0190, s * .0245 + .009), self.steel, .0005, d); q = turned('sc', [(.0001, 0), (.0040, 0), (.0034, .0016), (.0001, .0020)], self.steel, d, seg=28); q.rotation_euler.x, q.location = -math.pi / 2, (.0225, .0190, s * .0245); slab('sl', (.0195, .0206, s * .0245 - .0005), (.0255, .0212, s * .0245 + .0005), self.blk, 0, d)
        # plate on the side, arm on the plate, screws
        slab('pl', (0, y + .044, -.026), (.0025, y + .064, .026), self.steel, .0008, g); slab('pl', (0, y + .030, -.010), (.0045, y + .090, .010), self.steel, .0010, g); slab('am', (.0045, y + .016, -.0082), (.0140, y + .094, .0082), self.steel, .0024, g)
        for yy, z, x, r in ((y + .054, .019, .0025, .0042), (y + .054, -.019, .0025, .0042), (y + .078, 0, .0140, .0040), (y + .046, 0, .0140, .0032)):
            q = turned('sc', [(.0001, 0), (r, 0), (r * .85, .0014), (.0001, .0018)], self.chrome, g, seg=32); q.rotation_euler.y, q.location = math.pi / 2, (x, yy, z)
            for a in (0, math.pi / 2): e = empty('cr', g, (x + .0016, yy, z)); slab('c', (-.0004, -r * .55, -.0004), (.0006, r * .55, .0004), self.blk, 0, e); e.rotation_euler.x = a
        # the damper: a small cylinder riding on the arm
        q = turned('dm', [(.0001, 0), (.0040, 0), (.0044, .0006), (.0044, .036), (.0036, .038), (.0001, .038)], mat('dmp', '#8d9397', .35, .4), g, seg=36); q.rotation_euler.x, q.location = -math.pi / 2, (.0190, y + .036, 0); self.rod = empty('rod', g, (.0190, y + .034, 0)); q = turned('rd', ring(.0001, .0018, -.022, .004), self.chrome, self.rod, seg=20); q.rotation_euler.x = -math.pi / 2; ball('rt', .0030, (0, -.022, 0), self.blk, self.rod)
        self.links = [[slab('lk', (0, -.0036, z - .0011), (1, .0036, z + .0011), self.steel, 0, empty('le', g)) for z in (-.0062, .0062)] for _ in range(2)]; self.pins = [turned('pin', ring(.0001, .0022, -.0086, .0086), self.chrome, g, seg=20) for _ in range(3)]
        slab('bg', (-1.4, -1.6, -1), (1.8, -1.5, 1.4), mat('warmbg', '#b98f63', .9), 0, g)
        for loc, to, e, size, c in (((.22, .22, .13), (0, .03, 0), 0.8, .09, '#fff3e2'), ((.05, .30, .12), (.03, .02, 0), .5, .06, '#dbe8ff'), ((.5, -.7, .5), (0, -1.5, 0), 26, .5, '#ffdcae'), ((-.3, -.5, .4), (0, 0, 0), 5, .25, '#ffe9cd')): light('hl', 'AREA', LAB + Vector(loc), LAB + Vector(to), e, size, c)

    def hinge(self, a):
        """The door at angle a (0 shut). Two links fold between the arm's tip and the cup."""
        self.door.rotation_euler.z = -a; o = self.door.location
        c, s = math.cos(-a), math.sin(-a); lx, ly = .0190, .0205; C = Vector((o.x + lx * c - ly * s, o.y + lx * s + ly * c)); A = Vector((.0100, .0400)); L = .0300
        d = C - A; h = math.sqrt(max(0, L * L - d.length_squared / 4)); n = Vector((-d.y, d.x)).normalized(); n = n if n.x > 0 else -n; K = (A + C) / 2 + n * h
        for pair, (p, q) in zip(self.links, ((A, K), (K, C))):
            for o_ in pair: e = o_.parent; e.location, e.rotation_euler.z, e.scale = (p.x, p.y, 0), math.atan2(q.y - p.y, q.x - p.x), ((q - p).length, 1, 1)
        for o_, p in zip(self.pins, (A, K, C)): o_.location = (p.x, p.y, 0)
        self.rod.location.y = .054 + .016 * inout((.75 - a) / .75)

    # ---------- water on the board ----------
    def dropset(self):
        g = self.gd = empty('gd', None, DESK); slab('bd', (-.5, -.4, -.016), (.5, .4, 0), self.navy, .0015, g); slab('bg', (-3, 2, -1), (3, 2.1, 2), mat('coolbg', '#28343f', .9), 0, g)
        w = clear_glass('dropw', 1.33, '#f6fbfd'); r = random.Random(11); self.dr = []; used = []
        def bead(s, h):
            n, m = 14, 40; v, f = [(0, 0, h)], []
            for i in range(1, n + 1):
                a = i / n * 1.75; rr = math.sin(a) / 1.0; zz = (math.cos(a) - math.cos(1.75)) / (1 - math.cos(1.75)); v += [(s * rr * math.cos(6.2832 * j / m), s * rr * math.sin(6.2832 * j / m), h * zz) for j in range(m)]
            f = [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)] + [(1 + (i - 1) * m + j, 1 + i * m + j, 1 + i * m + (j + 1) % m, 1 + (i - 1) * m + (j + 1) % m) for i in range(1, n) for j in range(m)] + [tuple(1 + (n - 1) * m + j for j in reversed(range(m)))]
            return mesh('bead', v, f, w, g)
        while len(used) < 210:
            s = .0014 + .0072 * r.random() ** 2.4; x, y = r.uniform(-.10, .10), r.uniform(-.085, .14)
            if any((x - a) ** 2 + (y - b) ** 2 < (s + c + .0010) ** 2 for a, b, c in used) or math.hypot(x, y) < s + .0115: continue
            used.append((x, y, s)); o = bead(s, s * .82); o.location = (x, y, 0); o.rotation_euler.z = r.random() * 6; o.scale = (1, r.uniform(.86, 1.1), 1); self.dr.append((o, x))
        self.big = bead(.0098, .0072); self.fall = ball('fall', .0058, (0, 0, .2), w, g, (1, 1, 1.12), 40); self.rings = [mesh('crown', *self.torus(), w, g) for _ in range(1)]
        # a folded cloth
        c = self.cloth = empty('cloth', g); fab = bumpy(speckled('towel', '#e9e2d4', '#ddd3c1', '#f3eee3', 700, .95, 0, 1, .0012), 1400, 1, .0016)
        for i in range(3): slab('cl', (-.052 + .002 * i, -.15, .0005 + .0085 * i), (.052 - .001 * i, .15, .0088 + .0085 * i), fab, .0040, c)
        slab('st', (-.044, -.15, .0258), (-.038, .15, .0266), mat('stripe', '#0f2f5c', .9), .0003, c)
        for loc, to, e, size, col in (((-.35, .45, .35), (0, 0, 0), 5.5, .22, '#fff0dc'), ((.45, .30, .22), (0, 0, 0), 3.5, .18, '#cfe1ff'), ((.0, -.5, .45), (0, 0, 0), 1.6, .4, '#ffffff')): light('dl', 'AREA', DESK + Vector(loc), DESK + Vector(to), e, size, col)

    def torus(self): n, m = 48, 10; return [(( 1 + .07 * math.cos(6.2832 * j / m)) * math.cos(6.2832 * i / n), (1 + .07 * math.cos(6.2832 * j / m)) * math.sin(6.2832 * i / n), .16 * math.sin(6.2832 * j / m)) for i in range(n) for j in range(m)], [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(n) for j in range(m)]

    # ---------- frames ----------
    OUT = {'basin': (0, 0, .30), 'tap': (0, 0, .46), 'band': (0, -.34, .08), 'strip': (0, -.24, .015), 'plate': (0, -.46, .08), 'dl': (-.10, -.38, -.10), 'dr': (.10, -.38, -.10), 'l': (-.26, 0, 0), 'r': (.26, 0, 0), 'floor': (0, 0, -.16), 'rail': (0, 0, .11), 'back': (0, .0, 0), 'trap': (0, 0, .0)}

    def spread(self, q):
        """q: how far out each piece is, 0..1, one number or a dict."""
        for k, (e, rest) in self.P.items():
            a = q.get(k, 0) if isinstance(q, dict) else q; e.location = rest + Vector(self.OUT[k]) * a; e.rotation_euler = (0, 0, 0)

    def doors(self, l, r): self.P['dl'][0].rotation_euler.z = -l; self.P['dr'][0].rotation_euler.z = r

    def at(self, one, u):
        k = inout(u / SECS[one]); mix = lambda a, b, q=k: Vector(a).lerp(Vector(b), q); h = self.hand(u, .002)
        self.U.location = (0, 0, Z); self.inl.data.energy = 0; self.under.data.energy = 3; show([o for e, _ in self.P.values() for o in tree(e)], True); self.spread(0)
        cam = lambda c, at, lens, foc, f=4, o=Vector((0, 0, 0)): self.look(Vector(c) + o, Vector(at) + o, lens, Vector(foc) + o, f)
        if one == 'hook':
            self.spread(.10 * ease((u - 2.5) / .9)); cam(mix((-1.05, -1.95, 1.20), (-.72, -1.72, 1.10)) + h * 2, mix((0, -.1, .82), (0, -.15, .78)), 38, (0, -D, .7), 4)
        elif one == 'apart':
            q = .10 + .90 * inout(u / 1.9); self.spread(q); self.doors(.5 * q, .5 * q); self.U.location = (0, -.30 * inout(u / 1.9), Z + .05 * inout(u / 1.9)); cam(mix((-.95, -2.65, 1.30), (.70, -2.75, 1.22)) + h * 2, (0, -.35, .82), 32, (0, -.6, .8), 6)
        elif one == 'box':
            f = lambda a: 1 - ease((u - a) / .75); q = {'back': 0, 'l': f(.45), 'r': f(.75), 'floor': f(1.25), 'rail': f(1.75)}; self.spread(q); self.U.location = (0, -.20, Z + .10)
            for n, (e, _) in self.P.items(): show(tree(e), n in q)
            cam(mix((-1.0, -1.95, 1.42), (-.55, -1.80, 1.36)) + h * 2, mix((0, -.35, .80), (0, -.40, .78)), 36, (0, -.5, .8), 5)
        elif one == 'drops':
            tw = u - 2.35; x = -.24 + .50 * inout(tw / 1.35); self.cloth.location = (x, .01, 0); self.cloth.rotation_euler.z = .05 * math.sin(tw * 4)
            for o, a in self.dr: show([o], tw < 0 or a > x)
            tf = .55; t = u - tf; self.fall.location = (0, 0, .006 + 4.9 * max(0, -t) * max(.02, -t) * 1.0); show([self.fall], t < 0); on = t >= 0 and x < 0
            show([self.big], on); wob = .35 * math.exp(-t * 5) * math.cos(t * 34) if t > 0 else 0; self.big.scale = (1 + wob * .6, 1 + wob * .6, 1 - wob); p = max(0, t) / .16; show(self.rings, 0 <= t < .16); self.rings[0].scale = (.008 + .011 * p, .008 + .011 * p, .016 * max(.05, math.sin(3.1416 * min(1, p + .1)))); self.rings[0].location.z = .002
            cam(mix((-.040, -.140, .098), (.022, -.128, .090)) + h * .15, mix((0, -.002, .002), (.004, .001, .002)), 46, (0, -.004, .004), 9, DESK)
        elif one == 'hinge':
            a = 1.62 * (1 - .66 * inout(u / 2.6)) if u < 2.6 else 1.62 * .34 * (1 - inout((u - 2.6) / 2.3)); self.hinge(a)
            cam(mix((.165, .200, .085), (.120, .175, .062)) + h * .2, mix((.010, .022, -.002), (.012, .026, 0)), 42, (.012, .03, 0), 6, LAB)
        elif one == 'handle':
            cam(mix((-.20, -.86, .52), (.06, -.80, .93)) + h, mix((0, -D, .56), (.17, -D, .86)), 50, mix((0, -D - .02, .58), (.20, -D, .87)), 3)
        elif one == 'basin':
            z = 1 - ease((u - .5) / 1.3); self.spread({'basin': z, 'tap': (.30 * z + .5 * (1 - ease((u - 1.9) / .8))) / .46}); show(tree(self.P['tap'][0]), u > 1.8); cam(mix((-.80, -1.45, 1.50), (-.52, -1.22, 1.38)) + h * 2, mix((0, -.24, .97), (0, -.22, .96)), 38, (0, -.3, .95), 4)
        elif one == 'trap':
            q = inout((u - .15) / 1.3); self.doors(1.75 * q, 1.75 * q); self.inl.data.energy = .7 * q; cam(mix((-.34, -1.50, .58), (.16, -1.12, .55)) + h, mix((0, -.30, .66), (0, -.20, .68)), 38, (0, -.27, .70), 4)
        elif one == 'hang':
            q = ease((u - .35) / 1.7); s = inout((u - 1.9) / .5); self.U.location = (0, -.55 * (1 - q), Z + .10 * (1 - inout((u - 1.0) / 1.3))); self.under.data.energy = 9 * s; cam(mix((-1.25, -1.95, .55), (-.95, -1.80, .36)) + h * 2, mix((0, -.35, .62), (0, -.22, .46)), 34, (0, -.4, .55), 5)
        elif one == 'end':
            q = 1 - ease(u / 1.5); self.spread(.55 * q); self.under.data.energy = 7; cam(mix((.55, -2.0, 1.12), (.12, -2.20, 1.10)) + h * 2, mix((0, -.1, .84), (0, -.1, 1.0)), 34, (0, -D, .8), 5)


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    only = [int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else None
    R.setup(pct, samples)
    c = bpy.context.scene.cycles; c.transparent_max_bounces = 16; c.max_bounces = max(c.max_bounces, 10); c.transmission_bounces = 10
    s = Vanity()
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True)
        n = round(SECS[one] * FPS)
        for f in ([x for x in only if x < n] if only else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if not os.path.exists(p):
                s.at(one, f / FPS); render(p)
