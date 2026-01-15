from avulto import DMM, Tile, Path as p

src_dmm = DMM.from_file(
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations/boxstation.dmm"
)
dest_dmm = DMM.from_file(
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/generic/space.dmm"
)

CABLE_ICON_STATE_FLIPS = {
    "2-4": "2-8",
    "2-8": "2-4",
    "1-8": "1-4",
    "1-4": "1-8",
    "0-8": "0-4",
    "0-4": "0-8",
}

DIR_FLIP = {
    "north": "north",
    "south": "south",
    "west": "east",
    "east": "west",
}


def flip_dir(prefab_path: p, icon_state, current_dir):
    if prefab_path.child_of("/obj/effect/turf_decal/stripes/corner"):
        if current_dir == 8:
            return 2
        if current_dir == 10:
            return 6
        if current_dir == 2:
            return 8
        if current_dir == 1:
            return 4
        if current_dir == 4:
            return 1
        if current_dir == 6:
            return 10
    if prefab_path.child_of("/obj/effect/turf_decal/stripes/line"):
        if current_dir == 5:
            return 9
        if current_dir == 9:
            return 5
    if (
        prefab_path.child_of("/turf/simulated/floor/plasteel")
        and icon_state
        and "corner" in icon_state
    ):
        if current_dir == 2:
            return 8
        if current_dir == 8:
            return 2
        if current_dir == 9:
            return 5
        if current_dir == 5:
            return 9
        if current_dir == 1:
            return 4
        if current_dir == 4:
            return 1
    if prefab_path.child_of("/obj/structure/disposalpipe/segment/corner"):
        if current_dir == 2:
            return 4
        if current_dir == 4:
            return 2
        if current_dir == 1:
            return 8
        if current_dir == 8:
            return 1
    if prefab_path.child_of("/obj/machinery/atmospherics/pipe/simple"):
        if current_dir == 10:
            return 6
        if current_dir == 5:
            return 9
        if current_dir == 6:
            return 10
        if current_dir == 9:
            return 5

    if current_dir == 4:
        return 8
    if current_dir == 8:
        return 4
    if current_dir == 5:
        return 9
    if current_dir == 9:
        return 5
    if current_dir == 6:
        return 10
    if current_dir == 10:
        return 6

    return current_dir


def flip_tile(src: Tile, dest: Tile):
    for atom in src.find("/"):
        prefab_path = src.prefab_path(atom)
        if "/directional/" in str(prefab_path):
            prefab_path = prefab_path.parent / DIR_FLIP[prefab_path.stem]
        elif prefab_path == p("/obj/structure/disposalpipe/junction"):
            prefab_path = p("/obj/structure/disposalpipe/junction/reversed")
        elif prefab_path == p("/obj/structure/disposalpipe/junction/reversed"):
            prefab_path = p("/obj/structure/disposalpipe/junction")
        elif prefab_path == p("/obj/machinery/atmospherics/trinary"):
            prefab_path = p("/obj/machinery/atmospherics/trinary/flipped")
        elif prefab_path == p("/obj/machinery/atmospherics/trinary/flipped"):
            prefab_path = p("/obj/machinery/atmospherics/trinary")
        elif prefab_path == p("/obj/structure/disposalpipe/sortjunction"):
            prefab_path = p("/obj/structure/disposalpipe/sortjunction/reversed")
        elif prefab_path == p("/obj/structure/disposalpipe/sortjunction/reversed"):
            prefab_path = p("/obj/structure/disposalpipe/sortjunction")
        elif prefab_path.stem == "left":
            prefab_path = prefab_path.parent / "right"
        elif prefab_path.stem == "right":
            prefab_path = prefab_path.parent / "left"
        elif prefab_path.stem == "east":
            prefab_path = prefab_path.parent / "west"
        elif prefab_path.stem == "west":
            prefab_path = prefab_path.parent / "east"

        icon_state = src.get_prefab_var(atom, "icon_state", None)
        if prefab_path.child_of("/turf/simulated/floor/plasteel"):
            if "dir" not in src.prefab_vars(atom):
                src.set_prefab_var(atom, "dir", 2)

        dest.add_path(0, prefab_path)
        for var in src.prefab_vars(atom):
            if prefab_path.child_of("/obj/structure/cable") and var == "icon_state":
                icon_state = src.prefab_var(atom, var)
                dest.set_prefab_var(
                    0, var, CABLE_ICON_STATE_FLIPS.get(icon_state, icon_state)
                )
                continue
            if var == "dir":
                current_dir = src.prefab_var(atom, var)
                dest.set_prefab_var(
                    0, var, flip_dir(prefab_path, icon_state, current_dir)
                )
                continue
            if var == "pixel_x" and src.prefab_var(atom, var):
                dest.set_prefab_var(0, var, -src.prefab_var(atom, var))
                continue

            dest.set_prefab_var(0, var, src.prefab_var(atom, var))


for src_coord in src_dmm.coords():
    src_tile = src_dmm.tiledef(*src_coord)
    print(src_coord)
    dest_coord = (256 - src_coord[0], src_coord[1], src_coord[2])
    dest_tile = dest_dmm.tiledef(*dest_coord)
    dest_tile.make_unique()
    while dest_tile.find("/"):
        dest_tile.del_prefab(0)
    flip_tile(src_tile, dest_tile)

dest_dmm.save_to(
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations/xobstation2.dmm"
)
