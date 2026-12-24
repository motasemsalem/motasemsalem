"""«من الأساس لآخر مسمار»: the whole red film. The sample's scene slowed to 110 bpm, then bricks that fly in and become the walls, then the house taken apart floor by floor and shut again.

    python3 scripts/film/full.py <out dir> <pct> <samples> <a|b|c>[,...] [step | f=1,2]     frames already there are skipped
Beats are 60/109.8 s, the pulse of the track: a 0-17, b 17-27, c 27-52. The bricks start on beat 20 and the house shuts on beat 40, the track's own turns.
"""
import sys, time
import trend as TR
from trend import *
from design import Studio

BEAT = 60 / 109.8; B = lambda n: n * BEAT
FROM, TO = dict(a=0, b=17, c=27), dict(a=17, b=27, c=52)
# b, in its own beats: three bricks land, the rest follow, the roof closes, the word
BRICK, RAIN, FILL, ROOF, HOME = (.75, 1.5, 2.25), 3, 6.7, 7, 8
# c: it opens, one floor a beat, the whole stack, it shuts, the words, the name
OPENS, FLOOR, ALL, SHUTS, SLAM, W1, W2, AWAY, NAME = .5, 2, 9.2, 12.4, 13, 14, 16, 18.3, 19
FLOORS = [('foot', .75, 1.00, 'الأساس'), ('frame', 1.55, 2.58, 'الأعمدة'), ('water', 3.05, 4.52, 'السباكة'), ('wire', 4.90, 6.46, 'الكهربا'), ('unit', 7.00, 7.92, 'وحدة الحمام'), ('walls', 8.45, 10.18, 'الحيطان'), ('roof', 10.15, 12.02, 'السقف')]


class Base(Trend):
    """Two keys a frame for whatever moved, so the blur is right however far apart the frames are rendered."""
    def frame(self, t):
        seen = {}
        for q in (1, 0):
            self.pose(t + q / FPS)
            for o in self.movers: seen.setdefault(o, {})[q] = (tuple(o.location), tuple(o.rotation_euler), tuple(o.scale))
        for o, v in seen.items():
            if self.had.get(o) == v or (v[0] == v[1] and o not in self.had): continue
            for q in (0, 1):
                o.location, o.rotation_euler, o.scale = v[q]
                for c in ('location', 'rotation_euler', 'scale'): o.keyframe_insert(c, frame=q)
            self.had[o] = v
        bpy.context.scene.frame_set(0)

    def aim(self, p, at, lens=50, stop=5.6, foc=None):
        p, at = Vector(p), Vector(at); c = self.cam; c.location, c.rotation_euler, c.data.lens = p, (at - p).to_track_quat('-Z', 'Y').to_euler(), lens; c.data.dof.focus_distance, c.data.dof.aperture_fstop = (Vector(foc or at) - p).length, stop

    def split(self):
        """The finished house in two: what lifts off with the roof, and the rest."""
        self.gw, self.gr, self.gp = empty('walls', self.h), empty('roof', self.h), empty('plinth', self.h)
        for o in list(self.h.children):
            if o in (self.gw, self.gr, self.gp): continue
            k = o.name.split('.')[0]; o.parent = self.gr if k in ('slope', 'apex', 'ax', 'cap', 'turned') and k != 'clip' else self.gp if k in ('pl', 'st') else self.gw


