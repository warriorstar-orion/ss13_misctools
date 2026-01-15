from pathlib import Path

from avulto import DMM, DME, Dir, Path as p

PARA_ROOT = Path("D:/ExternalRepos/third_party/Paradise")

MAP_ROOT = PARA_ROOT / "_maps"
APC_PATH = p("/obj/machinery/power/apc")

coalesce_alist = lambda l: [x for xs in [list(x.keys()) for x in l] for x in xs]

update_paths_script_lines = list()

dme = DME.from_file(PARA_ROOT / "paradise.dme")
known_types = sorted(set(dme.paths_prefixed('/')))


def to_varstring(vars: dict):
    varstring = ""
    varstrings = list()
    for k, v in vars.items():
        if isinstance(v, str):
            varstrings.append(f'{k}="{v}"')
        elif isinstance(v, list):
            vl = ','.join([str(x) for x in v])
            varstrings.append(f'{k}=list({vl})')
        elif v is None:
            varstrings.append(f'{k}=null')
        else:
            varstrings.append(f"{k}={v}")

    if varstrings:
        varstrings.sort()
        varstring = "{" + ";".join(sorted(varstrings)) + "}"

    return varstring

def update_paths_line(origpath: p, vars: dict, result: str, variant: dict):
    origvars = to_varstring(vars)
    newvars = to_varstring(variant)
    return f"{origpath}{origvars} : {result}{newvars}"


def fix_apcs(dmm: DMM):
    result = list()
    print(dmm.filepath)
    for tile in dmm.tiles():
        if apcs := tile.find(APC_PATH):
            for apc_idx in apcs:
                pixel_x = tile.get_prefab_var(apc_idx, "pixel_x", 0)
                pixel_y = tile.get_prefab_var(apc_idx, "pixel_y", 0)

                original_apc_vardict = dict()
                apc_varlist = tile.convert()[apc_idx].get("vars", {})
                for k in apc_varlist:
                    if isinstance(k["value"], list):
                        original_apc_vardict[k["name"]] = coalesce_alist(k["value"])
                    else:
                        original_apc_vardict[k["name"]] = k["value"]

                original_variant = tile.prefab_path(apc_idx)
                variant = tile.prefab_path(apc_idx)
                if pixel_x != 0 and pixel_y != 0:
                    raise RuntimeError(
                        f"{tile} APC has multiple pixel shifts {pixel_x},{pixel_y}"
                    )
                if pixel_x not in (0, 24, -24) and pixel_y not in (0, 24, -24):
                    raise RuntimeError(
                        f"{tile} APC has invalid pixel shifts {pixel_x},{pixel_y}"
                    )
                
                if tile.get_prefab_var(apc_idx, "name", "") == "Worn-out APC":
                    variant = p("/obj/machinery/power/apc/worn_out")
                if "req_access" in tile.prefab_vars(apc_idx):
                    req_access = tile.get_prefab_var(apc_idx, "req_access", None)
                    if req_access:
                        accesses = sorted(
                            coalesce_alist(tile.prefab_var(apc_idx, "req_access"))
                        )
                        if accesses == [150]:
                            variant = p("/obj/machinery/power/apc/syndicate")
                        else:
                            raise RuntimeError(f"unknown accesses for {original_apc_vardict}")


                if not tile.prefab_path(apc_idx).child_of('/obj/machinery/power/apc/off_station/empty_charge'):
                    if 0 < tile.get_prefab_var(apc_idx, "cell_type", 0) < 20_000:
                        variant /= "important"
                    elif tile.get_prefab_var(apc_idx, "cell_type", 0) > 20_000:
                        variant /= "critical"

                if pixel_x == 24:
                    variant /= "directional/east"
                elif pixel_x == -24:
                    variant /= "directional/west"
                elif pixel_y == -24:
                    variant /= "directional/south"
                elif pixel_y == 24:
                    variant /= "directional/north"
                elif tile.prefab_path(apc_idx).child_of('/obj/machinery/power/apc/syndicate'):
                    variant = p('/obj/machinery/power/apc/syndicate') / 'directional' / original_variant.stem
                else:
                    raise RuntimeError(
                        f"some other kind of problem with APC on tile {tile}, {pixel_x},{pixel_y}"
                    )

                variant_vardict = dict()
                for x, y in original_apc_vardict.items():
                    # Special case for deepstorage.dmm ruin
                    if tile.get_prefab_var(apc_idx, "name", "") == "Bunker APC":
                        variant_vardict["name"] = "Bunker APC"
                        variant_vardict["keep_preset_name"] = 1

                    if x in (
                        "name",
                        "dir",
                        "pixel_x",
                        "pixel_y",
                        "cell_type",
                        "req_access",
                        "keep_preset_name",
                    ):
                        continue
                    if isinstance(y, list):
                        variant_vardict[x] = coalesce_alist(y)
                    else:
                        variant_vardict[x] = y

                if variant not in known_types:
                    raise RuntimeError(f"created variant {variant} that isn't a known type")

                result.append(
                    update_paths_line(
                        tile.prefab_path(apc_idx),
                        original_apc_vardict,
                        f"{variant}",
                        variant_vardict,
                    )
                )

    return result
    # dmm.save_to(dmm.filepath)


if __name__ == "__main__":
    all_results = list()
    for station_map in MAP_ROOT.glob("**/*.dmm"):
        dmm = DMM.from_file(station_map)
        all_results += fix_apcs(dmm)

    with open(
        "D:/ExternalRepos/third_party/Paradise/tools/UpdatePaths/scripts/24155_apc_directionals.txt",
        "w",
    ) as f:
        f.write("\n".join(sorted(set(all_results))))
