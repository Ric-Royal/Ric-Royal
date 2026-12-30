"""Route whole crates through a fictional road and rail network.

Earlier orders have priority. Each order uses the cheapest available route
until a link fills, then searches again. This is a dispatch rule, not a
global optimisation of cost or the number of crates delivered.
"""

import argparse
from heapq import heappop, heappush
from typing import NamedTuple


class Link(NamedTuple):
    origin: str
    destination: str
    capacity: int  # crates per dispatch period, shared across all orders
    cost: int  # illustrative KES per crate


class Order(NamedTuple):
    name: str
    origin: str
    destination: str
    crates: int


class Load(NamedTuple):
    order: str
    route: tuple[str, ...]
    crates: int
    unit_cost: int


NETWORK = {
    "ridge-road": Link("Ridge", "Depot", 5, 2),
    "valley-road": Link("Valley", "Depot", 6, 1),
    "trunk-rail": Link("Depot", "Port", 7, 3),
    "coast-road": Link("Depot", "Port", 8, 8),
}
ORDERS = (Order("Beans", "Ridge", "Port", 5), Order("Maize", "Valley", "Port", 6))


def cheapest(links, remaining, origin, destination):
    """Dijkstra on links with space. Link names break equal-cost ties."""
    queue = [(0, (), origin)]
    visited = set()
    while queue:
        cost, path, here = heappop(queue)
        if here in visited:
            continue
        visited.add(here)
        if here == destination:
            return cost, path
        for name, edge in links.items():
            if edge.origin == here and remaining[name] > 0:
                heappush(queue, (cost + edge.cost, path + (name,), edge.destination))
    return None


def dispatch(links, orders, closed=()):
    """Return routed loads and counts of waiting crates by order."""
    closed = set(closed)
    if closed.difference(links):
        raise ValueError("Unknown link closure")
    remaining = {}
    for name, edge in links.items():
        if any(type(x) is not int or x < 0 for x in (edge.capacity, edge.cost)):
            raise ValueError("Capacity and cost must be nonnegative integers")
        remaining[name] = 0 if name in closed else edge.capacity
    loads, waiting = [], {}
    for order in orders:
        if order.name in waiting or order.origin == order.destination:
            raise ValueError("Use distinct order names and different endpoints")
        need = order.crates
        if type(need) is not int or need < 0:
            raise ValueError("Crate counts must be nonnegative integers")
        while need:
            result = cheapest(links, remaining, order.origin, order.destination)
            if result is None:
                break
            cost, route = result
            amount = min(need, *(remaining[name] for name in route))
            loads.append(Load(order.name, route, amount, cost))
            for name in route:
                remaining[name] -= amount
            need -= amount
        waiting[order.name] = need
    return loads, waiting


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--close", choices=sorted(NETWORK), default="trunk-rail")
    args = parser.parse_args()
    print("Synthetic dispatch | each scenario starts with fresh capacity")
    for closed in ((), (args.close,)):
        print("\n" + (f"Closed: {args.close}" if closed else "All links open"))
        loads, waiting = dispatch(NETWORK, ORDERS, closed)
        for load in loads:
            print(f"  {load.order}: {load.crates} via {' > '.join(load.route)}"
                  f" at KES {load.unit_cost}/crate")
        for name, crates in waiting.items():
            if crates:
                print(f"  {name}: {crates} awaiting transport")
        delivered = sum(load.crates for load in loads)
        cost = sum(load.crates * load.unit_cost for load in loads)
        print(f"Delivered {delivered} | Waiting {sum(waiting.values())}"
              f" | Cost of delivered loads KES {cost}")


if __name__ == "__main__":
    main()
