from dataclasses import dataclass
from pathlib import Path

from avulto import DME, DMM, DMI


dme = DME.from_file("D:/ExternalRepos/third_party/Paradise/paradise.dme")

@dataclass(frozen=True)
class RedundantVar:
    filename: Path
    coord: tuple[int, int, int]
    prefab_path: str
    var_name: str


PARA_ROOT = Path("D:/ExternalRepos/third_party/Paradise")
MAP_ROOT = PARA_ROOT / "_maps" / "map_files"


def fix_map(filename:Path):
    dmm = DMM.from_file(filename)
    change_made = False

    redundants: list[RedundantVar] = list()

    for coord in dmm.coords():
        tiledef = dmm.tiledef(*coord)
        indexes = tiledef.find('/')
        for idx in indexes:
            propnames = tiledef.prefab_vars(idx)
            if not propnames:
                continue

            typedecl = dme.typedecl(tiledef.prefab_path(idx))
            for propname in propnames:
                if typedecl.value(propname) == tiledef.prefab_var(idx, propname):
                    redundants.append(RedundantVar(filename.relative_to(MAP_ROOT), coord, tiledef.prefab_path(idx), propname))
                    tiledef.del_prefab_var(idx, propname)
                    change_made = True


        # autonames = tiledef.atoms_prefixed("/obj/effect/mapping_helpers/airlock/autoname")
        # if len(autonames) > 1:
        #     print(filename, coord)
        # if airlocks := tiledef.atoms_prefixed("/obj/machinery/door/window"):
        #     airlock = airlocks[0]
        #     propnames = tiledef.atom_varnames(airlock)
        #     if "name" in propnames:
        #         area_idx = tiledef.atoms_prefixed("/area")[0]
        #         area_path = tiledef.atom_path(area_idx)
        #         area_name = dme.typedecl(area_path).value('name')
        #         airlock_name = tiledef.atom_varvalue(airlock, "name")
        #         area_name = area_name.replace("\\improper ", "").replace("\\proper ", "")
        #         if airlock_name == area_name:
        #             print(f"{coord}: {area_path} {area_name}")
        #             tiledef.remove_variable(airlock, "name")
        #             tiledef.add_atom(airlock+1, "/obj/effect/mapping_helpers/airlock/autoname")
        #             change_made = True
                # floor_atom = tiledef.atom_path(floor)
                # icon_state = dme.typedecl(floor_atom).value("icon_state")
                # if "icon_state" in propnames:
                #     icon_state = tiledef.atom_varvalue(floor, "icon_state")

                # dmi_filename = dme.typedecl(floor_atom).value("icon")
                # dmi = get_dmi(PARA_ROOT + "/" + dmi_filename)
                # state = dmi.state(icon_state)
                # d = tiledef.atom_varvalue(floor, "dir")
                # dn = None
                # try:
                #     dn = as_dir(d)
                # except RuntimeError:
                #     print(f"{coord}: {floor_atom} bad dir {d}")
                #     tiledef.remove_variable(floor, "dir")
                #     continue
                # if dn not in state.dirs():
                #     print(
                #         f"{coord}: {floor_atom} {dmi_filename} {state.name()} bad state dir {dn}"
                #     )
                #     tiledef.remove_variable(floor, "dir")
                #     continue

    if change_made:
        dmm.save_to(filename)

    return redundants


for map in (MAP_ROOT / "RandomRuins").glob("**/*.dmm"):
    results = fix_map(map)
    for result in results:
        print(result)
