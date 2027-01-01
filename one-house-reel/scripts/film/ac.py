"""«أحسن شغل هو اللي محدّش بياخد باله منه»: a quiet living room, and the machine hidden over its ceiling. Usage: see games.py
No condensate pipe leaves the machine, on purpose: it is the thing the film asks for."""
from interior import *

W, Y0, Y1, H = 1.95, -2.5, 2.9, 3.35
ZC = 2.72                                        # the finished ceiling
UX, UY, UZ = -.55, 1.55, 2.86                     # the hidden machine: centre and underside
UL, UD, UH = .96, .56, .27
SL = (-.62, 1.30, 1.72)                           # slot grille: x0, x1, centre line is on the drop
DY = .62                                          # the drop's face: air comes out here, towards the camera


class Ac(Inside):
    def __init__(self): super().__init__(W, Y0, Y1, H, (-1.25, 1.25, .10, 2.35), (), paint=('#e6dece', '#ddd4c3', '#efe8da'), rubble=14)

    def build(self):
        self.oak = pbr('oakv', 'oak_veneer_01', .8, value=1.1, rough=.5); self.wal = pbr('wal', 'walnut_veneer', .8, value=1.25, rough=.45); self.gz = bumpy(mat('gzd', '#b9c0c4', .32, .85), 26, .25, .004); self.wh = bumpy(mat('gyp', '#f3efe8', .75), 200, .2, .0006); self.cop = mat('cop', '#c0713f', .25, 1); self.ins = bumpy(mat('ins', '#1b1c1e', .9), 200, .6, .002); self.foil = bumpy(mat('foil', '#d5d9dc', .22, 1), 24, .8, .010)
        self.unit(); self.lines(); self.duct(); self.frame(); self.gyps(); self.tiles(marble('flr', '#d8cfc0', '#a89a84', .2, 1.7), .7); self.window(3, 'win', '#1d2023'); self.live(); self.air(); self.out()

    # ---- over the ceiling ---------------------------------------------------------------------
    def unit(self):
        g = self.un = empty('un', None, (UX, UY, UZ)); m = bumpy(mat('unt', '#dfe3e5', .35, .6), 60, .12, .002); slab('b', (-UL / 2, -UD / 2, 0), (UL / 2, UD / 2, UH), m, .006, g); slab('sp', (-UL / 2 + .04, -UD / 2 - .06, .035), (UL / 2 - .20, -UD / 2, UH - .03), self.gz, .003, g); slab('bx', (UL / 2, -.16, .03), (UL / 2 + .055, .16, UH - .03), mat('cbx', '#c9ced1', .4, .6), .005, g); slab('fl', (-UL / 2 + .04, UD / 2, .03), (UL / 2 - .06, UD / 2 + .02, UH - .02), self.black, .002, g)
        for i in range(22): slab('fn', (-UL / 2 + .06 + i * .038, UD / 2 + .019, .04), (-UL / 2 + .066 + i * .038, UD / 2 + .026, UH - .03), self.galv, 0, g)
        [slab('pn', (-UL / 2 + .03 + i * .30, -UD / 2 + .05, -.0025), (-UL / 2 + .31 + i * .30, UD / 2 - .05, .001), m, .002, g) for i in range(3)]; bl = mat('stk', '#2f78b7', .4); slab('sk', (-.38, -UD / 2 + .09, -.0032), (-.24, -UD / 2 + .17, -.002), bl, 0, g); slab('sk', (-.36, -UD / 2 + .115, -.0036), (-.27, -UD / 2 + .125, -.003), mat('stw', '#ffffff', .5), 0, g)
        self.rods = []
        for x in (-UL / 2 + .05, UL / 2 - .05):
            for y in (-UD / 2 - .025, UD / 2 + .025):
                q = empty('rd'); X, Y = UX + x, UY + y; sweep('r', [(X, Y, UZ + .04), (X, Y, H)], .0055, self.galv, sides=10, parent=q); lathe('n', [(.001, 0), (.012, 0), (.012, .010), (.001, .010)], self.galv, q, 6).location = (X, Y, UZ + .058); slab('p', (X - .03, Y - .03, H - .005), (X + .03, Y + .03, H), self.galv, .001, q); slab('br', (X - .022, Y - .028, UZ + .05), (X + .022, Y + .028, UZ + .055), self.galv, .001, q); lathe('n', [(.001, 0), (.013, 0), (.013, .010), (.001, .010)], self.black, q, 24).location = (X, Y, UZ + .055); self.add('rods', q, (0, 0, .25)); self.rods.append((X, Y))

    def pipe(self, name, pts, rad, m, step=.16):
        P = arc(pts, .05, 6); L = [0]; 
        for a, b in zip(P, P[1:]): L.append(L[-1] + (Vector(b) - Vector(a)).length)
        n = max(2, int(L[-1] / step)); at = lambda d: next((tuple(Vector(P[i]).lerp(Vector(P[i + 1]), (d - L[i]) / max(1e-6, L[i + 1] - L[i]))) for i in range(len(P) - 1) if d <= L[i + 1] + 1e-6), tuple(P[-1]))
        for i in range(n): a, b = L[-1] * i / n, L[-1] * (i + 1) / n + .004; self.grp.setdefault(name, []).append(sweep('pp', [at(min(L[-1], a + (b - a) * k / 6)) for k in range(7)], rad, m, sides=14))

    def lines(self):
        x = UX + UL / 2 + .05
        for y, z, r, cr in ((UY - .06, UZ + .10, .026, .010), (UY + .05, UZ + .17, .021, .006)):
            self.pipe('cu', [(x - .005, y, z), (x + .20, y, z)], cr, self.cop, .1); self.pipe('cu', [(x + .10, y, z), (1.62, y, z), (1.62, Y1 - .02, z), (1.62, Y1 + .2, z)], r, self.ins)
        self.pipe('cu', [(x - .005, UY - .03, UZ + .072), (1.645, UY - .03, UZ + .072), (1.645, Y1 + .2, UZ + .072)], .0055, mat('cbl', '#141517', .85))      # the power cable: dark and tied to the insulation, so nobody takes it for a drain
        self.drop_(-1, .4, 1.25)

    def duct(self):
        y1, z = UY - UD / 2 - .05, UZ + .02; g = empty('pl'); slab('p', (UX - .40, y1 - .16, z), (UX + .27, y1, z + .20), self.foil, .004, g); self.add('duct', g, (0, 0, .3)); r = random.Random(2)
        for i, (xa, xb) in enumerate(((UX - .26, -.30), (UX + .02, .34), (UX + .20, .98))):      # soft ducts to the grille
            P = [(xa, y1 - .15, z + .10), (xa, y1 - .28, z + .10), (xb, DY + .34, z + .09), (xb, DY + .16, z + .06)]; Q = []; m = 40
            for k in range(m + 1): t = k / m; u = 1 - t; Q.append(tuple(sum(c * p[j] for c, p in zip((u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3), P)) for j in range(3)))
            for k in range(m): self.add('duct', sweep('fx', [Q[k], tuple(Vector(Q[k]).lerp(Vector(Q[k + 1]), 1.05))], .078 + .006 * (k % 2), self.foil, sides=22), (0, 0, 0))
        g = empty('bt'); slab('b', (SL[0], DY + .015, z - .02), (SL[1], DY + .17, z + .16), self.gz, .004, g); [slab('f', (SL[0] + .1 + i * .3, DY + .014, z - .022), (SL[0] + .104 + i * .3, DY + .172, z + .162), self.galv, 0, g) for i in range(6)]; self.add('duct', g, (0, 0, .3))

    # ---- the ceiling --------------------------------------------------------------------------
    def frame(self):
        """The machine sits behind a dropped edge: the room's middle is higher, the drop holds the grille."""
        g = self.galv; self.hi = ZC + .32
        for x in np.arange(-W + .25, W, .55): self.add('grid', slab('mn', (x - .02, DY + .02, ZC + .015), (x + .02, Y1 - .02, ZC + .045), g, .001), (0, 0, -.4)); self.add('grid', slab('up', (x - .018, DY + .004, ZC + .012), (x + .018, DY + .012, self.hi + .02), g, .001), (0, -.3, 0)); self.add('grid', sweep('hg', [(x, 1.0, ZC + .045), (x, 1.0, H)], .003, g, sides=6), (0, 0, .3)); self.add('grid', sweep('hg', [(x, 2.5, ZC + .045), (x, 2.5, H)], .003, g, sides=6), (0, 0, .3))
        for y in np.arange(Y0 + .2, DY, .5): self.add('grid', slab('fu', (-W + .02, y - .03, self.hi + .015), (W - .02, y + .03, self.hi + .045), g, .001), (0, 0, -.4))

    def gyps(self):
        z, hi, w = ZC, self.hi, self.wh; n = 5
        for i in range(n):
            a, b = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n
            for y0, y1 in ((DY - .0, 1.75), (1.75, Y1 - .20)): self.add('lid', slab('gb', (a, y0, z), (b, y1, z + .0125), w, 0), (0, 0, -1.0))
            for y0, y1 in ((Y0, -.9), (-.9, DY)): self.add('lid', slab('gb', (a, y0, hi), (b, y1, hi + .0125), w, 0), (0, 0, -1.0))
        for lo, h_ in (((-W, DY - .0125, z), (W, DY, UZ - .01)), ((-W, DY - .0125, UZ + .10), (W, DY, hi)), ((-W, DY - .0125, UZ - .01), (SL[0], DY, UZ + .10)), ((SL[1], DY - .0125, UZ - .01), (W, DY, UZ + .10))): self.add('lid', slab('gf', lo, h_, w, 0), (0, -1.0, 0))
        bk = self.black; g = empty('grl'); slab('f', (SL[0] - .012, DY - .018, UZ - .022), (SL[1] + .012, DY - .012, UZ - .008), self.wh, .001, g); slab('f', (SL[0] - .012, DY - .018, UZ + .098), (SL[1] + .012, DY - .012, UZ + .112), self.wh, .001, g); slab('bk', (SL[0], DY + .012, UZ - .01), (SL[1], DY + .016, UZ + .10), bk, 0, g)
        for i in range(5): o = slab('bl', (SL[0], -.014, -.0015), (SL[1], .014, .0015), self.wh, .001, g); o.location = ((SL[0] + SL[1]) / 2, DY + .002, UZ + .004 + i * .021); o.rotation_euler.x = .45
        self.add('grille', g, (0, -.5, 0)); self.strip((-W + .1, DY - .03, z + .006), (W - .1, DY - .03, z + .006), (0, DY - .5, z - 1.2), 0)
        for x, y, q in ((-1.35, -1.6, hi), (0, -1.6, hi), (1.35, -1.6, hi), (-1.35, -.2, hi), (1.35, -.2, hi), (-1.3, 1.3, z), (0, 2.3, z), (1.3, 1.3, z)):
            o = lathe('sp', [(.028, q - .003), (.045, q - .003), (.045, q + .004), (.028, q + .004)], self.black, None, 24); o.location = (x, y, 0); e = lathe('se', [(.001, q - .001), (.028, q - .001)], self.em, None, 24); e.location = (x, y, 0); self.add('spot', o); self.add('spot', e); l = self.lamp((x, y, q - .01), (x, y, 0), 0, .05); l.data.spread = math.radians(85); self.lit.append((l, 7))

    # ---- living -------------------------------------------------------------------------------
    def live(self):
        A = lambda o, h=1.0: self.add('live', o, (0, 0, h)); A(R.cushion((2.3, 2.3, .02), (0, .35, .052), bumpy(mat('rug', '#e6dac4', .97), 220, 1, .004), None, 0, .009), .4); so = R.sofa(); so.location, so.rotation_euler = (W - .52, .35, .045), (0, 0, -math.pi / 2); A(so, 1.2); A(asset('coffee_table_round_01', (.15, .30, .06), .4, .72), .9); A(asset('mid_century_lounge_chair', (-1.15, 1.35, .045), 2.4, .95), 1.0)
        t = asset('pachira_aquatica_01', (0, 0, 0), 1, 1, '_a', 2); big(t, 1.35); t.location = (-1.55, 2.35, .36); A(t, 1.0); A(slab('pt', (-1.72, 2.18, .045), (-1.38, 2.52, .42), mat('potw', '#e8e2d6', .6), .02), 1.0)
        g = empty('cab'); slab('c', (-W + .03, -.75, .22), (-W + .40, 1.0, .56), self.wal, .004, g); [slab('cg', (-W + .3995, y - .002, .23), (-W + .4005, y + .002, .55), self.black, 0, g) for y in (-.17, .42)]; slab('tv', (-W + .035, -.55, .85), (-W + .06, .80, 1.62), mat('scr', '#07080a', .08), .004, g); A(g, .9)
        m = bumpy(mat('cur', '#efe6d4', .95), 260, .5, .001); self.cur = []
        for s, a, b in ((-1, -1.62, -.86), (1, .86, 1.62)):
            n, k = 54, 14; o = mesh('cu', [(0, 0, 0)] * ((n + 1) * (k + 1)), [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(k) for i in range(n)], m, None, False); o.data.polygons.foreach_set('use_smooth', [True] * (n * k)); self.cur.append((o, a, b, n, k)); self.add('live', o)
        self.work = self.lamp((.3, .2, 1.55), (.0, 1.3, 3.2), 0, 1.4); self.work.visible_glossy = False

    def sway(self, u, amp):
        for o, a, b, n, k in self.cur:
            for j in range(k + 1):
                f = j / k; z = ZC + .10 - (ZC + .04) * f
                for i in range(n + 1): t = i / n; o.data.vertices[j * (n + 1) + i].co = (a + (b - a) * t + amp * .05 * f * math.sin(u * 2.1 + a), Y1 - .115 + .026 * math.sin(t * 44) + amp * f * f * (.05 * math.sin(u * 2.4 + t * 5 + a) - .06), z)
            o.data.update()

    def air(self):
        """Cool air made visible: soft threads that leave the grille and sink into the room."""
        m = mat('airm', '#bfe4ff', 1); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.30, .68, 1, 1); b.inputs['Emission Strength'].default_value = 1.1; b.inputs['Alpha'].default_value = .34; self.th = []; r = random.Random(5)
        for i in range(34):
            x = SL[0] + .05 + (SL[1] - SL[0] - .10) * i / 33; ph = r.random() * 6; P = []
            for k in range(34): t = k / 33; P.append((x + (x - .34) * .7 * t + .05 * math.sin(ph + t * 6) * t, DY - .04 - 1.20 * t, UZ + .045 - .30 * t - 1.55 * t * t + .05 * math.sin(ph + t * 8) * t))
            self.th.append(([sweep('a', [P[k], P[k + 1]], .0032 * math.sin(math.pi * (k + 1) / 34) + .0003, m, sides=6) for k in range(33)], r.random()))
        self.arr = [o for L, _ in self.th for o in L]; [setattr(o, 'visible_shadow', False) for o in self.arr]

    def out(self):
        g = self.og = empty('og', None, (1.62, Y1 + .26, 1.55)); q = asset('exterior_aircon_unit', (0, 0, 0), 0, 1); q.parent = g; self.add('out', g, (0, 0, .6))

    def extra(self, on, night, g):
        self.work.data.energy = 55 * max(1 - g.get('lid', 0), g.get('peel', 0) * .8); self.work.data.color = (1, .93, .84); u = g.get('u', 0); a = g.get('blow', 0); self.sway(u, a); peel = g.get('peel', 0); up = g.get('unit', 0); show(tree(self.un), up > 0); self.un.location.z = UZ - 1.45 * (1 - ease(min(1, max(0, up)))) if up < 1 else UZ
        for o in self.grp['lid'] + self.grp['spot'] + self.grp['grille']:
            at = o.get('at')
            if peel > 0 and at is not None: k = inout(min(1, max(0, peel * 1.5 - .5 * (at[0] + W) / (2 * W)))) if o in self.grp['lid'] else inout(min(1, peel * 1.5)); o.location = Vector(at) + Vector((0, -5.5 * k, .0)) if o not in self.grp['lid'] else Vector(at) + Vector((0, 0, -.0)) ; show(tree(o), k < .5)
        for L, ph in self.th:
            n = len(L)
            for i, o in enumerate(L): t = (u * .55 + ph) % 1.4; o.hide_render = not (a > 0 and t - .30 < i / n < t)


