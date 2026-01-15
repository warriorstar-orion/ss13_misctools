import json
from pathlib import Path

from collections import defaultdict
from mapparse.reader import Reader
from mapparse.writer import Writer
from mapparse.tile import Tile
from dmenv import dmpath as p
from dmenv.paradise import PARA_ROOT

unmunged_objtree = json.loads(open(r"D:\StationBlueprints\cyberiad_access.json").read())
flattened_objtree_data: dict[p, dict] = dict()
for pth, data in unmunged_objtree.items():
    flattened_objtree_data[p(pth)] = data

MAPS = [
    PARA_ROOT.joinpath("_maps", "map_files", "cyberiad", "cyberiad.dmm"),    
    PARA_ROOT.joinpath("_maps", "map_files", "MetaStation", "MetaStation.dmm"),
    PARA_ROOT.joinpath("_maps", "map_files", "Delta", "delta.dmm"),
    PARA_ROOT.joinpath("_maps", "map_files", "cerestation", "cerestation.dmm"),
]

# MAPS = PARA_ROOT.joinpath("_maps").glob("**/*.dmm")

any_access_mapping = dict()
for pth, data in flattened_objtree_data.items():
    if p(pth).ischild("/obj/effect/mapping_helpers/airlock/windoor/access/any"):
        if "access" in data:
            access_code = data["access"]
            if access_code in any_access_mapping:
                print(
                    f"Conflicted access codes for {any_access_mapping[access_code]}, skipping {pth}"
                )
            else:
                any_access_mapping[data["access"]] = pth

all_access_mapping = dict()
for pth, data in flattened_objtree_data.items():
    if pth.ischild("/obj/effect/mapping_helpers/airlock/windoor/access/all"):
        if "access" in data:
            access_code = data["access"]
            if access_code in all_access_mapping:
                print(
                    f"Conflicted access codes for {all_access_mapping[access_code]}, skipping {pth}"
                )
            else:
                all_access_mapping[data["access"]] = pth


REQ_ACCESS_TXT = "req_access_txt"
REQ_ONE_ACCESS_TXT = "req_one_access_txt"

ACCESS_MAPPINGS = {
    REQ_ACCESS_TXT: all_access_mapping,
    REQ_ONE_ACCESS_TXT: any_access_mapping,
}

failed_mappings = set()


def rewrite_door_and_add_helpers(tile: Tile, door_idx, propname, mapping):
    propnames = tile.get_propnames(door_idx)
    if propname in propnames:
        vals = tile.get_value(door_idx, propname)
        if vals:
            vals = [int(x) for x in vals.split(";")]
            should_remove_prop = True
            for v in vals:
                if v in mapping:
                    tile.add_datum(mapping[v], idx=door_idx + 1)
                else:
                    failed_mappings.add(f"failed to find v={v} for prop={propname}")
                    should_remove_prop = False
            if should_remove_prop:
                tile.remove_prop(door_idx, propname)

AIRLOCK_ROOT = p("/obj/machinery/door/airlock")
WINDOOR_ROOT = p("/obj/machinery/door/window")

