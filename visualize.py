import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

from core.graph import build_graph


# Project directories
BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "datasets"
RESULTS_DIR = BASE_DIR / "results"


# Algorithm labels and colors
ALGORITHM_LABELS = {
    "geometric": "Geometric Heuristic",
    "branch-and-bound": "Branch and Bound",
    "simulated-annealing": "Simulated Annealing",
}

ALGORITHM_COLORS = {
    "geometric": "#2563EB",
    "branch-and-bound": "#DC2626",
    "simulated-annealing": "#059669",
}


def load_instance(file_path):
    """Load a routing instance from a JSON file."""

    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_figure(fig, filename):
    """Save and close a generated figure."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_path = RESULTS_DIR / filename

    fig.tight_layout()

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Generated: {output_path.name}")


def draw_city(ax, instance):
    """Draw the common elements of an urban routing scenario."""

    map_size = instance["map_size"]

    # Configure map
    ax.set_xlim(0, map_size)
    ax.set_ylim(0, map_size)
    ax.set_aspect("equal")
    ax.set_xlabel("X coordinate")
    ax.set_ylabel("Y coordinate")
    ax.set_axisbelow(True)

    ax.grid(
        True,
        linestyle="--",
        alpha=0.25
    )

    # Draw restricted flight zones
    for index, zone in enumerate(instance["no_fly_zones"]):

        polygon = Polygon(
            zone,
            closed=True,
            facecolor="red",
            edgecolor="darkred",
            alpha=0.2,
            hatch="//",
            label="No-fly zone" if index == 0 else None
        )

        ax.add_patch(polygon)

    # Draw delivery destinations
    for index, destination in enumerate(
        instance["destinations"]
    ):

        x = destination["x"]
        y = destination["y"]

        ax.scatter(
            x,
            y,
            color="royalblue",
            s=65,
            zorder=5,
            label="Delivery point" if index == 0 else None
        )

        ax.annotate(
            destination["id"],
            (x, y),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=8
        )

    # Draw charging stations
    for index, station in enumerate(
        instance["charging_stations"]
    ):

        x = station["x"]
        y = station["y"]

        ax.scatter(
            x,
            y,
            color="seagreen",
            marker="s",
            s=100,
            zorder=5,
            label="Charging station" if index == 0 else None
        )

        ax.annotate(
            station["id"],
            (x, y),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=9
        )

    # Draw central hub
    hub = instance["hub"]

    ax.scatter(
        hub["x"],
        hub["y"],
        color="black",
        marker="*",
        s=250,
        zorder=6,
        label="Central hub"
    )

    ax.annotate(
        hub["id"],
        (hub["x"], hub["y"]),
        xytext=(8, 8),
        textcoords="offset points",
        fontsize=10,
        fontweight="bold"
    )


def plot_city(instance):
    """Generate a graphical representation of the city."""

    fig, ax = plt.subplots(figsize=(10, 10))

    draw_city(ax, instance)

    num_destinations = len(instance["destinations"])

    ax.set_title(
        f"Urban Drone Routing Scenario\n"
        f"{num_destinations} Delivery Destinations",
        fontsize=15,
        fontweight="bold"
    )

    ax.legend(loc="upper left")

    save_figure(
        fig,
        f"{instance['name']}_map.png"
    )


def plot_route(instance, solution, graph, algorithm):
    """Visualize an optimized drone delivery route."""

    fig, ax = plt.subplots(figsize=(11, 10))

    draw_city(ax, instance)

    route = solution["route"]

    coordinates = [
        graph.nodes[node_id].position
        for node_id in route
    ]

    x_coordinates = [
        point[0] for point in coordinates
    ]

    y_coordinates = [
        point[1] for point in coordinates
    ]

    color = ALGORITHM_COLORS[algorithm]

    # Draw optimized route
    ax.plot(
        x_coordinates,
        y_coordinates,
        color=color,
        linewidth=1.8,
        alpha=0.8,
        zorder=3,
        label="Optimized route"
    )

    # Draw flight direction
    for start, end in zip(
        coordinates,
        coordinates[1:]
    ):

        midpoint = (
            (start[0] + end[0]) / 2,
            (start[1] + end[1]) / 2
        )

        ax.annotate(
            "",
            xy=midpoint,
            xytext=(
                midpoint[0] - (end[0] - start[0]) * 0.1,
                midpoint[1] - (end[1] - start[1]) * 0.1
            ),
            arrowprops={
                "arrowstyle": "->",
                "color": color,
                "lw": 1.5
            },
            zorder=4
        )

    # Highlight navigation waypoints
    waypoints = {
        node_id
        for node_id in route
        if graph.nodes[node_id].kind == "waypoint"
    }

    for index, node_id in enumerate(sorted(waypoints)):

        node = graph.nodes[node_id]

        ax.scatter(
            node.x,
            node.y,
            color="gray",
            s=25,
            zorder=4,
            label="Waypoint" if index == 0 else None
        )

    # Display route statistics
    statistics_text = (
        f"Distance: {solution['distance']:.2f}\n"
        f"Risk: {solution['risk']:.2f}\n"
        f"Charging stops: {solution['recharges']}"
    )

    ax.text(
        0.98,
        0.98,
        statistics_text,
        transform=ax.transAxes,
        verticalalignment="top",
        horizontalalignment="right",
        fontsize=10,
        bbox={
            "boxstyle": "round",
            "facecolor": "white",
            "alpha": 0.9
        }
    )

    ax.set_title(
        f"{ALGORITHM_LABELS[algorithm]}\n"
        f"{len(instance['destinations'])} Delivery Destinations",
        fontsize=15,
        fontweight="bold"
    )

    ax.legend(loc="upper left")

    save_figure(
        fig,
        f"{instance['name']}_{algorithm}_route.png"
    )


def load_benchmark_summary():
    """Load aggregated benchmark results."""

    file_path = RESULTS_DIR / "benchmark_summary.csv"

    with file_path.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def plot_metric(
    rows,
    metric,
    ylabel,
    title,
    filename,
    logarithmic=False,
    error_metric=None
):
    """Compare an experimental metric across algorithms."""

    fig, ax = plt.subplots(figsize=(10, 6))

    for algorithm, label in ALGORITHM_LABELS.items():

        algorithm_rows = sorted(
            [
                row for row in rows
                if row["algorithm"] == algorithm
            ],
            key=lambda row: int(row["destinations"])
        )

        if not algorithm_rows:
            continue

        sizes = [
            int(row["destinations"])
            for row in algorithm_rows
        ]

        values = [
            float(row[metric])
            for row in algorithm_rows
        ]

        errors = None

        if error_metric is not None:

            errors = [
                float(row[error_metric])
                for row in algorithm_rows
            ]

        ax.errorbar(
            sizes,
            values,
            yerr=errors,
            marker="o",
            markersize=7,
            linewidth=2,
            capsize=4,
            color=ALGORITHM_COLORS[algorithm],
            label=label
        )

    if logarithmic:
        ax.set_yscale("log")

    ax.set_xlabel("Number of delivery destinations")
    ax.set_ylabel(ylabel)

    ax.set_title(
        title,
        fontsize=14,
        fontweight="bold"
    )

    ax.set_xticks(
        sorted({
            int(row["destinations"])
            for row in rows
        })
    )

    ax.grid(
        True,
        which="both",
        linestyle="--",
        alpha=0.3
    )

    if ax.get_legend_handles_labels()[0]:
        ax.legend()

    save_figure(fig, filename)


def plot_benchmark_results():
    """Generate all comparative benchmark charts."""

    rows = load_benchmark_summary()

    if not rows:

        print("Benchmark summary is empty.")
        return

    # Execution time
    plot_metric(
        rows,
        metric="mean_time_s",
        ylabel="Mean execution time (s)",
        title="Algorithm Execution Time",
        filename="execution_time.png",
        logarithmic=True
    )

    # Peak memory
    plot_metric(
        rows,
        metric="mean_memory_kib",
        ylabel="Mean peak memory (KiB)",
        title="Algorithm Memory Usage",
        filename="memory_usage.png"
    )

    # Dominated hypervolume
    plot_metric(
        rows,
        metric="mean_hypervolume",
        ylabel="Mean normalized hypervolume",
        title="Dominated Hypervolume Comparison",
        filename="hypervolume.png",
        error_metric="std_hypervolume"
    )

    # Pareto diversity
    plot_metric(
        rows,
        metric="mean_diversity",
        ylabel="Mean normalized distance",
        title="Pareto Front Diversity",
        filename="diversity.png",
        error_metric="std_diversity"
    )

    # Feasible solution success rate
    plot_metric(
        rows,
        metric="success_rate",
        ylabel="Success rate",
        title="Feasible Solution Success Rate",
        filename="success_rate.png"
    )

    # Combined Pareto front size
    plot_metric(
        rows,
        metric="combined_pareto_solutions",
        ylabel="Number of non-dominated solutions",
        title="Combined Pareto Front Size",
        filename="pareto_front_size.png"
    )


def plot_pareto_front(instance_name, data):
    """Visualize the three-dimensional Pareto fronts."""

    fig = plt.figure(figsize=(11, 8))

    ax = fig.add_subplot(
        111,
        projection="3d"
    )

    has_solutions = False

    for algorithm, solutions in data["algorithms"].items():

        if not solutions:
            continue

        has_solutions = True

        distances = [
            solution["distance"]
            for solution in solutions
        ]

        risks = [
            solution["risk"]
            for solution in solutions
        ]

        recharges = [
            solution["recharges"]
            for solution in solutions
        ]

        ax.scatter(
            distances,
            risks,
            recharges,
            s=55,
            alpha=0.8,
            color=ALGORITHM_COLORS[algorithm],
            label=ALGORITHM_LABELS[algorithm]
        )

    ax.set_xlabel("Total distance")
    ax.set_ylabel("Accumulated risk")
    ax.set_zlabel("Charging stops")

    ax.set_title(
        f"Pareto Front Comparison\n{instance_name}",
        fontsize=14,
        fontweight="bold"
    )

    if has_solutions:

        ax.legend()

    else:

        ax.text2D(
            0.5,
            0.5,
            "No feasible solutions found",
            transform=ax.transAxes,
            horizontalalignment="center"
        )

    save_figure(
        fig,
        f"{instance_name}_pareto_front.png"
    )


def select_representative_solution(
    solutions,
    reference_point
):
    """Select a balanced solution from a Pareto front."""

    if not solutions:
        return None

    def balanced_score(solution):

        objectives = (
            solution["distance"],
            solution["risk"],
            solution["recharges"]
        )

        return sum(
            value / reference
            for value, reference in zip(
                objectives,
                reference_point
            )
        )

    return min(
        solutions,
        key=balanced_score
    )


def main():
    """Generate project maps and experimental visualizations."""

    parser = argparse.ArgumentParser(
        description="Drone routing visualization tools"
    )

    parser.add_argument(
        "--mode",
        choices=[
            "maps",
            "routes",
            "benchmark",
            "all"
        ],
        default="all",
        help="Type of visualization to generate"
    )

    args = parser.parse_args()

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    instance_files = sorted(
        DATASET_DIR.glob("instance_*.json")
    )

    instances = {}

    for file_path in instance_files:

        instance = load_instance(file_path)

        instances[instance["name"]] = instance

    print("=" * 60)
    print("DRONE ROUTE OPTIMIZATION - VISUALIZATION")
    print("=" * 60)

    # Generate city maps
    if args.mode in ("maps", "all"):

        print("\nGenerating city maps...")

        if not instances:

            print(
                "No instances found. "
                "Run generate_instances.py first."
            )

        for instance in instances.values():

            plot_city(instance)

    # Generate benchmark charts
    if args.mode in ("benchmark", "all"):

        print("\nGenerating benchmark charts...")

        summary_path = (
            RESULTS_DIR / "benchmark_summary.csv"
        )

        if summary_path.exists():

            plot_benchmark_results()

        else:

            print(
                "Benchmark results not found. "
                "Run benchmark.py first."
            )

    # Generate optimized routes and Pareto fronts
    if args.mode in ("routes", "all"):

        print("\nGenerating routes and Pareto fronts...")

        solutions_path = (
            RESULTS_DIR / "pareto_solutions.json"
        )

        if solutions_path.exists():

            with solutions_path.open(
                "r",
                encoding="utf-8"
            ) as file:

                fronts = json.load(file)

            for instance_name, data in fronts.items():

                instance = instances.get(
                    instance_name
                )

                if instance is None:

                    print(
                        f"Instance not found: {instance_name}"
                    )

                    continue

                graph = build_graph(instance)

                plot_pareto_front(
                    instance_name,
                    data
                )

                for algorithm, solutions in (
                    data["algorithms"].items()
                ):

                    selected = (
                        select_representative_solution(
                            solutions,
                            data["reference_point"]
                        )
                    )

                    if selected is None:

                        print(
                            f"No feasible routes: "
                            f"{instance_name} - {algorithm}"
                        )

                        continue

                    plot_route(
                        instance,
                        selected,
                        graph,
                        algorithm
                    )

        else:

            print(
                "Pareto solutions not found. "
                "Run benchmark.py first."
            )

    print("\n" + "=" * 60)
    print("VISUALIZATION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()