HID = dict(rods=1, unit=1, cu=1, duct=1, grid=1); FIN = dict(plas=1, paint=1, tile=1, win=1); DONE = dict(**HID, **FIN, lid=1, grille=1, spot=1, live=1)


def s_hook(s, u, n):
    p = inout((u - 1.3) / 1.5); s.put(**DONE, pipes=0, on=.0, night=0, blow=1, peel=p if u < 1.3 + 3 else 1, u=u); s.pan(u, n, (.55, -2.35, 1.25), (.25, -1.75, 1.05), (.0, 1.4, 1.55), (-.05, 1.35, 2.25), 21, (0, 1.4, 2), 8)
def s_unit(s, u, n): s.put(plas=1, pipes=1, junk=1, rods=min(1, .1 + u / (n * .32)), unit=min(1, max(.001, (u - n * .22) / (n * .58))), u=u); s.pan(u, n, (.85, -.75, 1.25), (.45, -.80, 1.35), (-.45, 1.5, 2.45), (-.5, 1.5, 2.75), 24, (UX, UY, UZ), 7)
def s_cu(s, u, n): s.put(plas=1, junk=1, rods=1, unit=1, cu=min(1, .06 + u / (n - .7)), u=u); s.pan(u, n, (.55, .55, 2.25), (.45, .35, 2.05), (.02, UY, 2.98), (1.05, 2.1, 2.92), 25, None, 6)
def s_duct(s, u, n): s.put(plas=1, junk=1, rods=1, unit=1, cu=1, duct=min(1, .05 + u / (n - .7)), u=u); s.pan(u, n, (1.35, -.75, 1.95), (.75, -1.0, 1.9), (.0, 1.0, 2.9), (.15, 1.0, 2.88), 24, None, 6)
def s_lid(s, u, n): v = u / n; s.put(**{**HID, 'grid': min(1, .1 + v / .34)}, plas=1, junk=1, lid=min(1, max(0, (v - .34) / .5)), u=u); s.pan(u, n, (.9, -2.2, 1.15), (.5, -2.3, 1.2), (-.05, .9, 2.45), (0, .9, 2.35), 22)
def s_grille(s, u, n): v = u / n; s.put(**HID, **FIN, lid=1, spot=1, grille=min(1, .1 + v / .32), blow=1 if v > .42 else 0, u=u); s.pan(u, n, (1.35, -.75, 2.05), (1.05, -.75, 2.15), (.45, DY, 2.83), (.40, DY, 2.82), 30, None, 5)
def s_live(s, u, n): s.put(**{**DONE, 'live': min(1, .08 + u / (n * .6))}, blow=1, u=u); s.pan(u, n, (-.9, -2.2, 1.45), (-.5, -2.3, 1.4), (.35, .9, 1.15), (.25, 1.0, 1.25), 21)
def s_end(s, u, n): q = inout((u - .3) / 1.2); s.put(**DONE, on=q, night=.7 * q, blow=1, u=u); show(s.arr, False); s.pan(u, n, (.35, -2.1, 1.3), (.0, -2.45, 1.4), (.0, 1.4, 1.5), (0, 1.4, 1.55), 20)


SHOTS = {'hook': (4.59, '', s_hook), 'unit': (4, '', s_unit), 'cu': (3.84, '', s_cu), 'duct': (3.75, '', s_duct), 'lid': (3.67, '', s_lid), 'grille': (3.5, '', s_grille), 'live': (3.5, '', s_live), 'end': (4.59, '', s_end)}

if __name__ == '__main__': main('ac', SHOTS, lambda k: Ac())
