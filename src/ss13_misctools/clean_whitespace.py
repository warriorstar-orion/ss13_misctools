from pathlib import Path

from avulto import DMM

BASE_MAP_PATH = Path("D:/ExternalRepos/third_party/Paradise/_maps")

def fix_whitespace(mappath:Path):
    print(mappath)
    dmm = DMM.from_file(mappath)
    dmm.save_to(dmm.filepath)


if __name__ == "__main__":
    for map in BASE_MAP_PATH.glob("**/*.dmm"):
        fix_whitespace(map)