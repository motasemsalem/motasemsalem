"""sched.py <post id> <day of January> | sched.py swap: dates a post at 21:00 Cairo on the calendar. swap moves spot-guess and spot-order from 11/12 to 30/31 January."""
import json, os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..')); os.chdir(ROOT); C = 'social/calendar.json'
pub = lambda *a: subprocess.run([sys.executable, 'social/publish.py', *a], check=True)


def put(pid, day):
    raw = open(C).read(); cal = json.loads(raw); at = f'2027-01-{int(day):02d}T21:00:00+02:00'
    if any(i['at'] == at and i['id'] != pid for i in cal): raise SystemExit(f'{at} is taken: ' + next(i['id'] for i in cal if i['at'] == at))
    if any(i['id'] == pid for i in cal): raise SystemExit(f'{pid} is already on the calendar')
    cal.append({'id': pid, 'at': at, 'facebook': None, 'instagram': None}); cal.sort(key=lambda i: i['at'])
    json.dump(cal, open(C, 'w'), ensure_ascii=False, indent=2 if '\n  {' in raw else 1 if '\n {' in raw else None)
    if raw.endswith('\n'): open(C, 'a').write('\n')


if sys.argv[1] == 'swap':
    for pid, day in (('reel-spot-guess', 30), ('reel-spot-order', 31)):
        pub('cancel', pid); put(pid, day)
else: put(*sys.argv[1:3])
pub('run')
ids = ['reel-spot-guess', 'reel-spot-order'] if sys.argv[1] == 'swap' else [sys.argv[1]]
for i in json.load(open(C)):
    if i['id'] in ids:
        print(i)
        if i['facebook'] is None: raise SystemExit('NOT in the Facebook queue')
