from avulto import DME, DMM, DMI, as_dir

MAPS = [
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/cerestation/cerestation.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/Delta/delta.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/MetaStation/MetaStation.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/cyberiad/cyberiad.dmm",
]

dme = DME.from_file("D:/ExternalRepos/third_party/Paradise/paradise.dme")


PARA_ROOT = "D:/ExternalRepos/third_party/Paradise"

DMI_CACHE: dict[DMI] = {}


def get_dmi(name) -> DMI:
    if name not in DMI_CACHE:
        DMI_CACHE[name] = DMI.from_file(name)
    return DMI_CACHE[name]


def fix_map(filename):
    dmm = DMM.from_file(filename)
    change_made = False

    for coord in dmm.all_coords():
        tiledef = dmm.tiledef(*coord)
        if cameras := tiledef.atoms_prefixed("/obj/item/camera"):
            for idx in cameras:
                propnames = tiledef.atom_varnames(idx)
                if 'name' in propnames:
                    if 'detective' in tiledef.atom_varvalue(idx, 'name').lower():
                        tiledef.set_path(idx, '/obj/item/camera/detective')
                        change_made = True
                    elif 'autopsy' in tiledef.atom_varvalue(idx, 'name').lower():
                        tiledef.set_path(idx, '/obj/item/camera/autopsy')
                        change_made = True
                for propname in propnames:
                    if propname.startswith('pixel_'):
                        continue
                    print(coord, idx, propname)
                    tiledef.remove_variable(idx, propname)
                    change_made = True

    if change_made:
        dmm.save_to(filename)


for map in MAPS:
    fix_map(map)
