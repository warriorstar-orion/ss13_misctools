from pathlib import Path

from avulto import DME, DMI, Path as p

DMI_CACHE = dict()
ROOT = Path("D:/ExternalRepos/third_party/Paradise")
dme = DME.from_file(ROOT / 'paradise.dme')

for pth in dme.paths_prefixed('/obj/item/clothing'):
    typedecl = dme.typedecl(pth)
    item_state = typedecl.value('item_state')
    item_color = typedecl.value('item_color')
    if not item_state and not item_color:
        print(f"skipping {pth}")
        continue
    icon = typedecl.value('icon')
    dmi: DMI = DMI_CACHE.setdefault(icon, DMI.from_file(ROOT / icon))

    # TODO: per-species?
    if item_state:
        if item_state not in dmi.state_names():
            print(f"{pth} missing item_state={item_state} in icon={icon}")
