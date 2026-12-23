"""Download the CC0 Poly Haven assets the film uses into assets/ph (not committed). python3 scripts/film/fetch.py"""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.path.dirname(__file__), '../../assets/ph')
MODELS = 'mid_century_lounge_chair modern_wooden_cabinet modern_ceiling_lamp_01 coffee_table_round_01 pachira_aquatica_01 ceramic_vase_03 ladder_sectioned_01 jacaranda_tree cement_bag trowel_01 rusted_spade_01 sledgehammer_01 wooden_ladder Barrel_01 wooden_bucket_01 measuring_tape_01 pliers portable_generator cross_pein_hammer handsaw_wood plastic_crate_01 hand_plane_no4 namaqualand_stones_01 shrub_01 wooden_bucket_02 plastic_broom exterior_aircon_unit shrub_03 shrub_04 painted_wooden_bench grass_medium_01 bench_vice_01 wooden_hammer_01 flathead_screwdriver steel_frame_shelves_01 wooden_crate_01 lubricant_spray tool_cart'.split()
TEX = 'herringbone_parquet walnut_veneer red_brick_03 concrete_floor_worn_001 concrete_wall_008 poly_wool_herringbone marble_01 grey_plaster_02 leafy_grass concrete_pavement white_plaster_rough_01 plywood wood_planks_dirt rough_plaster_brick_02 brown_mud_dry excavated_soil_wall sandy_gravel_02 coast_sand_01 rusty_metal_02 dirt_floor concrete_floor_02 concrete_wall_005 wood_plank_wall gravel_concrete_03 brick_wall_003 bitumen rough_plaster_03 stone_brick_wall_001 plaster_grey_04 oak_veneer_01 red_oak_veneer wood_table_001 wood_chips wood_floor_worn'.split()
HDRI = ['sunset_jhbcentral', 'belfast_sunset_puresky', 'hilltop_construction', 'construction_yard', 'abandoned_construction', 'wasteland_clouds', 'carpentry_shop_01', 'carpentry_shop_02']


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
