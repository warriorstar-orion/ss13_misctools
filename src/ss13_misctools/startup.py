import json
import math
from numbers import Number
import os
import pathlib
import time
from typing import Tuple

from IPython.display import display
import PIL
from PIL import Image, ImageDraw

from api import constants
from api.constants import CARDINALS
from api import defines
from api.GLOB import GLOB
from api.constants import dirname as _d
from api.datum.atom import atom
from api.datum.atom.movable.mob.living.carbon.human import human
from api.datum.atom.movable.mob.living.carbon.human.skrell import skrell

from blend.casting.manager import CastingManager
from blend.casting.member import CastMember

import api.datum.atom.movable.obj.item
import api.datum.atom.movable.obj.item.clothing.glasses.meson
import api.datum.atom.movable.obj.item.clothing.head.helmet.old
import api.datum.atom.movable.obj.item.clothing.head.helmet.space.hardsuit.mining
import api.datum.atom.movable.obj.item.clothing.head.helmet.space.nasavoid.old
import api.datum.atom.movable.obj.item.clothing.head.welding
import api.datum.atom.movable.obj.item.clothing.mask.breath
import api.datum.atom.movable.obj.item.clothing.mask.gas.fluff.kikerimask
import api.datum.atom.movable.obj.item.clothing.suit.armor.vest.old
import api.datum.atom.movable.obj.item.clothing.suit.hooded.explorer
import api.datum.atom.movable.obj.item.clothing.suit.space.hardsuit.mining
import api.datum.atom.movable.obj.item.clothing.suit.space.nasavoid.old
import api.datum.atom.movable.obj.item.gun.energy.ionrifle
import api.datum.atom.movable.obj.item.gun.energy.kinetic_accelerator
import api.datum.atom.movable.obj.item.gun.energy.laser.retro.old
import api.datum.atom.movable.obj.item.gun.energy.pulse
import api.datum.atom.movable.obj.item.multitool
import api.datum.atom.movable.obj.item.paper
import api.datum.atom.movable.obj.item.wrench
import api.datum.atom.movable.obj.item.stack.sheet.metal
import api.datum.atom.movable.obj.item.reagent_containers.glass.bucket
import api.datum.atom.movable.obj.item.storage.backpack
import api.datum.atom.movable.obj.item.storage.briefcase
import api.datum.atom.movable.obj.item.storage.belt.chef
import api.datum.atom.movable.obj.item.twohanded.kinetic_crusher
import api.datum.atom.movable.obj.item.clothing.suit.chef
import api.datum.atom.movable.obj.item.kitchen.knife
import api.datum.atom.movable.obj.item.stack.cable_coil
import api.datum.atom.movable.obj.item.reagent_containers.food.drinks.cans.beer

from api.icon import icon
from dmenv import hard_reset_iota
from dmenv import dmlist
from dmenv.environment import Environment
from dmenv.paradise import PARA_ROOT

env = Environment(PARA_ROOT)

SLOT_MAPPINGS = {
    defines.slot_wear_suit: ["wear_suit", "update_inv_wear_suit"],
    defines.slot_l_hand: ["l_hand", "update_inv_l_hand"],
    defines.slot_r_hand: ["r_hand", "update_inv_r_hand"],
    defines.slot_head: ["head", "update_inv_head"],
    defines.slot_wear_mask: ["wear_mask", "update_inv_wear_mask"],
    defines.slot_glasses: ["glasses", "update_inv_glasses"],
    defines.slot_back: ["back", "update_inv_back"],
    defines.slot_belt: ["belt", "update_inv_belt"],
}

PROP_CACHE = {}


class wielded_kinetic_crusher(
    api.datum.atom.movable.obj.item.twohanded.kinetic_crusher.kinetic_crusher
):
    def __init__(self, *args, **kwargs):
        super().__init__(self, *args, **kwargs)
        self.wielded = 1
        self.item_state = "crusher1"


class charged_ionrifle(api.datum.atom.movable.obj.item.gun.energy.ionrifle.ionrifle):
    def __init__(self, *args, **kwargs):
        super().__init__(self, *args, **kwargs)
        self.item_state = "ionrifle4"


MINER_HARDSUIT = [
    (
        api.datum.atom.movable.obj.item.clothing.suit.space.hardsuit.mining.mining,
        defines.slot_wear_suit,
        "s_hsuit",
    ),
    (
        api.datum.atom.movable.obj.item.clothing.head.helmet.space.hardsuit.mining.mining,
        defines.slot_head,
        "sh_hhelmet",
    ),
]

