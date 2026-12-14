import json
import random
from pathlib import Path


# Simulation parameters
MAP_SIZE = 100
DATASET_DIR = Path(__file__).resolve().parent / "datasets"
INSTANCE_SIZES = [10, 15, 20, 25]
RANDOM_SEED = 42

# Battery parameters
BATTERY_CAPACITY = 100.0
ENERGY_PER_UNIT = 1.0

# Restricted flight zones
NO_FLY_ZONES = [
    [(20, 20), (35, 20), (35, 35), (20, 35)],
    [(60, 15), (80, 15), (80, 30), (60, 30)],
    [(45, 65), (65, 65), (65, 85), (45, 85)],
]


def is_inside_restricted_zone(x, y):
    """Check whether a point is inside a restricted rectangle."""

    for polygon in NO_FLY_ZONES:
        xs = [point[0] for point in polygon]
        ys = [point[1] for point in polygon]

        if min(xs) <= x <= max(xs) and min(ys) <= y <= max(ys):
            return True

    return False


def generate_instance(num_destinations):
    """Generate a reproducible urban drone routing instance."""

    rng = random.Random(RANDOM_SEED + num_destinations)

    hub = {
        "id": "HUB",
        "x": 50,
        "y": 50
    }

    charging_stations = [
        {"id": "C1", "x": 10, "y": 50},
        {"id": "C2", "x": 50, "y": 10},
        {"id": "C3", "x": 90, "y": 50},
        {"id": "C4", "x": 30, "y": 90},
    ]

    occupied = {
        (node["x"], node["y"])
        for node in [hub] + charging_stations
    }

    destinations = []

    while len(destinations) < num_destinations:
        x = rng.randint(0, MAP_SIZE)
        y = rng.randint(0, MAP_SIZE)

        if (x, y) in occupied:
            continue

        if is_inside_restricted_zone(x, y):
            continue

        occupied.add((x, y))

        destinations.append({
            "id": f"D{len(destinations) + 1}",
            "x": x,
            "y": y
        })

    return {
        "name": f"instance_{num_destinations}",
        "seed": RANDOM_SEED + num_destinations,
        "map_size": MAP_SIZE,
        "battery_capacity": BATTERY_CAPACITY,
        "energy_per_unit": ENERGY_PER_UNIT,
        "hub": hub,
        "destinations": destinations,
        "charging_stations": charging_stations,
        "no_fly_zones": NO_FLY_ZONES
    }


def main():
    DATASET_DIR.mkdir(parents=True, exist_ok=True)

    for size in INSTANCE_SIZES:
        instance = generate_instance(size)
        file_path = DATASET_DIR / f"instance_{size}.json"

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(instance, file, indent=4)

        print(f"Generated: {file_path.name}")

    print("All instances generated successfully.")


if __name__ == "__main__":
    main()