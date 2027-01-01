"""«كل محل ناجح بدأ بباب مقفول»: a shutter goes up on an empty brick box, and it becomes a coffee shop with its first cup. Usage: see games.py
There is no fire extinguisher anywhere, on purpose: it is the thing the film asks for."""
from interior import *

W, Y0, Y1, H = 1.85, -1.9, 2.5, 3.0
FY = Y0 - .08                                   # the shop front
CX0, CX1, CY0, CY1, CH = -1.05, 1.85, .55, 1.15, 1.05   # the counter
CUP = Vector((.33, CY0 + .24, CH + .045 + .042))


class Shop(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, None, (), paint=('#e9dfcd', '#e0d5c1', '#f0e8da'), rubble=12)

    def build(self):
        self.br = mat('brass', '#c9a24a', .28, 1); self.grn = mat('grn', '#1f4a3d', .45); self.oak = pbr('oakv', 'red_oak_veneer', .9, value=1.0, rough=.5)
        self.front_(); self.lines(); self.splash(); self.tiles(marble('flr', '#cfc6b6', '#9c8f78', .22, 1.6), .6); self.lid(H - .14, ((-1.1, 1.4), (0, 1.4), (1.1, 1.4), (-1.1, -.4), (1.1, -.4)), 6); self.counter(); self.kit(); self.pend(); self.seat()

    def front_(self):
        """The street side: two piers, a beam with the sign, a roller shutter, later a glazed front."""
        s = bumpy(boxmap('fcd', 'plaster_grey_04', 1.8, 1.0, .5), 40, .5, .004); [slab('pr', (a, FY - .16, -.02), (b, FY + .08, 3.75), s, .006) for a, b in ((-2.45, -W + .02), (W - .02, 2.45))]; slab('bmf', (-2.45, FY - .16, 2.55), (2.45, FY + .08, 3.75), s, .006); slab('pvm', (-8, FY - 1.9, -.12), (8, FY + .10, .015), boxmap('pvs', 'concrete_pavement', 1.6, 1.1), .01); slab('step', (-W, FY - .20, -.02), (W, FY + .06, .035), self.conc, .006)
        nb = bumpy(speckled('nbw', '#c9b797', '#bba888', '#d6c6a9', 1.2, .9, 0, .6, .002), 50, .5, .003); [slab('nb', (a, FY - .10, -.05), (b, FY + 4, 7.2), nb, .01) for a, b in ((-6.5, -2.47), (2.47, 6.5))]; slab('nt', (-2.47, FY - .10, 3.75), (2.47, FY + 4, 7.2), nb, 0); wd, sh = mat('wtr', '#efe9dd', .6), mat('shg', '#5d7f74', .6)
        for x in (-4.4, -1.15, 1.15, 4.4): slab('wf', (x - .52, FY - .15, 4.35), (x + .52, FY - .09, 5.85), wd, .006); [slab('wl', (x + a, FY - .17, 4.42), (x + a + .44, FY - .14, 5.78), sh, .004) for a in (-.46, .02)]; [slab('wv', (x + a + .04, FY - .178, 4.50 + k * .085), (x + a + .40, FY - .168, 4.545 + k * .085), sh, .002) for a in (-.46, .02) for k in range(15)]
        slab('crn', (-6.5, FY - .22, 3.80), (6.5, FY - .09, 3.95), wd, .01); r = random.Random(6)
        for i in range(7):      # across the street
            x = -12 + i * 4; h = r.uniform(5.5, 9); c = speckled(f'os{i}', *(('#c8b592', '#bba784', '#d5c4a3'), ('#b98f6e', '#aa8060', '#c79f7f'), ('#d8d0c0', '#cbc2b1', '#e2dbcd'))[i % 3], 1.2, .9, 0, .6, .002); o = [slab('os', (x, -13, -.1), (x + 3.96, -11, h), c, .01), slab('od', (x + .5, -11.02, 0), (x + 3.4, -10.96, 2.5), mat(f'od{i % 4}', ('#7a8a90', '#8c3b32', '#3f5f74', '#6d6a5f')[i % 4], .5, .4), .004)] + [slab('ow', (x + a, -11.03, z), (x + a + .9, -10.97, z + 1.3), mat('owg', '#2a3540', .15), .004) for a in (.6, 2.4) for z in (3.4, 5.6) if z + 1.5 < h]
            for q in o: q.visible_shadow = False
        slab('rd', (-20, -11, -.14), (20, FY - 1.95, -.015), boxmap('asph', 'bitumen', 2.0, 1.4, .4), 0)
        m = bumpy(mat('shut', '#8d9498', .42, .7), 60, .25, .001); self.sl = []; n = 30; h = 2.55 / n
        for i in range(n):
            o = sweep('sl', [(-W + .03, 0, 0), (W - .03, 0, 0)], h * .56, m, sides=14); o.scale.y = .30; o.location = (0, FY - .03, .04 + h * (i + .5)); self.sl.append((o, .04 + h * (i + .5)))
        self.bot = slab('sbt', (-W + .02, FY - .05, .0), (W - .02, FY - .01, .055), self.galv, .004); self.hnd = slab('shd', (-.12, FY - .075, .02), (.12, FY - .05, .045), self.black, .004); [slab('gd', (s_ * W - .03, FY - .07, 0), (s_ * W + .03, FY + .01, 2.6), self.galv, .003) for s_ in (-1, 1)]; self.hx = slab('hbx', (-W - .02, FY - .30, 2.53), (W + .02, FY - .0, 2.80), self.galv, .012)
        # what replaces it
        sd = slab('fas', (-2.45, FY - .20, 2.52), (2.45, FY - .165, 3.35), self.grn, .006); self.add('sign', sd, (0, -.6, 0)); self.gm = mat('ltr', '#ffe7bd', .4); b = self.gm.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .66, .34, 1); self.ltk = b.inputs['Emission Strength']
        for i, c in enumerate('COFFEE'):
            bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = c; t.data.size = .50; t.data.extrude = .022; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.rotation_euler.x = math.pi / 2; t.location = (-1.15 + .46 * i, FY - .232, 2.93); t.data.materials.append(self.gm); self.add('sign', t, (0, -.4, .2))
        [self.add('sign', slab('pcl', (a, FY - .185, 0), (b_, FY - .16, 2.53), self.grn, .006), (0, -.4, 0)) for a, b_ in ((-2.45, -W), (W, 2.45))]
        al, gl = mat('alk', '#1a1c1e', .35, .5), pane()
        for x0, x1 in ((-W + .02, -.55), (.55, W - .02)):
            g = empty('gf'); [slab('f', lo, hi, al, .003, g) for lo, hi in (((x0, FY, .05), (x0 + .05, FY + .05, 2.5)), ((x1 - .05, FY, .05), (x1, FY + .05, 2.5)), ((x0, FY, .05), (x1, FY + .05, .12)), ((x0, FY, 2.44), (x1, FY + .05, 2.5)))]; slab('g', (x0 + .04, FY + .02, .11), (x1 - .04, FY + .028, 2.45), gl, 0, g); self.add('glaz', g, (0, -.6, 0))
        g = empty('aw'); n = 11; cr, gr = pbr('awc', 'poly_wool_herringbone', .4, '#f6efe0', value=1.6), pbr('awg', 'poly_wool_herringbone', .4, '#2a5a4b', value=1.2)
        for i in range(n):
            a, b_ = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n; v = [(a, FY - .19, 2.55), (b_, FY - .19, 2.55), (b_, FY - .95, 2.22), (a, FY - .95, 2.22), (b_, FY - .96, 2.08), (a, FY - .96, 2.08)]; mesh('a', v, [(0, 1, 2, 3), (3, 2, 4, 5)], gr if i % 2 else cr, g, False)
        self.add('sign', g, (0, 0, .5))

    def lines(self):
        c, h, d = mat('cw', '#2f6fb0', .4), mat('hw', '#c0392b', .4), mat('dr', '#8a8f93', .5); b = self.back
        self.line([b(-.35, .02), b(-.35, .62), b(.30, .62)], .013, c); self.line([b(-.47, .02), b(-.47, .74), b(.30, .74)], .013, h); self.line([b(.55, .02), b(.55, .40)], .026, d); self.drop_(0, 1.0, .85); self.drop_(0, -1.15, 1.25); self.drop_(1, .8, 1.3); self.drop_(-1, .6, 1.3)

    def splash(self):
        """Glazed green tiles behind the counter: hand-made, each its own shade."""
        r = random.Random(8); ms = [mat(f'zl{i}', c, .12, coat=.8) for i, c in enumerate(('#1f5a4a', '#2a6b58', '#17483b', '#357866', '#235f50'))]; w, h = .20, .066; rows = []
        for j in range(22):
            g = empty('zr'); y = Y1 - .0255; z = F + .02 + j * (h + .003)
            for i in range(int(2 * W / w) + 2):
                a = -W + (i - (.5 if j % 2 else 0)) * w; p, q = max(-W + .025, a), min(W - .025, a + w - .003)
                if q - p > .02: o = slab('zt', (p, y - .009, z), (q, y, z + h), r.choice(ms), .0025, g); o.rotation_euler = (r.uniform(-.0006, .0006), 0, 0)
            self.add('splash', g, (0, -.25, 0))
        self.add('splash', slab('ztr', (-W + .025, Y1 - .042, F + .02 + 22 * (h + .003)), (W - .025, Y1 - .025, F + .035 + 22 * (h + .003)), self.br, .002), (0, -.2, 0))

    def counter(self):
        n = 21; w = (CX1 - CX0) / n
        self.add('count', slab('cb', (CX0 + .03, CY0 + .06, F), (CX1, CY1, CH), self.oak, .003), (0, .5, 0)); self.add('count', slab('ck', (CX0 + .05, CY0 + .05, F), (CX1, CY0 + .07, F + .10), self.black, 0), (0, -.3, 0))
        for i in range(n): x = CX0 + w * (i + .5); o = sweep('ct', [(0, 0, F + .10), (0, 0, CH)], w * .47, self.oak, sides=16); o.location = (x, CY0 + .055, 0); self.add('count', o, (0, -.5, 0))
        m = marble('ctm', '#f2efe9', '#9a8f80', .12, 1.5); self.add('ctop', slab('tp', (CX0 - .03, CY0 - .03, CH), (CX1, CY1 + .02, CH + .042), m, .006), (0, 0, .7)); self.strip((CX0 + .1, CY0 + .0, CH - .012), (CX1 - .05, CY0 + .0, CH - .012), (0, CY0 - .2, 0), 2.4)
        # back bench
        self.add('count', slab('bb', (CX0 + .1, Y1 - .60, F + .08), (CX1, Y1 - .035, .88), self.grn, .004), (0, .4, 0)); [self.add('count', slab('bd', (CX0 + .13 + i * .56, Y1 - .618, F + .11), (CX0 + .66 + i * .56, Y1 - .60, .85), self.grn, .003), (0, -.3, 0)) for i in range(5)]; [self.add('count', sweep('bh', [(CX0 + .30 + i * .56, Y1 - .635, .78), (CX0 + .49 + i * .56, Y1 - .635, .78)], .006, self.br, sides=10), (0, -.2, 0)) for i in range(5)]; self.add('ctop', slab('bt', (CX0 + .08, Y1 - .63, .88), (CX1, Y1 - .03, .915), m, .004), (0, 0, .6))

    def cup(self, r=.040, h=.062, m=None, g=None, at=(0, 0, 0), coffee=True):
        c = empty('cup', g, at); m = m or mat('cera', '#fbfaf6', .12, coat=1); lathe('cu', [(.001, .002), (r * .55, .002), (r * .62, .0), (r * .9, h * .45), (r, h), (r * .95, h), (r * .84, h * .45), (r * .5, .008), (.001, .008)], m, c, 40); sweep('ca', arc([(r * .9, 0, h * .80), (r * 1.55, 0, h * .78), (r * 1.45, 0, h * .30), (r * .78, 0, h * .28)], r * .25), .0042, m, sides=10, parent=c); return c

    def kit(self):
        ch = mat('chr', '#e3e5e6', .10, 1); bk = self.black; a = lambda o, d=(0, 0, .6): self.add('kit', o, d); z0 = CH + .042; r = random.Random(3)
        g = self.mac = empty('mac', None, (.52, 0, z0)); y0, y1 = CY0 + .12, CY1 - .04; slab('b', (-.38, y0, .035), (.38, y1, .10), ch, .010, g); slab('u', (-.38, y0 + .20, .10), (.38, y1, .47), self.grn, .022, g); slab('t', (-.38, y0 + .02, .36), (.38, y1, .47), self.grn, .022, g); slab('tr', (-.35, y0 + .01, .100), (.35, y0 + .19, .106), bk, .002, g); [slab('gr', (-.35 + i * .028, y0 + .01, .106), (-.342 + i * .028, y0 + .19, .110), ch, 0, g) for i in range(26)]; slab('bnd', (-.383, y0 + .015, .385), (.383, y0 + .022, .398), self.br, 0, g); [slab('ft', (s_ * .33 - .02, yy, 0), (s_ * .33 + .02, yy + .04, .04), bk, .003, g) for s_ in (-1, 1) for yy in (y0 + .02, y1 - .07)]
        for x in (-.19, .19):
            q = lathe('gh', [(.001, .30), (.036, .30), (.038, .36), (.001, .36)], ch, g, 36); q.location = (x, y0 + .12, 0); q = lathe('pf', [(.001, .262), (.032, .262), (.034, .30), (.001, .30)], ch, g, 36); q.location = (x, y0 + .12, 0); sweep('ph', [(x, y0 + .09, .28), (x, y0 - .07, .272)], .0125, self.oak, sides=16, parent=g); [sweep('sp', arc([(x, y0 + .12, .268), (x + s_ * .012, y0 + .12, .255), (x + s_ * .012, y0 + .12, .243)], .006), .0046, ch, sides=10, parent=g) for s_ in (-1, 1)]
        for i in range(2): q = lathe('dg', [(.001, 0), (.026, 0), (.026, .006), (.001, .006)], ch, g, 30); q.rotation_euler.x = math.pi / 2; q.location = (-.04 + .08 * i, y0 + .02, .43)
        for i in range(10): self.cup(.036, .052, None, g, (-.32 + (i % 5) * .155, y1 - .10 - (i // 5) * .13, .47))
        [sweep('rl', [(-.36, yy, .505), (.36, yy, .505)], .005, self.br, sides=8, parent=g) for yy in (y0 + .06, y1 - .01)]; a(g, (0, 0, .8))
        g = empty('gri', None, (1.22, CY0 + .34, z0)); slab('g', (-.075, -.10, 0), (.075, .13, .30), bk, .02, g); lathe('h', [(.03, .30), (.085, .40), (.09, .50), (.086, .50), (.08, .40), (.026, .305)], pane(), g, 40); lathe('bn', [(.001, .305), (.03, .31), (.078, .40), (.080, .45), (.001, .455)], bumpy(mat('beans', '#3a2114', .45), 120, 1, .006), g, 40); a(g)
        g = empty('pas', None, (-.55, CY0 + .30, z0)); lathe('d', [(.001, .0), (.16, 0), (.165, .012), (.02, .014), (.018, .07), (.16, .08), (.165, .09), (.001, .09)], self.oak, g, 50); cq = bumpy(speckled('crs', '#c98538', '#a8622b', '#e0a552', 14, .5, .05, .6, .002), 60, .6, .004)
        for i in range(7):
            t = i * .9; p = [(.10 * math.cos(t) + .045 * math.cos(t + 1.6 + k), .10 * math.sin(t) + .045 * math.sin(t + 1.6 + k), .112) for k in np.linspace(-1.3, 1.3, 9)]
            for k in range(8): e = 1 - abs(k - 3.5) / 4.6; sweep('cr', [p[k], p[k + 1]], .024 * e + .006, cq, sides=12, parent=g)
        lathe('dm', [(.17, .09), (.17, .20), (.12, .28), (.001, .31)], pane(), g, 50); ball('kn', .014, (0, 0, .322), self.br, g, (1, 1, 1), 18); a(g)
        for j, z in enumerate((1.62, 2.02)):
            g = empty('shf'); slab('s', (CX0 + .15, Y1 - .27, z), (CX1 - .25, Y1 - .04, z + .03), self.oak, .004, g); [sweep('br', arc([(x, Y1 - .035, z + .16), (x, Y1 - .035, z - .008), (x, Y1 - .26, z - .008)], .012), .007, self.br, sides=10, parent=g) for x in (CX0 + .4, CX1 - .5)]; x = CX0 + .28
            while x < CX1 - .38:
                k = r.random()
                if k < .35: q = lathe('jr', [(.001, 0), (.045, 0), (.048, .13), (.036, .15), (.036, .17), (.001, .17)], r.choice((mat('j1', '#6b3b22', .2, coat=.6), mat('j2', '#d9b98a', .3, coat=.6), mat('j3', '#2f4a3f', .3, coat=.5))), g, 32); q.location = (x, Y1 - .15, z + .03); lathe('jl', [(.001, .17), (.040, .17), (.040, .19), (.001, .19)], self.br, g, 28).location = (x, Y1 - .15, z + .03); x += .13
                elif k < .8: [self.cup(.040, .062, None, g, (x, Y1 - .15, z + .03 + m_ * .05)) for m_ in range(r.choice((1, 2, 3)))]; x += .14
                else: slab('bg', (x - .045, Y1 - .20, z + .03), (x + .045, Y1 - .11, z + .20), mat('kraft', '#b98d5f', .85), .008, g); slab('bl', (x - .025, Y1 - .2012, z + .07), (x + .025, Y1 - .20, z + .13), self.grn, 0, g); x += .14
            a(g, (0, -.4, 0)); self.strip((CX0 + .2, Y1 - .05, z - .012), (CX1 - .3, Y1 - .05, z - .012), (0, Y1, z - .6), 3.0)
        # the first cup
        s = self.sau = empty('sau', None, CUP - Vector((0, 0, .042)) + Vector((0, 0, .110 - .045 + .0))); self.c1 = self.cup(.041, .064, None, s, (0, 0, 0)); cf = mat('cof', '#5a2c12', .15, coat=.5); self.crema = lathe('crm', [(.001, 0), (.0345, 0), (.0345, .001), (.001, .001)], bumpy(speckled('crmm', '#b5713a', '#8f5226', '#d39a5c', 40, .35, 0, .7, .0004), 90, .2, .0004), s, 40); self.jet = [sweep('jt', [(.52 - .19 + q * .012, CY0 + .24, z0 + .243), (.52 - .19 + q * .012, CY0 + .24, z0 + .125)], .0022, cf, sides=10) for q in (-1, 1)]

    def pend(self):
        for x in (-.55, .40, 1.35):
            g = empty('pd', None, (x, CY0 + .15, 0)); sweep('w', [(0, 0, H - .14), (0, 0, 2.16)], .004, self.black, sides=8, parent=g); lathe('s', [(.018, 2.18), (.03, 2.16), (.13, 1.98), (.125, 1.98), (.026, 2.15)], self.br, g, 44); ball('b', .035, (0, 0, 2.02), self.em, g, (1, 1, 1), 22); self.add('pend', g, (0, 0, .5)); l = self.lamp((x, CY0 + .15, 1.99), (x, CY0 + .15, 0), 0, .1); self.lit.append((l, 9))

    def seat(self):
        for x, y in ((-1.15, -.75),):
            g = empty('tb', None, (x, y, F)); lathe('t', [(.001, .72), (.32, .72), (.325, .735), (.32, .75), (.001, .75)], marble('ctm', '#f2efe9', '#9a8f80', .12, 1.5), g, 60); lathe('l', [(.001, 0), (.20, 0), (.20, .012), (.03, .03), (.024, .72), (.001, .72)], self.black, g, 44); self.cup(.036, .052, None, g, (.10, -.05, .75)); self.add('seat', g, (0, 0, .7))
            for s_ in (-1, 1):
                g = empty('st', None, (x + s_ * .10, y + s_ * .56, F)); lathe('s', [(.001, .44), (.18, .44), (.19, .46), (.18, .475), (.001, .48)], self.oak, g, 44); [sweep('l', [(.12 * math.cos(q), .12 * math.sin(q), .44), (.19 * math.cos(q), .19 * math.sin(q), 0)], .012, self.black, sides=12, parent=g) for q in (.8, 2.37, 3.94, 5.5)]; self.add('seat', g, (0, 0, .7))
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.15); t.location = (1.45, -1.15, F + .30); g = empty('pt'); lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], self.grn, g, 48).location = (1.45, -1.15, F); t.parent = g; self.add('seat', g, (0, 0, .8))
        g = empty('brd', None, (.0, FY - .85, 0)); [slab('l', (-.27, s_ * .16 - .01, 0), (.27, s_ * .16 + .01, .86), self.oak, .006, g) for s_ in (0,)]; slab('b', (-.235, -.016, .10), (.235, -.010, .82), mat('chalk', '#20262a', .8), 0, g); wh = mat('chk', '#f1efe8', .9)
        for i, (w, z) in enumerate(((.17, .68), (.12, .58), (.15, .50), (.10, .42))): slab('ln', (-w, -.0175, z), (w, -.016, z + (.045 if i == 0 else .014)), wh, 0, g)
        g.rotation_euler.x = -.16; g.location.x = -1.35; self.add('seat', g, (0, -.4, .3))

    def extra(self, on, night, g):
        self.fill.data.energy *= g.get('bright', 1); u = g.get('u', 0); q = g.get('open_', 1); n = len(self.sl); lift_ = 2.50 * q; gone = g.get('sign', 0) > 0
        for o, z in self.sl: zz = z + lift_; o.hide_render = zz > 2.56 or gone; o.location.z = zz
        for o, z in ((self.bot, .0275), (self.hnd, .0325)): o.location.z = z + lift_; o.hide_render = gone
        self.hx.hide_render = gone; self.ltk.default_value = .2 + 7 * on * (g.get('sign', 0) >= 1)
        p = g.get('pour', 0); show(tree(self.sau), g.get('kit', 0) >= 1); show(self.jet, 0 < p < 1); self.crema.hide_render = p <= .04; self.crema.location.z = .010 + .038 * min(1, p); k = .55 + .42 * min(1, p); self.crema.scale = (k, k, 1)


