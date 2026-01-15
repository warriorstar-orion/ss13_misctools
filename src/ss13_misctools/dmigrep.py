from pathlib import Path

import click

from avulto import DMI


class color:
   PURPLE = '\033[95m'
   CYAN = '\033[96m'
   DARKCYAN = '\033[36m'
   BLUE = '\033[94m'
   GREEN = '\033[92m'
   YELLOW = '\033[93m'
   RED = '\033[91m'
   BOLD = '\033[1m'
   UNDERLINE = '\033[4m'
   END = '\033[0m'


@click.command()
@click.argument('term')
@click.argument('dmi_rootdir')
def main(term, dmi_rootdir):
    dmi_rootdir = Path(dmi_rootdir)
    for dmi_file in dmi_rootdir.glob('**/*.dmi'):
        dmi = DMI.from_file(dmi_file)
        for name in dmi.state_names():
            if term.lower() in name.lower():
                m = name.replace(term, f'{color.PURPLE}{term}{color.END}')
                print(f"{dmi_file.relative_to(dmi_rootdir)}: {m}")


if __name__ == "__main__":
    main()
