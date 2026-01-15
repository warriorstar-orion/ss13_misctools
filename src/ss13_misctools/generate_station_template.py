from enum import Enum
from pathlib import Path

from PIL import Image
from avulto import DMM, Tile

STATIONMAP = Path("D:/ExternalRepos/third_party/Paradise/_maps/map_files/generic/lavaland_baselayer.dmm")
IMAGE_TEMPLATE = Path("C:/Users/warriorstar/Desktop/lavalavalavalava.png")

class Colors(Enum):
    RED = (255, 0, 0, 255)
    GREEN = (0, 255, 0, 255)
    BLUE = (0, 0, 255, 255)

TILE_MAPPINGS = {
    (255, 255, 255, 255): {"turf": "/turf/simulated/mineral/random/volcanic", "area": "/area/lavaland/surface/outdoors/unexplored/danger"},
    (0, 0, 0, 255): {"turf": "/turf/simulated/floor/lava/mapping_lava", "area": "/area/lavaland/surface/outdoors"},
}

def create_map():
    dmm: DMM = DMM.from_file(STATIONMAP)
    rarities = Image.open(IMAGE_TEMPLATE)
    pixels = rarities.load()

    for x, y, z in dmm.coords():
        # print([x, y, z])
        pixel = pixels[x - 1, y - 1]
        if pixel in TILE_MAPPINGS:
            data = TILE_MAPPINGS[pixel]
            tiledef: Tile = dmm.tiledef(x, y, z)
            tiledef.make_unique()
            tiledef.set_path(tiledef.only('/turf'), data["turf"])
            tiledef.set_path(tiledef.only('/area'), data["area"])
        else:
            raise RuntimeError(f"fefh {pixel}")

    dmm.save_to("D:/ExternalRepos/third_party/Paradise/_maps/map_files/generic/lavaland_baselayer.dmm")

if __name__ == "__main__":
    create_map()

