# ENCS3340 - Project 1
## Optimizing Emergency Department Patient Flow Using a Genetic Algorithm

This Python project uses a genetic algorithm (GA) to minimize the total completion time (makespan) of patients in an emergency department. Each patient's operations must follow the given order, and each station can serve only one patient at a time.

## Requirements

- Python 3 (tested using Python 3.14 on Windows)
- Matplotlib

Install the required plotting library:

```bash
python -m pip install matplotlib
```

## Project Files

Keep all five source and data files in the same directory.

| File | Description |
|---|---|
| `patient_data.json` | Patient operations and service times for instances A, B and C. |
| `genetic_algorithm.py` | Chromosome representation, population initialization, selection, crossover, mutation, fitness caching, elitism and early stopping. |
| `schedule_decoder.py` | Converts chromosomes into schedules, calculates makespan, validates schedules and calculates lower bounds and gaps. |
| `schedule_visualizer.py` | Generates Gantt and convergence plots. |
| `main.py` | Loads the data, runs experiments, checks the solutions and saves the results. |

## How to Run

Open a terminal in the project directory and run all three instances:

```bash
python main.py
```

To run a specific instance:

```bash
python main.py --instance A
python main.py --instance B
python main.py --instance C
```

To specify random seeds:

```bash
python main.py --instance B --seed 1 2 3 4 5
```

The default execution uses seeds 1 through 5 for each of three mutation settings: Fixed 0.10, Fixed 0.30 and Adaptive. An additional five-run experiment for instance B compares adaptive mutation with patience 20 and 50. Thus, a full default run performs 50 experiments.

## GA Settings

The default maximum number of generations is 100, the crossover rate is 0.80, and early stopping uses 20 consecutive generations without improvement. Population size is calculated as `max(20, min(300, 2 * total_operations))`. Thirty percent of the initial population is selected from a candidate pool three times the population size; the remaining chromosomes are generated randomly. The parent pool consists of the best half of the population.

## Output

The terminal displays the makespan, validity check, best and mean results, lower bound, percentage gap and station schedules. The `results/` directory is created automatically and contains:

- `runs.csv`: individual experiment results.
- `summary.csv`: best and mean makespans, lower bounds and gaps.
- `Gantt_A.png`, `Gantt_B.png`, `Gantt_C.png`: best schedules.
- `Convergence_*.png`: best and average population makespan per generation.
- `Comparison_*.png`: comparison curves for the best run of each setting, with its seed indicated.

Plots are saved as PNG files rather than displayed in separate windows. A non-interactive Matplotlib warning about `plt.show()` does not prevent saving the figures. Running a subset of instances or seeds replaces the CSV summaries; run the full default command to regenerate all results.

With the default seeds, the best makespans found are 72, 110 and 281 minutes for instances A, B and C, respectively. These are valid solutions found by the GA, not a claim of proven global optimality.
