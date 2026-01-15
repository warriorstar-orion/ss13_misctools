import pathlib
import os
from collections import defaultdict, OrderedDict
from mapparse.reader import Reader
from mapparse.writer import Writer

from dmenv import dmpath as p
from dmenv.paradise import CERESTATION_DMM, PARA_ROOT
from dmenv.environment import Environment
from iconparse import image_store
from iconparse import extractor
from iconparse.blender_extractor import BlenderExtractor

OBJFILE = r"D:\Projects\donk-project\pydonk\strongdmm\sdmm.7436253888166817515.json"
MAPFILE = r"D:\Projects\donk-project\pydonk\strongdmm\cyberiad.dmm.json"


# wd = world.WorldData(OBJFILE, MAPFILE)
# env = Environment(paradise.PARA_ROOT)
# imgstore = image_store.ImageStore(env.envroot)



matching_areas = defaultdict(set)

results = set()
ignored_results = set()

IGNORE_PREFIXES = {
    '/area/aisat',
    '/area/atmos',
    '/area/bridge',
    '/area/engine/engine_smes',
    '/area/engine/engineering',
    '/area/engine/hardsuitstorage',
    '/area/hallway',
    '/area/maintenance',
    '/area/security/brig',
    '/area/security/evidence',
    '/area/security/permabrig',
    '/area/security/prison',
    '/area/security/processing',
    '/area/shuttle',
    '/area/space',
    '/area/toxins/test_area',
    '/area/turret_protected/ai_upload',
    '/area/turret_protected/ai',
}


ANCIENT_MATERIAL = p('/turf/simulated/mineral/ancient')

def remove_all_but_asteroids():
    r = Reader(CERESTATION_DMM)
    d = r.Read()

    for k, tile in d.keys.items():
        print(tile)
        if tile.get_turf_path().ischild(ANCIENT_MATERIAL):
            new_tile = [
                OrderedDict({'name': p('/turf/simulated/mineral/ancient/outer')}),
                OrderedDict({'name': p('/area/mine/unexplored/cere')})
            ]

            tile.d = new_tile
        else:
            print(f"I don't think {tile.get_turf_path()} is a suffix of {ANCIENT_MATERIAL}")
            new_tile = [
                OrderedDict({'name': p('/turf/space')}),
                OrderedDict({'name': p('/area/space')}),
            ]
            
            tile.d = new_tile

    w = Writer(d)
    w.write_file(PARA_ROOT / "_maps" / "map_files" / "cerestation" / "cere_asteroids.dmm")

remove_all_but_asteroids()


# for k, tile in d.keys.items():
#     if any(tile.get_area_path().startswith(ignore) for ignore in IGNORE_PREFIXES):
#         ignored_results.add(tile.get_area_path())
#         continue
    
#     matching_areas[tile.get_area_path()].add(k)


# for area_path, matching_tiles in matching_areas.items():
#     has_spawner = [d.keys[x].get_datums_with_prefix('/obj/effect/landmark/start') for x in matching_tiles]
#     if any(has_spawner):
#         continue

#     for tile_key in matching_tiles:
#         tile = d.keys[tile_key]
#         for s in tile.get_datums_of_type('/obj/machinery/light_switch'):
#             tile.set_value(s, 'on', 0)
#             tile.set_value(s, 'icon_state', 'light0')
#             results.add(area_path)
#             print(f"AREA: {area_path} SWITCH AT {tile_key} MODIFIED")


# print('Modified areas:')
# print('\n'.join(sorted([str(x) for x in results])))
# print('Ignored areas:')
# print('\n'.join(sorted([str(x) for x in ignored_results])))

# for k, tile in d.keys.items():
#     floor = tile.get_datums_of_type('/turf/simulated/floor/plasteel')
#     if not floor:
#         continue

#     floor = floor[0]
#     attrs = dict()
#     propnames = tile.get_propnames(floor)
#     for pn in propnames:
#         if pn in ('dir', 'icon', 'icon_state'):
#             attrs[pn] = tile.get_value(floor, pn)

#     # rectkey = (tile.get_datum_name(floor), *[(x, y) for (x, y) in attrs.items()])
#     # all_attrs = wd.rectkey_attrs(rectkey)
#     # dmi_path = pathlib.Path(env.envroot / all_attrs['icon'])
#     # dmi_data = imgstore.GetDmiData(dmi_path)
#     # ex = imgstore.GetExtractor(dmi_path)
#     # idx, state = ex.GetState(all_attrs['icon_state'])
#     # ordering = extractor.ICON_ORDERING[state.dirs]
#     # if all_attrs['dir'] not in ordering:
#         # print(f"Icon state {all_attrs} missing defined dir, stated dirs={ordering}")
#         # tile.remove_prop(floor, 'dir')
        
    
#     # floor = tile.get_datums_of_type('/turf/simulated/floor/plasteel')
#     # if not floor:
#     #     continue
#     # floor = floor[0]
#     # if tile.get_propnames(floor):
#     #     continue

#     # HOLLOW = '/obj/effect/decal/warning_stripes/yellow/hollow'
#     # decal = tile.get_datums_of_type(HOLLOW)
#     # if len(decal) == 1:
#     #     decal = decal[0]
#     #     tile.set_value(floor, 'icon_state', 'bot')
#     #     tile.del_datums_of_type(HOLLOW)
#     #     print(f'Replaced key {k} decal with floor icon_state `bot`')
#     #     continue

#     # YELLOW = '/obj/effect/decal/warning_stripes/yellow'
#     # decal = tile.get_datums_of_type(YELLOW)
#     # if len(decal) == 1:
#     #     decal = decal[0]
#     #     tile.set_value(floor, 'icon_state', 'delivery')
#     #     tile.del_datums_of_type(YELLOW)
#     #     print(f'Replaced key {k} decal with floor icon_state `delivery`')
#     #     continue

#     # PARTIAL = '/obj/effect/decal/warning_stripes/yellow/partial'
#     # ARROW = '/obj/effect/decal/warning_stripes/arrow'
#     # partial = tile.get_datums_of_type(PARTIAL)
#     # arrow = tile.get_datums_of_type(ARROW)
#     # if len(partial) == 1 and len(arrow) == 1:
#     #     partial = partial[0]
#     #     arrow = arrow[0]
#     #     tile.set_value(floor, 'icon_state', 'loadingarea')
#     #     if 'dir' in tile.get_propnames(partial):
#     #         direction = tile.get_value(partial, 'dir')
#     #         tile.set_value(floor, 'dir', direction)
#     #     tile.del_datums_of_type(PARTIAL)
#     #     tile.del_datums_of_type(ARROW)
#     #     print(f'Replaced key {k} decals with floor icon_state `loadingarea`')
#     #     continue

