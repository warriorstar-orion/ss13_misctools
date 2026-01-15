import sys
import os

# sys.path.append(os.path.expanduser("D:/Projects/donk-project/pydonk/"))
sys.path.append(os.path.expanduser("~/Projects/donk-project/pydonk/"))
import argparse
import shlex
import json
import os
import random
import hashlib
import re
import subprocess
import datetime
from pathlib import Path
from collections import defaultdict, namedtuple
from typing import Callable, Dict, Optional, Pattern, Set

from avulto import DMM, DME, Path as p, Tile
from PIL import Image, ImageFont, ImageDraw
import pygit2

from api import constants
from dmenv.environment import Environment
from dmenv import dmpath, dmrsc
from blend.assets import ImageStore

OneIndexedCoords = namedtuple("Coords", ["x", "y", "z"])

IGNORED_PATH_REGEXES: Set[Pattern] = {
    re.compile("atmospherics.*hidden"),
    re.compile("^/datum/atom/movable/obj/structure/cable"),
    re.compile("^/datum/atom/movable/obj/structure/disposalpipe"),
    re.compile("^/datum/atom/movable/obj/effect"),
}


class MapIterator(object):
    def __init__(self, dmm: DMM) -> None:
        # TODO(wso): Stop hardcoding this crap
        self.dmm = dmm
        self.map_width = dmm.extents[0]
        self.map_height = dmm.extents[1]
        self.icon_size = 32

    def _iterate(
        self,
        tile_op: Callable[[Tile, OneIndexedCoords], None],
        tile_pred: Optional[Callable[[Tile, OneIndexedCoords], Optional[bool]]] = None,
    ) -> None:
        for y in range(1, self.map_height):
            for idx, x in enumerate(range(1, self.map_width)):
                try:
                    tile = self.dmm.tiledef(x, y, 1)

                    # print(f"idx={idx} key={key} coords={coords}", end='')
                    new_coords = OneIndexedCoords(
                        x=int((idx - 1) % (self.map_width)) + 1,
                        y=int((idx - 1) / (self.map_width)) + 1,
                        z=1,
                    )
                        # print(f"==> coords={new_coords}")

                    if tile_pred:
                        if tile_pred(tile, new_coords):
                            tile_op(tile, new_coords)
                        else:
                            continue
                    else:
                        tile_op(tile, new_coords)
                except Exception as ex:
                    print(f"failed to iterate on coord {x},{y},1")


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
        self.all_tile_coords = set()
        self.min_x = 1
        self.min_y = 1
        self.max_x = self.dmm.extents[0]
        self.max_y = self.dmm.extents[1]

    def iterate(self):
        self._iterate(self.operation, self.predicate)

    def predicate(self, tile: Tile, coords: OneIndexedCoords) -> Optional[bool]:
        return True

    def operation(self, tile: Tile, coords: OneIndexedCoords) -> None:
        self.all_tile_coords.add(coords)

REQUIRED_ATTRS = {"icon", "icon_state", "dir", "layer", "pixel_x", "pixel_y"}        

def avulto_build_objtree(dme: DME):
    result = defaultdict(dict)
    for pth in dme.paths_prefixed('/'):
        if pth == p('/'):
            continue
        for attr in REQUIRED_ATTRS:
            if val := dme.typedecl(pth).value(attr):
                result[pth][attr] = val

    return result        


