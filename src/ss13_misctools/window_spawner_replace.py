from dmenv.paradise import PARA_ROOT
from mapparse.reader import Reader
from mapparse.writer import Writer
from dmenv import dmpath as p

SPACE_RUINS_DIR = PARA_ROOT / "_maps" / "map_files" / "RandomRuins" / "SpaceRuins"

GRILLE = p('/obj/structure/grille')
FULLTILE_WINDOW = p('/obj/structure/window/full')
FULLTILE_PLASTITANIUM_WINDOW = p('/obj/structure/window/full/plastitanium')
FULLTILE_SHUTTLE_WINDOW = p('/obj/structure/window/full/shuttle')
SPAWNER = p('/obj/effect/spawner/window/reinforced')
PLASTITANIUM_SPAWNER = p('/obj/effect/spawner/window/plastitanium')
SHUTTLE_WINDOW_SPAWNER = p('/obj/effect/spawner/window/shuttle')

def retrofit_window_spawners(map_filepath):
    changes_made = False
    r = Reader(map_filepath)
    d = r.Read()

    for _, tile in d.keys.items():
        grille = tile.get_datums_of_type(GRILLE)
        fulltile = tile.get_datums_with_prefix(FULLTILE_WINDOW)
        if grille and fulltile:
            # Rough heuristic for inserting the spawner sensibly in the z-order
            idx = max(grille[0], fulltile[0]) - 1

            s = SPAWNER
            if tile.get_datum_name(fulltile[0]) == FULLTILE_PLASTITANIUM_WINDOW:
                s = PLASTITANIUM_SPAWNER
            elif tile.get_datum_name(fulltile[0]) == FULLTILE_SHUTTLE_WINDOW:
                s = SHUTTLE_WINDOW_SPAWNER

            tile.del_datums_of_type(GRILLE)
            tile.del_datums_of_type(FULLTILE_WINDOW, include_subtypes=True)
            tile.add_datum(s, vars=None, idx=idx)
            changes_made = True

    if changes_made:
        w = Writer(d)
        w.write_file(map_filepath)
        print(map_filepath)


for map_filepath in PARA_ROOT.glob('**/*.dmm'):
    try:
        retrofit_window_spawners(map_filepath)
    except Exception as ex:
        print(f"failed to retrofit map {map_filepath}")
        raise ex