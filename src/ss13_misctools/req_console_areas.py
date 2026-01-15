from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from avulto import DMM, DME, Path as p

MAPS = [
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations/boxstation.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations/cerestation.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations/deltastation.dmm",
    "D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations/metastation.dmm",
]


def fix_consoles():
    dme = DME.from_file("D:/ExternalRepos/third_party/Paradise/paradise.dme")
    for mapfile in MAPS:
        dmm = DMM.from_file(mapfile)
        for tiledef in dmm.tiles():
            if consoles := tiledef.find("/obj/machinery/requests_console"):
                area_path = tiledef.area_path()
                area_typedecl = dme.typedecl(area_path)
                area_name = area_typedecl.value("name").replace("\\improper ", "")
                area_console_name = area_typedecl.value("request_console_name")
                area_console_flags = area_typedecl.value("request_console_flags")
                for console in consoles:
                    console_dept = tiledef.get_prefab_var(console, "department")
                    console_flags = tiledef.get_prefab_var(console, "departmentType")
                    if console_dept == area_console_name:
                        tiledef.del_prefab_var(console, "department")
                    if console_flags == area_console_flags:
                        tiledef.del_prefab_var(console, "departmentType")
                    if console_dept == area_name:
                        tiledef.del_prefab_var(console, "department")
                    
                    tiledef.del_prefab_var(console, "announcementConsole")
                    tiledef.del_prefab_var(console, "name")
        dmm.save_to(dmm.filepath)


@dataclass(frozen=True)
class ConsoleSettings:
    department: str
    departmentType: int = 0
    announce: bool = False

@dataclass
class MapData:
    name: str
    dmm: DMM
    consoles_per_area: dict

    def __init__(self, filename: Path):
        self.name = filename.stem
        self.dmm = DMM.from_file(filename)
        self.consoles_per_area = defaultdict(set)

    def calculate(self):
        for tile in self.dmm.tiles():
            for req_console in tile.find("/obj/machinery/requests_console"):
                department = tile.get_prefab_var(req_console, "department")
                departmentType = tile.get_prefab_var(req_console, "departmentType", 0)
                consoleAnnounce = tile.get_prefab_var(req_console, "announcementConsole", False) and True
                if department is None and departmentType is None:
                    continue
                self.consoles_per_area[tile.area_path()].add(
                    ConsoleSettings(department, departmentType, consoleAnnounce)
                )


ALL_DATA = defaultdict(set)

for m in MAPS:
    pth = Path(m)
    map_data = MapData(pth)
    map_data.calculate()
    ALL_DATA[pth.stem] = map_data.consoles_per_area

RC_ASSIST = 1 << 0
RC_SUPPLY = 1 << 1
RC_INFO = 1 << 2


def num_to_rc_flags(i):
    flags = []
    if i & RC_ASSIST:
        flags.append("RC_ASSIST")
    if i & RC_SUPPLY:
        flags.append("RC_SUPPLY")
    if i & RC_INFO:
        flags.append("RC_INFO")

    return " | ".join(flags)

dme = DME.from_file("D:/ExternalRepos/third_party/Paradise/paradise.dme")

def remaining_varedits(mapfile:Path):
    dmm = DMM.from_file(mapfile)
    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        for console in tile.find("/obj/machinery/requests_console"):
            vals = dict()
            if 'department' in tile.prefab_vars(console):
                vals['department'] = tile.prefab_var(console, 'department')
            if 'departmentType' in tile.prefab_vars(console):
                vals['departmentType'] = tile.prefab_var(console, 'departmentType')

            if(vals):
                print(f"{mapfile.stem}: {coord} {tile.area_path()}: {vals}")

def convert(data):
    for area in sorted(data.keys()):
        info = data[area]
        
        varchanges = []
        if set(x[1] for x in info) != {None}:
            max_flags = max(x[1] for x in info if x[1] is not None)
            varchanges.append(f"\trequest_console_flags = {num_to_rc_flags(max_flags)}")
        typedecl = dme.typedecl(area)
        area_name = typedecl.value("name").replace("\\improper ", "")
        for name, flags in info:
            if name != area_name:
                varchanges.append(f'\trequest_console_name = "{name}"')
                continue
            
        if varchanges:
            print(area)
            for v in varchanges:
                print(v)
