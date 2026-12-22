"""Download the CC0 Poly Haven assets the film uses into assets/ph (not committed). python3 scripts/film/fetch.py"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(__file__), '../../assets/ph')
MODELS = 'mid_century_lounge_chair modern_wooden_cabinet modern_ceiling_lamp_01 coffee_table_round_01 pachira_aquatica_01 ceramic_vase_03 ladder_sectioned_01 jacaranda_tree'.split()
TEX = 'herringbone_parquet walnut_veneer red_brick_03 concrete_floor_worn_001 concrete_wall_008 poly_wool_herringbone marble_01 grey_plaster_02 leafy_grass concrete_pavement white_plaster_rough_01'.split()
HDRI = ['sunset_jhbcentral', 'belfast_sunset_puresky']


def get(url, path):
    if os.path.exists(path):
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    subprocess.run(['curl', '-sf', '-m', '120', '--retry', '3', '-A', 'asset-fetch/1.0', url, '-o', path], check=True)


def api(n):
    return json.loads(subprocess.run(['curl', '-sf', '-A', 'asset-fetch/1.0', f'https://api.polyhaven.com/files/{n}'], capture_output=True, check=True).stdout)


def jobs(n):
    f = api(n)
    if n in MODELS:
        g = f['gltf']['2k']['gltf']
        return [(g['url'], f'{ROOT}/{n}/{n}.gltf')] + [(v['url'], f'{ROOT}/{n}/{k}') for k, v in g['include'].items()]
    if n in HDRI:
        return [(f['hdri']['4k']['hdr']['url'], f'{ROOT}/{n}.hdr')]
    return [(f[k]['2k']['jpg']['url'], f'{ROOT}/{n}/{o}.jpg') for k, o in (('Diffuse', 'diff'), ('Rough', 'rough'), ('nor_gl', 'nor')) if k in f]


with ThreadPoolExecutor(8) as ex:
    todo = [j for js in ex.map(jobs, MODELS + TEX + HDRI) for j in js]
    list(ex.map(lambda j: get(*j), todo))
print(len(todo), 'files')
