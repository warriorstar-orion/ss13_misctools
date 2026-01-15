from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from avulto import DMI, Dir, IconState, Rect

@dataclass
class ComparisonResult:
    name: bool
    frames: bool
    delays: bool
    dirs: bool
    movement: bool
    rewind: bool
    data: dict[Dir, list[bool]]

    def __init__(self):
        self.data = defaultdict(list)

@dataclass
class IconStateData:
    icon_state: IconState
    rects: dict[Dir, list[Rect]]
    datas: dict[Dir, list[bytes]]

    def __init__(self, dmi: DMI, icon_state: IconState):
        self.icon_state = icon_state
        self.rects = dict()
        self.datas = dict()
        for d in self.icon_state.dirs():
            self.rects[d] = [self.icon_state.rect(d, x) for x in range(self.icon_state.frames())]
        for d in self.rects.keys():
            self.datas[d] = [dmi.data_rgba8(r) for r in self.rects[d]]

@dataclass
class DupeComparison:
    filename: Path
    dmi: DMI
    dupes: dict[str, list[IconStateData]]

    def __init__(self, filename):
        self.filename = filename
        self.dmi = DMI.from_file(self.filename)
        self.dupes = defaultdict(list)
        for state in self.dmi.states():
            icon_state_data = IconStateData(self.dmi, state)
            self.dupes[state.name()].append(icon_state_data)

    def duped_names(self) -> list[str]:
        result = list()
        for name, states in self.dupes.items():
            if len(states) > 1:
                result.append(name)

        return result
    
    def dupe_count(self, name:str) -> int:
        return len(self.dupes[name])

    def compare(self, state_name:str, i:int, j:int) -> ComparisonResult:
        statedata_i = self.dupes[state_name][i]
        statedata_j = self.dupes[state_name][j]

        comp_result = ComparisonResult()
        comp_result.name = statedata_i.icon_state.name() == statedata_j.icon_state.name()
        comp_result.frames = statedata_i.icon_state.frames() == statedata_j.icon_state.frames()
        comp_result.delays = statedata_i.icon_state.delays() == statedata_j.icon_state.delays()
        comp_result.dirs = statedata_i.icon_state.dirs() == statedata_j.icon_state.dirs()
        comp_result.movement = statedata_i.icon_state.movement() == statedata_j.icon_state.movement()
        comp_result.rewind = statedata_i.icon_state.rewind() == statedata_j.icon_state.rewind()

        for d in statedata_i.datas.keys():
            for frame in range(statedata_i.icon_state.frames()):
                comp_result.data[d].append(statedata_i.datas[d][frame] == statedata_j.datas[d][frame])

        return comp_result