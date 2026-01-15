from pathlib import Path
import argparse
import os
import sys
import hashlib

from iconparse.extractor import ICON_ORDERING
from iconparse.image_store import ImageStore
from api.constants import dirname as _d

sys.path.append("D:\\Projects\\donk-project\\pydonk\\")

class Diff(object):
    def __init__(self, infile:Path) -> None:
        self.infile:Path = infile
        self.dme_file = None

        dmi_path = Path(infile).resolve()
        searchdir = dmi_path.parent
        while searchdir.parent != searchdir:
            has_dme = [x for x in searchdir.glob('*.dme')]
            if len(has_dme) == 1:
                self.dme_file = has_dme[0]
                break

            searchdir = searchdir.parent

        self.dme_file = Path(str(self.dme_file))

        store = ImageStore(self.dme_file.parent)
        self.extractor = store.GetExtractor(dmi_path)
        self.dmi_data = store.GetDmiData(dmi_path)

    def print_states(self):
        #states = sorted(self.dmi_data.states, key=lambda x: x.name)
        for state in self.dmi_data.states:
            for d in ICON_ORDERING[state.dirs]:
                m = hashlib.md5()
                rects = self.extractor._all_rects_for_state_and_direction(state.name, d)
                img = self.extractor.SpriteSheet(rects)
                m.update(img.tobytes())
                print(f"{_d(d).ljust(10)} {m.hexdigest()} {state.name}")

    def _print_state(self, name):
        print(f"foo {name}")


def main(infile):
    d = Diff(infile)
    d.print_states()
    # dme_file = ""

    # print("HEY")
    
    # dmi_path = Path(infile).resolve()
    # searchdir = dmi_path.parent
    # print(searchdir)
    # while searchdir.parent != searchdir:
    #     print(searchdir)
    #     has_dme = [x for x in searchdir.glob('*.dme')]
    #     print(has_dme)
    #     if len(has_dme) == 1:
    #         dme_file = has_dme[0]
    #         print(f"Found {dme_file}")
    #         break

    #     searchdir = searchdir.parent

    # print(f"dme_file={dme_file} bool(dmi_file)={bool(dme_file)}")
    # print(f"dme_file={dme_file} bool(dmi_file)={bool(dme_file)} exists={dme_file.exists()}")
    # if not bool(dme_file):
    #     print("NOT")
    #     raise RuntimeError("Foo")
    # else:
    #     print("YES")
    #store = ImageStore(dme_file.parent)
    # extractor = store.GetExtractor(dmi_path)
    # dmi_data = store.GetDmiData(dmi_path)

    # for state in dmi_data.states:
    #     print(state.name)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: git-compare-dmi foo.dmi")
        sys.exit(1)

    sys.exit(main(sys.argv[1]))