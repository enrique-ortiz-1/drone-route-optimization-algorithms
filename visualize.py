import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon


# Project directories
BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR / "datasets"
RESULTS_DIR = BASE_DIR / "results"


def load_instance(file_path):
    """Load a routing instance from a JSON file."""
    with file_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def plot_city(instance):
    """Generate a graphical representation of the city."""

    fig, ax = plt.subplots(figsize=(10, 10))

    map_size = instance["map_size"]

    # Configure map
    ax.set_xlim(0, map_size)
    ax.set_ylim(0, map_size)
    ax.set_aspect("equal")
    ax.set_xlabel("X coordinate")
    ax.set_ylabel("Y coordinate")
    ax.set_axisbelow(True)
    ax.grid(True, linestyle="--", alpha=0.25)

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
    for index, destination in enumerate(instance["destinations"]):
        x = destination["x"]
        y = destination["y"]

        ax.scatter(
            x, y,
            color="royalblue",
            s=65,
            zorder=3,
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
    for index, station in enumerate(instance["charging_stations"]):
        x = station["x"]
        y = station["y"]

        ax.scatter(
            x, y,
            color="seagreen",
            marker="s",
            s=100,
            zorder=4,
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
        zorder=5,
        label="Central hub"
    )

    ax.annotate(
        "HUB",
        (hub["x"], hub["y"]),
        xytext=(8, 8),
        textcoords="offset points",
        fontsize=10,
        fontweight="bold"
    )

    # Configure title and legend
    num_destinations = len(instance["destinations"])

    ax.set_title(
        f"Urban Drone Routing Scenario\n"
        f"{num_destinations} Delivery Destinations",
        fontsize=15,
        fontweight="bold"
    )

    ax.legend(loc="upper left")

    fig.tight_layout()

    # Save the generated map
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_path = RESULTS_DIR / f"{instance['name']}_map.png"

    fig.savefig(
        output_path,
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Generated: {output_path.name}")


def main():
    """Generate maps for all available instances."""

    instance_files = sorted(DATASET_DIR.glob("instance_*.json"))

    if not instance_files:
        print("No instances found. Run generate_instances.py first.")
        return

    for file_path in instance_files:
        instance = load_instance(file_path)
        plot_city(instance)

    print("All city maps generated successfully.")


if __name__ == "__main__":
    main()
