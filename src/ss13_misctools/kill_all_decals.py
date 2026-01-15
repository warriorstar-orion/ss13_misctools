from collections import namedtuple
from collections import defaultdict
from dataclasses import dataclass, field

from avulto import DMM, DME, DMI, Path as p
from pathlib import Path

@dataclass(frozen=True)
class HashablePrefab:
    path: str
    varedits: tuple[tuple]

all_maps = Path("D:/ExternalRepos/third_party/STALKER-13-tg/_maps/map_files/stalker")

def kill_all_duplicate_decals():
    for mapfile in all_maps.glob("**/*.dmm"):
        dmm = DMM.from_file(mapfile)
        for tile in dmm.tiles():
            decals = tile.find("/obj/effect/turf_decal")
            if len(decals) > 1:
                prefabs = set()
                converted = tile.convert()
                for decal in reversed(sorted(decals)):
                    c = converted[decal]
                    path = c['name']
                    varedits = list()
                    for varedit in c.get('vars', []):
                        vartuple = (varedit['name'], varedit['value'])
                        varedits.append(vartuple)
                    hashable_prefab = HashablePrefab(path, tuple(varedits))
                    if hashable_prefab in prefabs:
                        tile.del_prefab(decal)
                    else:
                        prefabs.add(hashable_prefab)

        dmm.save_to(dmm.filepath)

def kill_all_decal_tags():
    for mapfile in all_maps.glob("**/*.dmm"):
        dmm = DMM.from_file(mapfile)
        for tile in dmm.tiles():
            for decal in tile.find("/obj/effect/turf_decal"):
                if 'tag' in tile.prefab_vars(decal):
                    tile.del_prefab_var(decal, 'tag')

        dmm.save_to(dmm.filepath)

kill_all_decal_tags()
