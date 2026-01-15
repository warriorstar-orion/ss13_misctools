from avulto import DMM, DME, DMI, Dir, Path as p
from pathlib import Path
from collections import defaultdict

stations = Path("D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations")

maint_floor_tile_count = defaultdict(int)
maint_loot_spawner_count = defaultdict(int)
for station in stations.glob("*.dmm"):
    dmm = DMM.from_file(station)
    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        if tile.area_path.child_of("/area/station/maintenance"):
            if tile.turf_path.child_of("/turf/simulated/floor"):
                maint_floor_tile_count[station.name] += 1
        maint_loot_spawner_count[station.name] += len(tile.find("/obj/effect/spawner/random/maintenance"))                
                

for x, y in maint_floor_tile_count.items():
    print(f"{x}: {y / maint_loot_spawner_count[x]}")
