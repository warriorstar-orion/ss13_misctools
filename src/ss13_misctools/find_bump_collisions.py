from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

from avulto import DMM, DME, Dir, Path as p

CODE_ROOT = Path("D:/ExternalRepos/third_party/Paradise/")


@dataclass(frozen=True)
class ResultRow:
    map_path: Path
    area_path: p
    area_name: str
    coords: tuple[int, int, int]
    collisions: list[p]

    def format_bumps(self):
        return ", ".join([str(pth) for pth in sorted(self.collisions)])

    def to_justified(self, justifies=None):
        if justifies is None:
            justifies = self.justify_sizes()
        return f"{str(self.map_path.stem):<{justifies[0]}}\t{self.area_name:<{justifies[1]}}\t{str(self.coords):<{justifies[2]}}\t{self.format_bumps()}"

    def to_tsv(self):
        return f"{str(self.map_path.stem)}\t{self.area_name}\t{str(self.coords)}\t{self.format_bumps()}"

    def justify_sizes(self):
        return (
            len(str(self.map_path.stem)),
            len(str(self.area_name)),
            len(str(self.coords)),
        )


@dataclass(frozen=True)
class BumpCheck:
    pth: p
    exact: bool = False
    allowed: list[p] = field(default_factory=list)


dme = DME.from_file(CODE_ROOT / "paradise.dme")

BUMPS: list[BumpCheck] = [
    BumpCheck(p("/obj/item/radio/intercom")),
    BumpCheck(p("/obj/machinery/alarm")),
    BumpCheck(p("/obj/machinery/camera")),
    BumpCheck(p("/obj/machinery/door/airlock")),
    BumpCheck(p("/obj/machinery/door/firedoor")),
    BumpCheck(p("/obj/machinery/economy/vending/wallmed")),
    BumpCheck(p("/obj/machinery/firealarm")),
    BumpCheck(p("/obj/machinery/light_switch")),
    BumpCheck(p("/obj/machinery/light"), exact=True),
    BumpCheck(p("/obj/machinery/light/small"), exact=True),
    BumpCheck(p("/obj/machinery/newscaster")),
    BumpCheck(p("/obj/machinery/power/apc")),
    BumpCheck(p("/obj/machinery/recharger/wallcharger")),
    BumpCheck(p("/obj/machinery/requests_console")),
    BumpCheck(p("/obj/structure/closet/walllocker/emerglocker")),
    BumpCheck(p("/obj/structure/extinguisher_cabinet")),
    BumpCheck(p("/obj/structure/reagent_dispensers/peppertank")),
    BumpCheck(p("/obj/structure/reagent_dispensers/spacecleanertank")),
    BumpCheck(p("/obj/structure/reagent_dispensers/virusfood")),
    BumpCheck(p("/obj/machinery/status_display")),
    BumpCheck(p("/obj/machinery/ai_status_display")),
]

area_paths_to_names = dict()
for typepath in dme.typesof("/area/station"):
    typedecl = dme.types[typepath]
    area_paths_to_names[typepath] = typedecl.var_decl("name").const_val.replace("\\improper ", "")


def find_colliding_bumps(dmm: DMM):
    results = list()
    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        bumps_per_dir = defaultdict(list)
        for bump in BUMPS:
            for found_bump in tile.find(bump.pth, exact=bump.exact):
                apparent_dir = tile.get_prefab_var(found_bump, "dir", Dir.SOUTH)

                prefab_path = tile.prefab_path(found_bump)
                typedecl = dme.types[prefab_path]
                pixel_x = typedecl.var_decl("pixel_x").const_val
                pixel_y = typedecl.var_decl("pixel_y").const_val
                if "pixel_x" in tile.prefab_vars(found_bump):
                    pixel_x = tile.prefab_var(found_bump, "pixel_x")
                if "pixel_y" in tile.prefab_vars(found_bump):
                    pixel_y = tile.prefab_var(found_bump, "pixel_y")
                if pixel_x > 0:
                    apparent_dir = Dir.EAST
                elif pixel_x < 0:
                    apparent_dir = Dir.WEST
                elif pixel_y > 0:
                    apparent_dir = Dir.NORTH
                elif pixel_y < 0:
                    apparent_dir = Dir.SOUTH

                # fucking cameras
                if bump.pth.child_of(p("/obj/machinery/camera")):
                    if apparent_dir == Dir.EAST:
                        apparent_dir = Dir.WEST
                    elif apparent_dir == Dir.WEST:
                        apparent_dir = Dir.EAST
                    elif apparent_dir == Dir.SOUTH:
                        apparent_dir = Dir.NORTH
                    elif apparent_dir == Dir.NORTH:
                        apparent_dir = Dir.SOUTH

                bumps_per_dir[apparent_dir].append(prefab_path)

        for apparent_dir, bumps in bumps_per_dir.items():
            if len(bumps) > 1:
                if len(bumps) == 2 and all(
                    bump.child_of(p("/obj/machinery/door")) for bump in bumps
                ):
                    # print(bumps)
                    continue
                if all(
                    bump.child_of(p("/obj/machinery/recharger/wallcharger"))
                    for bump in bumps
                ):
                    continue

                results.append(
                    ResultRow(
                        dmm.filepath.relative_to(MAP_ROOT),
                        tile.area_path,
                        area_paths_to_names.get(tile.area_path, "Unknown Area"),
                        coord,
                        sorted(bumps),
                    )
                )

    return results


MAP_ROOT = CODE_ROOT / "_maps/map_files/stations"

def test_map(mapfile: Path):
    dmm = DMM.from_file(mapfile)

    results = sorted(find_colliding_bumps(dmm), key=lambda c: c.area_name)

    with open(f"{dmm.filepath.stem}_bump_collisions.tsv", "w") as f:
        for result in results:
            f.write(result.to_tsv() + "\n")

for mappath in MAP_ROOT.glob("*.dmm"):
    if "mapmanipout" in mappath.stem:
        continue
    test_map(mappath)
