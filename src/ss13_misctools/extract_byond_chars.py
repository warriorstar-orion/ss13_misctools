from pathlib import Path

from avulto import Dir

from dmenv import paradise
from dmenv.environment import Environment
from iconparse import image_store
from iconparse.blender_extractor import BlenderExtractor

env = Environment(paradise.PARA_ROOT)
EXTRACT_ROOT = Path('D:/Animation/ProjectIncense/assets/textures/casting')
CASTING_ROOT = env.envroot / "data" / "exports" / "characters" / "incense"

imgstore = image_store.ImageStore(env.envroot)
be = BlenderExtractor(imgstore, str(EXTRACT_ROOT))

FILENAME = {
   Dir.SOUTH: "south",
   Dir.NORTH: "north",
   Dir.EAST: "east",
   Dir.WEST: "west",
}

for dmi_path in CASTING_ROOT.glob("**/*.dmi"):
  print(f"PATH  ={dmi_path}", end='')

  extractor = imgstore.GetExtractor(dmi_path)
  if not extractor:
    print(" ...SKIPPED")
    continue

  extractor = be.image_store.GetExtractor(dmi_path)
  print('')

  for d in (Dir.SOUTH, Dir.EAST, Dir.WEST, Dir.NORTH):
    filename = EXTRACT_ROOT / str(dmi_path.relative_to(CASTING_ROOT)).replace(".dmi", "") / f"{FILENAME[d]}.png"
    print(filename, end='')
    if filename.exists():
        print('...exists.')
        continue
    filename.parent.mkdir(parents=True, exist_ok=True)

    rect = extractor.get_rect('', d, frame=0)
    image = extractor.image_from_rect(rect)
    image.save(filename)
    print('...saved.')
