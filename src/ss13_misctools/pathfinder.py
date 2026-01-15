from dataclasses import dataclass
import math
from typing import Optional

from astar import AStar

from avulto import DMM, DME, Path as p


def cardinal_neighbors(coord, min=1, max=255):
    l = []

    if coord[0] > min:
        l.append((coord[0] - 1, coord[1], coord[2]))
    if coord[0] < max:
        l.append((coord[0] + 1, coord[1], coord[2]))
    if coord[1] > min:
        l.append((coord[0], coord[1] - 1, coord[2]))
    if coord[1] < max:
        l.append((coord[0], coord[1] + 1, coord[2]))

    return l


@dataclass(frozen=True)
class Node:
    x: int = 0
    y: int = 0
    z: int = 0

    def tuple(self):
        return (self.x, self.y, self.z)

    def __str__(self):
        return f"({self.x}, {self.y}, {self.z})"


@dataclass
class TelepadLink:
    origin: Node
    origin_path: p
    preset_target: Optional[p] = None
    destination: Optional["TelepadLink"] = None


TRAVERSAL_COSTS = {
    "/area/space": 999.0,
    "/area/station/hallway": 0.8,
    "/area/station/maintenance": 500.0,
    "/obj/effect/spawner/window": 999.0,
    "/obj/structure/railing": 999.0,
    "/obj/structure/table": 999.0,
    "/turf/simulated/floor/plating/asteroid/airless": 999.0,
    "/turf/simulated/mineral": 999.0,
    "/turf/simulated/wall": 999.0,
    "/turf/space": 999.0,
}


def manhattan(a, b):
    return sum(abs(val1 - val2) for val1, val2 in zip(a, b))


def default_dist_heuristic(a: Node, b: Node) -> float:
    return math.sqrt(math.pow(abs(b.x - a.x), 2) + math.pow(abs(b.y - a.y), 2))


class PortalDoorSolver(AStar):
    def __init__(self, dmm: DMM, dme: DME, regions, accesses=None, telepads=None):
        self.dmm = dmm
        self.dme = dme
        self.bounds = ((1, 1), (self.dmm.extents[0], self.dmm.extents[1]))
        self.solved = False
        self.regions = regions
        if accesses is None:
            self.accesses = list()
        else:
            self.accesses = accesses

        self.telepads: dict[Node, TelepadLink] = telepads or dict()

    def solve(self, start_node, end_node):
        if self.solved:
            return
        result = self.astar(start_node, end_node)
        self.solved = True
        return result

    def neighbors(self, node: Node):
        cardinal_nodes = [
            Node(x=n[0], y=n[1], z=n[2])
            for n in cardinal_neighbors((node.x, node.y, node.z))
        ]

        for pad_node, pad in self.telepads.items():
            if node == pad_node and pad.destination:
                cardinal_nodes.append(pad.destination.origin)

        return cardinal_nodes

    def distance_between(self, n1: Node, n2: Node) -> float:
        t1 = self.dmm.tiledef(*n1.tuple())
        t2 = self.dmm.tiledef(*n2.tuple())

        max_traversal_cost = 1.0

        if self.is_linked_telepad(n1, n2):
            return 0.0

        else:
            for n in (t1, t2):
                if accesses := n.find("/obj/effect/mapping_helpers/airlock"):
                    for access in accesses:
                        full_path = n.prefab_path(access)
                        if "autoname" in str(full_path):
                            continue
                        access_val = self.dme.typedecl(full_path).value("access")
                        if access_val not in self.accesses:
                            return 500.0
                else:
                    if n.find("/obj/machinery/door/airlock"):
                        # print((n1, n2))
                        # airlocks with no helpers are public
                        return 0.0

                max_traversal_cost = 1.0
                for t, traversal_cost in TRAVERSAL_COSTS.items():
                    if n.find(t):
                        max_traversal_cost = max(max_traversal_cost, traversal_cost)

        # print(f"distance_between={n1}, {n2} cost={cost}")
        return max_traversal_cost

    def heuristic_cost_estimate(self, current: Node, goal: Node) -> float:
        default_cost = default_dist_heuristic(current, goal)

        # Ugh I think we just have to check every telepad to see whether the
        # cost between the current node and the telepad link is less than the
        # current node and the goal. Because if we're closer to the goal than
        # the (faster) telepad then we won't bother going further in that
        # direction
        #
        # We also have to choose the lowest cost for all telepads to properly
        # deal with jumping through multiples of them in each trip under certain
        # circumstances.
        telepad_costs = set()
        for telepad_origin, telepad in self.telepads.items():
            if telepad.destination:
                telepad_origin_to_current = default_dist_heuristic(
                    current, telepad_origin
                )
                telepad_dest_to_goal = default_dist_heuristic(
                    goal, telepad.destination.origin
                )
                total = telepad_origin_to_current + telepad_dest_to_goal
                telepad_costs.add(total)

        if telepad_costs:
            return min(telepad_costs)

        return default_cost

    def is_linked_telepad(self, a: Node, b: Node) -> bool:
        for pad_node, pad in self.telepads.items():
            if a == pad_node and pad.destination:
                if pad.destination.origin == b:
                    return True
        return False
