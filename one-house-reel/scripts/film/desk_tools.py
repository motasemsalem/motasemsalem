"""The tools on the engineer's table, each seen from straight above on nothing: public/reels/same/tools/<name>.png

    python3 scripts/film/desk_tools.py <name>,...
"""
import sys
import room as R
from trend import *

OUT = f'{ROOT}/public/reels/same/tools'
cyl = lambda n, r, a, b, m, g, seg=48: sweep(n, [a, b], r, m, sides=seg, parent=g)


def cone(m, g, r0, r1, x0, x1, seg=36): o = turned('cone', [(.0001, 0), (r0, 0), (r1, x1 - x0), (.0001, x1 - x0)], m, g, seg=seg); o.rotation_euler.y, o.location = math.pi / 2, (x0, 0, 0); return o


def pencil(g):      # its point at the origin, lying to the right
    cone(mat('lead', '#23262c', .4), g, .0015, .008, 0, .035); cone(timber('pw', .5, 1.2, .5), g, .008, .040, .035, .17); cone(mat('pb', '#e1071a', .3, coat=.6), g, .040, .040, .17, 1.25, 6); cone(mat('pf', '#c9ced4', .25, 1), g, .041, .041, 1.25, 1.36); [cone(mat('pf2', '#8d949b', .3, 1), g, .043, .043, x, x + .012) for x in (1.27, 1.30, 1.33)]; cone(mat('pe', '#e58a8a', .7), g, .038, .034, 1.36, 1.46); return 1.6, .4, (.73, 0)


def compass(g):     # needle at the origin, lead at x .62
    st = mat('cst', '#cfd5dc', .22, 1); dk = mat('cdk', '#15305c', .35, coat=.5)
    for a, b in (((0, 0), (.31, 1.05)), ((.62, 0), (.31, 1.05))):
        A, B = Vector((*a, 0)), Vector((*b, .03)); cyl('l', .008, A, A.lerp(B, .22), st, g); cyl('l', .024, A.lerp(B, .20), A.lerp(B, .55), dk, g); cyl('l', .019, A.lerp(B, .55), B, st, g); cyl('l', .030, A.lerp(B, .53), A.lerp(B, .58), st, g)
    turned('hg', [(.0001, 0), (.062, 0), (.062, .05), (.05, .06), (.0001, .06)], st, g).location = (.31, 1.05, 0); turned('hs', [(.0001, 0), (.026, 0), (.026, .075), (.0001, .075)], dk, g).location = (.31, 1.05, 0); cyl('h', .020, (.31, 1.08, .03), (.31, 1.28, .03), st, g); cyl('sc', .007, (.13, .46, .03), (.49, .46, .03), st, g); turned('sw', [(.0001, -.02), (.035, -.02), (.035, .02), (.0001, .02)], st, g).location = (.31, .46, .04); return 1.0, 1.5, (.31, .62)


def square(g):      # right angle at the origin
    m = mat('sq', '#ffc21f', .15, coat=1); q = m.node_tree.nodes['Principled BSDF'].inputs; q['Alpha'].default_value = .72; k = mat('sqk', '#3a2a05', .6)
    out, inn = [(0, 0), (1.5, 0), (0, 1.5)], [(.20, .20), (1.02, .20), (.20, 1.02)]; v = [(x, y, z) for z in (0, .02) for p in (out, inn) for x, y in p]; f = []
    for i in range(3): j = (i + 1) % 3; f += [(6 + i, 6 + j, 9 + j, 9 + i), (i, 3 + i, 3 + j, j), (i, j, 6 + j, 6 + i), (3 + j, 3 + i, 9 + i, 9 + j)]
    mesh('sq', v, f, m, g, smooth=False)
    for i in range(1, 53): L = .07 if i % 10 == 0 else .05 if i % 5 == 0 else .03; [slab('t', a, b, k, 0, g) for a, b in (((.04 + i * .025, 0, .0205), (.043 + i * .025, L, .022)), ((0, .04 + i * .025, .0205), (L, .043 + i * .025, .022)))]
    return 1.7, 1.7, (.75, .75)


