from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
import re

from avulto import DMM

MAP_PATH = Path("D:/ExternalRepos/third_party/Paradise/_maps/map_files/stations")

DIRECTIONALS = OrderedDict({
    "North-West": "Northwest",
    "North-East": "Northeast",
    "South-West": "Southwest",
    "South-East": "Southeast",
    "North West": "Northwest",
    "North East": "Northeast",
    "South West": "Southwest",
    "South East": "Southeast",
    "Northeast": "Northeast",
    "Northwest": "Northwest",
    "Southeast": "Southeast",
    "Southwest": "Southwest",
    "North": "North",
    "South": "South",
    "East": "East",
    "West": "West",
})

NAUTICALS = OrderedDict({
    "Fore-Port": "Fore Port",
    "Fore Port": "Fore Port",
    "Port-Fore": "Fore Port",
    "Port Fore": "Fore Port",
    "Fore-Starboard": "Fore Starboard",
    "Fore Starboard": "Fore Starboard",
    "Starboard-Fore": "Fore Starboard",
    "Starboard Fore": "Fore Starboard",
    "Port-Aft": "Port Aft",
    "Port Aft": "Port Aft",
    "Aft-Port": "Port Aft",
    "Aft Port": "Port Aft",
    "Starboard-Aft": "Starboard Aft",
    "Starboard Aft": "Starboard Aft",
    "Aft-Starboard": "Starboard Aft",
    "Aft Starboard": "Starboard Aft",
    "Aft": "Aft",
    "Fore": "Fore",
    "Port": "Port",
    "Starboard": "Starboard",
})

COMMON_NAME_DIRECTIONALS = OrderedDict({
    "AI Sat": "AI Satellite",
    "MiniSat": "AI Satellite",
    "Mini Satellite": "AI Satellite",
    "AI Minisatellite": "AI Satellite",
    "SM": "Supermatter",
    "Engineering Supermatter": "Supermatter",
    "Xenobio": "Xenobiology",
    "Xenobiology Lab": "Xenobiology",
    "Xenobiology Module": "Xenobiology",
    r"Mini[^-]": "",
    r"\s\s+": " ",
    "Head of Personnel Office": "Head of Personnel's Office",
    "Engineering Chief Engineer's Office": "Chief Engineer's Office",
    "HOS Office": "Head of Security's Office",
    "Xeno": "Xenobiology",
})

SCRIPT_RULES = set()

RULE_TEMPLATE = """{original_path}{{c_tag="{old_c_tag}"}} : /obj/machinery/camera{{@OLD;c_tag="{new_c_tag}"}}"""

@dataclass
class TokenizedName:
    old_name: str
    nauticals: list[str] = field(default_factory=list)
    directionals: list[str] = field(default_factory=list)
    names: list[str] = field(default_factory=list)

    def new_name(self):
        names = []
        numbers = []
        for n in self.names:
            o = n
            for old, new in COMMON_NAME_DIRECTIONALS.items():
                if re.findall(fr"\b{old}\b", o, flags=re.IGNORECASE):
                    o = o.replace(old, new)
            for match in re.findall(fr"\b\d+\b", o):
                numbers.append(match)
            o = re.sub(rf"\b\d+\b", '', o, flags=re.IGNORECASE)
                
            names.append(o.strip())

        nauticals = []
        for n in self.nauticals:
            found = False
            for old, new in NAUTICALS.items():
                if n.lower() == old.lower():
                    found = True
                    nauticals.append(new)
            if not found:
                raise RuntimeError(f"couldn't find old `{n}` in nauticals")
        directionals = []
        for d in self.directionals:
            found = False
            for old, new in DIRECTIONALS.items():
                if d.lower() == old.lower():
                    found = True
                    directionals.append(new)
            if not found:
                raise RuntimeError(f"couldn't find old `{d}` in directionals")

        result = ' '.join(names)
        if nauticals:
            if len(nauticals) > 1:
                result = nauticals[0] + ' ' + result + ' - ' + ' '.join(nauticals[1:])
            else:
                result = result + ' - ' + ' '.join(nauticals)
        if directionals:
            result = result + (' ' if len(nauticals) > 1 else ' - ') + ' '.join(directionals)
        if numbers:
            result = result + ' ' + ' '.join(numbers)
        return result

def tokenize_name(name):
    tokenized = TokenizedName(name)
    copy = name
    # for key in DIRECTIONALS.keys():
    #     if matches := re.findall(fr"\b{key}\b", copy, flags=re.IGNORECASE):
    #         tokenized.directionals += matches
    #         for m in matches:
    #             copy = re.sub(rf"\b{m}\b", '', copy, flags=re.IGNORECASE)
    # for key in NAUTICALS.keys():
    #     if matches := re.findall(fr"\b{key}\b", copy, flags=re.IGNORECASE):
    #         tokenized.nauticals += matches
    #         for m in matches:
    #             copy = re.sub(rf"\b{m}\b", '', copy, flags=re.IGNORECASE)
    # for s in re.split(r'\s+', copy):
    #     if s.strip():
    #         tokenized.names.append(s.strip())
    tokenized.names.append(copy)
    return tokenized

olds = set()
news = set()


for dmm_filepath in MAP_PATH.glob("**/*.dmm"):
    dmm = DMM.from_file(dmm_filepath)
    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        for camera_idx in tile.find("/obj/machinery/camera"):
            if tile.prefab_path(camera_idx).child_of("/obj/machinery/camera/autoname"):
                continue
            old_c_tag = tile.get_prefab_var(camera_idx, "c_tag")
            new_c_tag = tile.get_prefab_var(camera_idx, "c_tag")
            if not old_c_tag:
                print(f"{dmm_filepath}@{tile} camera missing c_tag")
                continue
            tokenized = tokenize_name(old_c_tag)
            new_name = tokenized.new_name()
            print(f"{tokenized} -> {new_name}")
            if old_c_tag != new_name:
                olds.add(old_c_tag)
                news.add(new_name)
                SCRIPT_RULES.add(RULE_TEMPLATE.format(original_path=tile.prefab_path(camera_idx), old_c_tag=old_c_tag, new_c_tag=new_name))

with open("XXXXX_rename_camera_directions.txt", "w") as f:
    for rule in sorted(SCRIPT_RULES):
        f.write(f"{rule}\n")

print(f"{len(olds)} olds, {len(news)} news")
