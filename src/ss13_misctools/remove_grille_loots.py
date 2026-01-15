from pathlib import Path

from avulto import DMM

META_PATH = Path("D:/ExternalRepos/third_party/Paradise/_maps/map_files/MetaStation/MetaStation.dmm")

def remove_grille_loots():
    dmm = DMM.from_file(META_PATH)
    for td in dmm.tiles():
        spawners = td.find('/obj/effect/spawner/lootdrop')

        for spawner in reversed(sorted(spawners)):
            if 'icon_state' in td.prefab_vars(spawner) and td.prefab_var(spawner, 'icon_state') == 'grille':
                td.del_prefab(spawner)

                girders = td.find('/obj/structure/girder')
                if girders:
                    for girder in girders:
                        td.del_prefab(girder)

                td.add_path(0, '/obj/effect/spawner/random_spawners/grille_often')

    dmm.save_to(META_PATH)

def fix_nearspace_spawners():
    dmm = DMM.from_file(META_PATH)
    for td in dmm.tiles():
        spawners = td.find('/obj/effect/spawner/random_spawners/grille_often')
        area = td.area_path()
        if spawners and area == '/area/space/nearstation':
            spawner = spawners[0]
            td.set_path(spawner, '/obj/effect/spawner/random_spawners/grille_space')

    dmm.save_to(META_PATH)

def remove_preexisting_lattices():
    dmm = DMM.from_file(META_PATH)
    for td in dmm.tiles():
        spawners = td.find('/obj/effect/spawner/random_spawners/grille_space')
        if spawners:
            if lattices := td.find('/obj/structure/lattice'):
                for lattice in reversed(sorted(lattices)):
                    td.del_prefab(lattice)

    dmm.save_to(META_PATH)

def remove_preexisting_airless_plating():
    dmm = DMM.from_file(META_PATH)
    for td in dmm.tiles():
        spawners = td.find('/obj/effect/spawner/random_spawners/grille_space')
        if spawners:
            if turfs := td.find('/turf/simulated/floor/plating/airless'):                
                td.del_prefab(turfs[0])
                td.add_path(turfs[0], '/turf/space')

    dmm.save_to(META_PATH)

def just_fuck_it():
    dmm = DMM.from_file(META_PATH)
    for td in dmm.tiles():
        spawners = td.find('/obj/effect/spawner/random_spawners/grille_space')
        if spawners:
            td.del_prefab(spawners[0])
            td.add_path(spawners[0], '/obj/structure/grille')

    dmm.save_to(META_PATH)

if __name__ == "__main__":
    # remove_grille_loots()
    # fix_nearspace_spawners()
    # remove_preexisting_lattices()
    # remove_preexisting_airless_plating()
    just_fuck_it()