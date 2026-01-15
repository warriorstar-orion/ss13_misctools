from pathlib import Path

from avulto import DMM

PARADISE_ROOT = Path("D:/ExternalRepos/third_party/Paradise")

def remove_apc_dirs(filename:Path):
    changes_made = False
    dmm = DMM.from_file(filename)
    for td in dmm.tiles():
        if apcs := td.find('/obj/machinery/power/apc'):
            apc = apcs[0]
            if 'dir' in td.prefab_vars(apc):
                td.del_prefab_var(apc, 'dir')
                changes_made = True

    if changes_made:
        dmm.save_to(filename)

def main():
    remove_apc_dirs(PARADISE_ROOT / "_maps/map_files/cyberiad/cyberiad.dmm")


if __name__ == "__main__":
    main()