def print_update_paths_command(tile: Tile, door_idx) -> list[str]:
    # print(f"print_update_paths_command(tile={tile.d} door_idx={door_idx}")
    strings = list()
    req_access_txt_str = ""
    req_one_access_txt_str = ""
    req_access_txt_vals = list()
    req_one_access_txt_vals = list()
    propnames = tile.get_propnames(door_idx)

    if REQ_ACCESS_TXT in propnames:
        req_access_txt_str = tile.get_value(door_idx, REQ_ACCESS_TXT)
    if REQ_ONE_ACCESS_TXT in propnames:
        req_one_access_txt_str = tile.get_value(door_idx, REQ_ONE_ACCESS_TXT)

    if req_access_txt_str and req_one_access_txt_str:
        print(f"airlock has multiple req_* varedits (`{req_access_txt_str}`,`{req_one_access_txt_str}`)")
        return strings
    
    if req_access_txt_str:
        access_replacements = list()
        req_access_txt_vals = [int(x) for x in req_access_txt_str.split(";")]
        root_name = WINDOOR_ROOT

        before_str = f"{root_name.as_common_string()}/@SUBTYPES"
        varedits = dict()
        varedits["req_access_txt"] = f"\"{req_access_txt_str}\""
        if 'dir' in propnames:
            varedits["dir"] = tile.get_value(door_idx, 'dir')
        varedit_str = ";".join([f"{k}={varedits[k]}" for k in sorted(varedits)])
        pre_replace_str = f"{before_str}{{{varedit_str}}} : {before_str}{{@OLD;req_access_txt=@SKIP}}"

        for val in req_access_txt_vals:
            if val in all_access_mapping:
                replacement_datum = any_access_mapping[val].as_common_string()
                if 'dir' in propnames:
                    replacement_datum += f"{{dir={tile.get_value(door_idx, 'dir')}}}"

                access_replacements.append(replacement_datum)

        if access_replacements:
            strings.append(f"{pre_replace_str}, {', '.join(sorted(access_replacements))}")
        else:
            print(f"failed to find replacements for {req_access_txt_str}")

    if req_one_access_txt_str:
        access_replacements = list()
        req_one_access_txt_vals = [int(x) for x in req_one_access_txt_str.split(";")]
        root_name = AIRLOCK_ROOT
        if p(tile.get_datum_name(door_idx)).ischild("/obj/machinery/door/window"):
            root_name = WINDOOR_ROOT

        before_str = f"{root_name.as_common_string()}/@SUBTYPES"
        varedits = dict()
        varedits["req_one_access_txt"] = f"\"{req_one_access_txt_str}\""
        if 'dir' in propnames:
            varedits["dir"] = tile.get_value(door_idx, 'dir')
        varedit_str = ";".join([f"{k}={varedits[k]}" for k in sorted(varedits)])
        pre_replace_str = f"{before_str}{{{varedit_str}}} : {before_str} {{@OLD;req_one_access_txt=@SKIP}}"

        for val in req_one_access_txt_vals:
            if val in any_access_mapping:
                replacement_datum = any_access_mapping[val].as_common_string()
                if 'dir' in propnames:
                    replacement_datum += f"{{dir={tile.get_value(door_idx, 'dir')}}}"
                access_replacements.append(replacement_datum)

        if access_replacements:
            strings.append(f"{pre_replace_str},{','.join(sorted(access_replacements))}")
        else:
            print(f"failed to find replacements for {req_access_txt_str}")

    return strings


def rewrite_doors_for_map(map_filename):
    r = Reader(map_filename)
    d = r.Read()

    for k, tile in d.keys.items():
        airlocks = (tile.get_datums_with_prefix("/obj/machinery/door/airlock") +
                    tile.get_datums_with_prefix("/obj/machinery/door/window"))

        if airlocks:
            if len(airlocks) != 1:
                print(f"too many airlocks on tile {k}")

            a = airlocks[0]
            for prop in [REQ_ACCESS_TXT, REQ_ONE_ACCESS_TXT]:
                rewrite_door_and_add_helpers(tile, a, prop, ACCESS_MAPPINGS[prop])
            #commands = print_update_paths_command(tile, a)
            # print(commands)

    w = Writer(d)
    w.write_file(map_filename)


def remove_null_req_access(map_filename):
    r = Reader(map_filename)
    d = r.Read()

    changes_made = False

    for k, tile in d.keys.items():
        airlocks = (tile.get_datums_with_prefix("/obj/machinery/door/airlock") +
                    tile.get_datums_with_prefix("/obj/machinery/door/window"))

        for airlock in airlocks:
            propnames = tile.get_propnames(airlock)
            if REQ_ACCESS_TXT in propnames and tile.get_value(airlock, REQ_ACCESS_TXT) == None:
                tile.remove_prop(airlock, REQ_ACCESS_TXT)
                changes_made = True
            if REQ_ONE_ACCESS_TXT in propnames and tile.get_value(airlock, REQ_ONE_ACCESS_TXT) == None:
                tile.remove_prop(airlock, REQ_ONE_ACCESS_TXT)
                changes_made = True

    if changes_made:
        w = Writer(d)
        w.write_file(map_filename)
        print(map_filename)


def reorder_access_helpers(map_filename):
    r = Reader(map_filename)
    d = r.Read()

    for k, tile in d.keys.items():
        airlocks = (tile.get_datums_with_prefix("/obj/machinery/door/airlock") +
                    tile.get_datums_with_prefix("/obj/machinery/door/window"))
        
        helpers = tile.get_datums_with_prefix("")

