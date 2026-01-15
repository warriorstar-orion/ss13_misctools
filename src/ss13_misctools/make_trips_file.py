import itertools

import click
import toml


@click.command()
@click.option("--map_data_file", required=True)
@click.option("--trips_output_file", required=True)
def main(map_data_file, trips_output_file):
    map_data = toml.load(open(map_data_file))

    regions = map_data["regions"]
    region_names = set(regions.keys())
    x = list(itertools.combinations(region_names, 2))

    deduped = set()
    for region_pair in x:
        deduped.add(tuple(sorted(region_pair)))
    # print(deduped)

    output = dict()
    output["traversal"] = dict()
    output["traversal"]["trips"] = sorted(deduped)

    with open(trips_output_file, "w") as f:
        toml.dump(output, f)

    # print(toml.dumps(output))


if __name__ == "__main__":
    main()
