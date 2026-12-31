"""«سور وبوابة»: the house of villa.py gets its fence, from the trench to the gate's first evening. Usage: see games.py"""
from villa import *
import villa as V

FY, G0, HL, HT = -6.25, -.10, .92, 1.98        # the fence line, street level, top of the low wall, top of the louvres
PX = (-7.0, -4.15, -.05, 2.35, 4.70, 7.0); PW = .19; GA, GB = -3.96, -.24     # piers; the gate's opening
BAYS = ((-7.0, -4.15), (-.05, 2.35), (2.35, 4.70), (4.70, 7.0))
KEEP = dict(pit=0, gf=1, s0=7, s1=7, rows=1, plas=1, paint=1, clad=1, alu=1, garden=1)


class Fence(Villa):
    def __init__(self):
        super().__init__(); self.k = {}; r = random.Random(11)
        bpy.data.objects.remove(bpy.data.objects['far']); q = boxmap('farm', 'brown_mud_dry', 5, 1.25, .7)
        mesh('far2', [(-60, -60, G0), (60, -60, G0), (60, 60, G0), (-60, 60, G0), (-8.3, -8.0, G0), (8.3, -8.0, G0), (8.3, 8.7, G0), (-8.3, 8.7, G0)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], self.soilm)
        for s in (-1, 1): a, b = sorted((s * 6.9, s * 8.35)); mesh('sidel', [(a, -5.15, G0 - .001), (b, -5.15, G0 - .001), (b, 8.75, G0 - .001), (a, 8.75, G0 - .001)], [(0, 1, 2, 3)], self.soilm)
        o, x, y = self.st_ = field('strip', (460, 120), -8.35, 8.35, -8.05, -5.12, self.soilm); e = np.clip(np.minimum(np.minimum(x + 8.35, 8.35 - x), np.minimum(y + 8.05, -5.12 - y)) / .3, 0, 1)
        self.sflat = G0 + (rough_(x, y, .7, 3) * .03 + rough_(x, y, 5, 8) * .014) * e; self.sd = np.maximum(np.abs(y - FY), np.maximum(np.abs(x) - 7.3, 0)) + rough_(x, y, 2.4, 6) * .05; self.sr = rough_(x, y, 1.3, 4); self.sn2 = rough_(x, y, 4, 9) * .03
        self.spoil = .42 * np.exp(-((y - FY + 1.05 + self.sr * .12) / .28) ** 2) * (np.abs(x) < 7.4) * (1 + self.sr * .4)
        self.under(); self.piers(); self.wallwork(); self.coats_(); self.dress_(); self.louvres(); self.gate(); self.lights_()

    def under(self):
        c = self.conc; W2 = .28; self.leanf = slab('ln2', (-7.4, FY - W2 - .06, -.76), (7.4, FY + W2 + .06, -.70), c, .01); m = self.fm2 = []
        for a in (-.2, -.07, .07, .2): m.append((sweep('fb2', [(-7.3, FY + a, -.63), (7.3, FY + a, -.63)], .008, self.steel, True, 8), .3 + abs(a)))
        t = sweep('ft2', arc([(0, -.22, .14), (0, -.22, 0), (0, .22, 0), (0, .22, .14)], .03), .006, self.steel, sides=8); t.location = (0, 0, -50)
        for i in range(73): m.append((copy(t, (-7.2 + i * .2, FY, -.645)), i / 73))
        g = field('fw2', (420, 30), -7.35, 7.35, FY - W2, FY + W2, self.wetc); self.fw2 = (*g, rough_(g[1], g[2], 8, 2, 5)); self.strip2 = slab('st2', (-7.35, FY - W2, -.70), (7.35, FY + W2, -.42), c, .01)

    def piers(self):
        bars, hoops = self.cage(2.62); self.pc, self.ps, self.pb = [], [], []; cp = self.ply
        for i, x in enumerate(PX):
            self.pc += [(copy(o, (x + a, FY + b, -.66 + z)), (i + z / 2.62) / 6) for o, (a, b, z) in bars + hoops]; self.pb.append(slab('pb', (x - .16, FY - .16, -.45), (x + .16, FY + .16, HT - .03), self.conc, .006)); g = empty('sh2')
            for s in (-1, 1): p, q = sorted((s * .16, s * .178)); slab('a', (x - .178, FY + p, -.40), (x + .178, FY + q, HT), cp, .001, g); slab('a', (x + p, FY - .16, -.40), (x + q, FY + .16, HT), cp, .001, g)
            for z in (0, .5, 1.0, 1.5, 1.9):
                for s in (-1, 1): slab('y', (x - .30, FY + s * .205 - .027, z), (x + .30, FY + s * .205 + .027, z + .08), self.timber, .003, g); slab('y', (x + s * .205 - .027, FY - .30, z + .08), (x + s * .205 + .027, FY + .30, z + .16), self.timber, .003, g)
            for s in (-1, 1): sweep('br', [(x + s * .2, FY - .2, 1.4), (x + s * .75, FY - .95, G0)], .022, self.galv, sides=10, parent=g)
            self.ps.append(g)

    def wallwork(self):
        self.br = []
        for i, (a, b) in enumerate(BAYS): self.br.append(self.wall('x', a + .16, b - .16, FY, -.42, HL, (), 20 + i))
        rb = boxmap('sbrick', 'red_brick_03', 1.35, 1.9, 1.0); self.sb = [slab('sb', (s * 7 - .06, FY + .1, -.3), (s * 7 + .06, 8.4, HL), rb, 0) for s in (-1, 1)]

    def coats_(self):
        pa = bumpy(speckled('fpaint', '#f1ece2', '#ede7db', '#f5f1e8', 2, .8, 0, .5, .002), 240, .35, .0009); self.co = {}
        for n, m, d in (('plas', self.plas, .016), ('paint', pa, .0175)):
            q, k = coating('f' + n, 0, -7.4, 7.4, m, None, 3., wet=4 if n == 'paint' else None); self.k[n] = k
            self.co[n] = [slab(n, (a + .1, FY - .06 - d, G0 - .05), (b - .1, FY + .06 + d, HL + d), q, .003) for a, b in BAYS] + [slab(n, (x - .16 - d, FY - .16 - d, G0 - .05), (x + .16 + d, FY + .16 + d, HT - .03 + d), q, .003) for x in PX] + [slab(n, (s * 7 - .06 - d, FY + .1, G0 - .05), (s * 7 + .06 + d, 8.4, HL + d), q, .003) for s in (-1, 1)]

    def dress_(self):
        """Dark stone on the piers, copings, the pavement outside, planting."""
        r = random.Random(4); st = own(bumpy(speckled('fbas', '#4a4743', '#3b3936', '#5a5650', 6, .8, .04, .8, .003), 26, 1, .008), 31); cp = boxmap('fcop', 'marble_01', 1.4, 1.1, .5, rough=.35); self.stn, self.caps, self.out = [], [], []; w = .178
        for x in PX:
            z = G0
            while z < HT - .04:
                h = min(HT - .035 - z, r.choice((.10, .14, .18)))
                if HT - .035 - z - h < .05: h = HT - .035 - z
                q = r.uniform(-.07, .07)
                for s in (-1, 1): p, t = sorted((s * w, s * (w + .022 + r.gauss(0, .002)))); self.stn += [(slab('fs', (x - w - .02, FY + p, z + .002), (x + q - .0015, FY + t, z + h - .002), st, .003), (0, s * .5, .1)), (slab('fs', (x + q + .0015, FY + p, z + .002), (x + w + .02, FY + t, z + h - .002), st, .003), (0, s * .5, .1)), (slab('fs', (x + p, FY - w, z + .002), (x + t, FY + w, z + h - .002), st, .003), (s * .5, 0, .1))]
                z += h
            self.caps.append((slab('cp', (x - .25, FY - .25, HT), (x + .25, FY + .25, HT + .05), cp, .008), (0, 0, .5)))
        for a, b in BAYS: self.caps.append((slab('cl', (a + .2, FY - .12, HL + .018), (b - .2, FY + .12, HL + .055), cp, .006), (0, 0, .5)))
        self.caps += [(slab('cs', (s * 7 - .12, FY + .2, HL + .018), (s * 7 + .12, 8.4, HL + .055), cp, .006), (0, 0, .5)) for s in (-1, 1)]
        m = pbr('pav3', 'concrete_pavement', 2.4, value=1.3, sat=.5); s = .6; ds = pbr('pav4', 'concrete_pavement', 1.6, value=.72, sat=.4)
        for i in range(-12, 12):
            for j in range(3): self.out.append((slab('pv', (i * s + .003, -8.0 + j * s + .003, G0 - .05), ((i + 1) * s - .003, -8.0 + (j + 1) * s - .003, .02 + r.gauss(0, .0008)), ds if GA - .1 < (i + .5) * s < GB + .1 else m, .004), (0, 0, .35)))
        for i in range(6): self.out.append((slab('pv', (GA + i * .62 + .002, -6.2 + .003, G0 - .05), (GA + (i + 1) * .62 - .002, -5.755, .028), ds, .004), (0, 0, .35)))
        self.out.append((slab('kb', (-7.2, -8.16, G0 - .1), (7.2, -8.005, .06), self.white, .01), (0, 0, .3)))
        for i in range(15):
            x = -6.6 + i * .95
            if GA - .5 < x < GB + .5: continue
            t = plant(i * 1.7); big(t, r.choice((.5, .62, .7))); t.location = (x, FY + .42, G0 + .02); self.out.append((t, (0, 0, -.6)))

    def louvres(self):
        al = mat('falu', '#1b1c1e', .42, .6); self.lo = []
        for a, b in BAYS + ((-99, -7.0), (-99, 7.0)):
            side = a == -99; n = 9
            for k in range(n):
                z = HL + .13 + k * .098
                self.lo.append((slab('lv', (a + .17, FY - .018, z), (b - .17, FY + .018, z + .062), al, .003), (0, -.6, .1)) if not side else (slab('lv', (b - .018, FY + .17, z), (b + .018, 8.4, z + .062), al, .003), (0, 0, .5)))
            for t in ((a + .175, b - .175, (a + b) / 2) if not side else ()): self.lo.append((slab('lp', (t - .02, FY + .018, HL + .05), (t + .02, FY + .058, HT - .06), al, .002), (0, 0, .5)))
            for t in ((-4, -1.5, 1, 3.5, 6, 8.3) if side else ()): self.lo.append((slab('lp', (b - .02, t - .02, HL + .05), (b + .02, t + .02, HT - .06), al, .002), (0, 0, .5)))

    def gate(self):
        g = self.gt = empty('gate'); al = mat('galu', '#17181a', .38, .6); wd = pbr('slat', 'walnut_veneer', 1.2, value=1.5, sat=1.1, rough=.55); y0, y1 = -6.00, -5.95; a, b, t = GA - .16, GB + .16, .07; self.gp = []
        def add(o, d): o.parent = g; self.gp.append((o, d))
        for lo, hi in (((a, y0, .06), (b, y1, .06 + t)), ((a, y0, 1.90), (b, y1, 1.90 + t)), ((a, y0, .06), (a + t, y1, 1.97)), ((b - t, y0, .06), (b, y1, 1.97)), (((a + b) / 2 - .02, y0 + .01, .13), ((a + b) / 2 + .02, y1, 1.9))): add(slab('gf', lo, hi, al, .004), (0, -.3, 1.2))
        n = 34; w = (b - a - 2 * t) / n
        for i in range(n): add(slab('gs', (a + t + i * w + .009, y0 - .012, .12), (a + t + (i + 1) * w - .009, y0 + .012, 1.91), wd, .003), (0, -.9, .2))
        for x in (a + .35, b - .35): q = lathe('wh', [(.001, 0), (.045, 0), (.045, .03), (.001, .03)], self.galv, None, 28); q.rotation_euler.x = math.pi / 2; q.location = (x, -5.955, .055); add(q, (0, 0, .4))
        add(slab('gh', (a + .12, y0 - .05, .85), (a + .15, y0 - .02, 1.45), al, .004), (0, -.4, 0))
        self.rail = [slab('rl', (GA - .2, -5.985, .02), (3.75, -5.965, .038), self.galv, .003), slab('rb', (GB + .1, -6.03, G0 - .1), (3.8, -5.92, .021), self.conc, .004), slab('mo', (GB + .32, -5.90, .02), (GB + .62, -5.68, .36), mat('motor', '#d8d9da', .5), .02)]
        self.ic = [slab('ic', (-.05 - .055, FY - .222, 1.18), (-.05 + .055, FY - .198, 1.42), al, .006), slab('ic2', (-.05 - .035, FY - .225, 1.30), (-.05 + .035, FY - .221, 1.38), mat('icg', '#0b1a2a', .1), 0)]

    def lights_(self):
        em = mat('emf', '#ffd9a0', .5); b = em.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .62, .28, 1); self.fk = b.inputs['Emission Strength']; self.fx2, self.fl2 = [], []
        for x in PX:
            self.fx2.append(slab('wl', (x - .045, FY - .29, 1.50), (x + .045, FY - .198, 1.70), self.black, .005))
            for s in (-1, 1): z = 1.60 + s * .101; self.fx2.append(slab('we', (x - .03, FY - .275, z - .001), (x + .03, FY - .215, z + .001), em, 0)); q = self.lamp((x, FY - .25, z + s * .01), (x, FY - .235, z + s * 2), 0, .05); q.data.spread = math.radians(85); self.fl2.append((q, 9 if s < 0 else 4))
        for a, b in BAYS: self.fx2.append(slab('ls', (a + .22, FY - .118, HL + .008), (b - .22, FY - .100, HL + .017), em, 0)); q = self.lamp(((a + b) / 2, FY - .108, HL + .004), ((a + b) / 2, FY - .09, 0), 0, 1); q.data.shape = 'RECTANGLE'; q.data.size, q.data.size_y = b - a - .5, .02; self.fl2.append((q, 14))
        for x in (-3.2, -1.0): q = self.lamp((x, -5.2, 2.6), (x, -4.4, 0), 0, .5); self.fl2.append((q, 9))

    def go(self, dig=0, steel=0, pour=0, back=0, cage=0, shut=0, core=0, rows=0, plas=0, paint=0, stone=0, cap=0, lou=0, gate=0, out=0, open_=0, led=0, night=0):
        self.state(**KEEP, night=night, led=led, room=led); show(self.stones and [o for o, _ in self.stones], False); show(tree(self.stuff), False)
        o, x, y = self.st_; h = self.sflat - .68 * dig * smooth(1 - (self.sd - .36) / .16) + self.sn2 * dig * (self.sd < .4)
        if back > 0: h = np.maximum(h, np.minimum(-.8 + .72 * back + self.sn2, self.sflat))
        lift(o, x, y, h + self.spoil * dig * (1 - back)); below = back < 1 and dig > 0
        show([self.leanf], dig >= 1 and below); [setattr(q, 'hide_render', not (steel > k and below and pour < 1)) for q, k in self.fm2]; g, x, y, a = self.fw2; g.hide_render = not 0 < pour < 1; show([self.strip2], pour >= 1 and below)
        if 0 < pour < 1: t = (x + 7.35) / 14.7 + a * .02; lift(g, x, y, -.705 + .285 * smooth((pour * 1.15 - .05 - t) / .08) + a * .012)
        [setattr(q, 'hide_render', not (cage > k and core <= 0)) for q, k in self.pc]
        for i, q in enumerate(self.ps): t = min(1, max(0, (shut * 6 - i) if core <= 0 else 1 - (core * 7 - i))); show(tree(q), t > 0 and shut > 0); q.location = (0, -.9 * (1 - ease(t)), 0)
        show(self.pb, core > 0)
        for i, w in enumerate(self.br):
            t = rows * len(w) * 1.25 - i * .08 * len(w)
            for j, (z, obs) in enumerate(w): n = len(obs); [setattr(q, 'hide_render', not t - j > k / n) for k, q in enumerate(obs)]
        show(self.sb, rows > .3); [setattr(q, 'default_value', v) for q, v in ((self.k['plas'], plas), (self.k['paint'], paint))]; show(self.co['plas'], 0 < plas and paint < 1); show(self.co['paint'], paint > 0)
        self.fly(self.stn, stone, .15); self.fly(self.caps, cap, .3); self.fly(self.out, out, .3); self.fly(self.lo, lou, .25); self.fly(self.gp, gate, .3); show(self.rail, gate > 0 or out >= 1); show(self.ic, gate >= 1); self.gt.location.x = 3.66 * open_
        show(self.fx2, lou >= 1 or gate > 0); self.fk.default_value = 14 * led
        for q, e in self.fl2: q.data.energy = 1.3 * e * led

    def shoot(self, u, n, c0, c1, a0, a1, lens, focus=None, f=9): k = inout(u / n); self.look(mixv(c0, c1, k) + self.hand(u, .008), mixv(a0, a1, k), lens, focus or a1, f)


