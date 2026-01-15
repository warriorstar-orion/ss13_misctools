from enum import Enum
from pathlib import Path

from PIL import Image
import avulto
from avulto import DMM, Tile

STATIONMAP = Path(r"D:\ExternalRepos\third_party\scratch8.dmm")
IMAGE_TEMPLATE = Path(r"C:\Users\Warriorstar\Desktop\dome2.png")


class Colors(Enum):
    RED = (255, 0, 0)
    WHITE = (255, 255, 255)
    BLACK = (0, 0, 0)


TILE_MAPPINGS = {
    Colors.WHITE.value: {
        "turf": "/turf/simulated/floor/plating/asteroid/snow/iceplanet",
        "area": "/area/iceplanet/surface",
    },
    Colors.RED.value: {
        "turf": "/turf/simulated/floor/plating",
        "area": "/area/station/sealant_dome",
    },
    Colors.BLACK.value: {
        "turf": "/turf/simulated/floor/plating",
        "area": "/area/station/sealant_dome",
        "others": ["/obj/effect/spawner/window/reinforced/plasma/grilled"],
    },
}


def create_map():
    print(avulto.version())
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
            tiledef.set_path(tiledef.only("/turf"), data["turf"])
            tiledef.set_path(tiledef.only("/area"), data["area"])
            if "others" in data:
                for other in data["others"]:
                    tiledef.add_path(0, other)
        else:
            raise RuntimeError(f"fefh {pixel}")

    dmm.save_to(
        "D:/ExternalRepos/third_party/Paradise/_maps/map_files/generic/circle.dmm"
    )


if __name__ == "__main__":
    create_map()
