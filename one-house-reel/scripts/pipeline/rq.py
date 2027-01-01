"""Renders the films in date order, two workers per film, resuming; stops when one film is ready (its name goes to <work>/up/ready.txt)."""
import re, subprocess, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); os.chdir(ROOT)
UP = os.path.join(os.environ.get('FILM_TMP') or f'{ROOT}/.work', 'up'); READY = f'{UP}/ready.txt'
# shots with fast motion are drawn on every frame, the others on every other one
FAST = {'power_trip': 'hook panel switch bulb wire walls meter', 'garden': 'hook turf plant grow stone swing', 'shop': 'hook sign cup skin count kit', 'kids': 'hook paint mark four nine teen', 'ac': 'hook unit grille lid cu duct', 'lobby': 'hook steps walls lift boxes', 'column': 'hook bars ties form rise', 'path': 'hook gravel sand pave plant', 'tower': 'hook rise lives brick skin'}
ONLY = {'power_trip': ['walls', 'meter']}   # the other shots are already in public/reels


def shots(f):
    t = open(f'scripts/film/{f}.py').read(); t = t[t.rindex('SHOTS = {'):]
    return [(a, round(float(b) * 24)) for a, b in re.findall(r"'(\w+)': \(([\d.]+)", t) if a in ONLY.get(f, [a])]


def need(f):
    return {a: [q for q in range(0, n, 1 if a in FAST[f].split() else 2) if not os.path.exists(f'{UP}/{f}/{a}/f{q:04d}.png')] for a, n in shots(f)}


os.makedirs(UP, exist_ok=True)
for f in FAST:
    done = open(READY).read().split() if os.path.exists(READY) else []
    if f in done: continue
    left = {a: q for a, q in need(f).items() if q}; A, B, w, P = [], [], [0, 0], []
    for a in sorted(left, key=lambda k: -len(left[k])):
        i = w[0] > w[1]; (B if i else A).append(a); w[i] += len(left[a])
    for tag, L in (('a', A), ('b', B)):
        fast, slow = (','.join(x for x in L if (x in FAST[f].split()) == k) for k in (True, False))
        cmd = ' ; '.join(f'python3 scripts/film/{f}.py {UP}/{f} 60 7 {n} {st}' for n, st in ((fast, 1), (slow, 2)) if n)
        if cmd: P.append(subprocess.Popen(cmd, shell=True, stdout=open(f'{UP}/{f}-{tag}.log', 'a'), stderr=subprocess.STDOUT))
    for p in P: p.wait()
    if any(need(f).values()): print('INCOMPLETE', f); sys.exit(1)
    open(READY, 'a').write(f + '\n'); print('ready', f, flush=True); sys.exit(0)
