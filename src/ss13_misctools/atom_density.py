import os
import random
from collections import OrderedDict, defaultdict
from pathlib import Path

from avulto import DMM
from PIL import Image

def random_gray():
    r = random.randint(180, 240)
    g = random.randint(180, 240)
    b = random.randint(180, 240)
    return (r, r, r, 255)

import matplotlib as mpl
from matplotlib import pyplot as plt
from matplotlib import cm
from matplotlib.colors import LinearSegmentedColormap            


# for map, dmm in STATION_MAPS.items():
#     vals = set()
#     r = Reader(os.path.expanduser(dmm))
#     d = r.Read()

#     for coords, key_row in d.map.items():
#         x = coords[0] - 1
#         y = 0
#         for key in key_row:
#             tile = d.keys[key]
#             vals.add(len(tile.get_datums_with_prefix('/atom')))

#     print(f"{map}: {sorted(vals)}")

def render_atom_density(dmm: DMM):
    vals = set()

    i = Image.new('RGBA', (dmm.extents[0], dmm.extents[1]))
    pixels = i.load()

    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        atom_count = len(tile.find('/obj'))
        vals.add(atom_count)

    norm = plt.Normalize(vmin=min(vals), vmax=max(vals))

    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        atom_count = len(tile.find('/obj'))        
        normed_val = norm(atom_count)
        orig_color = mpl.colormaps["plasma"](normed_val)
        int_colors = [int(x * 255.0) for x in orig_color]
        pixels[coord[0] - 1, dmm.extents[1] - coord[1] - 1] = tuple(int_colors)

    i.save(f"{dmm.filepath.stem}.png")

allmaps = Path("D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations")

counts = dict()

for mappath in allmaps.glob("**/*.dmm"):
    print(mappath)
    dmm = DMM.from_file(mappath)
    results = OrderedDict({
        'floors': 0,
        'walls': 0,
        'airlocks': 0,
        'windows': 0,
        'lights': 0,
    })
    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        if tile.turf_path().child_of('/turf/simulated/floor'):
            results['floors'] += 1
        if tile.turf_path().child_of('/turf/simulated/wall'):
            results['walls'] += 1
        results['airlocks'] += len(tile.find('/obj/machinery/door/airlock'))
        results['windows'] += len(tile.find('/obj/effect/spawner/window'))
        results['lights'] += len(tile.find('/obj/machinery/light'))
    counts[dmm.filepath.stem] = results    


    # render_atom_density(dmm)
for name, results in counts.items():
    print(f"{name}:")
    for k, v in results.items():
        print(f"\t{k}: {v}")
    print()
