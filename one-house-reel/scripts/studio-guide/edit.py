"""The cut of the three studio films, on the voice's clock: writes src/motion/studios.json (boxes and paths come from the filming log).

    python3 scripts/studio-guide/edit.py <dir with kitchen/ wardrobe/ home/>
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]
# shots: id, when it is touched, playback rate. zooms: from, to, how close, which height of the phone stays put (%)
FILMS = {
    'kitchen': dict(url='onehouse-eg.web.app/studio/kitchen', hook=['صمّم مطبخك', 'من موبايلك'], open='orbit', hookEnd=3.6, site=3.75, page=4.65, order=[26.95, [16, 662, 175, 48]], card=27.75, end=30.6,
        shots=[('wide', 5.05), ('door', 6.55), ('window', 7.5), ('next1', 8.75), ('washer', 10.15), ('washon', 10.75), ('next2', 13.3), ('ell', 14.9), ('u', 15.65), ('two', 16.6), ('back', 17.6), ('room', 18.25), ('colors', 19.95), ('beige', 20.7), ('top', 21.15), ('stone', 21.6), ('down', 22.2), ('doors', 22.85), ('orbit', 24.15, 1.3)],
        steps=[(4.75, 'اكتب المساحة'), (8.55, 'حدّد الأجهزة'), (13.1, 'جرّب الترتيب'), (19.85, 'غيّر الألوان'), (22.15, 'افتح الضلف'), (25.65, 'اطلب معاينة')],
        zooms=[(6.3, 8.4, .07, 30), (11.1, 13.0, .16, 12), (14.8, 17.8, .06, 25), (18.6, 19.8, .06, 34), (22.4, 25.6, .07, 30)]),
    'wardrobe': dict(url='onehouse-eg.web.app/studio/furniture/wardrobe', short='onehouse-eg.web.app/design', hook=['دولاب على مقاسك', 'من موبايلك'], open='orbit', hookEnd=3.2, site=3.35, page=4.2, order=[24.05, [16, 662, 175, 48]], card=24.75, end=27.6,
        shots=[('slide', 6.7), ('mirror', 7.6), ('hinge', 8.4), ('next1', 8.8), ('wide', 9.2, 1.5), ('tall', 9.95, 1.5), ('deep', 10.6, 1.3), ('next2', 11.35), ('two', 13.2), ('col', 14.6), ('long', 15.5), ('next3', 17.0, 1.6), ('beige', 17.8), ('grip', 18.4), ('gold', 18.8), ('down', 19.2, 1.4), ('doors', 19.7), ('orbit', 20.8, 1.25)],
        steps=[(4.35, 'اختار النوع'), (8.75, 'حدّد المقاس'), (11.35, 'قسّمه من جوّه'), (17.05, 'غيّر الألوان'), (19.25, 'افتحه ولفّه'), (22.85, 'اطلبه')],
        zooms=[(6.4, 8.3, .05, 25), (11.8, 16.7, .13, 15), (19.7, 22.8, .07, 30)]),
    'home': dict(url='onehouse-eg.web.app/design', hook=['فرش بيتك كله', 'على مقاسك'], open='list', hookEnd=3.3, site=None, page=0, order=[23.35, [34, 474, 330, 50]], card=24.35, end=28.0,
        shots=[('bed', 3.35), ('bedwood', 5.2), ('sofa', 6.05), ('sofau', 7.8), ('tv', 8.65), ('tvwall', 11.05), ('dining', 12.4), ('round', 14.25), ('kids', 15.0), ('loft', 17.15), ('kidscol', 18.75), ('add', 20.3), ('mine', 21.4), ('scrollmine', 21.85, 1.5)],
        steps=[(3.35, 'السرير'), (6.05, 'الركنة'), (8.65, 'التليفزيون'), (12.4, 'السفرة'), (15.0, 'أوضة الأطفال'), (18.6, 'ضيفه لبيتي'), (21.45, 'طلب واحد')],
        zooms=[(4.0, 5.95, .08, 25), (6.6, 8.55, .08, 25), (9.4, 12.3, .08, 25), (13.0, 14.9, .08, 25), (15.7, 18.4, .08, 25), (22.4, 24.2, .05, 40)]),
}
out = {}
for name, f in FILMS.items():
    log = json.load(open(f'{D}/{name}/log.json'))
    f['shots'] = [dict(id=s[0], at=s[1], rate=s[2] if len(s) > 2 else 1, n=log[s[0]]['frames'], box=log[s[0]]['box'], path=log[s[0]]['path'], cut=not os.path.exists(f'{D}/{name}/{s[0]}/pre.jpg')) for s in f['shots']]; f['openN'] = log[f['open']]['frames']
    out[name] = f
json.dump(out, open(HERE + '/../../src/motion/studios.json', 'w'), ensure_ascii=False, indent=1); print({k: len(v['shots']) for k, v in out.items()})
