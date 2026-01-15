from avulto import DMM, DME, Path as p, Dir
from collections import defaultdict

import pyjson5

paths = pyjson5.load(open('primordius_paths.json5'))

dme = DME.from_file("D:/ExternalRepos/third_party/Paradise/paradise.dme")
dmm = DMM.from_file("D:/ExternalRepos/third_party/Paradise/_maps/map_files/primordius/primordius.dmm")
# all_paths = set(dme.paths_prefixed('/'))
# missing_paths_set = set()
# missing_paths = defaultdict(set)
# for coord in dmm.coords():
#     tile = dmm.tiledef(*coord)
    
#     for idx in tile.find('/'):
#         path = tile.prefab_path(idx)
#         if path not in all_paths:
#             missing_paths[coord].add(path)
#             missing_paths_set.add(path)

for tile in dmm.tiles():
    for path, instructions in paths["replacements"].items():
        if "path" in instructions:
            if pths := tile.find(path, exact=instructions.get('exact', False)):
                for pth in reversed(sorted(pths)):
                    tile.set_path(pth, instructions["path"])
                    if "delete" in instructions:
                        for varedit in instructions["delete"]:
                            tile.del_prefab_var(pth, varedit)
        elif "action" in instructions:
            if instructions["action"] == "delete":
                if pths := tile.find(path, exact=instructions.get('exact', False)):
                    for pth in reversed(sorted(pths)):
                        tile.del_prefab(pth)

