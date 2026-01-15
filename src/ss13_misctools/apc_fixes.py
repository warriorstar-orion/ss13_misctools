from avulto import DMM, Dir

STATION_MAPS = {
    "box": "D:/ExternalRepos/third_party/Paradise/_maps/map_files/cyberiad/cyberiad.dmm",
    "delta": "D:/ExternalRepos/third_party/Paradise/_maps/map_files/delta/delta.dmm",
    "meta": "D:/ExternalRepos/third_party/Paradise/_maps/map_files/metastation/metastation.dmm",
    "cere": "D:/ExternalRepos/third_party/Paradise/_maps/map_files/cerestation/cerestation.dmm",
}

BUMP_VAREDITS = {
    Dir.SOUTH: {
        "name": "south bump",
        "pixel_y": -24,
        "dir": int(Dir.NORTH),
    },
    Dir.NORTH: {
        "name": "north bump",
        "pixel_y": 24,
        "dir": int(Dir.SOUTH),
    },
    Dir.EAST: {
        "name": "east bump",
        "pixel_x": 24,
        "dir": int(Dir.WEST),
    },
    Dir.WEST: {
        "name": "west bump",
        "pixel_x": -24,
        "dir": int(Dir.EAST),
    }
}


def fix_apcs(dmm:DMM):
    changes_made = False
    for tile in dmm.tiles():
        if apcs := tile.find('/obj/machinery/power/apc'):
            for apc_idx in apcs:
                pixel_x = tile.prefab_var(apc_idx, 'pixel_x') if 'pixel_x' in tile.prefab_vars(apc_idx) else 0
                pixel_y = tile.prefab_var(apc_idx, 'pixel_y') if 'pixel_y' in tile.prefab_vars(apc_idx) else 0
                if pixel_x != 0 and pixel_y != 0:
                    raise RuntimeError(f"tile {tile} has APC with multiple pixel shifts {pixel_x},{pixel_y}")
                if pixel_x not in (0, 24, -24) and pixel_y not in (0, 24, -24):
                    raise RuntimeError(f"tile {tile} has APC with invalid pixel shifts {pixel_x},{pixel_y}")
                varnames = tile.prefab_vars(apc_idx)
                for var in varnames:
                    if var not in ("name", "dir", "pixel_x", "pixel_y"):
                        print(f"keeping unique apc varedit {var}")
                    else:
                        tile.del_prefab_var(apc_idx, var)
                new_bump_dir = None
                if pixel_x == 24:
                    new_bump_dir = Dir.EAST
                elif pixel_x == -24:
                    new_bump_dir = Dir.WEST
                elif pixel_y == -24:
                    new_bump_dir = Dir.SOUTH
                elif pixel_y == 24:
                    new_bump_dir = Dir.NORTH
                else:
                    raise RuntimeError(f"some other kind of problem with APC on tile {tile}, {pixel_x},{pixel_y}")
                for k, v in BUMP_VAREDITS[new_bump_dir].items():
                    tile.set_prefab_var(apc_idx, k, v)
                changes_made = True

    if changes_made:
        dmm.save_to(dmm.filepath)

if __name__ == "__main__":
    for station_map in STATION_MAPS.values():
        print(station_map)
        dmm = DMM.from_file(station_map)
        fix_apcs(dmm)
