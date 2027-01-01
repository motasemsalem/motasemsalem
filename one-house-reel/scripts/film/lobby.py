"""«المدخل بيقول أهلاً لكل الناس»: the entrance hall of a building, from brick to its three rings of light. Usage: see games.py
Three steps lead to the lift and nothing else does, on purpose: the ramp is the thing the film asks for."""
from interior import *

W, Y0, Y1, H = 1.95, -2.2, 4.6, 3.5
SY, SR, SG, UP = 1.05, .17, .32, .51               # the first riser, rise, going, the upper level
PY = SY + 2 * SG                                   # where the upper level starts
LX, LZ = .52, UP + 2.15                            # the lift's opening: half width, top


class Lobby(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, (-LX, LX, UP - .02, LZ), (), paint=('#ece4d5', '#e4dac8', '#f3ecdf'), rubble=12)

    def build(self):
        self.br = mat('brass', '#c39a50', .25, 1); self.inox = bumpy(mat('inox', '#c6c9cb', .26, 1), 8, .05, .001); self.wal = pbr('wal', 'walnut_veneer', .8, value=1.35, rough=.42); self.trav = marble('trv', '#d9c7a8', '#a88f68', .22, .9); self.dark = marble('drk', '#24282a', '#b99a66', .12, 1.1); self.lite = marble('flr', '#ece5d8', '#a89d8b', .16, 1.3)
        c = self.conc; [slab('cs', (-W, SY + i * SG, -.02), (W, Y1, SR * (i + 1) - .035), c, .008) for i in range(3)]
        for o in self.junk:
            if o.location.y > SY - .2: o.location.z = (UP if o.location.y > PY else .34) + .02 if o.location.y > SY else .035
        self.floor(); self.stone(); self.flute(); self.lift(); self.boxes(); self.rings(); self.lines(); self.lid(H - .14, ((-1.45, -1.2), (1.45, -1.2), (-1.45, .4), (1.45, .4), (-1.45, 2.4), (1.45, 2.4), (-1.0, 4.1), (1.0, 4.1)), 8); self.stuff(); self.entry(); self.work = self.lamp((.2, -.6, 2.1), (0, 3.2, 1.6), 0, 1.6); self.work.visible_glossy = False

    def lines(self): self.drop_(1, -.7, 1.3); self.drop_(-1, .3, 1.3); self.drop_(1, 2.6, 1.8); self.drop_(0, .85, 1.55); self.drop_(-1, 2.6, 1.8)

    def floor(self):
        y1, self.Y1 = self.Y1, SY + .03; self.tiles(self.lite, .78); self.Y1 = y1; self.inl = []
        for lo, hi in (((-W + .32, Y0, F - .004), (-W + .38, SY - .30, F + .0006)), ((W - .38, Y0, F - .004), (W - .32, SY - .30, F + .0006)), ((-W + .32, SY - .30, F - .004), (W - .32, SY - .24, F + .0006))): self.add('inlay', slab('il', lo, hi, self.dark, 0), (0, 0, .3))
        for i in range(3):
            y = SY + i * SG; z = SR * (i + 1); self.add('steps', slab('rs', (-W + .02, y - .022, z - SR + (F if i == 0 else 0)), (W - .02, y, z - .032), self.dark, .001), (0, -.5, 0))
            if i < 2: n = 2; [self.add('steps', slab('td', (-W + .02 + k * (W - .02) * 2 / n, y - .038, z - .032), (-W + .02 + (k + 1) * (W - .02) * 2 / n - .0012, y + SG, z), self.lite, .004), (0, -.3, .6)) for k in range(n)]
            else:
                s = .78; n = math.ceil(2 * W / s); ny = math.ceil((Y1 - y) / s); [self.add('steps', slab('tp', (max(-W, -W + k * s), y - .038 if j == 0 else y + j * s, z - .032), (min(W, -W + (k + 1) * s) - .001, min(Y1, y + (j + 1) * s) - .001, z), self.lite, .002), (0, -.3, .6)) for j in range(ny) for k in range(n)]
            self.strip((-W + .1, y - .030, z - .040), (W - .1, y - .030, z - .040), (0, y - .3, z - .3), 1.3)

    def stone(self):
        """Left: travertine slabs. Back: dark marble round the lift."""
        n = 6; L = (Y1 - Y0) / n
        for i in range(n):
            for j, (a, b) in enumerate(((0, 1.62), (1.62, H - .15))): self.add('stone', slab('ts', (-W + .02, Y0 + i * L, a), (-W + .044, Y0 + (i + 1) * L - .003, b - .003), self.trav, .0015), (.7, 0, 0))
        y = Y1 - .05
        for lo, hi in (((-W + .044, y, UP), (-LX - .10, Y1 - .02, 1.95)), ((LX + .10, y, UP), (W - .06, Y1 - .02, 1.95)), ((-W + .044, y, 1.953), (-LX - .10, Y1 - .02, H - .15)), ((LX + .10, y, 1.953), (W - .06, Y1 - .02, H - .15)), ((-LX - .097, y, LZ + .10), (LX + .097, Y1 - .02, H - .15))): self.add('stone', slab('ds', lo, hi, self.dark, .0015), (0, -.8, 0))

    def flute(self):
        n = 112; L = (Y1 - Y0) / n; self.add('flute', slab('bk', (W - .034, Y0, 0), (W - .02, Y1, H - .15), self.wal, 0), (-.4, 0, 0)); o = sweep('fl', [(0, 0, 0), (0, 0, H - .15)], L * .46, self.wal, sides=14); o.location = (0, 0, -50)
        for i in range(n): self.add('flute', copy(o, (W - .038, Y0 + L * (i + .5), 0)), (0, 0, 1.4))

    def lift(self):
        a, b, k = Y1 + .125, Y1 + 1.62, mat('shw', '#6f6a63', .95); [slab('sh', lo, hi, k, 0) for lo, hi in (((-.95, b, UP - 1.2), (.95, b + .1, 5)), ((-.95, a, UP - 1.2), (-.80, b, 5)), ((.80, a, UP - 1.2), (.95, b, 5)))]; slab('sh', (-.95, a, UP - 1.3), (.95, b, UP - 1.2), self.conc, 0); slab('sh', (-.95, a, 5), (.95, b + .1, 5.1), self.conc, 0)      # the shaft is there from the start: nothing of the street shows through it
        [slab('rl', (x - .02, b - .09, UP - 1.2), (x + .02, b - .01, 5), self.galv, .002) for x in (-.34, .34)]; [slab('rb', (-.45, b - .012, z), (.45, b, z + .05), self.galv, .002) for z in (UP + .35, UP + 1.55)]; self.shl = light('shl', 'AREA', (0, Y1 + .55, 4.6), (0, Y1 + 1.0, 0), 7, .5, '#ffe2b8')
        g = empty('lf'); s = self.inox; y = Y1 - .075
        for lo, hi in (((-LX - .10, y, UP), (-LX, Y1 + .02, LZ + .10)), ((LX, y, UP), (LX + .10, Y1 + .02, LZ + .10)), ((-LX + .001, y, LZ), (LX - .001, Y1 + .02, LZ + .10))): slab('fr', lo, hi, self.br, .003, g)
        for lo, hi, m in (((-.62, Y1 + .06, UP - .04), (.62, Y1 + 1.35, UP), self.dark), ((-.62, Y1 + 1.33, UP), (.62, Y1 + 1.36, 2.9), s), ((-.64, Y1 + .06, UP), (-.61, Y1 + 1.36, 2.9), self.wal), ((.61, Y1 + .06, UP), (.64, Y1 + 1.36, 2.9), self.wal), ((-.62, Y1 + .06, 2.72), (.62, Y1 + 1.36, 2.76), self.wht_())): slab('cb', lo, hi, m, 0, g)
        slab('mr', (-.45, Y1 + 1.322, 1.35), (.45, Y1 + 1.33, 2.55), mat('mir', '#eef2f3', .03, 1), 0, g); sweep('hr', [(-.58, Y1 + .3, 1.42), (-.58, Y1 + 1.25, 1.42)], .018, self.br, sides=14, parent=g); slab('ce', (-.3, Y1 + .4, 2.712), (.3, Y1 + 1.0, 2.72), self.em, 0, g); l = self.lamp((0, Y1 + .7, 2.68), (0, Y1 + .7, 0), 0, .5); self.lit.append((l, 16)); self.add('lift', g, (0, .9, 0)); self.dr = []
        for sd in (-1, 1): o = slab('do', (sorted((0, sd * LX))[0], Y1 + .035, UP), (sorted((0, sd * LX))[1], Y1 + .055, LZ), s, .002); o['x'] = o.location.x; self.dr.append((sd, o)); self.add('lift', o, (0, .9, 0))
        g = empty('btn', None, (LX + .30, Y1 - .055, UP + 1.10)); slab('p', (-.045, -.008, -.12), (.045, .006, .12), self.inox, .003, g); self.bt = mat('btm', '#ffffff', .3); b = self.bt.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .55, .2, 1); self.btk = b.inputs['Emission Strength']
        for z in (-.04, .04): q = lathe('b', [(.001, 0), (.019, 0), (.019, .007), (.001, .009)], self.inox, g, 30); q.rotation_euler.x = math.pi / 2; q.location = (0, -.008, z); q = lathe('r', [(.020, 0), (.025, 0), (.025, .004), (.020, .004)], self.bt, g, 36); q.rotation_euler.x = math.pi / 2; q.location = (0, -.008, z)
        self.add('lift', g, (0, -.3, 0))

    def wht_(self): return mat('wt', '#f1ece2', .5)

    def boxes(self):
        """Ten brass letter boxes, numbered."""
        g = empty('mb', None, (W - .075, -.55, 1.18)); w, h, d = .30, .165, .16; slab('c', (-d - .012, -w - .018, -.015), (.0, w + .018, 5 * h + .015), self.dark, .003, g); self.flap = []
        for j in range(5):
            for i in range(2):
                y0 = -w + i * w; z0 = j * h; slab('f', (-d - .022, y0 + .004, z0 + .004), (-d - .010, y0 + w - .004, z0 + h - .004), self.br, .002, g); slab('s', (-d - .0235, y0 + .05, z0 + h - .046), (-d - .021, y0 + w - .05, z0 + h - .034), self.black, 0, g); q = lathe('k', [(.001, 0), (.008, 0), (.008, .004), (.001, .005)], self.inox, g, 20); q.rotation_euler.y = -math.pi / 2; q.location = (-d - .022, y0 + w - .035, z0 + .045)
                bpy.ops.object.text_add(); t = bpy.context.object; t.data.body = str((4 - j) * 2 + (1 - i) + 1); t.data.size = .062; t.data.extrude = .001; t.data.align_x = 'CENTER'; t.rotation_euler = (math.pi / 2, 0, -math.pi / 2); t.location = (-d - .023, y0 + w / 2, z0 + .034); t.data.materials.append(self.black); t.parent = g
        self.add('boxes', g, (-.5, 0, 0)); e = empty('ev', None, (W - .075 - .16 - .022, -.55 + .15, 1.18 + 2 * .165 + .125)); slab('e', (-.075, -.085, -.001), (.03, .085, .001), mat('env', '#f6f1e6', .8), 0, e); slab('es', (-.07, .045, -.0015), (-.05, .075, -.001), mat('stp', '#b5523f', .6), 0, e); e.rotation_euler.y = -.12; self.add('boxes', e, (-.25, 0, .02))
        self.strip((W - .20, -.86, 1.158), (W - .20, -.24, 1.158), (W - .20, -.55, 0), 1.6)

    def rings(self):
        self.rg = []
        for r, x, y, z in ((.62, -.10, -.35, 2.78), (.44, .22, -.15, 2.52), (.28, -.05, -.45, 2.28)):
            g = empty('rg', None, (x, y, z)); lathe('o', [(r - .016, -.022), (r + .016, -.022), (r + .016, .022), (r - .016, .022), (r - .016, -.022)], self.br, g, 110); lathe('e', [(r - .012, -.0225), (r + .012, -.0225), (r + .012, -.026), (r - .012, -.026), (r - .012, -.0225)], self.em, g, 110)
            for a in (.4, 2.5, 4.6): sweep('w', [(r * math.cos(a), r * math.sin(a), .02), (.03 * math.cos(a), .03 * math.sin(a), H - .15 - z)], .0014, self.inox, sides=6, parent=g)
            self.add('rings', g, (0, 0, .55)); l = self.lamp((x, y, z - .04), (x, y, 0), 0, r * 2); l.data.shape = 'DISK'; self.lit.append((l, 22 * r))

    def stuff(self):
        A = lambda o, d=(0, 0, .8): self.add('stuff', o, d); g = empty('bn', None, (-W + .32, -.55, 0)); slab('s', (-.22, -.72, .42), (.22, .72, .47), self.wal, .008, g); slab('c', (-.21, -.70, .47), (.21, .70, .54), pbr('cus', 'poly_wool_herringbone', .4, '#6b7f74', value=1.5), .022, g); [slab('l', (-.19, s * .56 - .02, F), (.19, s * .56 + .02, .42), self.br, .004, g) for s in (-1, 1)]; A(g)
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.75); t.location = (-W + .42, 3.75, UP + .40); g = empty('pt'); lathe('p', [(.001, 0), (.16, 0), (.19, .02), (.23, .44), (.21, .44), (.19, .39), (.001, .39)], self.dark, g, 50).location = (-W + .42, 3.75, UP); t.parent = g; A(g)
        t = asset('pachira_aquatica_01', (0, 0, 0), 2.6, 1, '_b', 0); big(t, 1.4); t.location = (-W + .36, .62, F + .34); g = empty('pt'); lathe('p', [(.001, 0), (.14, 0), (.16, .02), (.20, .38), (.18, .38), (.165, .33), (.001, .33)], self.dark, g, 50).location = (-W + .36, .62, F); t.parent = g; A(g)
        g = empty('mr'); o = lathe('m', [(.001, 0), (.42, 0), (.42, .006), (.001, .006)], mat('mir', '#eef2f3', .03, 1), g, 90); f = lathe('f', [(.42, 0), (.435, 0), (.435, .02), (.42, .02), (.42, 0)], self.br, g, 90); g.rotation_euler.y = math.pi / 2; g.location = (-W + .046, -.55, 1.62); A(g, (.4, 0, 0))
        A(slab('mt', (-.70, Y0 + .55, F + .0008), (.70, Y0 + 1.35, F + .014), bumpy(mat('mat', '#3b3a37', .98), 260, 1, .005), .004), (0, 0, .4))

    def entry(self):
        al = mat('alk', '#1a1c1e', .35, .5); g = empty('en'); y = Y0 - .04
        for lo, hi in (((-W, y, 0), (-W + .07, y + .06, H)), ((W - .07, y, 0), (W, y + .06, H)), ((-W, y, 2.52), (W, y + .06, 2.60)), ((-.92, y, 0), (-.86, y + .06, 2.52)), ((.86, y, 0), (.92, y + .06, 2.52))): slab('f', lo, hi, al, .003, g)
        for a, b, c, d in ((-W + .06, -.92, .02, 2.52), (.92, W - .06, .02, 2.52), (-W + .06, W - .06, 2.60, H)): slab('g', (a, y + .02, c), (b, y + .03, d), pane(), 0, g)
        for s in (-1, 1): q = empty('lf', g, (s * .86, y + .03, 0)); slab('g', (min(0, -s * .84), -.005, .03), (max(0, -s * .84), .005, 2.50), pane(), 0, q); sweep('h', [(-s * .76, -.05, .75), (-s * .76, -.05, 1.75)], .014, self.br, sides=14, parent=q); slab('r', (min(0, -s * .84), -.012, .0), (max(0, -s * .84), .012, .09), self.br, .002, q); q.rotation_euler.z = -s * 1.35
        self.add('entry', g, (0, -.5, 0))

    def extra(self, on, night, g):
        self.fill.data.energy *= g.get('bright', 1); self.shl.data.energy = 7 * (g.get('lift', 0) <= 0)
        q = g.get('door', 0); self.btk.default_value = 5 * g.get('call', on)
        if g.get('lift', 0) >= 1:
            for s, o in self.dr: o.location.x = o['x'] + s * (LX - .02) * q
        self.port.data.energy *= .15; self.work.data.energy = 60 * (1 - g.get('lid', 0)); self.work.data.color = (1, .92, .82)


