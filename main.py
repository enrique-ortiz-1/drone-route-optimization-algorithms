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

from metaheuristic.simulated_annealing import (
    solve_simulated_annealing
)


def print_solutions(solutions):
    """Display optimization results."""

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
        choices=[
            "geometric",
            "branch-and-bound",
            "simulated-annealing",
            "all"
        ],
        default="all",
        help="Optimization algorithm"
    )

    parser.add_argument(
        "--time-limit",
        type=float,
        default=10.0,
        help="Branch and bound time limit in seconds"
    )

    parser.add_argument(
        "--iterations",
        type=int,
        default=1000,
        help="Simulated annealing iterations per weight configuration"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed"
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

    algorithms = (
        [
            "geometric",
            "branch-and-bound",
            "simulated-annealing"
        ]
        if args.algorithm == "all"
        else [args.algorithm]
    )

    for algorithm in algorithms:

        print("\n" + "=" * 60)
        print(f"Algorithm: {algorithm}")
        print("=" * 60)

        start_time = time.perf_counter()

        statistics = None

        if algorithm == "geometric":

            solutions = solve_geometric(
                graph,
                battery_capacity
            )

        elif algorithm == "branch-and-bound":

            statistics = solve_branch_and_bound(
                graph,
                battery_capacity,
                time_limit=args.time_limit
            )

            solutions = statistics.solutions

        else:

            solutions = solve_simulated_annealing(
                graph,
                battery_capacity,
                iterations=args.iterations,
                seed=args.seed
            )

        elapsed_time = (
            time.perf_counter() - start_time
        )

        print(f"Execution time: {elapsed_time:.6f} seconds")

        if statistics is not None:

            print(f"Search completed: {statistics.completed}")
            print(f"Explored nodes: {statistics.explored_nodes}")
            print(f"Pruned nodes: {statistics.pruned_nodes}")

        print_solutions(solutions)


if __name__ == "__main__":
    main()