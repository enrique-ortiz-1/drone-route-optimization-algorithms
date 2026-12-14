# Drone Route Optimization Algorithms

A comparative study of three algorithms for multi-objective drone delivery route optimization in simulated urban environments.

The main objectives are to minimize flight distance, accumulated risk and battery recharges while avoiding restricted flight zones.

## Algorithms

- **Branch and Bound:** recursive search with lower bounds and dominance pruning.
- **Geometric Heuristic:** visibility graphs, nearest neighbor and Dijkstra's algorithm.
- **Simulated Annealing:** randomized local search and multi-objective optimization.

## Project Structure

```text
core/             Shared routing and optimization modules
exact_bb/         Branch and Bound
geo_heuristic/    Geometric Heuristic
metaheuristic/    Simulated Annealing
datasets/         Synthetic routing instances
results/          Experimental results and visualizations
tests/            Unit tests
```

## Installation

```bash
git clone https://github.com/enrique-ortiz-1/drone-route-optimization-algorithms.git
cd drone-route-optimization-algorithms
pip install -r requirements.txt
```

## Usage

Run all three algorithms:

```bash
python main.py
```

Run the experimental benchmark:

```bash
python benchmark.py
```

Generate visualizations:

```bash
python visualize.py
```

Run the 110 unit tests:

```bash
python -m unittest discover -s tests -v
```

On Windows, `py` can be used instead of `python`.

## Experimental Evaluation

The algorithms are evaluated on four scenarios containing 10, 15, 20 and 25 delivery destinations, with five repetitions per algorithm and scenario.

The comparison considers execution time, peak Python memory allocation, Pareto fronts, dominated hypervolume and solution diversity.

Branch and Bound uses a 10-second time limit. Interrupted searches do not guarantee optimality.

## Results

### Optimized Route

![Optimized route](results/instance_10_simulated-annealing_route.png)

### Execution Time

![Execution time](results/execution_time.png)

### Memory Usage

![Memory usage](results/memory_usage.png)

### Pareto Front

![Pareto front](results/instance_10_pareto_front.png)

## Technologies

Python · Matplotlib · unittest · Git