from mapparse.reader import Reader
from mapparse.writer import Writer
from dmenv.paradise import PARA_ROOT


def parse_all_maps():
    parsed = {}

    for m in PARA_ROOT.glob("_maps/**/*.dmm"):
        print(m)
        r = Reader(str(m))
        parsed[m] = r.Read()

    return parsed


#maps = [PARA_ROOT / "_maps" / "map_files" / "RandomRuins" / "SpaceRuins" / "syndiecakesfactory.dmm"]

def parse_standalone(maps):
    parsed = {}

    for m in maps:
        print(m)
        r = Reader(str(m))
        parsed[m] = r.Read()

    return parsed

def write_all(parsed_maps):
    for filename, dmm in parsed_maps.items():
        w = Writer(dmm)
        w.write_file(filename)
        print(filename)

# if __name__ == "__main__":
#     x = parse_standalone(maps)
#     write_all(x)