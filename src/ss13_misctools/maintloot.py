from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import click

from avulto import DMM, DME, Path as p


@dataclass
class MapData:
    name: str
    dmm: DMM
    tile_counts: dict
    spawner_counts: dict

    def __init__(self, filename: Path):
        self.name = filename.stem
        self.dmm = DMM.from_file(filename)
        self.tile_counts = defaultdict(int)
        self.spawner_counts = defaultdict(int)

    def calculate(self):
        for coord in self.dmm.coords():
            tile = self.dmm.tiledef(*coord)
            for loot in tile.find("/obj/effect/spawner/lootdrop/maintenance"):
                self.spawner_counts[tile.prefab_path(loot)] += 1
            if tile.area_path().child_of(
                "/area/station/maintenance"
            ) and tile.turf_path().child_of("/turf/simulated/floor"):
                self.tile_counts[tile.area_path()] += 1

    def total_maint_tile_count(self):
        return sum(self.tile_counts.values())

    def total_spawner_count(self):
        return sum(self.spawner_counts.values())

    def total_spawner_amount(self):
        count = 0
        count += self.spawner_counts[p("/obj/effect/spawner/lootdrop/maintenance")]
        count += (
            self.spawner_counts[p("/obj/effect/spawner/lootdrop/maintenance/two")] * 2
        )
        count += (
            self.spawner_counts[p("/obj/effect/spawner/lootdrop/maintenance/three")] * 3
        )
        count += (
            self.spawner_counts[p("/obj/effect/spawner/lootdrop/maintenance/eight")] * 8
        )

        return count


ALL_DATA = dict()


@click.command()
@click.argument("dmm_rootdir")
def main(dmm_rootdir):
    dmm_rootdir = Path(dmm_rootdir)
    for dmm_file in dmm_rootdir.glob("**/*.dmm"):
        map_data = MapData(dmm_file)
        map_data.calculate()
        print(f"{dmm_file}: {map_data.total_spawner_amount()}")


if __name__ == "__main__":
    main()
