from avulto import DMM, DME, DMI, Path as p, Dir
from pathlib import Path

all_maps = Path("D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations")

crates = [
    "/obj/structure/closet/crate",
    "/obj/structure/closet/crate/engineering",
    "/obj/structure/closet/crate/engineering/electrical",
    "/obj/structure/closet/crate/sci/robo",
    "/obj/structure/closet/crate/sci",
    "/obj/structure/closet/crate/hydroponics",
    "/obj/structure/closet/crate/radiation",
    "/obj/structure/closet/crate/medical",
    "/obj/structure/closet/crate/internals",
    "/obj/structure/closet/crate/plastic",
]

lockers = {
    "/obj/structure/closet": 125,
    "/obj/structure/closet/body_bag": 2,
    "/obj/structure/closet/cabinet": 3,
    "/obj/structure/closet/cardboard": 3,
    "/obj/structure/closet/emcloset": 84,
    "/obj/structure/closet/firecloset": 44,
    "/obj/structure/closet/firecloset/full": 19,
    "/obj/structure/closet/l3closet": 1,
    "/obj/structure/closet/l3closet/scientist": 6,
    "/obj/structure/closet/radiation": 1,
    "/obj/structure/closet/secure_closet": 1,
    "/obj/structure/closet/secure_closet/bar": 1,
    "/obj/structure/closet/secure_closet/engineering_electrical": 4,
    "/obj/structure/closet/secure_closet/engineering_welding": 2,
    "/obj/structure/closet/secure_closet/freezer/fridge": 1,
    "/obj/structure/closet/secure_closet/freezer/fridge/open": 3,
    "/obj/structure/closet/secure_closet/freezer/meat": 2,
    "/obj/structure/closet/secure_closet/hydroponics": 1,
    "/obj/structure/closet/secure_closet/medical2": 1,
    "/obj/structure/closet/secure_closet/personal": 5,
    "/obj/structure/closet/secure_closet/personal/cabinet": 2,
    "/obj/structure/closet/secure_closet/reagents": 2,
    "/obj/structure/closet/secure_closet/research_reagents": 1,
    "/obj/structure/closet/toolcloset": 4,
    "/obj/structure/closet/walllocker/emerglocker/north": 1,
    "/obj/structure/closet/wardrobe/atmospherics_yellow": 1,
    "/obj/structure/closet/wardrobe/black": 2,
    "/obj/structure/closet/wardrobe/mixed": 2,
    "/obj/structure/closet/wardrobe/pjs": 1,
    "/obj/structure/closet/wardrobe/white": 5,
}

for mapfile in all_maps.glob("**/*.dmm"):
    dmm = DMM.from_file(mapfile)
    for tile in dmm.tiles():
        for spawner in tile.find("/obj/effect/spawner/lootdrop/maintenance"):
            tile.set_path(spawner, "/obj/effect/spawner/random/maintenance")
        # if tile.area_path().child_of("/area/station/maintenance"):
        #     for crate_type in crates:
        #         if crate_idxes := tile.find(crate_type, exact=True):
        #             for crate_idx in crate_idxes:
        #                 tile.set_path(
        #                     crate_idx, "/obj/effect/spawner/random/crate/maintloot"
        #                 )
        #             for maintspawn in reversed(
        #                 tile.find("/obj/effect/spawner/random/maintenance")
        #             ):
        #                 tile.del_prefab(maintspawn)
        #     for closet_type in lockers.keys():
        #         if closet_idxes := tile.find(closet_type, exact=True):
        #             for closet_idx in closet_idxes:
        #                 tile.set_path(
        #                     closet_idx, "/obj/effect/spawner/random/locker/maintloot"
        #                 )
        #             for maintspawn in reversed(
        #                 tile.find("/obj/effect/spawner/random/maintenance")
        #             ):
        #                 tile.del_prefab(maintspawn)

    dmm.save_to(dmm.filepath)
