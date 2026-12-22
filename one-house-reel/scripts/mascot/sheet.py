"""Character sheet stills: python3 scripts/mascot/sheet.py <out dir> [pct]"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from beeto import *
out, pct = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 40
reset(samples=40, pct=pct)
studio('#0f4488')
b = Beeto()
camera((0, -9.2, 2.1), (0, 0, 1.62), 58)
PI = math.pi
shots = {
    'wave': dict(turn=.12, head=(0, .08, .05), smile=1, open_=.55, right=dict(at=(.86, -.18, 1.62), rot=(0, PI - .35, 0), curl=.02, thumb=.8), left=dict(at=(-.55, -.12, .72), rot=(0, .5, 0), curl=.6), brow=(.5, .6)),
    'side': dict(turn=.75, head=(0, 0, 0), smile=.7),
    'point': dict(turn=-.1, head=(0, -.07, -.05), smile=.5, open_=.3, wide=.8, right=dict(at=(.78, -.42, 1.28), rot=(-1.1, PI / 2 + .5, 0), curl=1, point=True, thumb=.1), brow=(.9, .1), look=(.5, 0)),
}
for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else shots):
    b.pose(**shots[n])
    render(f'{out}/{n}.png')
