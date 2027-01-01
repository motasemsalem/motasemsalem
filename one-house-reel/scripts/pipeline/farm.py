"""farm.py <film> [shot,shot]: for a second machine. Installs what the film needs, draws every frame of every shot with two workers,
encodes each shot when it is complete and pushes it to the branch claude/render-<film>. Run it again to resume.
With a list of shots only those are drawn, by one worker (the garden needs 7.5 GB a worker once the tree is in)."""
import glob, os, re, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); os.chdir(ROOT)
F = sys.argv[1]; UP = f"{os.environ.get('FILM_TMP') or ROOT + '/.work'}/up/{F}"; OUT = f'public/reels/{F}'; BR = f'claude/render-{F}'; PUSH = os.environ.get('PUSH', '1') == '1'
V = 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,tpad=stop_mode=clone:stop_duration=0.5'


def sh(c, tries=1):
    for i in range(tries):
        if subprocess.run(c, shell=True).returncode == 0: return True
        if i + 1 < tries: time.sleep(5 * 2 ** i)
    return False


if subprocess.run('python3 -c "import bpy, scipy, PIL"', shell=True, stderr=subprocess.DEVNULL).returncode: assert sh('pip install -q bpy scipy pillow numpy', 3)
if not sh('command -v ffmpeg >/dev/null'): assert sh('apt-get update -qq && apt-get install -y -qq ffmpeg', 2)
assert sh('python3 scripts/film/fetch.py > /tmp/fetch.log 2>&1', 3), 'assets: see /tmp/fetch.log'
t = open(f'scripts/film/{F}.py').read(); t = t[t.rindex('SHOTS = {'):]; SH = {a: round(float(b) * 24) for a, b in re.findall(r"'(\w+)': \(([\d.]+)", t)}
if len(sys.argv) > 2: SH = {a: SH[a] for a in sys.argv[2].split(',')}
os.makedirs(UP, exist_ok=True); os.makedirs(OUT, exist_ok=True); sent = set()
have = lambda a: len(glob.glob(f'{UP}/{a}/f*.png'))


def send():
    for a, n in SH.items():
        if a in sent or have(a) < n or time.time() - max(map(os.path.getmtime, glob.glob(f'{UP}/{a}/f*.png'))) < 8: continue
        assert sh(f'ffmpeg -v error -y -framerate 24 -i {UP}/{a}/f%04d.png -vf "{V}" -pix_fmt yuv420p -crf 17 -movflags +faststart {OUT}/{a}.mp4'); sent.add(a)
        if PUSH: sh(f'git add --sparse -f {OUT}/{a}.mp4; git diff --cached --quiet || git commit -qm "{F}: shot {a}"'); sh(f'git push -q origin HEAD:refs/heads/{BR}', 5)
        print('shot done', a, flush=True)


L = [[], []]; w = [0, 0]; P = []
for a in sorted((a for a in SH if have(a) < SH[a]), key=lambda a: have(a) - SH[a]): i = w[0] > w[1] and len(sys.argv) < 3; L[i].append(a); w[i] += SH[a] - have(a)
for i, l in enumerate(L):
    if l: P.append(subprocess.Popen(f'python3 scripts/film/{F}.py {UP} 60 7 {",".join(l)} 1', shell=True, stdout=open(f'{UP}/w{i}.log', 'a'), stderr=subprocess.STDOUT))
k = 0
while True:
    live = any(p.poll() is None for p in P); send()
    if k % 30 == 0: print(time.strftime('%H:%M'), sum(map(have, SH)), '/', sum(SH.values()), flush=True)
    if not live: time.sleep(9); send(); break
    time.sleep(20); k += 1
print('FILM COMPLETE' if len(sent) == len(SH) else f'INCOMPLETE, missing {set(SH) - sent}: run again', F, flush=True); sys.exit(len(sent) != len(SH))