BASE = dict()
STEPS = [('pipes', .7), ('plas', .6), ('paint+lid', .5), ('tile2', .6), ('splash', .5), ('count', .5), ('ctop', .3), ('kit', .6), ('pend+spot', .3), ('seat+glaz', .5), ('sign', .6)]
def fix(k): return {('tile' if a == 'tile2' else a): v for a, v in k.items()}
def upto(n): return fix({m: 1 for names, _ in STEPS[:n] for m in names.split('+')})
DONE = upto(11)


def s_hook(s, u, n):
    p = (u - 1.05) / (n - 1.05) * 6.4; k, t = {}, .1
    for names, d in STEPS:
        for m in names.split('+'): k[m] = min(1, max(0, (p - t) / d))
        t += d
    q = inout((p - t + .1) / .5); s.put(**fix(k), junk=k['tile2'] < .1, on=q, night=.75 * q, open_=inout((u - .15) / .85), u=u); s.pan(u, n, (.25, -5.6, 1.35), (.0, -6.1, 1.55), (.0, 0, 1.50), (0, 0, 1.72), 24, (0, FY, 1.5), 8)
def s_bare(s, u, n): s.put(junk=1, open_=inout((u + .5) / 1.6), bright=2.2, u=u); s.pan(u, n, (-1.0, 1.9, 1.15), (-.7, 1.5, 1.35), (.2, -2.0, 1.25), (.15, -2.0, 1.3), 20, (0, -2, 1), 7)
def s_lines(s, u, n): s.put(junk=1, pipes=min(1, .06 + u / (n - .5)), bright=4, u=u); s.pan(u, n, (-.75, -.7, 1.4), (.25, -.9, 1.35), (-.2, Y1, 1.2), (.2, Y1, 1.15), 23)
def s_skin(s, u, n): v = u / n; s.put(pipes=1, plas=min(1, .1 + v / .34), paint=min(1, max(0, (v - .36) / .2)), lid=v > .5, tile=min(1, max(0, (v - .44) / .26)), splash=min(1, max(0, (v - .62) / .34)), bright=4 - 2.8 * inout((v - .2) / .5), u=u); s.pan(u, n, (.6, -1.6, 1.5), (.2, -1.5, 1.35), (.0, Y1, 1.35), (0, Y1, 1.05), 22)
def s_count(s, u, n): v = u / n; s.put(**upto(5), count=min(1, .06 + v / .58), ctop=min(1, max(0, (v - .62) / .24)), u=u); s.pan(u, n, (-1.35, -1.25, 1.45), (-.75, -1.5, 1.5), (.45, .9, .70), (.4, .9, .85), 23)
def s_kit(s, u, n): v = u / n; s.put(**upto(7), kit=min(.999, .08 + v / .8), u=u); s.pan(u, n, (1.0, -.95, 1.65), (.35, -1.1, 1.60), (.35, 1.4, 1.42), (.3, 1.4, 1.48), 24)
def s_sign(s, u, n): v = u / n; q = inout((v - .62) / .14); s.put(**{**upto(10), 'sign': min(1, .05 + v / .55), 'glaz': min(1, v / .3)}, on=q, night=.35 + .4 * q, u=u); s.pan(u, n, (-1.5, -5.0, 1.15), (-1.0, -5.3, 1.35), (0, FY, 2.25), (0, FY, 2.35), 24, (0, FY, 2.8), 7)
def s_cup(s, u, n): s.put(**DONE, on=1, night=.6, pour=min(1.05, .02 + u / (n - 1.2)), u=u); c = s.sau.location; s.pan(u, n, c + Vector((-.26, -.44, .27)), c + Vector((-.10, -.42, .24)), c + Vector((.01, 0, .055)), c + Vector((.0, 0, .045)), 40, c + Vector((0, -.02, .04)), 4)
def s_end(s, u, n): s.put(**DONE, on=1, night=.80, pour=1.05, u=u); s.pan(u, n, (.45, -4.3, 1.35), (.0, -6.3, 1.6), (.1, .5, 1.35), (0, 0, 1.75), 24, (0, FY, 1.5), 8)


SHOTS = {'hook': (4.42, '', s_hook), 'bare': (3.5, '', s_bare), 'lines': (3.59, '', s_lines), 'skin': (4.09, '', s_skin), 'count': (3.67, '', s_count), 'kit': (3.92, '', s_kit), 'sign': (3.09, '', s_sign), 'cup': (3.25, '', s_cup), 'end': (4.42, '', s_end)}

if __name__ == '__main__': main('shop', SHOTS, lambda k: Shop())
