"""«رحلة الكهربا»: press a switch, the wall turns to glass, and the light is followed from the meter to the bulb. Usage: see games.py
Only two wires run all the way, on purpose: the earth wire is the step the film asks for."""
from interior import *

W, Y0, Y1, H = 1.75, -2.5, 1.9, 2.85
PX, PZ, SX, SZ, LX, LY = -1.15, 1.62, .95, 1.18, .0, .55      # panel, switch, lamp
M = Vector((-9, 0, 9)); B2 = Vector((9, 0, 9)); SW = Vector((9, 0, 14))      # small sets away from the room: meter, wire, switch


def glow(name, col, k=0):
    m = mat(name, col, .35); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = srgb(col); b.inputs['Emission Strength'].default_value = k; return m, b.inputs['Emission Strength']


TILT = -1.02; UP = Vector((math.cos(TILT), 0, -math.sin(TILT)))      # the big wire runs up the frame
class Trip(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, None, (), paint=('#d9cbb4', '#d0c1a8', '#e2d6c2'), rubble=0)

    def build(self):
        self.red, self.blu, self.cop = mat('wr', '#c4201c', .35), mat('wb', '#1f57b5', .35), mat('cop', '#d98a55', .25, 1); self.wh = mat('wht', '#f3f1ec', .3, coat=.3); self.gm, self.gk = glow('spark', '#ffc257', 40); self.path_(); self.panel_(); self.switch_(); self.lamp_(); self.lid(H - .13, ((-1.1, 1.0), (1.1, 1.0)), 5); self.tiles(pbr('oakf', 'oak_veneer_01', 1.0, value=.95, rough=.4, coat=.15), .9); self.room_(); self.meter_(); self.wire_(); self.inner_()

    def path_(self):
        """The conduit: panel, up, across the wall under the ceiling, down to the switch; and from there to the lamp."""
        o = bumpy(mat('cond', '#d9701c', .45), 40, .1); y = Y1 - .005; z = 2.52; self.way = [Vector(p) for p in ((PX, y, PZ + .2), (PX, y, z), (SX, y, z), (SX, y, SZ + .05))]; self.back_ = [Vector(p) for p in ((SX + .05, y, SZ + .05), (SX + .05, y, z + .08), (LX, y, z + .08), (LX, y, H - .02), (LX, LY, H - .02))]
        self.cd = [sweep('cd', arc(q, .05), .015, o, sides=14) for q in (self.way, self.back_)]; self.sp = [sweep('sp', [(-.05, 0, 0), (.05, 0, 0)], .021, self.gm, sides=14) for _ in range(9)]; self.spl = [light('spl', 'POINT', (0, 0, 0), (0, -1, 0), 0, .03, '#ffb347') for _ in range(3)]

    def at(self, P, t):
        L = [(b - a).length for a, b in zip(P, P[1:])]; d = max(0, min(.9999, t)) * sum(L)
        for a, b, l in zip(P, P[1:], L):
            if d <= l: return a.lerp(b, d / l), (b - a).normalized()
            d -= l
        return P[-1], (P[-1] - P[-2]).normalized()

    def panel_(self):
        """A flush board: a main breaker, a row of six, the cover off its hinges."""
        g = self.pn = empty('pn', None, (PX, Y1 - .045, PZ)); g_ = mat('pbox', '#dcdad4', .45); dk = mat('pin', '#8b8f92', .5)
        slab('b', (-.204, .016, -.159), (.204, .021, .159), dk, 0, g); [slab('bf', lo, hi, g_, .004, g) for lo, hi in (((-.23, -.02, .16), (.23, .03, .185)), ((-.23, -.02, -.185), (.23, .03, -.16)), ((-.23, -.02, -.16), (-.205, .03, .16)), ((.205, -.02, -.16), (.23, .03, .16)))]
        slab('rail', (-.20, .012, -.018), (.20, .02, .018), self.galv, .001, g); self.brk_ = []
        for i, x in enumerate((-.165, -.105, -.063, -.021, .021, .063, .105)):
            w = .034 if i == 0 else .019; slab('br', (x - w, -.012, -.045), (x + w, .014, .045), self.wh, .003, g); slab('bw', (x - w + .003, -.022, -.018), (x + w - .003, -.010, .022), self.wh, .003, g); h = empty('h', g, (x, -.022, .002)); slab('hd', (-w * .55, -.016, -.006), (w * .55, .002, .008), mat('tog', '#24282c', .35) if i else self.red, .002, h); self.brk_.append(h); slab('ld', (x - .004, -.0125, .030), (x + .004, -.0118, .036), self.gm, 0, g)
            for m, dx, s in ((self.red, 0, 1),) if i else ((self.red, -.012, 1), (self.blu, .012, 1)): sweep('pw', arc([(x + dx, .002, .043), (x + dx, -.004, .085), (x + dx * 1.3, .004, .125), (.0 + dx, .008, .165)], .02), .0032, m, sides=10, parent=g)
        slab('nb', (-.17, .0, -.115), (.17, .012, -.095), mat('brass', '#c9a24a', .3, 1), .001, g)
        for i in range(6): x = -.095 + i * .042; sweep('pn', arc([(x, .002, -.044), (x, -.006, -.07), (x + .008, .002, -.10)], .012), .0032, self.blu, sides=10, parent=g); lathe('sc', [(.001, 0), (.006, 0), (.006, .003), (.001, .003)], self.galv, g, 14).rotation_euler.x = math.pi / 2; g.children[-1].location = (x + .008, 0, -.105)
        d = self.dor = empty('dor', g, (-.23, -.022, 0)); slab('d', (0, -.012, -.185), (.46, 0, .185), g_, .005, d); slab('dg', (.05, -.014, -.06), (.41, -.012, .06), mat('smoke', '#3a4146', .12, coat=1), .003, d)

    def switch_(self):
        g = self.swt = empty('swt', None, (SX + .02, Y1 - .026, SZ)); slab('p', (-.06, -.008, -.045), (.06, 0, .045), self.wh, .005, g); k = self.key = empty('key', g, (0, -.009, 0)); slab('k', (-.032, -.006, -.030), (.032, .002, .030), self.wh, .003, k); slab('kd', (-.004, -.0066, .016), (.004, -.0058, .020), self.gm, 0, k)
        s = mat('skin', '#b9825f', .55); f = self.fin = empty('fin'); sweep('f', [(0, 0, 0), (.0, -.028, -.006), (.004, -.055, -.018), (.008, -.10, -.03)], .0088, s, sides=18, parent=f); ball('ft', .0088, (0, 0, 0), s, f, (1, 1, 1), 18); slab('nail', (-.0055, -.010, .0062), (.0055, .004, .0092), mat('nail', '#e2b59a', .25, coat=.4), .002, f); sweep('wri', [(.026, -.13, -.044), (.045, -.24, -.10)], .026, s, sides=22, parent=f); sweep('cuff', [(.042, -.215, -.088), (.085, -.50, -.24)], .037, pbr('shirt', 'poly_wool_herringbone', .12, '#a9bccb', value=1.5), sides=26, parent=f)
        for i in (1, 2, 3): sweep('fk', [(.018 * i, -.052, -.030), (.018 * i + .003, -.082, -.034), (.02 * i, -.12, -.04)], .0092, s, sides=16, parent=f); ball('fb', .0095, (.018 * i, -.052, -.030), s, f, (1, 1, 1), 16)
        ball('palm', .034, (.034, -.125, -.042), s, f, (1.1, 1.2, .62), 24)

    def lamp_(self):
        g = self.lp = empty('lp', None, (LX, LY, 0)); z = 2.02; sweep('c', [(0, 0, H), (0, 0, z + .12)], .0035, self.black, sides=10, parent=g); lathe('r', [(.001, H - .13), (.05, H - .13), (.05, H - .155), (.001, H - .16)], self.black, g, 30); self.bulb_(g, z, 1.0)
        for o in tree(g): o.visible_shadow = False
        self.bl = light('bl', 'POINT', (LX, LY, z - .02), (LX, LY, 0), 0, .06, '#ffbe78')

    def bulb_(self, g, z, s):
        br = mat('brass', '#c9a24a', .3, 1); lathe('so', [(r * s, z + h * s) for r, h in ((.001, .125), (.014, .125), (.018, .11), (.018, .055), (.001, .055))], br, g, 32); gl = pane(); lathe('gl', [(r * s, z + h * s) for r, h in ((.0145, .056), (.017, .04), (.035, .012), (.044, -.018), (.040, -.045), (.024, -.066), (.001, -.073))], gl, g, 48); m, self.fk = glow('fila', '#ffb45c', 0)
        for a in range(4): c, n = math.cos(a * math.pi / 2 + .5), math.sin(a * math.pi / 2 + .5); sweep('fl', [(c * .008 * s, n * .008 * s, z + .030 * s), (c * .016 * s, n * .016 * s, z - .032 * s)], .0017 * s, m, sides=8, parent=g)
        sweep('st', [(0, 0, z + .056 * s), (0, 0, z + .025 * s)], .0045 * s, mat('stem', '#dfe6e6', .1), sides=12, parent=g)

    def room_(self):
        """A reading corner: what the light is for."""
        a = lambda o, d=.9: self.add('furn', o, (0, 0, d)); cr = pbr('cream', 'poly_wool_herringbone', .4, '#fff1dd', value=1.7); wd = pbr('wal', 'walnut_veneer', .9, value=1.15, rough=.45); br = mat('brass', '#c9a24a', .3, 1)
        a(asset('mid_century_lounge_chair', (.25, 1.1, F), -.35, 1)); a(R.cushion((2.3, 1.7, .018), (0, .5, F + .009), pbr('rug', 'poly_wool_herringbone', 1.0, '#c98a5e', value=1.4), None, 0, .008), .3); g = empty('tb', None, (-.45, 1.05, F)); lathe('tt', [(.001, .46), (.22, .46), (.225, .475), (.22, .49), (.001, .49)], wd, g, 50); [sweep('tl', [(.15 * math.cos(q), .15 * math.sin(q), .46), (.19 * math.cos(q), .19 * math.sin(q), 0)], .011, wd, sides=12, parent=g) for q in (.4, 2.5, 4.6)]
        for i, c in enumerate(('#7c2f2a', '#24495a', '#c9a45c')): slab('bk', (-.10 + .01 * i, -.075, .491 + .026 * i), (.09 - .005 * i, .065, .515 + .026 * i), mat('bk' + str(i), c, .6), .003, g)
        a(g); t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.2); t.location = (-1.30, 1.25, F + .30); q = empty('pt'); lathe('pot', [(.001, 0), (.12, 0), (.14, .02), (.165, .33), (.15, .33), (.135, .29), (.001, .29)], mat('potw', '#e9e6e0', .5), q, 48).location = (-1.30, 1.25, F); t.parent = q; a(q); g = empty('fr'); y = Y1 - .03
        slab('pf', (-.36, y - .025, 1.30), (.24, y, 2.10), self.black, .004, g); slab('pp', (-.33, y - .027, 1.33), (.21, y - .024, 2.07), mat('pap', '#f1e8d8', .8), 0, g); [slab('ps', (-.24 + .11 * i, y - .029, 1.44 + .06 * i), (-.15 + .11 * i, y - .026, 1.70 + .09 * i), mat('ps' + str(i), c, .8), .001, g) for i, c in enumerate(('#c2593a', '#2c4a66', '#d3a54c'))]; a(g, .3)

    def meter_(self):
        """The meter in its box on the stair wall: a disc that turns, digits that climb."""
        p = M; w = bumpy(speckled('mw', '#b9ad99', '#ab9f8b', '#c6bba8', 6, .85, 0, .6, .002), 60, .5, .002); slab('mw', p + Vector((-2.5, .02, -3)), p + Vector((2.5, .2, 3)), w, 0); g = self.mt = empty('mt', None, p); bx = mat('mbx', '#c9ccca', .4); [slab('mb', lo, hi, bx, .004, g) for lo, hi in (((-.20, -.09, -.245), (-.185, .012, .245)), ((.185, -.09, -.245), (.20, .012, .245)), ((-.20, -.09, .245), (.20, .02, .26)), ((-.20, -.09, -.26), (.20, .02, -.245)), ((-.20, .012, -.245), (.20, .02, .245)))]
        slab('mc', (-.115, -.055, -.10), (.115, .012, .17), mat('mbk', '#e9e8e2', .35), .012, g); slab('mg', (-.095, -.060, .045), (.095, -.054, .150), self.black, .006, g); self.dg = []
        for i in range(6):
            x = -.070 + i * .028; slab('dw', (x - .011, -.0625, .098), (x + .011, -.060, .136), self.wh if i < 5 else self.red, .001, g); bpy.ops.object.text_add(); t = bpy.context.object; t.data.size = .036; t.data.align_x = 'CENTER'; t.data.align_y = 'CENTER'; t.rotation_euler.x = math.pi / 2; t.location = (x, -.0632, .117); t.parent = g; t.data.materials.append(self.black if i < 5 else self.wh); self.dg.append(t)
        slab('sl', (-.075, -.0615, .058), (.075, -.0600, .078), mat('dkk', '#050505', .3), .001, g); d = self.disc = lathe('di', [(.001, 0), (.062, 0), (.062, .0035), (.001, .0035)], self.galv, g, 60); d.location = (0, -.010, .066); slab('dm', (.045, -.006, .0002), (.0632, .006, .0037), self.red, 0, d); slab('ter', (-.10, -.05, -.155), (.10, .012, -.105), self.black, .005, g); self.mw = []
        for m, x in ((self.red, -.05), (self.blu, .05)):
            for s in (-1, 1): P = arc([(x + s * .022, -.02, -.15), (x + s * .022, -.025, -.20), (x + s * .03, -.02, -.24), (x + s * .03, -.02, -.60)], .02); sweep('mwr', P, .0065, m, sides=14, parent=g)
            self.mw.append([Vector(q) + p for q in ((x + .022, -.02, -.15), (x + .022, -.025, -.20), (x + .03, -.02, -.24), (x + .03, -.02, -.60))])
        light('ml', 'AREA', p + Vector((-.7, -1.4, .9)), p, 26, .8, '#fff0dd'); light('mr', 'AREA', p + Vector((.9, -.8, .1)), p, 9, .5, '#ffc98a')

    def wire_(self):
        """Inside the conduit: two insulated wires, their ends stripped to seven strands."""
        o = bumpy(mat('cond', '#d9701c', .45), 40, .1); p = B2; g = empty('wi', None, p); n = 48; r, R_ = .115, .135; v, f = [], []
        for i in range(n * 5 // 8 + 1): a = 3.8 + i / n * 2 * math.pi; v += [(x, q * math.cos(a), q * math.sin(a)) for x in (-1.1, .10) for q in (r, R_)]
        # a half pipe opened towards the camera
        k = len(v) // 4
        for i in range(k - 1): a, b = 4 * i, 4 * i + 4; f += [(a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1), (a + 2, b + 2, b + 3, a + 3), (a, a + 1, b + 1, b)]
        f += [(0, 2, 3, 1), (4 * k - 4, 4 * k - 3, 4 * k - 1, 4 * k - 2)]; mesh('hp', v, f, o, g); self.sr = []
        for m, y, z in ((self.red, .02, .045), (self.blu, -.005, -.045)):
            pts = arc([(-1.1, y, z), (-.5, y + .012, z - .008), (.0, y, z + .006), (.30, y - .01, z)], .2); sweep('iw', pts, .040, m, sides=36, parent=g)
            for j in range(7):
                a = j * math.pi / 3; q = 0 if j == 6 else .0195; P = [(.29 + t * .30, y - .01 + q * math.cos(a + t * 1.6), z + q * math.sin(a + t * 1.6)) for t in np.linspace(0, 1, 14)]; sweep('sd', P, .0095, self.cop, sides=14, parent=g)
        self.es = [ball('e', .0062, (0, 0, -40), self.gm, None, (2.2, 1, 1), 12) for _ in range(46)]; [setattr(e, 'parent', g) for e in self.es]; g.rotation_euler.y = TILT; slab('wbk', p + Vector((-4, .20, -2.4)), p + Vector((4, .25, 2.4)), pbr('brbig', 'red_brick_03', 3.2, value=1.5, sat=1.1), 0); light('wl', 'AREA', p + Vector((-.3, -1.0, .9)), p, 15, .7, '#fff2e0'); light('wr_', 'AREA', p + Vector((1.0, -.2, -.3)), p + Vector((.3, 0, 0)), 9, .4, '#ffb870')

    def inner_(self):
        """The switch from behind its plate: a rocker that tips a copper blade on to its contact."""
        p = SW; g = empty('in', None, p); dk = mat('bak', '#5b6470', .5); slab('wbk', (-4, .7, -2.2), (4, .75, 2.4), mat('dkb', '#2b3d55', .8), 0, g); slab('hb', (-.30, .06, -.24), (.30, .09, .24), dk, .01, g); [slab('hs', lo, hi, dk, .008, g) for lo, hi in (((-.30, -.05, .21), (.30, .09, .24)), ((-.30, -.05, -.24), (.30, .09, -.21)))]
        r = self.rk = empty('rk', g, (0, -.02, .10)); slab('ro', (-.15, -.05, -.012), (.15, .05, .030), self.wh, .012, r); slab('rs', (-.012, -.02, -.06), (.012, .02, 0), self.wh, .006, r); b = self.bd = empty('bd', g, (-.17, .0, .03)); slab('b', (0, -.018, -.006), (.34, .018, .006), self.cop, .002, b); ball('bc', .022, (.325, 0, -.008), mat('slv', '#dfe2e4', .15, 1), b, (1, 1, .45), 24)
        slab('pv', (-.20, -.022, -.09), (-.15, .022, .036), self.cop, .003, g); slab('ct', (.12, -.022, -.038), (.20, .022, -.010), self.cop, .003, g); ball('cc', .022, (.155, 0, -.006), mat('slv', '#dfe2e4', .15, 1), g, (1, 1, .45), 24); self.iw = []
        for x, z in ((-.175, -.09), (.16, -.038)): P = arc([(x, 0, z), (x, 0, z - .05), (x * 1.35, 0, -.19), (x * 1.35, 0, -.60)], .024, 8); sweep('iw', P, .020, self.red, sides=24, parent=g); self.iw.append([Vector(q) + p for q in P])
        self.skl = light('sk', 'POINT', p + Vector((.155, -.06, .01)), p, 0, .01, '#ffcf8a'); light('il', 'AREA', p + Vector((-.5, -1.1, .8)), p, 24, .6, '#fff2e0'); light('ir', 'AREA', p + Vector((.9, -.7, -.1)), p, 6, .4, '#ffbe88')

    def extra(self, on, night, g):
        u = g.get('u', 0); k = g.get('key', 0); self.key.rotation_euler.x = -.13 + .26 * k; q = g.get('fin', 0); show(tree(self.fin), q > 0); self.fin.location = (SX + .02, Y1 - .052 - .10 * (1 - ease(q)) + .006 * k, SZ - .014)
        gl = g.get('glass', 0); show(self.cd, True); live = g.get('live', 0); w = g.get('way', 0)            # way: 0..1 to the switch, 1..2 on to the lamp
        for i, o in enumerate(self.sp):
            t = w - i * .045 if live < 1 else (u * .55 + i * 2 / 9) % 2; vis = (live > 0) and t > 0 and t < 2 and gl > .15; o.hide_render = not vis
            if vis: a, d = self.at(self.way if t < 1 else self.back_, t % 1); o.location = a + Vector((0, -.004, 0)); o.rotation_euler = d.to_track_quat('X', 'Z').to_euler(); s = 1 if live >= 1 else 1 - i * .09; o.scale = (s, s, s)
            if i % 3 == 0: l = self.spl[i // 3]; l.data.energy = 2.2 if vis else 0; l.location = (o.location.x, o.location.y - .07, o.location.z)
        self.dor.rotation_euler.z = -2.0 * g.get('door', 0); b = g.get('breaker', 7)
        for i, h in enumerate(self.brk_): t = ease(min(1, max(0, (b - i) * 2))); h.rotation_euler.x = .55 - 1.1 * t
        self.bl.data.energy = 95 * on; self.fk.default_value = 26 * on; self.disc.rotation_euler.z = u * 5.5; v = 14207.3 + u * .55
        for i, t in enumerate(self.dg): c = str(int(v * 10)).zfill(6)[i]; t.data.body = c if t.data.body != c else t.data.body
        e = g.get('flow', 0)
        for i, o in enumerate(self.es): t = (u * .42 + i / 23) % 1; s = i % 2; y, z = ((.02, .045), (-.005, -.045))[s]; o.location = Vector(((-1.05 + 1.65 * t) if s == 0 else (.60 - 1.65 * t), y - .040 * math.cos(i * 1.3) - .004, z + .036 * math.sin(i * 1.3))); o.hide_render = e <= 0
        c = g.get('close', 0); self.rk.rotation_euler.y = -.20 + .40 * c; self.rk.location.z = .131 - .036 * c; self.bd.rotation_euler.y = -.16 + .184 * c; self.skl.data.energy = g.get('arc', 0) * 5


BASE = dict(plas=1, paint=1, lid=1, tile=1, furn=1, spot=0, alu=1)
def s_hook(s, u, n):
    k = inout((u - .75) / .12); on = min(1, max(0, (u - .85) / .12)); g = inout((u - 1.5) / 1.1); s.put(**{**BASE, 'paint': 1 - min(1, g * 1.25), 'plas': 1 - min(1, max(0, g * 1.25 - .15)) , 'furn': 1}, u=u, on=on, night=.62, key=k, fin=min(1, .35 + u / .5) if u < 1.35 else max(0, 1 - (u - 1.35) / .35), glass=g, live=1); v = inout((u - .95) / 1.4)
    a, b = Vector((SX - .16, Y1 - .62, SZ + .10)), Vector((.05, -2.15, 1.55)); c, d = Vector((SX + .02, Y1, SZ)), Vector((.0, Y1, 1.55)); s.pan(u, n, a.lerp(b, v), a.lerp(b, v) + Vector((0, .02, 0)), c.lerp(d, v), c.lerp(d, v), 30 - 6 * v, c.lerp(d, v), 5)
def s_meter(s, u, n): s.put(**BASE, u=u, night=.9); s.pan(u, n, M + Vector((-.32, -.72, .22)), M + Vector((-.06, -.62, .10)), M + Vector((0, 0, .02)), M + Vector((0, 0, .03)), 34, M + Vector((0, -.05, .06)), 5)
def s_panel(s, u, n): s.put(plas=1, paint=1, lid=1, tile=1, u=u, on=0, night=.55, door=ease(min(1, u / .8)), breaker=max(0, (u - 1.1) / (n - 1.7) * 7)); c = Vector((PX, Y1, PZ)); s.pan(u, n, c + Vector((.34, -.86, .10)), c + Vector((.05, -.70, .03)), c + Vector((0, 0, .0)), c, 34, c + Vector((0, -.04, 0)), 5)
def s_wire(s, u, n): s.put(**BASE, u=u, flow=1, night=.9); a, b = B2 - UP * .30, B2 + UP * .16; s.pan(u, n, a + Vector((-.22, -.95, .10)), b + Vector((.16, -.86, .06)), a, b, 28, b, 5)
def s_walls(s, u, n): t = u / n; s.put(u=u, night=.5, live=.5, way=.02 + .98 * t, glass=1, plas=0, paint=0); a, _ = s.at(s.way, .10 + .85 * t); s.pan(u, n, (-.8, -.75, 1.9), (.5, -.55, 1.75), (-.65, Y1, 2.1), (.60, Y1, 1.85), 30, a, 4)
def s_switch(s, u, n): c = inout((u - n * .42) / .10); s.put(**BASE, u=u, close=c, arc=math.exp(-max(0, u - n * .42 - .08) * 9) * (c > .9), night=.9); s.pan(u, n, SW + Vector((-.36, -.95, .14)), SW + Vector((.20, -.80, .04)), SW + Vector((0, 0, .02)), SW + Vector((.05, 0, -.03)), 32, SW + Vector((.10, 0, -.06)), 5)
def s_bulb(s, u, n): on = min(1, max(0, (u - 1.15) / .10)) * (1 if not 1.27 < u < 1.33 else .45); s.put(**BASE, u=u, on=on, night=.92); c = Vector((LX, LY, 2.03)); s.pan(u, n, c + Vector((.22, -.42, -.06)), c + Vector((.06, -.52, .0)), c, c, 32, c + Vector((0, -.02, 0)), 5)
def s_end(s, u, n): s.put(**BASE, u=u, on=1, night=.84); s.pan(u, n, (.45, -1.55, 1.25), (.05, -2.25, 1.45), (.05, 1.6, 1.25), (0, 1.7, 1.42), 25)


SHOTS = {'hook': (4.09, '', s_hook), 'meter': (4, '', s_meter), 'panel': (4.75, '', s_panel), 'wire': (4.92, '', s_wire), 'walls': (3.42, '', s_walls), 'switch': (4.75, '', s_switch), 'bulb': (3.09, '', s_bulb), 'end': (4.5, '', s_end)}

if __name__ == '__main__': main('power_trip', SHOTS, lambda k: Trip())
