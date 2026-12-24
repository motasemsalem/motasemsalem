"""Turns words into flat outlines for Blender (shaped Arabic included; Blender cannot shape it itself).

    python3 scripts/film/type3d.py <font.ttf> <out.json> <word> [word ...]
Each word: Latin gives one shape per letter, Arabic one shape for the joined word. Units: capital height = 1 (Arabic: the word's own height).
"""
import json, sys
import uharfbuzz as hb
from shapely.geometry import Polygon
from shapely.ops import unary_union


def outline(font, gid):
    rings, cur = [], []
    def q(p0, *c):
        n = 10
        for i in range(1, n + 1):
            t = i / n
            if len(c) == 2: cur.append(tuple((1-t)**2*a + 2*t*(1-t)*b + t*t*d for a, b, d in zip(p0, *c)))
            else: cur.append(tuple((1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*d + t**3*e for a, b, d, e in zip(p0, *c)))
    f = hb.DrawFuncs()
    f.set_move_to_func(lambda x, y, d: (cur.clear(), cur.append((x, y)))); f.set_line_to_func(lambda x, y, d: cur.append((x, y)))
    f.set_quadratic_to_func(lambda a, b, x, y, d: q(cur[-1], (a, b), (x, y))); f.set_cubic_to_func(lambda a, b, c, e, x, y, d: q(cur[-1], (a, b), (c, e), (x, y)))
    f.set_close_path_func(lambda d: rings.append(list(cur)))
    font.draw_glyph(gid, f)
    g = Polygon()
    for r in rings:      # inner rings are cut out, whichever way they run
        if len(r) > 3: g = g.symmetric_difference(Polygon(r).buffer(0))
    return g


def word(face, text):
    font = hb.Font(face); b = hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(font, b)
    x, out = 0, []
    for i, p in zip(b.glyph_infos, b.glyph_positions):
        from shapely.affinity import translate
        out.append(translate(outline(font, i.codepoint), x + p.x_offset, p.y_offset)); x += p.x_advance
    if b.direction == 'rtl': out = [unary_union([o.buffer(1) for o in out]).buffer(-1)]
    return [o for o in out if not o.is_empty]


if __name__ == '__main__':
    face, res = hb.Face(hb.Blob.from_file_path(sys.argv[1])), {}
    for w in sys.argv[3:]:
        gs = word(face, w); b = unary_union(gs).bounds; k = 1 / (b[3] - b[1])
        pts = lambda r: [[round((x - (b[0] + b[2]) / 2) * k, 5), round((y - b[1]) * k, 5)] for x, y in list(r.simplify(1.0).coords)[:-1]]
        res[w] = {'width': round((b[2] - b[0]) * k, 4), 'shapes': [[{'out': pts(p.exterior), 'in': [pts(h) for h in p.interiors]} for p in getattr(g, 'geoms', [g])] for g in gs]}
        print(w, res[w]['width'], len(gs))
    try: old = json.load(open(sys.argv[2]))
    except FileNotFoundError: old = {}
    json.dump({**old, **res}, open(sys.argv[2], 'w'), ensure_ascii=False)
