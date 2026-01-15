from collections import defaultdict, OrderedDict
from numbers import Number

from dmenv import dmpath, dmrsc
from dmenv.paradise import PARA_ROOT
from mapparse.reader import Reader
from mapparse.writer import Writer
from mapparse.tile import DatumProp, PropValueList

CYBERIAD_DMM = PARA_ROOT / "_maps" / "map_files" / "cyberiad" / "cyberiad.dmm"

r = Reader(CYBERIAD_DMM)
d = r.Read()

def datum_to_hash(d):
    elms = []
    if isinstance(d, str):
        return d
    if isinstance(d, Number):
        return str(d)
    if isinstance(d, (list, tuple)):
        return tuple(sorted([datum_to_hash(x) for x in d]))
    if isinstance(d, dmpath):
        return str(d)
    if isinstance(d, dmrsc):
        return d.name
    if isinstance(d, DatumProp):
        return (d.name, datum_to_hash(d.value))
    if isinstance(d, PropValueList):
        if None in d.keys:
            return tuple(d.values)
        return tuple([(d.keys[x], d.values[x]) for x in range(len(d.keys))])
    if d is None:
        return "_None"
    if isinstance(d, (dict, OrderedDict)):
        for key, value in d.items():
            elms.append((key, datum_to_hash(value)))
        return tuple(sorted(elms))
        
    raise RuntimeError(f"can't deal with {d}")


def make_matching_sets():
    matching_sets = defaultdict(list)
    for k, tile in d.keys.items():
        contents = list()
        for datum in tile.d:
            r = datum_to_hash(datum)
            contents.append(r)

        matching_sets[tuple(sorted(contents))].append(k)

    return matching_sets


def report_matching_sets(matching_sets):
    for s, k in matching_sets.items():
        if len(k) > 1:
            l = sorted(k)
            first = l.pop(0)
            print(f"{first}: {', '.join(l)}")
            for head_coords in d.map.keys():
                d.map[head_coords] = [first if x in k else x for x in d.map[head_coords]]

    w = Writer(d)
    w.write_file(CYBERIAD_DMM)