for tile in dmm.tiles():
    windows = tile.find('/obj/window')
    if windows:
        if grilles := tile.find('/obj/structure/grille'):
            reinforced = False
            for window in windows:
                if 'reinf' in tile.prefab_vars(window):
                    reinforced = True
            for idx in reversed(sorted(windows + grilles)):
                tile.del_prefab(idx)
            if reinforced:
                tile.add_path(0, '/obj/effect/spawner/window/reinforced/grilled')
            else:
                tile.add_path(0, '/obj/effect/spawner/window/grilled')

            tile.set_path(tile.find('/turf')[0], '/turf/simulated/floor/plating')
        else:
            for window in windows:
                if 'icon_state' in tile.prefab_vars(window) and tile.prefab_var(window, 'icon_state') == 'rwindow':
                    tile.set_path(window, '/obj/structure/window/reinforced')
                else:
                    tile.set_path(window, '/obj/structure/window')
    
    for idx in tile.find('/obj/machinery/power/apc'):
        if 'dir' in tile.prefab_vars(idx):
            d = tile.prefab_var(idx, 'dir')
            if d == Dir.SOUTH:
                tile.set_prefab_var(idx, 'pixel_y', -24)
            elif d == Dir.NORTH:
                tile.set_prefab_var(idx, 'pixel_y', 24)
            elif d == Dir.EAST:
                tile.set_prefab_var(idx, 'pixel_x', 24)
            elif d == Dir.WEST:
                tile.set_prefab_var(idx, 'pixel_x', -24)
        else:
            tile.set_prefab_var(idx, 'pixel_y', -24)
            
    for idx in tile.find('/obj/machinery/alarm'):
        if 'dir' in tile.prefab_vars(idx):
            d = tile.prefab_var(idx, 'dir')
            if d == Dir.SOUTH:
                tile.set_prefab_var(idx, 'pixel_y', 24)
            elif d == Dir.NORTH:
                tile.set_prefab_var(idx, 'pixel_y', -24)
            elif d == Dir.EAST:
                tile.set_prefab_var(idx, 'pixel_x', 24)
            elif d == Dir.WEST:
                tile.set_prefab_var(idx, 'pixel_x', -24)
        else:
            tile.set_prefab_var(idx, 'pixel_y', 24)

    if solars := tile.find('/obj/machinery/power/solar', exact=True):
        tile.set_prefab_var(tile.find('/turf')[0], 'icon_state', "solarpanel")

    if tile.find('/area', exact=True) and tile.find('/obj/structure/wall'):
        tile.set_path(tile.find('/area'), '/area/station')

    if not tile.find('/area'):
        tile.add_path(len(tile.find('/')) - 1, '/area/station')

    if str(tile.turf_path) == "/turf/space":
        tile.set_path(tile.find("/area")[0], "/area/space")

    if tile.turf_path.child_of("/turf/station/floor"):
        replacement = "/turf/simulated/floor/plasteel"
        turf_idx = tile.find('/turf')[0]
        icon_state = None
        ignore_vars = {'icon_state'}
        if 'icon_state' in tile.prefab_vars(turf_idx):
            icon_state = tile.prefab_var(turf_idx, 'icon_state')        
        if icon_state == 'Floor1':
            replacement = '/turf/simulated/floor/plating'
            ignore_vars -= {'icon_state'}

        if tile.turf_path == "/turf/station/floor/grid":
            replacement = "/turf/simulated/floor/bluegrid"
        
        if 'name' in tile.prefab_vars(turf_idx) and tile.prefab_var(turf_idx, "name") == "airlessFloor":
            replacement = str(p(replacement) / "airless")

        tile.set_path(turf_idx, replacement)

        for varname in tile.prefab_vars(turf_idx):
            if varname not in ignore_vars:
                tile.del_prefab_var(turf_idx, varname)

    if tile.area_path.child_of("/area/station/medical"):
        tile.set_prefab_var(tile.find('/turf')[0], 'icon_state', 'white')

    if movewalls := tile.find('/obj/move/wall'):
        for movewall in movewalls:
            tile.del_prefab(movewall)
        tile.set_path(tile.find('/turf')[0], '/turf/simulated/wall/mineral/titanium')
        tile.del_prefab_var(tile.find('/turf')[0], 'icon_state')

    for doorwindow in tile.find('/obj/machinery/door/window'):
        if 'dir' in tile.prefab_vars(doorwindow):
            d = tile.prefab_var(doorwindow, 'dir')
            if d == Dir.SOUTH:
                tile.set_prefab_var(doorwindow, 'dir', int(Dir.EAST))
            elif d == Dir.NORTH:
                tile.set_prefab_var(doorwindow, 'dir', int(Dir.WEST))
            elif d == Dir.EAST:
                tile.set_prefab_var(doorwindow, 'dir', int(Dir.SOUTH))
            elif d == Dir.WEST:
                tile.set_prefab_var(doorwindow, 'dir', int(Dir.SOUTH))
        else:
            tile.set_prefab_var(doorwindow, 'dir', int(Dir.EAST))

    for landmark in reversed(sorted(tile.find('/obj/landmark'))):
        name = tile.prefab_var(landmark, 'name')
        found = False
        if name == "blobstart":
            tile.del_prefab(landmark)
            continue
        if name.startswith('CTF-'):
            tile.del_prefab(landmark)
            continue
        if name == "barrier":
            tile.del_prefab(landmark)
            continue
        if name == "blob-directive":
            tile.del_prefab(landmark)
            continue
        if name == "monkey":
            # No thanks
            tile.del_prefab(landmark)
            continue

        if name == "Nuclear-Disk":
            found = True
            tile.set_path(landmark, "/obj/item/disk/nuclear")
        if name == "id computer":
            found = True
            tile.set_path(landmark, "/obj/machinery/computer/card")
        if name == "recharger":
            found = True
            tile.set_path(landmark, '/obj/machinery/recharger')
        if name == "Security Locker":
            found = True
            tile.set_path(landmark, "/obj/structure/closet/secure_closet/security")

        if found:
            varnames = tile.prefab_vars(landmark)
            for varname in varnames:
                tile.del_prefab_var(landmark, varname)
        else:
            print(f"/obj/landmark name={name}")

dmm.save_to(dmm.filepath)
