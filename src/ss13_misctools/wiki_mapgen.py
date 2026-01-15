import sys
sys.path.append("D:/Projects/donk-project/pydonk/")
import argparse
import json
import os
import random
import re
from pathlib import Path
from collections import OrderedDict, defaultdict, namedtuple
from typing import Callable, Dict, Pattern, Set, Tuple

from PIL import Image
import pygame

from api import constants
from avulto import Path as p
from avulto import DMM, DME, Tile, Dir
from dmenv.environment import Environment
from dmenv.paradise import PARA_ROOT
from iconparse.image_store import ImageStore
from mapparse.reader import Reader, TreeToDmmData
from mapparse.writer import Writer
from mapparse.examples.pathfinder import Node, PortalDoorSolver

OneIndexedCoords = namedtuple('Coords', ['x', 'y', 'z'])

IGNORED_PATH_REGEXES: Set[Pattern] = {
    re.compile('atmospherics.*hidden'),
    re.compile('^/obj/structure/cable'),
    re.compile('^/obj/structure/disposalpipe'),
}


class MapIterator(object):
    def __init__(self, dmm: DMM) -> None:
        self.dmm = dmm
        # TODO(wso): Stop hardcoding this crap
        self.map_width = self.dmm.extents[0]
        self.map_height = self.dmm.extents[1]
        self.icon_size = 32

    def _iterate(self, tile_op: Callable[[Tile, OneIndexedCoords], None], tile_pred: Callable[[Tile, OneIndexedCoords], None] = None) -> None:
        for coords in self.dmm.coords():
            ncoords = OneIndexedCoords(x=coords[0], y=coords[1], z=coords[2])
            tile = self.dmm.tiledef(*coords)
            if tile_pred:
                if tile_pred(tile, ncoords):
                    tile_op(tile, ncoords)
                else:
                    continue
            else:
                tile_op(tile, ncoords)

class BoundRect(object):
    def __init__(self, max_width, max_height):
        self.min_x: int = max_width
        self.min_y: int = max_height
        self.max_x: int = 0
        self.max_y: int = 0

    def adjust(self, coords: OneIndexedCoords):
        self.min_x = min(self.min_x, coords.x)
        self.min_y = min(self.min_y, coords.y)
        self.max_x = max(self.max_x, coords.x)
        self.max_y = max(self.max_y, coords.y)


class EntireMapFinder(MapIterator):
    def __init__(self, dmm: DMM) -> None:
        super().__init__(dmm)
        self.coords = set()
        self.min_x = 1
        self.min_y = 1
        self.max_x = 255
        self.max_y = 255

    def iterate(self):
        self._iterate(self.operation, self.predicate)

    def predicate(self, tile: Tile, coords: OneIndexedCoords) -> None:
        return True

    def operation(self, tile: Tile, coords: OneIndexedCoords) -> None:
        self.coords.add(coords)

class WikiTagMapFinder(MapIterator):
    def __init__(self, tree: TreeToDmmData, tag_prefix) -> None:
        super().__init__(tree)
        self.tag_prefix = tag_prefix
        self.coords_per_tag: defaultdict[str, Set[OneIndexedCoords]] = defaultdict(set)
        self.dimensions_per_tag: dict[str, BoundRect] = dict()

    def iterate(self):
        self._iterate(self.operation, self.predicate)
        if not self.coords_per_tag:
            print("warning: no tiles found")

    def predicate(self, tile: Tile, coords: OneIndexedCoords) -> None:
        return True
        # objs = tile.get_datums_of_type('/obj')

        # return (objs
        #         and 'tag' in tile.get_propnames(objs[0])
        #         and tile.get_value(objs[0], 'tag').startswith(self.tag_prefix))

    def operation(self, tile: Tile, coords: OneIndexedCoords) -> None:
        objs = tile.find('/obj')
        for obj_idx in objs:
            tag = tile.prefab_var(obj_idx, 'tag')
            if tag.startswith(self.tag_prefix):
                if tag not in self.dimensions_per_tag:
                    self.dimensions_per_tag[tag] = BoundRect(self.map_width, self.map_height)
                self.dimensions_per_tag[tag].adjust(coords)
                self.coords_per_tag[tag].add(coords)

