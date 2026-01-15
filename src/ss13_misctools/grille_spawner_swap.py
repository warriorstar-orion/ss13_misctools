from dmenv.paradise import PARA_ROOT
from mapparse.reader import Reader
from mapparse.writer import Writer
from dmenv import dmpath as p

GRILLE = p('/obj/structure/grille')
FULLTILE_WINDOW = p('/obj/structure/window/full')
FULLTILE_PLASTITANIUM_WINDOW = p('/obj/structure/window/full/plastitanium')
FULLTILE_SHUTTLE_WINDOW = p('/obj/structure/window/full/shuttle')
SPAWNER = p('/obj/effect/spawner/window/reinforced')
PLASTITANIUM_SPAWNER = p('/obj/effect/spawner/window/plastitanium')
SHUTTLE_WINDOW_SPAWNER = p('/obj/effect/spawner/window/shuttle')

def grille_spawner_swap(map_filepath):
    print(map_filepath, end=None)
    changes_made = False
    r = Reader(map_filepath)
    d = r.Read()

    for _, tile in d.keys.items():
        spawner = tile.get_datums_with_prefix('/obj/effect/spawner/window')
        if not spawner:
            continue
        cables = tile.get_datums_with_prefix('/obj/structure/cable')
        for cidx in cables:
            print(tile.get_propnames(cidx))
            if 'd1' not in tile.get_propnames(cidx):
                tile.d[spawner[0]]['name'] /= '/grilled'
                changes_made = True
                break

    if changes_made:
        w = Writer(d)
        w.write_file(map_filepath)
        print('...updated')
    else:
        print('...skipped')


for map_filepath in PARA_ROOT.glob('**/*.dmm'):
    try:
        grille_spawner_swap(map_filepath)
    except Exception as ex:
        print(f"failed to retrofit map {map_filepath}")
        raise ex