STEPS = [('dig', .8), ('steel', .4), ('pour', .5), ('back', .4), ('cage', .5), ('shut', .4), ('core', .5), ('rows', .9), ('plas', .6), ('paint', .5), ('stone', .5), ('cap', .3), ('lou', .6), ('out', .3), ('gate', .7)]
def upto(name): i = [a for a, _ in STEPS].index(name); return {a: 1 for a, _ in STEPS[:i + 1]}
DONE_ = upto('gate')


def s_hook(s, u, n):
    p = u / n * 9.6; k, t = {}, 0
    for a, d in STEPS: k[a] = min(1, max(0, (p - t) / d)); t += d
    q = inout((p - 8.1) / .8); s.go(**k, open_=inout((p - 8.3) / 1.2), led=q, night=q); s.shoot(u, n, (-5.4, -13.2, 2.5), (-4.8, -12.7, 2.3), (-1.3, -4, 2.35), (-1.3, -4, 2.45), 24)

def s_dig(s, u, n):
    a = 1.5; s.go(dig=inout(u / a)) if u < a else s.go(dig=1, steel=min(1, (u - a) / .9)) if u < a + .95 else s.go(dig=1, steel=1, pour=min(.99, (u - a - .95) / (n - a - 1.0)))
    s.shoot(u, n, (-7.0, -8.1, 1.75), (-6.6, -7.55, 1.45), (-3.6, -5.6, -.2), (-4.1, -5.9, -.45), 23, (-5.2, FY, -.5), 8)

