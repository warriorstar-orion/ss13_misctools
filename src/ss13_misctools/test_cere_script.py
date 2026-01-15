from pathlib import Path

from blend.stationgen.generator import StationGenerator
from blend.stationgen.blueprint import StationBlueprint

blueprint = StationBlueprint.make(
    name="delta",
    envroot=Path("D:/ExternalRepos/third_party/Paradise"),
    dmm_path="_maps/map_files/delta/delta.dmm",
    resource_root=Path("D:/SS13/Blueprints/delta"),
)

# blueprint = StationBlueprint.make(
#     name="centcomm",
#     envroot=Path("D:/ExternalRepos/third_party/Paradise"),
#     dmm_path="_maps/map_files/generic/centcomm.dmm",
#     resource_root=Path("D:/SS13/Blueprints/centcomm"),
# )

# from blend.stationgen.blueprints import make_timelapse_blueprint, TIMELAPSE_PARACODE_ROOT
# blueprint = make_timelapse_blueprint("8b57e54e71afada36fa2bfe2ddac62384a863f0f")

# env = Environment(TIMELAPSE_PARACODE_ROOT)
generator = StationGenerator(blueprint)


# PICKLE = r"D:/Cere/rects/allrects_asteroids.pickle"

# blueprint = StationBlueprint(
#     json_path = r"D:/Cere/json/cere.json",
#     dmm_path = r"D:/ExternalRepos/third_party/Paradise/_maps/map_files/cerestation/cere_asteroids.dmm",
#     resource_dir = r'D:/SS13/Cere/icons',
# #    all_rects_path = r"D:/Cere/rects/allrects.pickle"
# )

# generator = StationGenerator(blueprint, env)
# #generator.copy_all_objrects(templates=CLASSIC_STATION_FLOOR_TEMPLATES, collection="CYBERIAD_FLOORS")
# all_rects = generator.make_all_rects()

# with open(PICKLE, "wb") as pfile:
#     pickle.dump(all_rects, pfile, protocol=pickle.HIGHEST_PROTOCOL)


generator.calculate_and_save_all_rects()
generator.calculate_and_save_hull_rects()
