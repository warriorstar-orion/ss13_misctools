import json
import pathlib

from IPython.display import display
from PIL import Image, ImageDraw
from api.GLOB import GLOB
from api.constants import ICON_ADD, ICON_OVERLAY, ICON_AND, ICON_UNDERLAY
from api.constants import NORTH, SOUTH, EAST, WEST
from api.constants import dirname as _d
from api.datum.atom import atom
from api.datum.atom.movable.mob.living.carbon.human import human
from api.datum.atom.movable.mob.living.carbon.human.skrell import skrell
from api.defines import LEFT, RIGHT
from api.defines import LIMBS_LAYER, BODY_LAYER, UNDERWEAR_LAYER, layer_to_name
from api.icon import icon
from dmenv import dmlist
from dmenv.environment import Environment
from dmenv.paradise import PARA_ROOT
from iconparse import image_store
from iconparse.blender_extractor import BlenderExtractor
env = Environment(PARA_ROOT)
imgstore = image_store.ImageStore(env.envroot)
DMI_FILE = pathlib.Path(env.envroot / "icons/obj/vending.dmi")
imgstore.GetDmiData(DMI_FILE)
imgstore.GetExtractor(DMI_FILE)
be = BlenderExtractor(imgstore, 'D:/SS13/icons/')
extractor = be.image_store.GetExtractor(DMI_FILE)
# be.mkdirs_for(DMI_FILE)
be.export_state(DMI_FILE, 'yellow_drobe')
# be.export_state(DMI_FILE, 'swarmer')
# be.export_state(DMI_FILE, 'swarmer_movestate')
# be.export_state(DMI_FILE, 'swarmer_melee')
# be.export_state(DMI_FILE, 'swarmer_ranged')
# be.export_state(DMI_FILE, 'swarmer_melee_movestate')
# be.export_state(DMI_FILE, 'swarmer_ranged_movestate')