class TimelapseMapRenderer(object):
    
    def __init__(
        self,
        map_iterator: MapIterator,
        dmm: DMM,
        image_store: ImageStore,
        flattened_objtree_path: dict,
    ):
        self.map_iterator = map_iterator
        self.x_tilecount = self.map_iterator.max_x - self.map_iterator.min_x
        self.y_tilecount = self.map_iterator.max_y - self.map_iterator.min_y
        self.x_resolution = (self.x_tilecount + 1) * self.map_iterator.icon_size
        self.y_resolution = (self.y_tilecount + 1) * self.map_iterator.icon_size
        self.flattened_objtree = flattened_objtree_path
        self.image_store = image_store
        self.dmifile_resolution: dict[str, Path] = dict()
        self.final_image: Optional[Image.Image] = None
        self.tile_render_count = 0

    def inflate_parent_attrs(self, pth):
        walker = dmpath(pth)
        while (
            not set(self.flattened_objtree[pth].keys()).issuperset(REQUIRED_ATTRS)
            and walker != dmpath.Root
        ):
            for attr in REQUIRED_ATTRS:
                if (
                    attr not in self.flattened_objtree[pth]
                    and walker in self.flattened_objtree
                ):
                    p_attrs = self.flattened_objtree[walker]
                    if attr in p_attrs:
                        self.flattened_objtree[pth][attr] = p_attrs[attr]
            walker = walker.parent()
        if "dir" not in self.flattened_objtree[pth]:
            self.flattened_objtree[pth]["dir"] = constants.SOUTH
        if not constants.is_valid_dir(self.flattened_objtree[pth]["dir"]):
            self.flattened_objtree[pth]["dir"] = constants.SOUTH
        if "pixel_x" not in self.flattened_objtree[pth]:
            self.flattened_objtree[pth]["pixel_x"] = 0
        if "pixel_y" not in self.flattened_objtree[pth]:
            self.flattened_objtree[pth]["pixel_y"] = 0

    def __render_atom_onto(
        self, tile: Tile, tile_coord, atom_idx: int, atom_path: p
    ):
        if atom_path not in self.flattened_objtree:
            raise RuntimeError(f"cannot find expected atom {atom_path}")
        atom_obj = self.flattened_objtree[atom_path]
        self.inflate_parent_attrs(atom_path)
        instance_obj = dict()
        instance_obj.update(**atom_obj)

        propnames = tile.prefab_vars(atom_idx)
        for attr in REQUIRED_ATTRS:
            if attr in propnames:
                instance_obj[attr] = tile.prefab_var(atom_idx, attr)

        extractor = None
        rect = None

        str_icon = instance_obj["icon"]
        if isinstance(instance_obj["icon"], dmrsc):
            str_icon = instance_obj["icon"].name
        if str_icon not in self.dmifile_resolution:
            self.dmifile_resolution[str_icon] = find_replacement_icon_file(
                self.image_store.root, str_icon
            )
        extractor = self.image_store.GetExtractor(self.dmifile_resolution[str_icon])

        if extractor:
            try:
                rect = extractor.dmi.state(instance_obj.get("icon_state", "")).rect(dir, frame=0)
            except KeyError as ex:
                print(f"path {atom_path} is completely missing a key: {instance_obj}")
                print("this probably means it shouldn't be rendered at all anyway")

        if extractor and rect:
            try:
                img = extractor.image_from_rect(rect)
                paste_x = tile_coord.x - self.map_iterator.min_x
                paste_y = ((self.map_iterator.max_y - self.map_iterator.min_y) -
                    (tile_coord.y - self.map_iterator.min_y))

                box = [
                    paste_x * self.map_iterator.icon_size + instance_obj["pixel_x"],
                    paste_y * self.map_iterator.icon_size - instance_obj["pixel_y"],
                ]
                self.final_image.paste(img, box, img)
            except Exception as ex:
                # raise(ex)
                print(f"Atom paint failure: {ex}")
                print("Continuing")

    def __render_tile_onto(self, tile: Tile, tile_coord):
        # Turf
        turf_path = tile.turf_path()
        turf_idx = tile.find('/turf')[0]
        self.__render_atom_onto(tile, tile_coord, turf_idx, turf_path)
        # Objects
        object_idxes = tile.get_datums_with_prefix(dmpath.Obj)
        for idx in sorted(object_idxes):
            obj_path = tile.get_datum_name(idx)
            if obj_path == dmpath.Obj:
                continue

            skip = False
            for regex in IGNORED_PATH_REGEXES:
                if regex.search(str(obj_path)):
                    skip = True

            if skip:
                continue

            self.__render_atom_onto(tile, tile_coord, idx, obj_path)
        self.tile_render_count += 1

    def render(self, z_level=1) -> Image.Image:
        self.final_image = Image.new(
            "RGBA", (self.x_resolution, self.y_resolution), (0, 0, 0, 0)
        )
        for tile_coord in self.map_iterator.all_tile_coords:
            if tile_coord.z == z_level:
                tile = self.map_iterator.tree.tiledef_for_coords(*tile_coord)
                self.__render_tile_onto(tile, tile_coord)

        print(f"{self.tile_render_count} tiles rendered.")
        return self.final_image