class Bricks(Base):
    def __init__(self):
        TR.RED = '#0d3b86'; TR.rnd.seed(3); w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value, w.inputs[1].default_value = srgb('#3b4a66'), .45
        self.had = {}; self.mats(); self.set_(); self.house(); self.split(); self.lights(); self.key.data.energy = 780; self.wash.data.color = srgb('#bcd2ff')[:3]; self.rimr.data.color = srgb('#cfe0ff')[:3]
        q = [n for n in self.red.node_tree.nodes if n.type == 'MIX'][0].inputs; q[6].default_value = srgb('#28344a')
        self.lit.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.25
        self.w1, self.w2, self.w3 = letters('طوبة', 1.30, .30, self.ivory, None), letters('على', 1.10, .30, self.ivory, None), letters('بيت', 1.50, .30, self.ivory, None)
        self.w5 = letters('طوبة', 1.30, .30, self.ivory, None); self.rows(); self.cam = camera((0, -8, 1.5), (0, 0, 1.4), 50); self.cam.data.dof.use_dof = True; self.cam.data.clip_start = .01
        self.movers = [b['o'] for b in self.br] + self.big3 + [self.gr, self.gw, self.h, self.cam] + self.w1 + self.w2 + self.w3 + self.w5

    def rows(self):
        cl = [bumpy(speckled('br' + c, c, d, e, 60, .9, .25, .5, .004), 90, .7, .006) for c, d, e in (('#b4482c', '#8f3421', '#cf6a48'), ('#a53d25', '#7e2c1b', '#c25b3a'), ('#c25a38', '#9c4027', '#da8058'))]
        L, Hh, P = .150, .058, .070; rs = np.random.RandomState(6); me = []
        for m in cl: o = slab('brk', (-L / 2 + .003, -P / 2, .002), (L / 2 - .003, P / 2, Hh - .002), m, .004); me.append(o)
        self.src = me; self.br = []
        def wall(p0, d, w, zt, holes, gable, y=0):
            """One face, laid in running courses: d is its direction, holes are (from, to, bottom, top) along it."""
            n = int((zt[1] - .07) / Hh)
            for j in range(n):
                z = .07 + j * Hh; lo, hi = 0, w
                if z + Hh * .6 > zt[0]:
                    if not gable: break
                    k = (z + Hh * .5 - zt[0]) / (zt[1] - zt[0]); lo, hi = w / 2 * k, w - w / 2 * k
                x = -L / 2 if j % 2 else 0
                while x < w:
                    a, b = max(x, lo), min(x + L, hi); parts = [(a, b)]
                    for h0, h1, z0, z1 in holes:
                        if z + Hh * .5 > z0 and z + Hh * .5 < z1: parts = [q for a_, b_ in parts for q in ((a_, min(b_, h0)), (max(a_, h1), b_))]
                    for a_, b_ in parts:
                        if b_ - a_ > .02:
                            s = me[rs.randint(3)]; o = bpy.data.objects.new('b', s.data); bpy.context.scene.collection.objects.link(o)
                            for q in s.modifiers: m2 = o.modifiers.new('b', 'BEVEL'); m2.width, m2.segments, m2.limit_method = .004, 2, 'ANGLE'
                            c = Vector(p0) + Vector(d) * ((a_ + b_) / 2) + Vector((0, 0, z + Hh / 2)); th = math.atan2(d[1], d[0]); a0 = rs.uniform(0, 6.28); r = rs.uniform(2.2, 3.6)
                            self.br.append(dict(o=o, home=c, th=th, sx=(b_ - a_) / L, z=z / 1.7, t0=0, sp=Vector((r * math.cos(a0), .4 + r * math.sin(a0) * .7, rs.uniform(.2, 3.6))), rot=Vector(rs.normal(0, 2.6, 3)), k=rs.uniform(0, 1)))
                    x += L
        for BB, holes in ((BIG, ((.21, .55, 0, .74), (.60, .84, 1.06, 1.30))), (SMALL, ((.27, .69, .22, .58), (.37, .59, .79, .98)))):
            w = BB['x1'] - BB['x0']; wall((BB['x0'], BB['y0'] + .035, 0), (1, 0, 0), w, (BB['w'], BB['w'] + BB['rise']), holes, True)
            wall((BB['x0'] + .035, BB['y0'] + .07, 0), (0, 1, 0), BB['y1'] - BB['y0'] - .07, (BB['w'], BB['w']), (), False); wall((BB['x1'] - .035, BB['y0'] + .07, 0), (0, 1, 0), BB['y1'] - BB['y0'] - .07, (BB['w'], BB['w']), (), False)
        for b in self.br: b['t0'] = B(RAIN) + (B(FILL) - B(RAIN) - .30) * min(1, b['z'] * .92 + .08 * b['k']) ** .72
        print('bricks', len(self.br))
        self.big3 = []
        for i in range(3): o = bpy.data.objects.new('bb', me[i].data); bpy.context.scene.collection.objects.link(o); m2 = o.modifiers.new('b', 'BEVEL'); m2.width, m2.segments = .004, 3; self.big3.append(o)
        for o in me: o.hide_render = True

    def pose(self, t):
        wide = t >= B(RAIN) - 1e-6; done = t >= B(HOME) - .02; mix = lambda a, b, q: Vector(a).lerp(Vector(b), q); rs = np.random.RandomState(int(t * 48))
        for i, (o, n) in enumerate(zip(self.big3, BRICK)):       # the first three, close
            f = B(n) - t; z = max(0, f) * 2.4 + 5 * max(0, f) ** 2; b = .012 * math.exp(-(t - B(n)) * 14) * abs(math.sin((t - B(n)) * 22)) if f < 0 else 0; o.location = (-.55 + (.012, -.03, .015)[i], -1.6, .029 + .058 * i + z + b); o.rotation_euler = (.5 * max(0, f), 1.1 * max(0, f), (.12, -.10, .05)[i] + 2 * max(0, f)); o.hide_render = wide or f > .5
        for b in self.br:
            o = b['o']; q = (t - b['t0']) / .42; o.hide_render = not wide or q <= -1.1 or done; k = ease(max(0, q)); u = min(0, q); o.location = b['sp'].lerp(b['home'], k) + Vector((0, 0, math.sin(math.pi * k) * .5 + u * 1.2)) + Vector((-(b['sp'].y - .4), b['sp'].x, 0)) * (.35 * u); o.rotation_euler = Vector((0, 0, b['th'])) + b['rot'] * (1 - k - u * .6); o.scale = (b['sx'], 1, 1)
        show(tree(self.gw), done); fz = max(0, B(ROOF) - t); q = 6 * fz * fz + 3.2 * fz; self.gr.location.z = q; show(tree(self.gr), wide and fz < .55); show(tree(self.gp), wide)
        hit = t - B(ROOF); h2 = t - B(HOME); pr = (.035 * math.exp(-hit * 10) * math.cos(hit * 38) if hit > 0 else 0) + (.04 * math.exp(-h2 * 10) * math.cos(h2 * 34) if h2 > 0 else 0); self.h.scale = (1 + pr * .5, 1 + pr * .5, 1 - pr); self.gw.scale = (1, 1, 1)
        self.lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9; self.spot.data.energy = 3.2 if done else 0
        a = -.10 + .05 * (t - B(RAIN))
        def word(obs, t0, z, y=2.1, t1=1e9):
            for k, o in enumerate(obs):
                q = back((t - t0 - k * .04) / .32) * (1 - inout((t - t1) / .22)); o.location = (o['x'] * 1.03 * math.cos(a) - (y - .3) * math.sin(a), .3 + (y - .3) * math.cos(a) + o['x'] * math.sin(a), z - 4.2 * (1 - q)); o.rotation_euler = Euler((math.pi / 2 - .5 * (1 - min(1, q)), 0, a)); o.hide_render = t < t0 - .04 or t > t1 + .22 or not wide
        word(self.w1, B(RAIN), 2.05, t1=B(4.5) - .1); word(self.w2, B(4.5), 2.05, t1=B(5.8)); word(self.w5, B(5.8), 2.05, t1=B(ROOF) - .15); word(self.w3, B(HOME), 1.95)
        hand = Vector((math.sin(t * 1.3) * .012, 0, math.sin(t * 1.7 + 1) * .010))
        if not wide:
            n = sum(t >= B(k) for k in BRICK); last = t - B(BRICK[n - 1]) if n else 9; kick = Vector((rs.normal(), 0, rs.normal())) * .010 * math.exp(-last * 12); q = t / B(RAIN); self.aim(mix((-.98, -2.42, .30), (-.30, -2.36, .34), q) + kick, mix((-.55, -1.6, .13), (-.55, -1.6, .12), q) + kick, 50, 4, (-.55, -1.66, .08))
        else:
            q = 1 - (1 - min(1, (t - B(RAIN)) / .5)) ** 4; kick = Vector((rs.normal(), 0, rs.normal())) * ((.05 * math.exp(-hit * 9) if hit > 0 else 0) + (.06 * math.exp(-h2 * 9) if h2 > 0 else 0)); far = 8.2 - .10 * (t - B(RAIN)); at = Vector((0, .3, 1.75)); p = Vector((math.sin(a) * far, .3 - math.cos(a) * far, 1.5)); self.aim(mix((-.3, -2.5, .4), p, q) + kick * .5 + hand, mix((-.5, -1.6, .2), at, q) + kick, 50, 5.6, (0, -.2, 1))


