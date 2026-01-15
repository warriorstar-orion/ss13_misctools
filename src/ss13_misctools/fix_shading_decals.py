from collections import namedtuple
from collections import defaultdict
from dataclasses import dataclass, field

from avulto import DMM, DME, DMI, Path as p, Dir
from pathlib import Path

all_maps = Path("D:/ExternalRepos/third_party/STALKER-13-tg/_maps/map_files/stalker")

decals_to_dirs = {
    "border1": Dir.SOUTH,
    "border2": Dir.NORTH,
    "border4": Dir.EAST,
    "border8": Dir.WEST,
    "border6:": Dir.SOUTHEAST,
    "borde10:": Dir.SOUTHWEST,  # yes "borde"
    "border5": Dir.NORTHEAST,
    "border9": Dir.NORTHWEST,
}

def fix_shading_decals():
    for mapfile in all_maps.glob("**/*.dmm"):
        fixed = False
        dmm = DMM.from_file(mapfile)
        for tile in dmm.tiles():
            if decals := tile.find("/obj/effect/turf_decal"):
                dirs = 0
                fix = list()
                for decal in decals:
                    icon = tile.get_prefab_var(decal, 'icon', "")
                    icon_state = tile.get_prefab_var(decal, 'icon_state', "")
                    if icon == 'icons/stalker/warning_stripes.dmi' and icon_state.startswith('borde'):
                        dirs |= int(decals_to_dirs[icon_state])
                        fix.append(decal)

                if fix:
                    for decal in reversed(sorted(fix)):
                        tile.del_prefab(decal)
                    tile.add_path(0, '/obj/effect/turf_decal/turf_shading')
                    if dirs != 2 and dirs != 0:
                        tile.set_prefab_var(0, 'dir', dirs)
                    fixed = True

        if fixed:
            dmm.save_to(dmm.filepath)

fix_shading_decals()
