from dataclasses import dataclass
from pathlib import Path

import largestinteriorrectangle
from avulto import DMM, Path as p
import rasterio
import rasterio.features
from shapely.geometry import Polygon
import numpy as np
from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class MapRegion:
    areas: list[p]
    color: str
    text: str


SUPPLY_COLOR = "#ff6a00ff"
COMMAND_COLOR = "#0094ffff"
HALLWAY_COLOR = "#fff1adff"
MAINTS_COLOR = "#808080ff"

AREAS = [
    MapRegion([p("/area/station/supply/qm")], SUPPLY_COLOR, "QM"),
    MapRegion([p("/area/station/supply/storage")], SUPPLY_COLOR, "Cargo\nBay"),
    MapRegion([p("/area/station/supply/office")], SUPPLY_COLOR, "Cargo"),
    MapRegion([p("/area/station/supply/miningdock")], SUPPLY_COLOR, "Mining"),
    MapRegion([p("/area/station/command/office/ntrep")], COMMAND_COLOR, "NT\nRep"),


    # TODO(wso): Make separate areas for different area types based on one parent type
    MapRegion([p("/area/station/hallway/primary/aft")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/central/ne")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/central/north")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/central/nw")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/central/se")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/central/south")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/central/sw")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/central/west")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/fore")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/port")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/starboard/east")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/hallway/primary/starboard/west")], HALLWAY_COLOR, ""),
    MapRegion([p("/area/station/security/lobby")], HALLWAY_COLOR, ""),

    MapRegion([p('/area/station/maintenance/abandonedbar')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/aft')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/aft2')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/apmaint')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/apmaint2')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/asmaint')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/asmaint2')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/assembly_line')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/auxsolarport')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/auxsolarstarboard')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/disposal')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/electrical')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/fore')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/fpmaint')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/fpmaint2')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/fsmaint')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/incinerator')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/port')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/portsolar')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/starboardsolar')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/storage')], MAINTS_COLOR, ''),
    MapRegion([p('/area/station/maintenance/turbine')], MAINTS_COLOR, ''),    
]

# TODO(wso): https://stackoverflow.com/questions/52516043/get-path-of-boundaries-of-contiguous-regions-in-2d-array

def render_map(dmm: DMM, output_path: Path):
    fnt = ImageFont.truetype("Minecraftia-Regular.ttf", 8)
    image = Image.new(size=(1024, 1024), mode="RGBA")
    draw = ImageDraw.Draw(image)
    draw.fontmode = "1"
    for region in AREAS:
        area_points = set()
        for coord in dmm.coords():
            tile = dmm.tiledef(*coord)
            if tile.area_path() in region.areas:
                area_points.add((coord[0], coord[1]))

        myarray = np.zeros((256, 256))
        for point in area_points:
            myarray[point] = 1
        myarray = myarray.astype(np.int32)
        polygons = [p[0]["coordinates"] for p in rasterio.features.shapes(myarray)]
        flipped = [(y * 4, (255 - x) * 4) for (x, y) in polygons[0][0]]
        draw.polygon(flipped, fill=region.color, outline="#00000000")
        if region.text:
            msg = region.text
            lir = largestinteriorrectangle.lir(np.array([flipped], np.int32))
            x, y, width, height = lir
            best_fit_rect = [
                [x, y],
                [x + width, y],
                [x + width, y + height],
                [x, y + height],
            ]
            shapely_poly = Polygon(best_fit_rect)
            centroid = shapely_poly.centroid
            rect = draw.textbbox(xy=(centroid.x, centroid.y), text=msg)
            (left, top, right, bottom) = rect
            text_xy = (
                left - ((right - left) / 2),
                top - ((bottom - top) / 2),
            )
            print(f"rect={rect}, poly={shapely_poly}, text_xy={text_xy}")
            draw.text(text_xy, msg, fill="black", font=fnt)

    image.save(output_path)


if __name__ == "__main__":
    dmm_path = Path(
        "D:/ExternalRepos/third_party/Paradise/_maps/map_files/cyberiad/cyberiad.dmm"
    )
    dmm = DMM.from_file(dmm_path)
    render_map(dmm, Path(f"./{dmm_path.stem}.png"))
