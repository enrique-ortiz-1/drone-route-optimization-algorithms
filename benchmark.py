import argparse
import csv
import gc
import json
import statistics
import time
import tracemalloc

from pathlib import Path

from core.graph import build_graph
from core.pareto import (
    hypervolume_3d,
    pareto_diversity,
    pareto_front,
)

from geo_heuristic.geometric_heuristic import (
    solve_geometric
)

from exact_bb.branch_and_bound import (
    solve_branch_and_bound
)

from metaheuristic.simulated_annealing import (
    solve_simulated_annealing
)


# Project directories
BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "datasets"
RESULTS_DIR = BASE_DIR / "results"

# Benchmark configuration
DEFAULT_REPETITIONS = 5
DEFAULT_TIME_LIMIT = 10.0
DEFAULT_ITERATIONS = 1000
BASE_SEED = 42

ALGORITHMS = [
    "geometric",
    "branch-and-bound",
    "simulated-annealing",
]


def run_algorithm(
    algorithm,
    graph,
    battery_capacity,
    time_limit,
    iterations,
    seed
):
    """Execute an optimization algorithm."""

    if algorithm == "geometric":

        solutions = solve_geometric(
            graph,
            battery_capacity
        )

        return solutions, {}

    if algorithm == "branch-and-bound":

        result = solve_branch_and_bound(
            graph,
            battery_capacity,
            time_limit=time_limit
        )

        return result.solutions, {
            "completed": result.completed,
            "explored_nodes": result.explored_nodes,
            "pruned_nodes": result.pruned_nodes
        }

    if algorithm == "simulated-annealing":

        solutions = solve_simulated_annealing(
            graph,
            battery_capacity,
            iterations=iterations,
            seed=seed
        )

        return solutions, {}

    raise ValueError(f"Unknown algorithm: {algorithm}")


def measure_algorithm(
    algorithm,
    graph,
    battery_capacity,
    time_limit,
    iterations,
    seed
):
    """Measure execution time and peak memory separately."""

    arguments = (
        algorithm,
        graph,
        battery_capacity,
        time_limit,
        iterations,
        seed
    )

    # Execution time measurement
    gc.collect()

    start_time = time.perf_counter()

    solutions, search_statistics = run_algorithm(
        *arguments
    )

    elapsed_time = (
        time.perf_counter() - start_time
    )

    # Independent memory measurement
    gc.collect()

    tracemalloc.start()

    try:

        run_algorithm(*arguments)

        _, peak_memory = (
            tracemalloc.get_traced_memory()
        )

    finally:

        tracemalloc.stop()

    return {
        "execution_time": elapsed_time,
        "peak_memory_kib": peak_memory / 1024,
        "solutions": solutions,
        "statistics": search_statistics
    }


def calculate_reference_point(solutions):
    """Create a common reference point for an instance."""

    if not solutions:
        return (1.0, 1.0, 1.0)

    return tuple(
        max(
            1.0,
            max(
                solution.objectives[index]
                for solution in solutions
            ) * 1.1 + 1.0
        )
        for index in range(3)
    )


def write_csv(file_path, rows):
    """Export experimental results to CSV."""

    if not rows:
        return

    with file_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def serialize_solution(solution):
    """Convert a route result to a JSON-compatible dictionary."""

    return {
        "route": solution.route,
        "distance": solution.distance,
        "risk": solution.risk,
        "energy_consumption": solution.energy_consumption,
        "recharges": solution.recharges,
        "remaining_battery": solution.remaining_battery,
        "feasible": solution.feasible
    }


def standard_deviation(values):
    """Calculate sample standard deviation."""

    if len(values) < 2:
        return 0.0

    return statistics.stdev(values)


