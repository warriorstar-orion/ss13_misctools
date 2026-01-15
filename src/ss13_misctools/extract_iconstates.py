import json
from pathlib import Path

from dmenv.environment import Environment
from iconparse import image_store
from iconparse.blender_extractor import BlenderExtractor

# env = Environment(Path("D:/ExternalRepos/third_party/Paradise"))
root = Path("D:/ExternalRepos/third_party/Paradise")
imgstore = image_store.ImageStore(root)

EXTRACTS = json.load(open("D:/Animation/ProjectIncense/assets/data/iconstates.json"))
be = BlenderExtractor(imgstore, "D:/Animation/ProjectIncense/assets/textures/")

for dmi_filename, states in EXTRACTS.items():
    dmi_path = Path(root / dmi_filename)
    print(dmi_path)
    imgstore.GetExtractor(dmi_path)
    extractor = be.image_store.GetExtractor(dmi_path)

    if not states:
        states = extractor.dmi.state_names()

    try:
        be.mkdirs_for(dmi_path, states=states)
    except Exception as e:
        print(f"...SKIPPED DUE TO {e}")
        continue

    for state_name in states:
        be.export_state(dmi_path, state_name)
        if extractor.has_state(state_name, is_movement=True):
            be.export_state(dmi_path, state_name, is_movement=True, skip_exists=False)
