import argparse
from pathlib import Path
import json
import sys
from typing import Optional

sys.path.append("D:/Projects/donk-project/pydonk/")

from dataclasses import dataclass

import pygame
import toml

from avulto import DMM, DME, Path as p
from mapparse.examples.pathfinder import Node, PortalDoorSolver, TelepadLink
from mapparse.examples.wiki_mapgen import (
    DefaultMapRenderer,
    pil_image_to_pygame_surface,
    setup_pygame,
)
from dmenv.environment import Environment
from iconparse.image_store import ImageStore


@dataclass
class Trip:
    start: Node
    start_region: str
    end: Node
    end_region: str
    pathfinder: PortalDoorSolver

    def solve(self):
        return self.pathfinder.solve(self.start, self.end)

    def solved(self):
        return self.pathfinder.solved


class Trips:
    def __init__(self, data):
        self.data = data


@dataclass
class StationData:
    def __init__(
        self, dme: DME, dmm: DMM, dmm_file: str, station_data, trips_data, telepads
    ):
        self.dme = dme
        self.dmm = dmm
        self.data = station_data
        self.trips_data = trips_data
        self.telepads = telepads
        self.dmm_file = dmm_file

    def has_region(self, region):
        return region in self.data["regions"]

    def create_trip(self, origin_region_name, destination_region_name):
        if not self.has_region(origin_region_name):
            raise RuntimeError(f"cannot find origin region {origin_region_name}")
        if not self.has_region(destination_region_name):
            raise RuntimeError(
                f"cannot find destination region {destination_region_name}"
            )

        origin_region = self.data["regions"][origin_region_name]
        destination_region = self.data["regions"][destination_region_name]

        origin_portal = origin_region["portal_doors"][0]
        destination_portal = destination_region["portal_doors"][0]

        accesses = set()

        for region_name in (origin_region_name, destination_region_name):
            if "related_job" in self.data["regions"][region_name]:
                job_datum = self.dme.typedecl(
                    self.data["regions"][region_name]["related_job"]
                )
                if "minimal_access" in job_datum.varnames():
                    for access in job_datum.value("minimal_access"):
                        accesses.update(sorted(access.keys()))

                # print(f"datum={job_datum.path} accesses={accesses}")

        pathfinder = PortalDoorSolver(
            self.dmm,
            self.dme,
            (origin_region_name, destination_region_name),
            accesses=sorted(accesses),
            telepads=self.telepads,
        )
        return Trip(
            start=Node(*origin_portal),
            start_region=origin_region_name,
            end=Node(*destination_portal),
            end_region=destination_region_name,
            pathfinder=pathfinder,
        )

    def get_trip_regions(self):
        return self.trips_data.data["traversal"]["trips"]