# list[Tuple[iota, Number, str]]
MINER_COSTUME_PIECES = [
    (
        api.datum.atom.movable.obj.item.clothing.glasses.meson.meson,
        defines.slot_glasses,
        "e_msns",
    ),
    (
        api.datum.atom.movable.obj.item.clothing.suit.hooded.explorer.explorer,
        defines.slot_wear_suit,
        "s_ssuit",
    ),
]

KINETIC_ACCELERATOR = [
    (
        api.datum.atom.movable.obj.item.gun.energy.kinetic_accelerator.kinetic_accelerator,
        defines.slot_l_hand,
        "lh_ka",
    ),
    (
        api.datum.atom.movable.obj.item.gun.energy.kinetic_accelerator.kinetic_accelerator,
        defines.slot_r_hand,
        "rh_ka",
    ),
]

KINETIC_CRUSHER = [
    (
        api.datum.atom.movable.obj.item.twohanded.kinetic_crusher.kinetic_crusher,
        defines.slot_l_hand,
        "lh_kc",
    ),
    (wielded_kinetic_crusher, defines.slot_l_hand, "lh_wkc"),
]

GAS_MASK = [
    (
        api.datum.atom.movable.obj.item.clothing.mask.breath.breath,
        defines.slot_wear_mask,
        "f_msk",
    ),
]

NNO_PROPS = [
    (api.datum.atom.movable.obj.item.paper.paper, defines.slot_r_hand, "rh_fld"),
    (
        api.datum.atom.movable.obj.item.storage.briefcase.briefcase,
        defines.slot_l_hand,
        "lh_case",
    ),
]

# {
#     "type": "/obj/item/flashlight/lantern",
#     "icon_state": "lantern-on"
# },

# /obj/item/twohanded/spear/bonespear

import api.datum.atom.movable.obj.item.twohanded.spear.bonespear
import api.datum.atom.movable.obj.item.flashlight.lantern


class lantern_on(api.datum.atom.movable.obj.item.flashlight.lantern.lantern):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.icon_state = "lantern-on"


ASHWALKER_PROPS = [
    (lantern_on, defines.slot_r_hand, "rh_ltn"),
    (
        api.datum.atom.movable.obj.item.twohanded.spear.bonespear.bonespear,
        defines.slot_l_hand,
        "lh_spr",
    ),
]


class welding_helmet_up(api.datum.atom.movable.obj.item.clothing.head.welding.welding):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.flags_inv ^= defines.HIDEMASK
        self.icon_state = "weldingup"


MINING_SUITS_INHANDS = [
    (
        api.datum.atom.movable.obj.item.clothing.suit.space.hardsuit.mining.mining,
        defines.slot_r_hand,
        "rh_hs",
    ),
]

BUCKETS = [
    (
        api.datum.atom.movable.obj.item.reagent_containers.glass.bucket.bucket,
        defines.slot_l_hand,
        "lh_bk",
    ),
    (
        api.datum.atom.movable.obj.item.reagent_containers.glass.bucket.bucket,
        defines.slot_r_hand,
        "rh_bk",
    ),
]

