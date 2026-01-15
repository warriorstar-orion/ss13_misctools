from pathlib import Path

from avulto import DMM, DME, Dir, Path as p

PARA_ROOT = Path("D:/ExternalRepos/third_party/Paradise")

MAP_ROOT = PARA_ROOT / "_maps"
REQCONSOLE_PATH = p("/obj/machinery/requests_console")

coalesce_alist = lambda l: [x for xs in [list(x.keys()) for x in l] for x in xs]

update_paths_script_lines = list()

dme = DME.from_file(PARA_ROOT / "paradise.dme")
known_types = sorted(set(dme.paths_prefixed("/")))


def to_varstring(vars: dict):
    varstring = ""
    varstrings = list()
    for k, v in vars.items():
        if isinstance(v, str):
            varstrings.append(f'{k}="{v}"')
        elif isinstance(v, list):
            vl = ",".join([str(x) for x in v])
            varstrings.append(f"{k}=list({vl})")
        elif v is None:
            varstrings.append(f"{k}=null")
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


def fix_alarms(dmm: DMM):
    result = list()

    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        for reqconsole in tile.find(REQCONSOLE_PATH):
            pixel_x = tile.get_prefab_var(reqconsole, "pixel_x", 0)
            pixel_y = tile.get_prefab_var(reqconsole, "pixel_y", 0)

            original_apc_vardict = dict()
            apc_varlist = tile.convert()[reqconsole].get("vars", {})
            for k in apc_varlist:
                if isinstance(k["value"], list):
                    original_apc_vardict[k["name"]] = coalesce_alist(k["value"])
                else:
                    original_apc_vardict[k["name"]] = k["value"]

            variant = tile.prefab_path(reqconsole)
            if pixel_x != 0 and pixel_y != 0:
                print(
                    f"{tile} {REQCONSOLE_PATH} has multiple pixel shifts {pixel_x},{pixel_y}"
                )
            # if pixel_x not in (0, 24, -24) and pixel_y not in (0, 24, -24):
            #     raise RuntimeError(
            #         f"{tile} {WALLMED_PATH} has invalid pixel shifts {pixel_x},{pixel_y}"
            #     )

            if pixel_x in (30, 32):
                variant /= "directional/east"
            elif pixel_x in (-24, -28, -32, -30):
                variant /= "directional/west"
            elif pixel_y in (-28, -29, -30, -32):
                variant /= "directional/south"
            elif pixel_y in (28, 29, 30, 32):
                variant /= "directional/north"
            else:
                raise RuntimeError(
                    f"some other kind of problem with {REQCONSOLE_PATH} on tile {tile} {pixel_x},{pixel_y}"
                )

            variant_vardict = dict()
            for x, y in original_apc_vardict.items():
                if x in (
                    "dir",
                    "name",
                    "layer",
                    "pixel_x",
                    "pixel_y",
                ):
                    continue
                if isinstance(y, list):
                    variant_vardict[x] = coalesce_alist(y)
                elif isinstance(y, float):
                    variant_vardict[x] = round(y, 1)
                else:
                    variant_vardict[x] = y

            if variant not in known_types:
                raise RuntimeError(f"created variant {variant} that isn't a known type")

            result.append(
                update_paths_line(
                    tile.prefab_path(reqconsole),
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
        print(station_map)
        dmm = DMM.from_file(station_map)
        all_results += fix_alarms(dmm)

    with open(
        "D:/ExternalRepos/third_party/Paradise/tools/UpdatePaths/scripts/XXXXX_reqconsole_directionals.txt",
        "w",
    ) as f:
        f.write("\n".join(sorted(set(all_results))))