def ruler(g):
    m, k, r = mat('rl', '#f7f4ec', .35, coat=.4), mat('rk', '#1a2436', .6), mat('rr', '#e1071a', .4); slab('r', (0, 0, 0), (2.4, .20, .03), m, .006, g); slab('rs', (0, .092, .03), (2.4, .108, .033), r, 0, g)
    for i in range(1, 118): L = .06 if i % 10 == 0 else .045 if i % 5 == 0 else .026; slab('t', (.02 + i * .02, 0, .0302), (.0226 + i * .02, L, .032), k, 0, g); slab('t', (.02 + i * .02, .2 - L, .0302), (.0226 + i * .02, .2, .032), k, 0, g)
    return 2.6, .4, (1.2, .1)


def mug(g):
    w, c = mat('mw', '#0b3f8a', .2, coat=1), mat('mc', '#3b1d0e', .08, coat=1); turned('m', [(.0001, 0), (.25, 0), (.30, .06), (.31, .6), (.285, .6), (.275, .08), (.0001, .06)], w, g); turned('c', [(.0001, .50), (.28, .50), (.28, .51), (.0001, .51)], c, g); sweep('h', arc([(.29, 0, .48), (.50, 0, .48), (.50, 0, .16), (.28, 0, .16)], .08, 6), .035, w, sides=24, parent=g); turned('s', [(.0001, -.03), (.44, -.03), (.50, .01), (.49, .02), (.43, -.01), (.0001, -.01)], mat('ms', '#f4f1ea', .25, coat=.8), g); return 1.25, 1.25, (0, 0)


def rolls(g):
    for i, (y, z, c) in enumerate(((0, .09, '#1659ab'), (.19, .09, '#f1ede2'), (.095, .25, '#1c6cc9'))): o = turned('rl', [(.07, 0), (.092, 0), (.092, 1.7), (.07, 1.7)], mat('pp' + c, c, .8), g); o.rotation_euler.y, o.location = math.pi / 2, (0, y, z); q = turned('bd', [(.0921, 0), (.096, 0), (.096, .05), (.0921, .05)], mat('band', '#e1071a', .5), g); q.rotation_euler.y, q.location = math.pi / 2, (.8 + .06 * i, y, z)
    return 1.9, .6, (.85, .1)


def eraser(g): slab('e', (0, 0, 0), (.42, .2, .1), mat('ew', '#f6f3ee', .7), .02, g); slab('e2', (.14, -.004, -.002), (.43, .204, .104), mat('eb', '#0b3f8a', .5), .012, g); return .6, .4, (.21, .1)


def tape(g): a = R.asset('measuring_tape_01', (0, 0, 0), 0, 6); a.parent = g; return 1.2, 1.2, (0, 0)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[1].split(','):
        R.setup(100, 24); sc = bpy.context.scene; sc.render.film_transparent = True; sc.view_settings.view_transform, sc.view_settings.look = 'Khronos PBR Neutral', 'None'; sc.render.image_settings.color_mode = 'RGBA'
        g = empty('g'); w, h, c = globals()[n](g); k = 520; sc.render.resolution_x, sc.render.resolution_y = int(w * k), int(h * k); wd = sc.world.node_tree.nodes['Background']; wd.inputs[0].default_value, wd.inputs[1].default_value = srgb('#dfe8f5'), .7
        cam = camera((*c, 6), (*c, 0), 50); cam.rotation_euler = (0, 0, 0); cam.data.type, cam.data.ortho_scale = 'ORTHO', max(w, h); light('k', 'AREA', (-3, 3, 4), (.4, .3, 0), 260, .8, '#fff1dc'); light('f', 'AREA', (3, -2, 4), (.4, .3, 0), 60, 3, '#dbe8ff'); render(f'{OUT}/{n}.png'); print(n, 'ok')