def find_replacement_icon_file(envroot: Path, original_path: str) -> Path:
    if isinstance(original_path, dmrsc):
        original_path = original_path.name
    fn = Path(original_path).name
    if (envroot / original_path).exists():
        return original_path

    dmi = [x for x in envroot.glob(f"**/{fn}")]
    if dmi:
        return dmi[0]


def main():
    # big_mono = ImageFont.truetype("VCR_OSD_MONO_1.001.ttf", 200)
    # small_mono = ImageFont.truetype("VCR_OSD_MONO_1.001.ttf", 100)

    parser = argparse.ArgumentParser(
        description="Generate images of specific station tiles."
    )
    parser.add_argument("--dmm_file", dest="dmm_file", required=True)
    parser.add_argument("--environment_root", dest="env_root", required=True)
    parser.add_argument(
        "--tag_prefix", dest="tag_prefix", required=False, default="wikimap_"
    )
    parser.add_argument("--head_only", action="store_true")
    parser.add_argument("--binarypb_outdir", dest="binarypb_outdir", required=True)
    parser.add_argument("--dme_file", dest="dme_file", required=True)
    parser.add_argument("--skip_json", action="store_true")
    parser.add_argument("--output_dir", dest="output_dir", required=True)
    args = parser.parse_args()

    envroot = Path(os.path.expanduser(args.env_root))
    dmm_path: Path = envroot / os.path.expanduser(args.dmm_file)
    binarypb_outdir: Path = Path(os.path.expanduser(args.binarypb_outdir))
    repo = pygit2.Repository(envroot)
    output_dir: Path = Path(os.path.expanduser(args.output_dir))

    if not binarypb_outdir.exists():
        binarypb_outdir.mkdir(parents=True, exist_ok=True)

    def snapshot_ref(commit):
        last_seen_file_hash = ""
        last_seen_date = datetime.date(1, 1, 1)

        # repo.reset(commit.oid, pygit2.GIT_RESET_SOFT)
        commit_date = datetime.datetime.utcfromtimestamp(commit.committer.time).date()

        if not dmm_path.exists():
            print(f"path {dmm_path} no longer exists, exiting")
            return

        commit_imagefile_path: Path = (
            output_dir / "images" / f"{commit.committer.time}.{commit.hex}.png"
        )

        if commit_imagefile_path.exists():
            print(
                f"commithash={commit.hex} date={commit_date} EXISTS as {commit_imagefile_path}"
            )
            last_seen_date = commit_date
            return

        if last_seen_date == commit_date:
            print(
                f"commithash={commit.hex} date={commit_date} lastMapHash={last_seen_file_hash} SAME DATE"
            )
            return

        commit_imagefile_path.parent.mkdir(parents=True, exist_ok=True)

        with open(dmm_path, "r") as f:
            current_hash = hashlib.md5(f.read().encode("utf-8")).hexdigest()

            if last_seen_file_hash == current_hash:
                print(
                    f"commithash={commit.hex} date={commit_date} lastMapHash={last_seen_file_hash} UNCHANGED"
                )
                return

        patch_filenames = [
            os.path.expanduser("~/ohmygod.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/3633b0aaa5735d0ea8dc8d6105d73cf8c2ad061d.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/50117386c32872d5359b89d5f7e3d145a3b44a58.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/620207a9cd4ccb25eb2dbc78d511d61fdcb00a95.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/2e5224f0c9b4430e18e3a4c5a78244f82470fa30.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/e034f63e8dee45ba97cc8479fdacab802fd0c0c1.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/a550e3fe1734f4dd3e54e65f9d4b5895df1a02ce.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/954cfd8d333d4c9057af676cd33e3c67e4b7ec49.patch"),
            os.path.expanduser("~/Projects/donk-project/pydonk/timelapse_patches/fd735cdfb559b51c162fdf1d2d55db68ffbe7715.patch"),
            "~/Projects/donk-project/pydonk/timelapse_patches/firedoor.dm.patch",
        ]

        patch_errors = [os.path.expanduser(x) for x in patch_filenames]
        for patch in patch_errors:
            patch_process = subprocess.run(
                shlex.split(f"patch -p1"), input=open(patch, "rb").read(), cwd=envroot
            )

        binarypb_file = binarypb_outdir / f"{commit.hex}.binarypb"
        json_output_file = output_dir / "json" / f"{commit.hex}.json"

        if not args.skip_json:
            if not binarypb_file.exists():
                command = f"bazel run -c opt @spacemandmm//src/dm2pb -- -e {envroot / args.dme_file} -o {binarypb_file}"
                print(command)
                dm2pb = subprocess.run(
                    shlex.split(command),
                    cwd=os.path.expanduser("D:/Projects"),
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                if dm2pb.returncode != 0:
                    print(f"command failed: {command}")
                    print(f"failed to run dm2pb on commit {commit.hex}")
                    print("Continuing")
                    return
            command = f"bazel run @donk_transpiler//tools:json_extract -- -input_proto {binarypb_file} -extract_type /atom,/turf,/obj,/mob,/datum -recursive -output_path {json_output_file}"
            print(command)
            json_extract = subprocess.run(
                shlex.split(command),
                cwd=os.path.expanduser("D:/Projects"),
                # stdout=subprocess.DEVNULL,
                # stderr=subprocess.DEVNULL,
            )
            if json_extract.returncode != 0:
                print(f"failed to run json_extract on commit {commit.hex}")
                print("Continuing")
                return

        image_store = ImageStore(envroot)
        tree = None
        try:
            r = Reader(dmm_path)
            tree = r.Read()
        except (
            Exception,
            lark.exceptions.UnexpectedCharacters,
            lark.exceptions.UnexpectedToken,
        ) as ex:
            print("failed to parse with tgm parser, switching to dmm")
            r = dmm_reader.Reader(dmm_path)
            tree = r.Read()
        finally:
            if tree is None:
                raise RuntimeError("could not parse map at all, aborting")

        wmf = EntireMapFinder(tree)
        wmf.iterate()

        unmunged_objtree = json.loads(open(json_output_file).read())
        flattened_objtree_data: Dict[dmpath, Dict] = dict()

        for pth, data in unmunged_objtree.items():
            flattened_objtree_data[dmpath(pth)] = data

        wmr = TimelapseMapRenderer(
            wmf, tree, image_store, flattened_objtree_path=flattened_objtree_data
        )
        image = wmr.render()
        # image = image.resize((int(image.width / 2), int(image.height / 2)))

        draw = ImageDraw.Draw(image)

        # draw.text(
        #     (40, 40),
        #     f"{commit_date.strftime('%Y-%m-%d')}",
        #     font=big_mono,
        #     fill=(255, 255, 255),
        # )
        # draw.text((40, 250), commit.hex, font=small_mono, fill=(255, 255, 255))
        # draw.text((40,40), f"????-??-??", font=big_mono, fill=(255,255,255))
        # draw.text((40, 250), "?"*40, font=small_mono, fill=(255,255,255))

        image.save(commit_imagefile_path)
        print(
            f"commithash={commit.hex} date={commit_date} currentHash={current_hash} SAVED AS {commit_imagefile_path}"
        )
        last_seen_file_hash = current_hash
        last_seen_date = commit_date
        # break

    if args.head_only:
        # raise RuntimeError('foo')
        snapshot_ref(repo[repo.head.target])
    else:
        branch = repo.branches["master"]
        walker = repo.walk(branch.target)
        walker.simplify_first_parent()
        for commit in walker:
            repo.reset(commit.oid, pygit2.GIT_RESET_HARD)
            snapshot_ref(commit)


if __name__ == "__main__":
    main()