class PygameRunner:
    def __init__(
        self,
        dme: DME,
        dmm: DMM,
        image_store: ImageStore,
        station_data: StationData,
        scale=4,
    ):
        self.dme = dme
        self.dmm = dmm
        self.image_store = image_store
        self.scale = scale
        self.station_data = station_data
        self.current_trip_idx = -1
        self.trips = list()
        self.overlay_text = ""
        self.overlay_text_2 = ""
        self.current_run = list()
        self.current_tile_count = 0
        self.total_tile_count = 0
        self.result_running = False
        self.trips_run = 0
        self.average_trip = 0.0
        self.finalized = False
        self.trip_results = list()
        self.wrote_results = False

    @property
    def current_trip(self) -> Trip | None:
        if self.current_trip_idx < 0:
            return None
        if self.current_trip_idx >= len(self.trips):
            return None
        return self.trips[self.current_trip_idx]

    def run_pygame(self):
        overlay_surface = pygame.Surface((255 * self.scale, 255 * self.scale))
        overlay_surface.set_colorkey((0, 0, 0))

        # pygame setup
        screen = setup_pygame()
        self.my_font = pygame.font.SysFont("PragmataPro Mono", 30)
        clock = pygame.time.Clock()
        running = True

        print("making renderer")
        wmr = DefaultMapRenderer(self.dmm, self.image_store, self.dme)
        print("building image")
        i = wmr.render()
        srf = pil_image_to_pygame_surface(i)
        scaled = pygame.transform.smoothscale(srf, (255 * self.scale, 255 * self.scale))

        print("done building image")

        while running:
            # poll for events
            # pygame.QUIT event means the user clicked X to close your window
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

            keys = pygame.key.get_pressed()

            if keys[pygame.K_p] and not self.trips:
                region_pairs = self.station_data.get_trip_regions()
                for region_pair in region_pairs:
                    self.trips.append(self.station_data.create_trip(*region_pair))

                self.overlay_text = f"{len(self.trips)} trips found"
                self.current_trip_idx = 0

            if not self.finalized and not self.result_running:
                if not self.current_trip:
                    self.overlay_text = "no more trips"
                    self.current_trip_idx = len(self.trips)

                    if keys[pygame.K_w] and not self.wrote_results:
                        print("writing results")
                        formatted_results = dict()
                        for start_region, end_region, count in self.trip_results:
                            formatted_results[f"{start_region} -> {end_region}"] = count
                        sorted_results = list()
                        for key in sorted(formatted_results):
                            sorted_results.append([key, formatted_results[key]])
                        with open(
                            self.station_data.dmm_file.replace(".dmm", "_trips.json"),
                            "w",
                        ) as f:
                            json.dump(sorted_results, f)
                        self.wrote_results = True

            if self.current_trip and not self.current_trip.pathfinder.solved:
                self.current_run = list(self.current_trip.solve())
                self.current_tile_count = 0
                self.result_running = True

                if not self.current_run:
                    self.overlay_text = "no valid path found"

                overlay_surface.fill((0, 0, 0))

            if self.current_run and self.current_trip and self.result_running:
                node = self.current_run.pop(0)
                pygame.draw.rect(
                    overlay_surface,
                    pygame.Color(255, 0, 0),
                    ((node.x - 1) * 4, (255 - node.y) * 4, 4, 4),
                )
                self.current_tile_count += 1
                self.overlay_text = f"{self.current_trip.start_region} -> {self.current_trip.end_region}"

            if not self.current_run and self.result_running:
                self.result_running = False
                self.trips_run += 1
                self.total_tile_count += self.current_tile_count
                self.average_trip = self.total_tile_count / self.trips_run
                if self.current_trip:
                    self.trip_results.append(
                        [
                            self.current_trip.start_region,
                            self.current_trip.end_region,
                            self.current_tile_count,
                        ]
                    )
                if self.current_trip_idx < len(self.trips):
                    self.current_trip_idx += 1

            self.overlay_text_2 = f"Tile count: {self.current_tile_count} Average Trip: {self.average_trip:.2f} tiles ({self.current_trip_idx + 1} / {len(self.trips)})"

            # fill the screen with a color to wipe away anything from last frame
            screen.fill("purple")

            # RENDER YOUR GAME HERE
            screen.blit(scaled, (0, 0))
            screen.blit(overlay_surface, (0, 0))

            # text_overlay = self.my_font.render()
            text_overlay = self.my_font.render(self.overlay_text, True, (255, 255, 255))
            screen.blit(text_overlay, (20, 20))
            text_overlay_2 = self.my_font.render(
                self.overlay_text_2, True, (255, 255, 255)
            )
            screen.blit(text_overlay_2, (20, 60))
            # flip() the display to put your work on screen
            pygame.display.flip()

            clock.tick(60)  # limits FPS to 60

        pygame.quit()


def read_telepads(dme: DME, dmm: DMM) -> dict[Node, TelepadLink]:
    print("finding telepads")
    result: dict[Node, TelepadLink] = dict()
    # Collect all of them first
    for coord in dmm.coords():
        tile = dmm.tiledef(*coord)
        if pad := tile.find("/obj/machinery/quantumpad"):
            origin = Node(x=coord[0], y=coord[1], z=coord[2])
            origin_path = tile.prefab_path(pad[0])
            typedecl = dme.typedecl(origin_path)
            preset_target = None
            if "preset_target" in typedecl.varnames():
                preset_target = p(typedecl.value("preset_target"))

            link = TelepadLink(origin, origin_path, preset_target)

            result[origin] = link

    for origin, link in result.items():
        if link.preset_target:
            for possible_destination in result.values():
                if possible_destination.origin_path == link.preset_target:
                    link.destination = possible_destination

    return result


def main():
    parser = argparse.ArgumentParser("Test station traversals.")
    parser.add_argument("--dmm_file", dest="dmm_file", required=True)
    parser.add_argument("--dme_file", dest="dme_file", required=True)
    parser.add_argument("--env_root", dest="env_root", required=True)
    parser.add_argument("--navdata_file", dest="navdata_file", required=True)
    parser.add_argument("--trip_file", dest="trip_file", required=True)

    args = parser.parse_args()

    print("parsing DME")
    dme = DME.from_file(args.dme_file)
    print("parsing DMM")
    dmm = DMM.from_file(args.dmm_file)
    print("building image store")
    env = Environment(Path(args.env_root))
    image_store = ImageStore(env.envroot)

    station_toml = toml.load(open(args.navdata_file))
    trips_toml = toml.load(open(args.trip_file))
    trips_data = Trips(trips_toml)
    telepads = read_telepads(dme, dmm)
    print(f"telepads: {telepads}")

    station_data = StationData(
        dme, dmm, args.dmm_file, station_toml, trips_data, telepads
    )

    print("starting game")
    runner = PygameRunner(dme, dmm, image_store, station_data)
    runner.run_pygame()


if __name__ == "__main__":
    main()
