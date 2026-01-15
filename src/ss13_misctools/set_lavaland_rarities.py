import os
import random
from collections import OrderedDict
from pathlib import Path

from avulto import DMM
from PIL import Image


LAVALAND_MAP = Path(
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/generic/Lavaland.dmm"
)
RARITIES_MAP = Path(
    "D:/Projects/donk-project/pydonk/mapparse/examples/lavaland_mining_rarities.png"
)


LOW = (0, 255, 0, 255)
MEDIUM = (255, 255, 0, 255)
HIGH = (255, 0, 0, 255)
LOW_TURF = "/turf/simulated/mineral/random/volcanic/low_value"
MEDIUM_TURF = "/turf/simulated/mineral/random/volcanic/medium_value"
HIGH_TURF = "/turf/simulated/mineral/random/volcanic/high_value"

DEFAULT_AREA = "/area/lavaland/surface/outdoors/unexplored/danger"


TURF_MAPPINGS = {
    LOW: LOW_TURF,
    MEDIUM: MEDIUM_TURF,
    HIGH: HIGH_TURF,
}

# CALL gets_drilled() ON /turf/simulated/mineral


def set_lavaland_rarities():
    dmm = DMM.from_file(LAVALAND_MAP)

    rarities = Image.open(RARITIES_MAP)
    pixels = rarities.load()

    for coord in dmm.coords():
        x, y, z = coord
        pixel = pixels[x - 1, y - 1]
        print(f"({x}, {y}, {z}) -> {pixel}")
        if pixel in TURF_MAPPINGS:
            new_tile = dmm.generate_new_tile()
            tiledef = dmm.tiledef(x, dmm.extents[1] - y, z)
            for idx in tiledef.find("/"):
                if tiledef.prefab_path(idx).child_of("/turf"):
                    new_tile.add_path(len(new_tile.find('/')), TURF_MAPPINGS[pixel])
                else:
                    new_tile.add_path(len(new_tile.find('/')), tiledef.prefab_path(idx))

            dmm.set_coord_to_tile(x, y, z, new_tile)

    dmm.save_to(LAVALAND_MAP)


def remove_laborcamp_minerals():
    dmm = DMM.from_file(LAVALAND_MAP)
    for tile in dmm.tiles():
        if turf := tile.find("/turf/simulated/mineral/random/labormineral/volcanic"):
            tile.set_path(
                turf[0],
                "/turf/simulated/floor/plating/asteroid/basalt/lava_land_surface",
            )
    dmm.save_to(LAVALAND_MAP)


if __name__ == "__main__":
    # remove_laborcamp_minerals()
    set_lavaland_rarities()