class Stack(Base):
    def __init__(self):
        TR.rnd.seed(3); w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value, w.inputs[1].default_value = srgb('#4a2a28'), .45
        self.had = {}; self.mats(); self.set_(); self.house(); self.split(); self.lights()
        self.lit.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.25; self.lamp.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 9
        self.g = {'walls': self.gw, 'roof': self.gr}; [self.g.__setitem__(k, empty(k, self.h)) for k in ('foot', 'frame', 'water', 'wire', 'unit')]; self.gp.parent = self.g['foot']; self.inside()
        self.spot.parent = self.gw
        self.lab = {}
        for k, off, z, word in FLOORS: e = self.lab[k] = empty('lab', None); [setattr(o, 'parent', e) or setattr(o, 'location', (o['x'], 0, 0)) for o in letters(word, min(.46, 1.70 / TYPE[word]['width']), .10, self.ivory, None, .006)]
        self.w1, self.w2, self.w3, self.w4 = letters('من الأساس', .84, .24, self.ivory, None), letters('لآخر مسمار', .84, .24, self.ivory, None), letters('ONE', 1.70, .30, self.ivory, None), letters('HOUSE', 1.02, .30, self.ivory, None)
        self.rig = empty('lights'); [setattr(o, 'parent', self.rig) for o in (self.key, self.rimr, self.fill, self.wash)]
        self.cam = camera((0, -8, 1.5), (0, 0, 1.4), 50); self.cam.data.dof.use_dof = True
        self.movers = list(self.g.values()) + list(self.lab.values()) + [self.h, self.rig, self.cam] + self.w1 + self.w2 + self.w3 + self.w4

    def inside(self):
        conc = pbr('concL', 'concrete_wall_008', 1.0, value=1.15, sat=.12); g = self.g; C = .085; e = g['foot']
        for x in (-.86, -.20, .44, .86):
            for y in (.10, 1.25) if x < .5 else (-.42, .62): slab('nk', (x - C / 2, y - C / 2, -.42), (x + C / 2, y + C / 2, 0), conc, .004, e); slab('pd', (x - .19, y - .19, -.56), (x + .19, y + .19, -.42), conc, .008, e)
        for y in (.10, 1.25): slab('gb', (-.90, y - .04, -.12), (.48, y + .04, -.02), conc, .004, e)
        slab('gb', (.40, -.46, -.12), (.90, -.38, -.02), conc, .004, e)
        e = g['frame']
        for BB in (BIG, SMALL):
            x0, x1, y0, y1, w = BB['x0'] + .05, BB['x1'] - .05, BB['y0'] + .06, BB['y1'] - .06, BB['w'] - .04
            for x in (x0, x1 - C):
                for y in (y0, y1 - C): slab('col', (x, y, .075), (x + C, y + C, w - .09), conc, .004, e)
            for y in (y0, y1 - C): slab('bm', (x0, y, w - .09), (x1, y + C, w), conc, .004, e)
            for x in (x0, x1 - C): slab('bm', (x, y0 + C, w - .09), (x + C, y1 - C, w), conc, .004, e)
            slab('sl', (x0 + C, y0 + C, w - .05), (x1 - C, y1 - C, w - .01), conc, .003, e)
        steel = bumpy(mat('rebar', '#5b4a42', .55, .7), 200, .5, .001)
        for x in (BIG['x0'] + .05, BIG['x1'] - .05 - C):
            for y in (.06, 1.29 - C): [turned('rb', [(.0001, 0), (.006, 0), (.006, .13), (.0001, .13)], steel, e, seg=10).__setattr__('location', (x + a, y + b, .90)) for a in (.018, .067) for b in (.018, .067)]
        T = lambda pts, r, m, e: sweep('tb', arc([Vector(p) for p in pts], .045, 6), r, m, sides=20, parent=e); e = g['water']
        cold, hot, dr = mat('cold', '#1aa3f0', .3, coat=.5, emit=.35), mat('hot', '#ff8a1f', .3, coat=.5, emit=.35), mat('drain', '#e8edf2', .35)
        T([(-.80, .15, .10), (-.80, .15, 1.02), (-.50, .15, 1.02), (-.50, .15, 1.10)], .026, cold, e); T([(-.80, .15, .34), (.36, .15, .34), (.36, .15, .56)], .020, cold, e); T([(-.50, .15, 1.02), (.20, .15, 1.02), (.20, .15, 1.16)], .020, cold, e); T([(-.80, .15, .20), (-.80, 1.15, .20), (.30, 1.15, .20)], .020, cold, e)
        T([(-.30, .05, 1.14), (-.30, .05, .92), (-.66, .05, .92), (-.66, .05, .46), (.28, .05, .46), (.28, .05, .56)], .018, hot, e); T([(.10, .30, 1.14), (.10, .30, .12), (.70, .10, .10)], .045, dr, e); T([(.42, .30, .52), (.42, .30, .22), (.70, .10, .12), (.86, -.30, .09)], .038, dr, e)
        tk = turned('tank', [(.0001, -.19), (.09, -.19), (.115, -.165), (.115, .165), (.09, .19), (.0001, .19)], mat('tankw', '#f3f5f7', .25, coat=.5), e, seg=64); tk.rotation_euler.y, tk.location = math.pi / 2, (-.42, .15, 1.22)
        for x, y in ((-.80, .15), (.36, .15)): v = turned('vl', [(.0001, 0), (.030, 0), (.034, .006), (.034, .026), (.026, .034), (.0001, .034)], mat('vred', '#d3121f', .35), e, seg=8); v.rotation_euler.x, v.location = math.pi / 2, (x, y - .03, .60 if x < 0 else .44)
        e = g['wire']; el, bd, bk = mat('elec', '#ffd21f', .35, coat=.4, emit=.5), mat('bd', '#f2f4f7', .35), mat('brk', '#1a2436', .4); bulb = mat('bulbL', '#ffdf9a', .3, emit=9)
        slab('bd', (-.24, .02, .46), (.02, .07, .78), bd, .008, e); [slab('br', (-.215 + k * .036, .004, .58), (-.187 + k * .036, .022, .68), bk, .002, e) for k in range(6)]
        for p in ([(-.11, .05, .78), (-.11, .05, .92), (-.84, .05, .92), (-.84, .05, .34)], [(-.11, .05, .92), (-.11, .05, 1.40)], [(-.11, .05, .92), (.42, .05, .92), (.42, 1.2, .92), (.42, 1.2, .40)], [(-.84, .05, .92), (-.84, 1.2, .92), (-.84, 1.2, .40)], [(-.05, .05, .46), (-.05, .05, .20), (.10, -.40, .20), (.84, -.40, .20), (.84, -.40, .62), (.46, -.40, .74)], [(-.55, .05, .92), (-.55, .05, .84)]): T(p, .013, el, e)
        for x, y, z in ((-.11, .05, 1.44), (.46, -.40, .70), (-.55, .05, .79), (.42, .6, .86)): ball('bl', .045, (x, y, z), bulb, e, seg=32); turned('cp', [(.0001, 0), (.022, 0), (.020, .028), (.0001, .030)], self.brass, e, seg=24).location = (x, y, z + .038)
        for x, y, z in ((-.84, .03, .30), (.30, -.42, .20), (.66, -.42, .20)): slab('so', (x - .045, y - .014, z - .04), (x + .045, y + .01, z + .04), bd, .006, e); [slab('sh', (x + s * .015 - .005, y - .0155, z - .005), (x + s * .015 + .005, y - .014, z + .005), bk, 0, e) for s in (-1, 1)]
        u = Studio.__new__(Studio); u.rig, u.dw = empty('urig', g['unit'], (0, .3, .02)), []; u.mats(); u.unit('navy', .80, u.navy, u.navy, 'doors', u.white, u.cer, 'rect', u.gold, 1, u.gold); u.rig.scale = (1.12,) * 3

    def pose(self, t):
        mix = lambda a, b, q: Vector(a).lerp(Vector(b), q); rs = np.random.RandomState(int(t * 48)); op = ease((t - B(OPENS)) / .55); sq = inout((t - B(ALL)) / .5); op = op * (1 - .50 * sq); sl = t - B(SLAM); n = len(FLOORS)
        for i, (k, off, z, word) in enumerate(FLOORS):
            u = min(1, max(0, (t - B(SHUTS) - i * .028) / (B(SLAM) - B(SHUTS) - .17))); q = op * (1 - u ** 3); base = .75 * op * (1 - u ** 3)
            self.g[k].location.z = off * q; e = self.lab[k]; p = back((t - B(FLOOR + i) + .06) / .24, 2.4) * (1 - inout((t - B(ALL) + .1) / .2)); e.scale = (max(.001, p),) * 3; e.location = (0, -.62, z * op + .02); e.rotation_euler = (math.pi / 2, 0, 0) if 0 else (0, 0, .0); show(tree(e), p > .001)
        shut = t < B(OPENS) or sl >= 0; self.g['unit'].scale = (1, 1, 1); show([o for k in ('foot', 'frame', 'water', 'wire', 'unit') for o in tree(self.g[k]) if o.parent != self.gp and o != self.gp], not shut); show(tree(self.gp), True)
        pr = (.05 * math.exp(-sl * 9) * math.cos(sl * 34) if sl > 0 else 0) + (.045 * inout(t / B(OPENS)) if t < B(OPENS) else 0); self.h.scale = (1 + pr * .5, 1 + pr * .5, 1 - pr); self.spot.data.energy = 3.2 if shut else 1.5
        a = -.10 + .02 * t if t < B(SLAM) else -.10 + .035 * (t - B(SLAM))
        def word(obs, t0, z, y=2.1, t1=1e9):
            for k, o in enumerate(obs):
                q = back((t - t0 - k * .03) / .32) * (1 - inout((t - t1) / .24)); o.location = (o['x'] * 1.03 * math.cos(a) - (y - .3) * math.sin(a), .3 + (y - .3) * math.cos(a) + o['x'] * math.sin(a), z - 4.6 * (1 - q)); o.rotation_euler = Euler((math.pi / 2 - .5 * (1 - min(1, q)), 0, a)); o.hide_render = t < t0 - .04 or t > t1 + .24
        word(self.w1, B(W1), 3.02, 2.35, B(AWAY)); word(self.w2, B(W2), 1.92, 2.1, B(AWAY)); word(self.w3, B(NAME), 2.80, 2.4); word(self.w4, B(NAME + 1), 1.64, 2.15)
        f = (t - B(FLOOR)) / BEAT; i = min(n - 1, max(0, int(math.floor(f + 1e-6)))); s = ease(min(1, max(0, (f - i) / .62))); mid = lambda j: FLOORS[j][2] - .38; zf = mid(0) if f < 0 else mid(max(0, i - 1)) + (mid(i) - mid(max(0, i - 1))) * s
        op1 = inout((t - B(OPENS)) / .5); z = 1.75 + (zf - 1.75) * op1; far = 8.2 + (6.3 - 8.2) * op1; z = z + (3.30 - z) * sq; far = far + (12.6 - far) * sq; c = ease((t - B(SLAM) + .22) / .40); z = z + (2.02 - z) * c; far = far + (8.3 - .10 * max(0, sl) - far) * c
        kick = Vector((rs.normal(), 0, rs.normal())) * ((.09 * math.exp(-sl * 7) if sl > 0 else 0) + (.05 * math.exp(-(t - B(OPENS)) * 9) if t > B(OPENS) else 0) + (.012 * math.exp(-(f - i) * 9) if 0 <= f < n else 0)); hand = Vector((math.sin(t * 1.3) * .012, 0, math.sin(t * 1.7 + 1) * .010))
        self.rig.location.z = max(0, z - 1.75) * (1 - c); sw = a - .16 * op1 * (1 - sq) * (1 - c) * math.cos(f * .9); p = Vector((math.sin(sw) * far, .3 - math.cos(sw) * far, z + .42 * op1 * (1 - c) - .30 * (1 - op1) - .45 * c)); self.aim(p + kick * .5 + hand, Vector((0, .3, z)) + kick, 50, 5.6, (0, -.1, z))


