from collections import OrderedDict
from dataclasses import dataclass

from avulto import DMM, Path as p, Tile
import click

@dataclass
class VareditComparisonResult:
    added_kvs: dict
    removed_kvs: dict
    modified_kvs: dict[str, tuple[any, any]]

    def __init__(self):
        self.added_kvs = dict()
        self.removed_kvs = dict()
        self.modified_kvs = dict()

    def pretty_string(self):
        result = []
        if self.added_kvs:
            for key, value in self.added_kvs.items():
                result.append(f"\t\t\t+ Added varedit {key} => {value}")
        if self.removed_kvs:
            for key, value in self.removed_kvs.items():
                result.append(f"\t\t\t- Removed varedit {key} => {value}")
        if self.modified_kvs:
            for key, (old_value, new_value) in self.modified_kvs.items():
                result.append(f"\t\t\t* Modified varedit {key} from {old_value} => {new_value}")

        return '\n'.join(result)

@dataclass
class PrefabComparisonResult:
    prev_path: p
    new_path: p
    prev_varedits: OrderedDict
    new_varedits: OrderedDict

@dataclass
class TileComparisonResult:
    td1: Tile
    td2: Tile
    coord: tuple[int, int, int]
    area_path: str

    added_prefabs: OrderedDict
    removed_prefabs: OrderedDict
    modified_prefabs: OrderedDict[int, tuple[dict, VareditComparisonResult]]

    def __init__(self, coord, td1, td2, area_path):
        self.coord = coord
        self.td1 = td1
        self.td2 = td2
        self.area_path = area_path

        self.added_prefabs = OrderedDict()
        self.removed_prefabs = OrderedDict()
        self.modified_prefabs = OrderedDict()

    def compare(self):
        # Sample convert()
        # [{'name': '/obj/item/kirbyplants'},
        #  {'name': '/turf/simulated/floor/plasteel',
        #   'vars': [{'name': 'dir', 'value': 4},
        #    {'name': 'icon_state', 'value': 'red'}]},
        #  {'name': '/area/station/security/lobby'}]
        convert1 = self.td1.convert()
        convert2 = self.td2.convert()

        # Exactly the same, yay
        if convert1 == convert2:
            return

        for idx, prefab1 in enumerate(convert1):
            if len(convert2) >= idx + 1:
                prefab2 = convert2[idx]
                if prefab1 != prefab2:
                    path1 = prefab1['name']
                    path2 = prefab2['name']
                    if path1 != path2:
                        if prefab2 not in convert1:
                            self.added_prefabs[idx] = prefab2
                        elif prefab1 not in convert2:
                            self.removed_prefabs[idx] = prefab1
                    else:
                        varedit_comparison = compare_varedits(prefab1.get('vars', []), prefab2.get('vars', []))
                        self.modified_prefabs[idx] = (prefab1, varedit_comparison)

            # TODO(wso): Removed prefabs
          

        # First check to see what elements were added or removed
        # We want to still compare the pre-existing elements index by index,
        # So first we start with a set of indexes that match each other,
        # Then as elements get added or removed, we offset the respective index list

    def pretty_string(self):
        result = []
        result.append(f"Coordinates: {self.coord} ({self.area_path})")
        # if self.added_prefabs:
        #     result.append(f"\tAdded Prefabs:")
        #     for prefab in self.added_prefabs.values():
        #         result.append(f"\t\t+ {p(prefab['name'])}")

        # if self.removed_prefabs:
        #     result.append(f"\tRemoved Prefabs:")
        #     for prefab in self.removed_prefabs.values():
        #         result.append(f"\t\t+ {p(prefab['name'])}")

        # if self.modified_prefabs:
        #     result.append(f"\tModified Prefabs:")
        #     for (prefab, comparison) in self.modified_prefabs.values():
        #         result.append(f"\t\t* {p(prefab['name'])} modified:")
        #         result.append(comparison.pretty_string())

        return '\n'.join(result)


@dataclass
class MapComparisonResult:
    diff_tiles: dict[tuple[int, int, int], TileComparisonResult]

    def __init__(self):
        self.diff_tiles = dict()

    def pretty_string(self) -> str:
        if not self.diff_tiles:
            return "No Changes"

        result = []

        for tile_comparison in self.diff_tiles.values():
            result.append(tile_comparison.pretty_string())

        return '\n'.join(result)


def compare_varedits(varedits1: list[dict], varedits2: list[dict]) -> VareditComparisonResult:
    result = VareditComparisonResult()
    if varedits1 == varedits2:
        return result
    coalesced1 = dict([(x['name'], x['value']) for x in varedits1])
    coalesced2 = dict([(x['name'], x['value']) for x in varedits2])

    for k, v in coalesced1.items():
        if k not in coalesced2:
            result.removed_kvs[k] = v
            continue
        if v != coalesced2[k]:
            result.modified_kvs[k] = (v, coalesced2[k])

    for k, v in coalesced2.items():
        if k not in coalesced1:
            result.added_kvs[k] = v

    return result


def compare(dmm1: DMM, dmm2: DMM):
    map_comparison_result = MapComparisonResult()
    assert dmm1.extents == dmm2.extents
    for coord in dmm1.coords():
        td1 = dmm1.tiledef(*coord)
        td2 = dmm2.tiledef(*coord)
        if td1.convert() != td2.convert():
            tile_comparison_result = TileComparisonResult(coord, td1, td2, td1.area_path())
            tile_comparison_result.compare()
            map_comparison_result.diff_tiles[coord] = tile_comparison_result

    print(map_comparison_result.pretty_string())


@click.command()
@click.argument('local')
@click.argument('remote')
def main(local, remote):
    dmm1 = DMM.from_file(local)
    dmm2 = DMM.from_file(remote)

    compare(dmm1, dmm2)


if __name__ == "__main__":
    main()
