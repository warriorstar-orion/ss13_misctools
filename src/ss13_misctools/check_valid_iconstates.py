from pathlib import Path
import time

from avulto import DMI, DME

DMI_CACHE: dict[Path, DMI] = dict()

def load_icon(icon):
    icon_filepath = Path("D:/ExternalRepos/third_party/Paradise") / icon 
    if icon_filepath not in DMI_CACHE:
        DMI_CACHE[icon_filepath] = DMI.from_file(icon_filepath)
    return DMI_CACHE[icon_filepath]


def check_valid_iconstates():
    start = time.time()
    dme = DME.from_file("D:/ExternalRepos/third_party/Paradise/paradise.dme")

    for obj in dme.paths_prefixed('/obj/item'):
        typedecl = dme.typedecl(obj)
        icon_state = typedecl.value('icon_state')

        # Should None results be the empty icon_state name? Maybe???
        if icon_state is None:
            icon_state = ''

        icon = typedecl.value('icon')
        dmi = load_icon(icon)
        missing_primary_icon_state = icon_state not in dmi.state_names()
        if missing_primary_icon_state:
            print(f"item {obj} is missing icon state `{icon_state}` in icon {icon}")

    end = time.time()
    print(f"\ncheck_valid_iconstates tests completed in {end - start:.2f}s\n")

if __name__ == "__main__":
    check_valid_iconstates()