# COSTUME_ROLES = {
#     "cyberiad/miner/diona1": [
#         (charged_ionrifle, defines.slot_r_hand, "rh_ion"),
#         (charged_ionrifle, defines.slot_l_hand, "lh_ion"),
#     ]
#     + MINER_COSTUME_PIECES
#     + GAS_MASK
#     + KINETIC_ACCELERATOR,
#     "cyberiad/miner/human1": MINER_COSTUME_PIECES + MINER_HARDSUIT + MINING_SUITS_INHANDS + KINETIC_ACCELERATOR + GAS_MASK,
#     "cyberiad/miner/human2": MINER_COSTUME_PIECES + GAS_MASK + KINETIC_CRUSHER,
#     "cyberiad/miner/skrell1": MINER_COSTUME_PIECES + GAS_MASK + KINETIC_CRUSHER,
#     "cyberiad/miner/taj1": MINER_COSTUME_PIECES + GAS_MASK + KINETIC_ACCELERATOR,
#     "cyberiad/miner/vox1": MINER_COSTUME_PIECES + KINETIC_ACCELERATOR,
#     "players/sixzma/miner": MINER_COSTUME_PIECES + GAS_MASK + KINETIC_ACCELERATOR,
#     "players/xydonus/miner": [
#         (charged_ionrifle, defines.slot_r_hand, "rh_ion"),
#     ]
#     + MINER_COSTUME_PIECES
#     + KINETIC_ACCELERATOR
#     + GAS_MASK,
#     "players/simplecites/nno": NNO_PROPS,
#     "deathsquad": [
#         (
#             api.datum.atom.movable.obj.item.gun.energy.pulse.pulse,
#             defines.slot_l_hand,
#             "lh_pls",
#         ),
#         (
#             api.datum.atom.movable.obj.item.gun.energy.pulse.pulse,
#             defines.slot_r_hand,
#             "rh_pls",
#         ),
#     ],
#     # HACK(wso): Fluff item helmet acts weird with welding helmet
#     "players/confectioncore/engi": [
#         (
#             welding_helmet_up, defines.slot_head, "h_wh",
#         ),
#         (
#             api.datum.atom.movable.obj.item.clothing.mask.gas.fluff.kikerimask.kikerimask, defines.slot_wear_mask, "m_kk",
#         )
#     ],
#     "players/disheveled/cargo_tech": BUCKETS,
#     "players/carthusia/janitor": BUCKETS,
#     "ashwalker1": ASHWALKER_PROPS,
#     "ashwalker2": ASHWALKER_PROPS,
# }

COSTUME_ROLES = {
    "cyberiad/rd/human1": [
        (
            api.datum.atom.movable.obj.item.multitool.multitool,
            defines.slot_r_hand,
            "rh_mt",
        ),
        (
            api.datum.atom.movable.obj.item.stack.sheet.metal.metal,
            defines.slot_r_hand,
            "rh_mtl",
        ),
        (
            api.datum.atom.movable.obj.item.stack.cable_coil.cable_coil,
            defines.slot_r_hand,
            "rh_cbl",
        ),
        (
            api.datum.atom.movable.obj.item.wrench.wrench,
            defines.slot_r_hand,
            "rh_wrn",
        ),
    ],
    "theta/scientist": [
        (
            api.datum.atom.movable.obj.item.gun.energy.laser.retro.old.old,
            defines.slot_l_hand,
            "lh_lz",
        ),
        (
            api.datum.atom.movable.obj.item.gun.energy.laser.retro.old.old,
            defines.slot_r_hand,
            "rh_lz",
        ),
        (
            api.datum.atom.movable.obj.item.clothing.suit.armor.vest.old.old,
            defines.slot_wear_suit,
            "su_av",
        ),
        (
            api.datum.atom.movable.obj.item.clothing.suit.armor.vest.old.old,
            defines.slot_l_hand,
            "lh_av",
        ),
        (
            api.datum.atom.movable.obj.item.clothing.head.helmet.old.old,
            defines.slot_head,
            "hd_hlm",
        ),
        (
            api.datum.atom.movable.obj.item.clothing.head.helmet.old.old,
            defines.slot_r_hand,
            "rh_hlm",
        ),
    ],
    "theta/scientist2": [
        (
            api.datum.atom.movable.obj.item.storage.belt.chef.chef,
            defines.slot_belt,
            "bl_ap",
        ),
        (
            api.datum.atom.movable.obj.item.kitchen.knife.knife,
            defines.slot_l_hand,
            "lh_kf",
        ),
        (
            api.datum.atom.movable.obj.item.reagent_containers.food.drinks.cans.beer.beer,
            defines.slot_r_hand,
            "rh_br",
        ),
    ],
    "theta/scientist3": [
        (
            api.datum.atom.movable.obj.item.storage.backpack.backpack,
            defines.slot_l_hand,
            "lh_bp",
        ),
        (
            api.datum.atom.movable.obj.item.storage.backpack.backpack,
            defines.slot_r_hand,
            "rh_bp",
        ),
        (
            api.datum.atom.movable.obj.item.storage.backpack.backpack,
            defines.slot_back,
            "b_bp",
        ),
        (
            api.datum.atom.movable.obj.item.clothing.suit.space.nasavoid.old.old,
            defines.slot_wear_suit,
            "su_vd",
        ),
        (
            api.datum.atom.movable.obj.item.clothing.head.helmet.space.nasavoid.old.old,
            defines.slot_head,
            "hd_vd",
        ),
    ],
    "theta/scientist4": [
        (
            api.datum.atom.movable.obj.item.multitool.multitool,
            defines.slot_l_hand,
            "lh_mt",
        ),
    ],
}