if __name__ == '__main__':
    out, pct, samples, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; arg = sys.argv[5] if len(sys.argv) > 5 else '1'
    for one in names.split(','):
        os.makedirs(f'{out}/{one}', exist_ok=True); R.setup(pct, samples); sc = bpy.context.scene; sc.render.fps = 24; sc.view_settings.view_transform, sc.view_settings.look = 'Khronos PBR Neutral', 'None'
        sc.render.use_motion_blur, sc.render.motion_blur_shutter, sc.render.motion_blur_position = True, .5, 'START'; n = round(B(TO[one]) * 24) - round(B(FROM[one]) * 24); Trend.tm = None; del Trend.tm; t0 = time.time()
        TR.RED = '#e0000e'
        if one == 'a': TR.FPS = 24 * BEAT / .5; s = Trend(f'{out}/a'); s.keys(); step = lambda f: sc.frame_set(f + 1)
        else: s = Bricks() if one == 'b' else Stack(); step = lambda f: s.frame(f / 24)
        print(one, 'built', round(time.time() - t0, 1), n, flush=True)
        for f in ([int(x) for x in arg[2:].split(',')] if arg.startswith('f=') else range(int(arg) - 1, n, int(arg))):
            p = f'{out}/{one}/f{f:04d}.png'
            if f < n and not os.path.exists(p): t0 = time.time(); step(f); render(p); print(one, f, round(time.time() - t0, 1), flush=True)