def print_update_paths_commands(map_filename):
    all_results = set()
    r = Reader(map_filename)
    d = r.Read()

    for k, tile in d.keys.items():
        airlocks = tile.get_datums_with_prefix("/obj/machinery/door/window")
        
        if airlocks:
            for aidx in airlocks:
                result = print_update_paths_command(tile, aidx)
                if result:
                    all_results.add(*result)

    return all_results

def find_all_stacked_windoors(map_filename):
    stacked_windoor_types = set()
    r = Reader(map_filename)
    d = r.Read()

    for k, tile in d.keys.items():
        windoors = tile.get_datums_with_prefix("/obj/machinery/door/window")

        for idx in windoors:
            propnames = tile.get_propnames(idx)
            if REQ_ACCESS_TXT in propnames and (req_access_txt_str := tile.get_value(idx, REQ_ACCESS_TXT)):
                req_access_txt_vals = [int(x) for x in req_access_txt_str.split(";")]
                for val in req_access_txt_vals:
                    if val in all_access_mapping:
                        stacked_windoor_types.add(all_access_mapping[val].as_common_string())
            if REQ_ONE_ACCESS_TXT in propnames and (req_one_access_txt_str := tile.get_value(idx, REQ_ONE_ACCESS_TXT)):
                req_one_access_txt_vals = [int(x) for x in req_one_access_txt_str.split(";")]
                for val in req_one_access_txt_vals:
                    if val in all_access_mapping:
                        stacked_windoor_types.add(any_access_mapping[val].as_common_string())

    return stacked_windoor_types


def count_all_doors(map_filename):
    total_airlock_count = 0
    total_windoor_count = 0

    r = Reader(map_filename)
    d = r.Read()

    for x in range(d.width):
        for y in range(d.height):
            k = d.key_for_coords(x+1, y+1)
            tile = d.keys[k]
            total_airlock_count += len(tile.get_datums_with_prefix("/obj/machinery/door/airlock"))
            total_windoor_count += len(tile.get_datums_with_prefix("/obj/machinery/door/window"))

    return (total_airlock_count, total_windoor_count)

def count_various(map_filename:Path):
    various_counts = defaultdict(int)
    # print(map_filename)    
    r = Reader(map_filename)
    d = r.Read()

    for x in range(d.width):
        for y in range(d.height):
            k = d.key_for_coords(x+1, y+1)
            tile = d.keys[k]
            various_counts["pumps"] += len(tile.get_datums_with_prefix("/obj/machinery/atmospherics/unary/vent_pump"))
            various_counts["scrubbers"] += len(tile.get_datums_with_prefix("/obj/machinery/atmospherics/unary/vent_scrubber"))
            various_counts["lights"] += len(tile.get_datums_with_prefix("/obj/machinery/light"))
            various_counts["airlocks"] += len(tile.get_datums_with_prefix("/obj/machinery/door/airlock"))
            various_counts["windoors"] += len(tile.get_datums_with_prefix("/obj/machinery/door/window"))
            various_counts["floors"]+= len(tile.get_datums_with_prefix("/turf/simulated/floor"))
            various_counts["walls"]+= len(tile.get_datums_with_prefix("/turf/simulated/wall"))

    # print(map_filename.stem)
    print(f"{map_filename.name:16}" + ' | '.join(f"{y:5} {x}" for x, y in sorted(various_counts.items())))

grand_total_airlock_count = 0
grand_total_windoor_count = 0


def main():
    all_results = set()
    for map_filename in sorted(MAPS):
        print(map_filename)
        all_results = all_results.union(print_update_paths_commands(map_filename))

    with open(Path('D:/ExternalRepos/third_party/Paradise/tools/UpdatePaths/Scripts/21565_windoor_access_helpers.txt'), 'w') as f:
        f.write('\n'.join(sorted(all_results)))

if __name__ == "__main__":
    main()


# print(f"grand_total_airlock_count={grand_total_airlock_count} grand_total_windoor_count={grand_total_windoor_count}")

# print("\n".join(sorted(stacked_windoor_types)))

# print("\n".join(sorted(failed_mappings)))
