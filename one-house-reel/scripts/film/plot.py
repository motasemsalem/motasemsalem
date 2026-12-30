"""What the January building films share (stairs.py, tank.py, facade.py): the plot and its neighbours, brickwork, props, daylight that can turn to night."""
from build import *
from games import main, mixv


class Plot(Build):
    def __init__(self, ground=True, yard=True):
        sky('hilltop_construction', float(os.environ.get('SUN', -48)))
        self.haze(); nt = bpy.context.scene.world.node_tree
        self.real = nt.nodes['Background']; self.seen = next(q for q in nt.nodes if q.type == 'MIX_SHADER').inputs[2].links[0].from_node
        self.mats(); self.bricks_()
        if ground: self.ground(); self.land(0); show(self.lime + self.pegs, False)
        if yard: self.yard(); self.ladder.location = (0, 0, -50)
        self.street(); self.night(0)
        self.cam = camera((-3.4, -5, 1.6), (0, 0, 1), 35); self.cam.data.dof.use_dof = True

    def night(self, k):
        self.real.inputs[1].default_value = .8 * (1 - k) + .045 * k; self.seen.inputs[1].default_value = 1.5 * (1 - k) + .035 * k

    def bricks_(self):
        self.proto = []
        for i in range(4):
            o = slab('brick', (-BL / 2, -BD / 2, -BH / 2), (BL / 2, BD / 2, BH / 2), self.brk, .0035)
            me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
            for v in me.vertices: v.co += Vector((noise.noise(v.co * 22 + Vector((i * 9, 0, 0))), noise.noise(v.co * 22 + Vector((0, i * 9, 3))), noise.noise(v.co * 22 + Vector((5, 0, i * 9))))) * .0028
            o.modifiers.clear(); o.data = me; o.location = (0, 0, -50); self.proto.append(o)

    def wall(self, kind, a0, a1, at, z0, z1, holes=(), seed=1):
        """Running-bond brickwork between a0 and a1, centred on 'at'; holes are (a0, a1, z0, z1). Returns [(course height, [bricks, bed])]."""
        r = random.Random(seed); rows = []; n = round((z1 - z0) / (BH + J)); st = (z1 - z0) / n
        for k in range(n):
            z = z0 + st * (k + .5); segs = [(a0, a1)]
            for h in holes:
                if h[2] < z < h[3]: segs = [q for a, b in segs for q in ((a, min(b, h[0])), (max(a, h[1]), b)) if q[1] - q[0] > .02]
            obs = []
            for a, b in segs:
                p = a - (BL + J) * (.5 if k % 2 else 0) + ((a0 - a) % (BL + J))
                while p < b:
                    lo, hi = max(p, a) + J / 2, min(p + BL + J, b) - J / 2; p += BL + J
                    if hi - lo < .02: continue
                    c = (lo + hi) / 2; q = copy(self.proto[r.randrange(4)], (c, at + r.gauss(0, .0015), z) if kind == 'x' else (at + r.gauss(0, .0015), c, z), (r.gauss(0, .005), r.gauss(0, .004), (0 if kind == 'x' else math.pi / 2) + r.gauss(0, .004)))
                    q.scale.x = (hi - lo) / BL; obs.append(q)
                e = BD / 2 - .009
                obs.append(slab('bed', (a, at - e, z - st / 2) if kind == 'x' else (at - e, a, z - st / 2), (b, at + e, z + st / 2) if kind == 'x' else (at + e, b, z + st / 2), self.mortar, .001))
            rows.append((z, obs))
        return rows

    def propped(self, x, y, h, z0=0):
        g = empty('prop', None, (x, y, z0)); m = min(1.55, h * .62)
        slab('pl', (-.06, -.06, 0), (.06, .06, .008), self.prop, .001, g)
        sweep('o', [(0, 0, .005), (0, 0, m)], .030, self.prop, sides=14, parent=g); sweep('i', [(0, 0, m - .05), (0, 0, h - .008)], .024, self.galv, sides=14, parent=g)
        lathe('nut', [(.03, m - .05), (.046, m - .05), (.046, m + .02), (.03, m + .02)], self.galv, g, 14); sweep('h', [(-.12, 0, m - .015), (.12, 0, m - .015)], .008, self.galv, sides=8, parent=g)
        slab('hd', (-.07, -.07, h - .008), (.07, .07, h), self.prop, .001, g)
        return g

    def lamp(self, at, to, e, size=.12, col='#ffc98a'):
        return light('lamp', 'AREA', at, to, e, size, col)


def own(m, k=23):
    """Ties a world-space pattern to each piece, so it travels with the piece and no two are alike."""
    n, l = m.node_tree.nodes, m.node_tree.links
    co, oi, ad, mu = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeObjectInfo'), n.new('ShaderNodeVectorMath'), n.new('ShaderNodeMath')
    mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = k; l.new(oi.outputs['Random'], mu.inputs[0]); l.new(co.outputs['Object'], ad.inputs[0]); l.new(mu.outputs[0], ad.inputs[1])
    for q in [q for q in n if q.type == 'NEW_GEOMETRY']:
        for w in list(q.outputs['Position'].links): l.new(ad.outputs[0], w.to_socket)
    return m


def swap(obs, a, b):
    """One material for another on a list of objects."""
    for o in obs:
        for s in o.material_slots:
            if s.material == a: s.material = b


def seq(items, p, soft=0):
    """Shows the first p of a list, in order."""
    n = len(items)
    for i, o in enumerate(items): show(tree(o), p > i / n + 1e-6)