def benchmark_instance(
    instance,
    repetitions,
    time_limit,
    iterations
):
    """Benchmark all algorithms on the same routing instance."""

    graph = build_graph(instance)

    battery_capacity = instance["battery_capacity"]
    num_destinations = len(instance["destinations"])

    experiments = []

    for algorithm in ALGORITHMS:

        for repetition in range(repetitions):

            seed = BASE_SEED + repetition

            print(
                f"  {algorithm} | "
                f"Run {repetition + 1}/{repetitions}",
                flush=True
            )

            measurement = measure_algorithm(
                algorithm,
                graph,
                battery_capacity,
                time_limit,
                iterations,
                seed
            )

            measurement["algorithm"] = algorithm
            measurement["repetition"] = repetition + 1
            measurement["seed"] = seed

            experiments.append(measurement)

            print(
                f"    Time: "
                f"{measurement['execution_time']:.4f} s | "
                f"Memory: "
                f"{measurement['peak_memory_kib']:.2f} KiB | "
                f"Solutions: "
                f"{len(measurement['solutions'])}"
            )

    # Common reference point for all algorithms
    all_solutions = [
        solution
        for experiment in experiments
        for solution in experiment["solutions"]
    ]

    reference_point = calculate_reference_point(
        all_solutions
    )

    detailed_rows = []
    summary_rows = []
    saved_fronts = {}

    # Calculate metrics for individual runs
    for experiment in experiments:

        solutions = experiment["solutions"]
        search_statistics = experiment["statistics"]

        row = {
            "instance": instance["name"],
            "destinations": num_destinations,
            "algorithm": experiment["algorithm"],
            "repetition": experiment["repetition"],
            "seed": experiment["seed"],
            "execution_time_s": experiment["execution_time"],
            "peak_memory_kib": experiment["peak_memory_kib"],
            "pareto_solutions": len(solutions),
            "hypervolume": hypervolume_3d(
                solutions,
                reference_point
            ),
            "diversity": pareto_diversity(
                solutions,
                reference_point
            ),
            "best_distance": min(
                (s.distance for s in solutions),
                default=""
            ),
            "best_risk": min(
                (s.risk for s in solutions),
                default=""
            ),
            "minimum_recharges": min(
                (s.recharges for s in solutions),
                default=""
            ),
            "search_completed": search_statistics.get(
                "completed", ""
            ),
            "explored_nodes": search_statistics.get(
                "explored_nodes", ""
            ),
            "pruned_nodes": search_statistics.get(
                "pruned_nodes", ""
            )
        }

        detailed_rows.append(row)

    # Aggregate experimental results
    for algorithm in ALGORITHMS:

        rows = [
            row
            for row in detailed_rows
            if row["algorithm"] == algorithm
        ]

        times = [
            row["execution_time_s"]
            for row in rows
        ]

        memories = [
            row["peak_memory_kib"]
            for row in rows
        ]

        hypervolumes = [
            row["hypervolume"]
            for row in rows
        ]

        diversities = [
            row["diversity"]
            for row in rows
        ]

        successful_runs = sum(
            row["pareto_solutions"] > 0
            for row in rows
        )

        combined_solutions = [

            solution

            for experiment in experiments

            if experiment["algorithm"] == algorithm

            for solution in experiment["solutions"]
        ]

        combined_front = pareto_front(
            combined_solutions
        )

        summary_rows.append({
            "instance": instance["name"],
            "destinations": num_destinations,
            "algorithm": algorithm,
            "repetitions": repetitions,
            "mean_time_s": statistics.mean(times),
            "std_time_s": standard_deviation(times),
            "mean_memory_kib": statistics.mean(memories),
            "max_memory_kib": max(memories),
            "mean_hypervolume": statistics.mean(hypervolumes),
            "std_hypervolume": standard_deviation(hypervolumes),
            "mean_diversity": statistics.mean(diversities),
            "std_diversity": standard_deviation(diversities),
            "successful_runs": successful_runs,
            "success_rate": successful_runs / repetitions,
            "combined_pareto_solutions": len(combined_front),
            "combined_hypervolume": hypervolume_3d(
                combined_front,
                reference_point
            ),
            "combined_diversity": pareto_diversity(
                combined_front,
                reference_point
            )
        })

        saved_fronts[algorithm] = [
            serialize_solution(solution)
            for solution in combined_front
        ]

    return detailed_rows, summary_rows, {
        "instance": instance["name"],
        "reference_point": reference_point,
        "algorithms": saved_fronts
    }


def main():
    """Run the complete experimental benchmark."""

    parser = argparse.ArgumentParser(
        description="Drone routing algorithm benchmark"
    )

    parser.add_argument(
        "--repetitions",
        type=int,
        default=DEFAULT_REPETITIONS
    )

    parser.add_argument(
        "--time-limit",
        type=float,
        default=DEFAULT_TIME_LIMIT
    )

    parser.add_argument(
        "--iterations",
        type=int,
        default=DEFAULT_ITERATIONS
    )

    args = parser.parse_args()

    if args.repetitions <= 0:
        parser.error("Repetitions must be positive.")

    if args.time_limit <= 0:
        parser.error("Time limit must be positive.")

    if args.iterations <= 0:
        parser.error("Iterations must be positive.")

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    instance_files = sorted(
        DATASET_DIR.glob("instance_*.json")
    )

    if not instance_files:

        print("No datasets found.")
        return

    all_detailed_rows = []
    all_summary_rows = []
    all_fronts = {}

    print("=" * 65)
    print("DRONE ROUTE OPTIMIZATION BENCHMARK")
    print("=" * 65)

    benchmark_start = time.perf_counter()

    for file_path in instance_files:

        with file_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            instance = json.load(file)

        print(
            f"\nBenchmarking: {instance['name']}"
        )

        detailed, summary, fronts = benchmark_instance(
            instance,
            args.repetitions,
            args.time_limit,
            args.iterations
        )

        all_detailed_rows.extend(detailed)
        all_summary_rows.extend(summary)

        all_fronts[instance["name"]] = fronts

        # Save intermediate results after each instance
        write_csv(
            RESULTS_DIR / "benchmark_results.csv",
            all_detailed_rows
        )

        write_csv(
            RESULTS_DIR / "benchmark_summary.csv",
            all_summary_rows
        )

        with (
            RESULTS_DIR / "pareto_solutions.json"
        ).open("w", encoding="utf-8") as file:

            json.dump(
                all_fronts,
                file,
                indent=4
            )

    elapsed_time = (
        time.perf_counter() - benchmark_start
    )

    print("\n" + "=" * 65)
    print("BENCHMARK COMPLETED")
    print("=" * 65)

    print(
        f"Experimental runs: "
        f"{len(all_detailed_rows)}"
    )

    print(
        f"Total duration: "
        f"{elapsed_time:.2f} seconds"
    )

    print("\nGenerated files:")

    print("  results/benchmark_results.csv")
    print("  results/benchmark_summary.csv")
    print("  results/pareto_solutions.json")


if __name__ == "__main__":
    main()