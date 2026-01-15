from enum import IntEnum
from pathlib import Path
from typing import Any

from avulto import DMM, DME


class DEFINED_ACCESS(IntEnum):
    ACCESS_SECURITY = 1
    ACCESS_BRIG = 2
    ACCESS_ARMORY = 3
    ACCESS_FORENSICS_LOCKERS = 4
    ACCESS_MEDICAL = 5
    ACCESS_MORGUE = 6
    ACCESS_TOX = 7
    ACCESS_TOX_STORAGE = 8
    ACCESS_GENETICS = 9
    ACCESS_ENGINE = 10
    ACCESS_ENGINE_EQUIP = 11
    ACCESS_MAINT_TUNNELS = 12
    ACCESS_EXTERNAL_AIRLOCKS = 13
    ACCESS_EMERGENCY_STORAGE = 14
    ACCESS_CHANGE_IDS = 15
    ACCESS_AI_UPLOAD = 16
    ACCESS_TELEPORTER = 17
    ACCESS_EVA = 18
    ACCESS_HEADS = 19
    ACCESS_CAPTAIN = 20
    ACCESS_ALL_PERSONAL_LOCKERS = 21
    ACCESS_CHAPEL_OFFICE = 22
    ACCESS_TECH_STORAGE = 23
    ACCESS_ATMOSPHERICS = 24
    ACCESS_BAR = 25
    ACCESS_JANITOR = 26
    ACCESS_CREMATORIUM = 27
    ACCESS_KITCHEN = 28
    ACCESS_ROBOTICS = 29
    ACCESS_RD = 30
    ACCESS_CARGO = 31
    ACCESS_CONSTRUCTION = 32
    ACCESS_CHEMISTRY = 33
    ACCESS_CARGO_BOT = 34
    ACCESS_HYDROPONICS = 35
    ACCESS_MANUFACTURING = 36
    ACCESS_LIBRARY = 37
    ACCESS_INTERNAL_AFFAIRS = 38
    ACCESS_VIROLOGY = 39
    ACCESS_CMO = 40
    ACCESS_QM = 41
    ACCESS_COURT = 42
    ACCESS_CLOWN = 43
    ACCESS_MIME = 44
    ACCESS_SURGERY = 45
    ACCESS_THEATRE = 46
    ACCESS_RESEARCH = 47
    ACCESS_MINING = 48
    ACCESS_MINING_OFFICE = 49
    ACCESS_MAILSORTING = 50
    ACCESS_MINT = 51
    ACCESS_MINT_VAULT = 52
    ACCESS_HEADS_VAULT = 53
    ACCESS_MINING_STATION = 54
    ACCESS_XENOBIOLOGY = 55
    ACCESS_CE = 56
    ACCESS_HOP = 57
    ACCESS_HOS = 58
    ACCESS_RC_ANNOUNCE = 59
    ACCESS_KEYCARD_AUTH = 60
    ACCESS_TCOMSAT = 61
    ACCESS_EXPEDITION = 62
    ACCESS_SEC_DOORS = 63
    ACCESS_PSYCHIATRIST = 64
    ACCESS_XENOARCH = 65
    ACCESS_PARAMEDIC = 66
    ACCESS_BLUESHIELD = 67
    ACCESS_NTREP = 73
    ACCESS_MAGISTRATE = 74
    ACCESS_MINISAT = 75
    ACCESS_MINERAL_STOREROOM = 76
    ACCESS_NETWORK = 77
    ACCESS_CARGO_BAY = 78
    ACCESS_SUPPLY_SHUTTLE = 79
    ACCESS_WEAPONS = 99
    ACCESS_CENT_GENERAL = 101
    ACCESS_CENT_LIVING = 102
    ACCESS_CENT_MEDICAL = 103
    ACCESS_CENT_SECURITY = 104
    ACCESS_CENT_STORAGE = 105
    ACCESS_CENT_SHUTTLES = 106
    ACCESS_CENT_TELECOMMS = 107
    ACCESS_CENT_TELEPORTER = 108
    ACCESS_CENT_SPECOPS = 109
    ACCESS_CENT_SPECOPS_COMMANDER = 110
    ACCESS_CENT_BLACKOPS = 111
    ACCESS_CENT_THUNDER = 112
    ACCESS_CENT_BRIDGE = 113
    ACCESS_CENT_COMMANDER = 114
    ACCESS_SYNDICATE = 150
    ACCESS_SYNDICATE_LEADER = 151
    ACCESS_VOX = 152
    ACCESS_SYNDICATE_COMMAND = 153
    ACCESS_TRADE_SOL = 160
    ACCESS_CRATE_CASH = 200
    ACCESS_AWAY01 = 271
    ACCESS_FREE_GOLEMS = 300
    ACCESS_THETA_STATION = 301


SPECIAL_CASE_ACCESS = {DEFINED_ACCESS.ACCESS_WEAPONS, DEFINED_ACCESS.ACCESS_RC_ANNOUNCE}

coalesce_alist = lambda l: [x for xs in [list(x.keys()) for x in l] for x in xs]

dme = DME.from_file("D:/ExternalRepos/third_party/Paradise/paradise.dme")
map_path = Path("D:/ExternalRepos/third_party/Paradise/_maps/map_files")


def convert_accesses(val: Any) -> set:
    if val is None:
        return {}
    if isinstance(val, list):
        return {DEFINED_ACCESS(x) for x in coalesce_alist(val)}
    if isinstance(val, str):
        if val == "0":
            return {}
        split = ";"
        if "," in val:
            split = ","  # some accesses use the wrong separator
        return {DEFINED_ACCESS(int(x)) for x in val.split(split)}

    return {DEFINED_ACCESS(val)}


def get_all_obj_req_accesses(access_vars: list[Any]) -> set:
    result = set()
    for var in access_vars:
        if var:
            result.update(convert_accesses(var))

    return result


access_helper_types = dict()
for pth in dme.paths_prefixed("/obj/effect/mapping_helpers/airlock"):
    typedecl = dme.typedecl(pth)
    if access := typedecl.value("access"):
        access_helper_types[pth] = convert_accesses(access)

used_access_helpers = set()
used_req_accesses = set()

for pth in dme.paths_prefixed("/obj"):
    typedecl = dme.typedecl(pth)
    used_req_accesses.update(
        get_all_obj_req_accesses(
            [
                typedecl.value("req_access"),
                typedecl.value("req_access_txt"),
                typedecl.value("req_one_access"),
                typedecl.value("req_one_access_txt"),
            ]
        )
    )

for mapfile in map_path.glob("**/*.dmm"):
    dmm = DMM.from_file(mapfile)
    for tiledef in dmm.tiles():
        for helper in tiledef.find("/obj/effect/mapping_helpers/airlock"):
            helper_path = tiledef.prefab_path(helper)
            if helper_path in access_helper_types:
                used_access_helpers.update(access_helper_types[helper_path])
        for obj in tiledef.find("/obj"):
            used_req_accesses.update(
                get_all_obj_req_accesses(
                    [
                        tiledef.get_prefab_var(obj, "req_access"),
                        tiledef.get_prefab_var(obj, "req_access_txt"),
                        tiledef.get_prefab_var(obj, "req_one_access"),
                        tiledef.get_prefab_var(obj, "req_one_access_txt"),
                    ]
                )
            )

unused_defined_accesses = {
    access
    for access in DEFINED_ACCESS
    if access not in (used_req_accesses | used_access_helpers)
} - SPECIAL_CASE_ACCESS

for x in sorted(unused_defined_accesses):
    print(f"{x.name}: {x.value}")
