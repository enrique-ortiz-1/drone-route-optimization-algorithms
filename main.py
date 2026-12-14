import argparse
import json
import time
from pathlib import Path

from core.graph import build_graph

from geo_heuristic.geometric_heuristic import (
    solve_geometric
)

from exact_bb.branch_and_bound import (
    solve_branch_and_bound
)


def main():

    parser = argparse.ArgumentParser(
        description="Multi-objective drone route optimization"
    )

    parser.add_argument(
        "--instance",
        type=Path,
        default=Path("datasets/instance_10.json"),
        help="Path to the JSON routing instance"
    )

    parser.add_argument(
        "--algorithm",
        choices=["geometric", "branch-and-bound"],
        default="geometric",
        help="Optimization algorithm"
    )

    parser.add_argument(
        "--time-limit",
        type=float,
        default=10.0,
        help="Branch and bound time limit in seconds"
    )

    args = parser.parse_args()

    with args.instance.open("r", encoding="utf-8") as file:
        instance = json.load(file)

    graph = build_graph(instance)

    battery_capacity = instance["battery_capacity"]

    print("=" * 60)
    print("DRONE ROUTE OPTIMIZATION")
    print("=" * 60)

    print(f"Instance: {instance['name']}")
    print(f"Destinations: {len(instance['destinations'])}")
    print(f"Graph nodes: {graph.node_count}")
    print(f"Directed edges: {graph.edge_count}")
    print(f"Battery capacity: {battery_capacity}")
    print(f"\nAlgorithm: {args.algorithm}")

    start_time = time.perf_counter()

    if args.algorithm == "geometric":

        solutions = solve_geometric(
            graph,
            battery_capacity
        )

    else:

        result = solve_branch_and_bound(
            graph,
            battery_capacity,
            time_limit=args.time_limit
        )

        solutions = result.solutions

        print(f"Search completed: {result.completed}")
        print(f"Explored nodes: {result.explored_nodes}")
        print(f"Pruned nodes: {result.pruned_nodes}")

    elapsed_time = time.perf_counter() - start_time

    print(f"Execution time: {elapsed_time:.6f} seconds")
    print(f"Pareto solutions: {len(solutions)}")

    if not solutions:

        print("\nNo feasible solutions found.")
        return

    for index, solution in enumerate(solutions, start=1):

        print("\n" + "-" * 60)
        print(f"Solution {index}")
        print("-" * 60)

        print(f"Distance: {solution.distance:.2f}")
        print(f"Risk: {solution.risk:.2f}")
        print(f"Energy: {solution.energy_consumption:.2f}")
        print(f"Recharges: {solution.recharges}")
        print(f"Remaining battery: {solution.remaining_battery:.2f}")

        print("Route:")
        print(" -> ".join(solution.route))


if __name__ == "__main__":
    main()