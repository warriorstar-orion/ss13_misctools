from PIL import Image

from api.icon import icon
from dmenv.paradise import PARA_ROOT
from dmenv.environment import Environment
from api.datum.atom import atom

env = Environment(PARA_ROOT)

dest_state = "blue_arrow_4dir"
src_state = "black_dot_4dir"

def display_scaled(im, scale=4):
    display(im.resize((scale * im.width, scale * im.height), Image.NEAREST))

t = atom()

i1 = icon('icons/sample1.dmi', icon_state=dest_state)
i2 = icon('icons/sample2.dmi', icon_state=src_state)

i1.Insert(i2, icon_state=dest_state)

t.icon = i1
t.icon_state = dest_state