NON_COSTUME_ROLES = ["players/warriorstar/ntr"]

# NON_COSTUME_ROLES = [
#     # Players
#     "players/aligote/assistant",
#     "players/arczelf/chef",
#     "players/charliminator/sec",
#     "players/daeodon/qm",
#     "players/dearmochi/cmo",
#     "players/devanstrife/captain",
#     "players/farie82/doctor",
#     "players/itsmarmite/officer",
#     "players/marginalorb/nno",
#     "players/manarith/sci",
#     "players/rythenx/hop",
#     "players/stoniest/sci",
#     "players/warriorstar/ntr",
#     "players/wingedyordle/sec",
#     # Cyberiad Crew
#     "cyberiad/assistant/human1",
#     "cyberiad/cargo/vox1",
#     "cyberiad/coroner/drask",
#     "cyberiad/engi/grey1",
#     "cyberiad/robo/human1",
#     "cyberiad/psych/nian",
#     "cyberiad/engi/slime",
#     "cyberiad/chap/human",
#     "cyberiad/botany/human1",
#     "cyberiad/assistant/human2",
#     "cyberiad/iaa/plasmaman",
#     "cyberiad/assistant/grey1",
#     "cyberiad/bar/nian1",
#     "cyberiad/blueshield/skrell",
#     "cyberiad/doc/human1",
#     "cyberiad/para/human1",
#     # Trurl Staff/Visitors
#     "solgov/rep/human1",
#     "trurl/business/human1",
#     "trurl/business/human2",
#     "trurl/uniform/human_solfed1",
#     "trurl/uniform/human_vip",
#     "trurl/uniform/ice_thorn",
#     "trurl/bartender",
#     # Generic characters
#     "clown",
# ]


def check_obscured_slots(cfg):
    obscured = dmlist()

    if defines.slot_wear_suit in cfg:
        s = cfg[defines.slot_wear_suit][0]
        if s not in PROP_CACHE:
            PROP_CACHE[s] = s(None)
        obj = PROP_CACHE[s]
        if obj.flags_inv & defines.HIDEGLOVES:
            obscured |= defines.slot_gloves
        if obj.flags_inv & defines.HIDEJUMPSUIT:
            obscured |= defines.slot_w_uniform
        if obj.flags_inv & defines.HIDESHOES:
            obscured |= defines.slot_shoes

    if defines.slot_head in cfg:
        s = cfg[defines.slot_head][0]
        if s not in PROP_CACHE:
            PROP_CACHE[s] = s(None)
        obj = PROP_CACHE[s]
        if obj.flags_inv & defines.HIDEMASK:
            obscured |= defines.slot_wear_mask
        if obj.flags_inv & defines.HIDEEYES:
            obscured |= defines.slot_glasses
        if obj.flags_inv & defines.HIDEEARS:
            obscured |= defines.slot_r_ear
            obscured |= defines.slot_l_ear

    return obscured


def equip(atom: human, slot, costume_piece: api.datum.atom.movable.obj.item.item):
    mappings = SLOT_MAPPINGS[slot]
    if costume_piece not in PROP_CACHE:
        PROP_CACHE[costume_piece] = costume_piece(None)
    atom.equip_to_slot_if_possible(PROP_CACHE[costume_piece], slot)
    getattr(atom, mappings[1])()


def unequip(atom: human, slot):
    mappings = SLOT_MAPPINGS[slot]
    setattr(atom, mappings[0], None)
    getattr(atom, mappings[1])()