REQUIRED_ATTRS = {'icon', 'icon_state', 'dir', 'layer', 'pixel_x', 'pixel_y'}

def avulto_build_objtree(dme: DME):
    result = defaultdict(dict)
    for pth in dme.paths_prefixed('/'):
        if pth == p('/'):
            continue
        for attr in REQUIRED_ATTRS:
            if val := dme.typedecl(pth).value(attr):
                result[pth][attr] = val

    return result



class DefaultMapRenderer(object):
    

    def __init__(self, dmm: DMM, image_store: ImageStore, dme: DME):
        self.dmm = dmm
        self.map_finder: EntireMapFinder = EntireMapFinder(self.dmm)
        self.map_finder.iterate()
        x_tilecount = self.map_finder.max_x - self.map_finder.min_x
        y_tilecount = self.map_finder.max_y - self.map_finder.min_y
        self.x_resolution = (x_tilecount + 1) * self.map_finder.icon_size
        self.y_resolution = (y_tilecount + 1) * self.map_finder.icon_size
        self.dme = dme
        self.flattened_objtree = avulto_build_objtree(self.dme)  # processors.process_objtree(self.objjson)
        self.image_store = image_store

    def render(self):
        i = Image.new('RGBA', (self.x_resolution,
                      self.y_resolution), (0, 0, 0, 0))
        for coord in self.dmm.coords():
            tile = self.dmm.tiledef(*coord)

            # Turf
            turf_path = tile.turf_path()
            turf_idx = tile.find('/turf')[0]
            if turf_path not in self.flattened_objtree:
                raise RuntimeError(f"cannot find expected turf {turf_path}")
            turf_obj = self.flattened_objtree[turf_path]
            # print(f"before:          {turf_obj}")
            # print(f"after inflate:   {turf_obj}")
            turf_obj = dict(self.flattened_objtree[turf_path])

            propnames = tile.prefab_vars(turf_idx)
            for attr in REQUIRED_ATTRS:
                if attr in propnames:
                   turf_obj[attr] = tile.prefab_var(turf_idx, attr)

            # print(f"after overwrite: {turf_obj}\n")

            icon_file = str(turf_obj['icon'])
            icon_state = turf_obj['icon_state']
            icon_dir = turf_obj['dir']

            extractor = self.image_store.GetExtractor(icon_file)
            if icon_state not in extractor.dmi.state_names():
                continue
            if icon_dir not in extractor.dmi.state(icon_state).dirs():
                icon_dir = Dir.SOUTH

            rect = extractor.get_rect(icon_state, icon_dir, frame=0)
            image = extractor.image_from_rect(rect)
            paste_x = coord[0] - self.map_finder.min_x
            paste_y = (self.map_finder.max_y - self.map_finder.min_y) - \
                (coord[1] - self.map_finder.min_y)
            box = [paste_x * self.map_finder.icon_size, paste_y * self.map_finder.icon_size]
            i.paste(image, box)

        return i


# STATION_MAPS = {
#     'box': 'D:/ExternalRepos/third_party/Paradise/_maps/map_files/cyberiad/cyberiad.dmm',
#     'delta': 'D:/ExternalRepos/third_party/Paradise/_maps/map_files/delta/delta.dmm',
#     'meta': 'D:/ExternalRepos/third_party/Paradise/_maps/map_files/metastation/metastation.dmm',
# }
# MAP_FILENAME = os.path.expanduser(STATION_MAPS['box'])
# r = Reader(MAP_FILENAME)
# tree = r.Read()

# env = Environment(paradise.PARA_ROOT)
# imgstore = ImageStore(env.envroot)


def setup_pygame():
    pygame.init()
    pygame.font.init()
    screen = pygame.display.set_mode((255 * 4, 255 * 4))

    return screen


def pil_image_to_pygame_surface(i: Image.Image):
    surface = pygame.image.fromstring(i.tobytes(), i.size, i.mode)
    return surface


def generate_renderer(dme:DME, dmm:DMM):    
    env = Environment(Path(PARA_ROOT))
    image_store = ImageStore(env.envroot)
    wmr = DefaultMapRenderer(dmm, image_store, dme)

    return wmr
