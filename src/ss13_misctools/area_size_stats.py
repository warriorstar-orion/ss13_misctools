from collections import defaultdict
from pathlib import Path

from avulto import DMM, Path as p

MAPS = [
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/cyberiad/cyberiad.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/Delta/delta.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/MetaStation/MetaStation.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/cerestation/cerestation.dmm",
]

MAP_PATHS = [Path(p) for p in MAPS]
DMMS = {x.stem: DMM.from_file(x) for x in MAP_PATHS}

PRIMARY_AREAS = [
    p('/area/station/engineering'),
    p('/area/station/medical'),
    p('/area/station/service'),
    p('/area/station/science'),
    p('/area/station/security'),
    p('/area/station/supply'),
]


def compute_area_stats():
    area_stats = dict()
    for name, dmm in DMMS.items():
        map_stats = defaultdict(int)
        for coord in dmm.coords():
            td = dmm.tiledef(*coord)
            for primary in PRIMARY_AREAS:
                if td.area_path().child_of(primary):
                    map_stats[primary] += 1
        area_stats[name] = map_stats

    return area_stats


def make_csv_rows(area_stats):
    all_areas = set()
    for stats in area_stats.values():
        for path in stats.keys():
            all_areas.add(path)

    areas = sorted(all_areas)
    header_row = ["map_name"] + [str(area) for area in areas]

    rows = [header_row]

    for name, stats in area_stats.items():
        row = [name]
        for area in areas:
            row.append(str(stats.get(area, 0)))

        rows.append(row)

    return rows


if __name__ == "__main__":
    area_stats = compute_area_stats()
    csv_rows = make_csv_rows(area_stats)
    print(csv_rows)

    with open("area_stats.csv", "w") as f:
        for row in csv_rows:
            f.write(",".join(row))
            f.write("\n")