def s_piers(s, u, n): v = u / (n - .3); s.go(**upto('back'), cage=min(1, .06 + v / .38), shut=min(1, max(0, (v - .38) / .26)), core=min(1, max(0, (v - .68) / .30))); s.shoot(u, n, (-6.4, -9.4, 1.2), (-5.6, -10.6, 1.5), (-2.6, -6, 1.35), (-1.6, -6, 1.6), 23)
def s_rows(s, u, n): s.go(**upto('core'), rows=min(1, .06 + u / (n - .4))); s.shoot(u, n, (4.7, -8.1, 1.0), (5.0, -9.2, 1.3), (1.6, -6, .75), (1.0, -5.6, 1.15), 23, (2.9, FY, .5), 7)
def s_plas(s, u, n): v = u / (n - .3); s.go(**upto('rows'), plas=min(1, .1 + v / .32), paint=min(1, max(0, (v - .36) / .26)), stone=min(1, max(0, (v - .5) / .36)), cap=min(1, max(0, (v - .78) / .22))); s.shoot(u, n, (-6.5, -9.2, 1.35), (-5.4, -9.6, 1.4), (-3.4, -6, 1.15), (-2.4, -6, 1.35), 23)
def s_lou(s, u, n): s.go(**upto('cap'), lou=min(1, .05 + u / (n - .5)), out=min(1, max(0, (u - 1.2) / (n - 1.8)))); s.shoot(u, n, (4.6, -8.4, 1.4), (5.0, -9.2, 1.5), (1.9, -6, 1.3), (1.3, -5.8, 1.45), 24, (2.9, FY, 1.3), 7)
def s_gate(s, u, n): s.go(**upto('out'), gate=min(1, .03 + u / (n * .62)), open_=.62 * inout((u - n * .68) / (n * .32))); s.shoot(u, n, (-4.6, -10.6, 1.45), (-3.6, -11.2, 1.5), (-1.9, -6, 1.15), (-1.7, -5.5, 1.35), 24, (-2, FY, 1.1), 8)
def s_end(s, u, n): q = inout((u - .1) / 1.4); l = inout((u - .8) / .7); s.go(**DONE_, open_=1 - .94 * inout((u - 1.2) / (n - 2.0)), led=l, night=q); s.shoot(u, n, (-3.3, -11.0, 1.5), (-4.8, -13.0, 2.3), (-1.6, -5, 2.0), (-1.3, -4, 2.4), 24)


SHOTS = {'hook': (4, '', s_hook), 'dig': (5, '', s_dig), 'piers': (5.42, '', s_piers), 'rows': (3.42, '', s_rows), 'plas': (4.09, '', s_plas), 'lou': (3.75, '', s_lou), 'gate': (4.42, '', s_gate), 'end': (5.21, '', s_end)}

if __name__ == '__main__': main('fence', SHOTS, lambda k: Fence())
