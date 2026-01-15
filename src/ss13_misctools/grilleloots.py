from pathlib import Path

from loguru import logger

from avulto import DME, DMM

PARA_ROOT = Path("D:/ExternalRepos/third_party/Paradise")

MAPS = [
    PARA_ROOT / "_maps/map_files/cyberiad/cyberiad.dmm",
    PARA_ROOT / "_maps/map_files/Delta/delta.dmm",
    PARA_ROOT / "_maps/map_files/MetaStation/MetaStation.dmm",
    PARA_ROOT / "_maps/map_files/cerestation/cerestation.dmm",
]

logger.add("grilleloots_{time}.log", rotation="12:00", serialize=True)

logger.info('parsing DME')
dme = DME.from_file(PARA_ROOT / "paradise.dme")

AIRLOCK_AUTONAMER = "/obj/effect/mapping_helpers/airlock/autoname"
WINDOOR_AUTONAMER = "/obj/effect/mapping_helpers/airlock/windoor/autoname"

def fix_map(filename):
    dmm = DMM.from_file(filename)
    change_made = False

    for tile in dmm.tiles():
        for loot in tile.find("/obj/effect/spawner/lootdrop"):
            props = tile.prefab_vars(loot)
            if 'icon_state' in props and 'loot' in props:
                tile.del_prefab(loot)
                tile.add_path(loot, '/obj/effect/spawner/random_spawners/grille_often')
                change_made = True
        # # Tile already has autoname helpers, skip it
        # if tile.find(AIRLOCK_AUTONAMER) or tile.find(WINDOOR_AUTONAMER):
        #     continue

        # for airlock in tile.find("/obj/machinery/door/airlock"):
        #     props = tile.prefab_vars(airlock)
        #     if "name" in props:
        #         area_name = dme.typedecl(tile.area_path()).value('name')
        #         airlock_name = tile.prefab_var(airlock, "name")
        #         area_name = area_name.replace("\\improper ", "").replace("\\proper ", "")
        #         if airlock_name == area_name:
        #             logger.info(f"\tairlock {tile}: {tile.area_path()} {area_name}")
        #             tile.del_prefab_var(airlock, "name")
        #             tile.add_path(airlock+1, "/obj/effect/mapping_helpers/airlock/autoname")
        #             change_made = True

        # for windoor in tile.find("/obj/machinery/door/window"):
        #     props = tile.prefab_vars(windoor)
        #     if "name" in props:
        #         area_name = dme.typedecl(tile.area_path()).value('name')
        #         windoor_name = tile.prefab_var(windoor, "name")
        #         area_name = area_name.replace("\\improper ", "").replace("\\proper ", "")
        #         if windoor_name == area_name:
        #             logger.info(f"\twindoor {tile}: {tile.area_path()} {area_name}")
        #             tile.del_prefab_var(windoor, "name")
        #             tile.add_path(windoor+1, WINDOOR_AUTONAMER)
        #             if "dir" in props:
        #                 tile.set_prefab_var(windoor+1, "dir", tile.prefab_var(windoor, "dir"))
        #             change_made = True
        #         elif windoor_name == f"{area_name} Desk":
        #             logger.info(f"\twindesk {tile}: {tile.area_path()} {area_name}")
        #             tile.del_prefab_var(windoor, "name")
        #             tile.add_path(windoor+1, WINDOOR_AUTONAMER + "/desk")
        #             if "dir" in props:
        #                 tile.set_prefab_var(windoor+1, "dir", tile.prefab_var(windoor, "dir"))
        #             change_made = True



    if change_made:
        dmm.save_to(filename)


for map in MAPS:
    logger.info(map)
    fix_map(map)
