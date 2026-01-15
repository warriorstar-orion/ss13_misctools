from pathlib import Path

from avulto import DMM

PARADISE_ROOT = Path("D:/ExternalRepos/third_party/Paradise")

def fix_whitespace(filename:Path):
    dmm = DMM.from_file(filename)
    dmm.save_to(filename)

def main():
    fix_whitespace(PARADISE_ROOT / "_maps/map_files/cyberiad/cyberiad.dmm")


if __name__ == "__main__":
    main()