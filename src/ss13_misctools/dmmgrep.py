from avulto import DMM, DME, DMI, Path as p
from pathlib import Path
import click


@click.command()
@click.argument("term")
@click.argument("rootdir")
def main(term, rootdir):
    dmm_rootdir = Path(rootdir)
    files = [dmm_rootdir] if dmm_rootdir.is_file() else dmm_rootdir.glob("**/*.dmm")
    for dmm_file in files:
        dmm = DMM.from_file(dmm_file)
        for coord in dmm.coords():
            tiledef = dmm.tiledef(*coord)
            if count := tiledef.find(term):
                print(f"{dmm.filepath}: {coord} ({tiledef.area_path()}): {len(count)}")


if __name__ == "__main__":
    main()