STEPS = [('pipes', .6), ('plas', .6), ('tile2+steps', .8), ('stone', .6), ('flute', .5), ('lift+inlay', .5), ('paint+lid+spot', .3), ('boxes+rings', .6), ('stuff+entry', .6)]
fix = lambda k: {('tile' if a == 'tile2' else a): v for a, v in k.items()}
upto = lambda n: fix({m: 1 for names, _ in STEPS[:n] for m in names.split('+')})
DONE = upto(9)


def s_hook(s, u, n):
    p = u / (n - 1.1) * 5.3; k, t = {}, 0
    for names, d in STEPS:
        for m in names.split('+'): k[m] = min(1, max(0, (p - t) / d))
        t += d
    q = inout((p - t + .1) / .5); s.put(**fix(k), junk=k['tile2'] < .1, on=q, night=.75 * q, u=u); s.pan(u, n, (.25, -3.7, 1.55), (.0, -4.1, 1.55), (0, 3, 1.45), (0, 3, 1.55), 21, (0, 1, 1), 9)
def s_bare(s, u, n): s.put(junk=1, pipes=min(1, .1 + u / (n * .8)), bright=2.4, u=u); s.pan(u, n, (-1.0, -1.6, 1.5), (-.5, -1.3, 1.45), (.3, 3, .95), (.1, 3, 1.05), 22)
def s_steps(s, u, n): v = u / n; s.put(pipes=1, plas=1, tile=min(1, .1 + v / .45), steps=min(1, max(0, (v - .22) / .6)), u=u); s.pan(u, n, (1.1, -1.5, 1.45), (.6, -1.1, 1.3), (-.2, 2.2, .35), (-.1, 2.4, .40), 23)
def s_walls(s, u, n): v = u / n; s.put(pipes=1, plas=1, tile=1, steps=1, stone=min(1, .08 + v / .5), flute=min(1, max(0, (v - .4) / .45)), u=u); s.pan(u, n, (.7, -1.9, 1.5), (-.4, -1.8, 1.5), (-.7, 2.6, 1.6), (.5, 2.6, 1.6), 21)
def s_lift(s, u, n): v = u / n; s.put(**{**upto(7), 'lift': min(1, .1 + v / .34)}, on=inout((v - .25) / .2) * .9, night=.4, door=inout((v - .5) / .34), call=1 if v > .42 else 0, u=u); s.pan(u, n, (.75, 1.6, 1.85), (.35, 1.9, 1.75), (.05, Y1, 1.70), (.0, Y1, 1.62), 26)
def s_boxes(s, u, n): v = u / n; s.put(**{**DONE, 'boxes': min(1, .1 + v / .5), 'rings': 0}, on=1, night=.4, u=u); s.pan(u, n, (.95, -1.15, 1.75), (1.10, -.95, 1.68), (W, -.50, 1.55), (W, -.50, 1.56), 30, (W - .25, -.5, 1.55), 5)
def s_rings(s, u, n): v = u / n; q = inout((v - .5) / .15); s.put(**{**DONE, 'entry': 0, 'rings': min(1, .1 + v / .45)}, on=.25 + .75 * q, night=.75, u=u); s.pan(u, n, (.95, -1.95, 1.25), (.55, -1.95, 1.2), (.0, .2, 2.45), (.05, .4, 2.35), 23)
def s_end(s, u, n): s.put(**DONE, on=1, night=.75, door=inout((u - .6) / 1.2) * .0, u=u); s.pan(u, n, (.55, -2.9, 1.35), (.0, -3.9, 1.5), (-.1, 3, 1.2), (0, 3, 1.5), 21, (0, 1, 1), 8)


SHOTS = {'hook': (4.42, '', s_hook), 'bare': (3.59, '', s_bare), 'steps': (3.84, '', s_steps), 'walls': (4, '', s_walls), 'lift': (3.25, '', s_lift), 'boxes': (3.25, '', s_boxes), 'rings': (3.5, '', s_rings), 'end': (4.67, '', s_end)}

if __name__ == '__main__': main('lobby', SHOTS, lambda k: Lobby())