def make_costume_pieces(cast_member: CastMember, costume_pieces, log=False):
    start_time = time.time()
    all_poses = set()
    original_pieces = {
        defines.slot_head: cast_member.atom.head,
        defines.slot_wear_mask: cast_member.atom.wear_mask,
    }
    count = int(math.pow(2, len(costume_pieces)))
    suffixes = set()
    if log:
        print(f"make_costume_pieces: cast_member={cast_member.key} count={count}")

    def make_suffix(cfg):
        result = []
        for k in sorted(cfg.keys()):
            result.append(cfg[k][2])
        return "-".join(result)

    # Iterate over every value in the permutation set
    for i in range(0, count):
        complete_config = {}
        # config_start_time = time.time()
        # Config is the set of binary values for the costume permutation e.g. [1, 1, 0, 1]
        config = [y for y in reversed([int(x) for x in f"{i:0{len(costume_pieces)}b}"])]
        if log:
            print(f"make_costume_pieces: config={config}")
        for idx, piece in enumerate(costume_pieces):
            obj, slot, display_name = piece
            if log:
                print(
                    f"make_costume_pieces:\n\tobj={obj}\n\tslot={defines.SLOT_TO_NAME[slot]} display_name={display_name}"
                )
            should_use = config[idx]
            if should_use and slot not in complete_config:
                complete_config[slot] = piece

                if (
                    obj == wielded_kinetic_crusher
                    and defines.slot_r_hand in complete_config
                ):
                    complete_config.pop(slot)
                    continue

                if slot in check_obscured_slots(complete_config):
                    complete_config.pop(slot)
                    continue

                HARDSUIT = (
                    "/datum/atom/movable/obj/item/clothing/suit/space/nasavoid/old"
                )
                HARDSUIT_HELMET = "/datum/atom/movable/obj/item/clothing/head/helmet/space/nasavoid/old"

                if obj.PATH.startswith(
                    # "/datum/atom/movable/obj/item/clothing/head/helmet/space/hardsuit"
                    HARDSUIT_HELMET
                ):
                    # api.datum.atom.movable.obj.item.clothing.suit.space.hardsuit.hardsuit
                    if (
                        defines.slot_wear_suit in complete_config
                        and not complete_config[defines.slot_wear_suit][
                            0
                        ].PATH.startswith(HARDSUIT)
                    ):
                        complete_config.pop(slot)
                        continue
                    if defines.slot_wear_suit not in complete_config:
                        complete_config.pop(slot)
                        continue
                if (
                    obj.PATH.startswith(HARDSUIT)
                    and defines.slot_head in complete_config
                ):
                    # api.datum.atom.movable.obj.item.clothing.suit.space.hardsuit.hardsuit
                    if defines.slot_head in complete_config and not complete_config[
                        defines.slot_head
                    ][0].PATH.startswith(HARDSUIT_HELMET):
                        complete_config.pop(slot)
                        continue

                if log:
                    print(f"\tshould_use=True\n")

        suffix = make_suffix(complete_config)
        # print(f"Discovered suffix={suffix}")

        if suffix in suffixes:
            # print(f"skipped existing suffix={suffix}")
            continue

        suffixes.add(suffix)
        print(f"added new suffix={suffix}")

        for obj, slot, _ in complete_config.values():
            equip(cast_member.atom, slot, obj)

        new_pose = f"{cast_member.key}{'/' if suffix else ''}{suffix}"
        if new_pose not in all_poses:
            all_poses.add(new_pose)
            cast_member.make_image_textures(suffix=suffix)
            if log:
                print(f"make_costume_pieces: total suffix={suffix}")
            if log:
                display_scaled(
                    env._render_appearance(cast_member.atom, dir=constants.SOUTH)
                )

        for slot in complete_config.keys():
            unequip(cast_member.atom, slot)

        for slot, eq in original_pieces.items():
            if eq:
                unequip(cast_member.atom, slot)
                equip(cast_member.atom, slot, type(eq))

        cast_member.atom.update_body()

        # config_end_time = time.time()
        # print(f"{cast_member.key} config {config}/{suffix} generated in {config_end_time - config_start_time}s")

    end_time = time.time()
    print(f"{cast_member.key} generated in {end_time - start_time}s total.")
    return [f"casting/{x}" for x in sorted(all_poses)]


def run_all(casting_manager: CastingManager):
    all_results = []
    json_root = pathlib.Path("D:/Projects/3DModeling/Project_Friction/casting/")

    for cast_key in NON_COSTUME_ROLES:
        print(f"# NON-COSTUME PIECES: {cast_key}")
        cast_member = casting_manager.inflate_cast_member(cast_key)
        cast_member.make_image_textures()
        all_results.append(f"casting/{cast_key}")
    # all_results += [
    #     # Arbitrary non-organics that have directional sprites
    #     "casting/legion"
    # ]

    with open(json_root / "auto_costumes.json", "w") as f:
        json.dump(sorted(all_results), f, indent=4, sort_keys=True)
