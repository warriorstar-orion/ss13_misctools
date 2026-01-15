from pathlib import Path

from avulto import DMM

PARADISE_ROOT = Path("D:/ExternalRepos/third_party/Paradise")

BUMPS = [
    "/obj/machinery/requests_console",
    "/obj/machinery/power/apc",
    
]

def rotate_wallbumps(filename:Path):
    changes_made = False
    dmm = DMM.from_file(filename)
    for td in dmm.tiles():
        pass

    if changes_made:
        dmm.save_to(filename)

def main():
    rotate_wallbumps(PARADISE_ROOT / "_maps/map_files/cyberiad/cyberiad.dmm")


if __name__ == "__main__":
    main()