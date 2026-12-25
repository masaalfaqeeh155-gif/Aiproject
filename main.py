import argparse
import csv
import json
from pathlib import Path
from statistics import mean

import matplotlib
# Save plots without opening blocking windows in the partner's functions.
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from genetic_algorithm import genetic_algorithm, validate_chromosome
from schedule_decoder import (
    schedule_decode, validate_schedule, calculate_lowerbound, calculate_gap
)
from schedule_visualizer import plot_gantt_chart, plot_convergence_chart

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "results"
SETTINGS = {
    "Fixed_010": {"adaptive": False, "fixed_mutation_rate": 0.10},
    "Fixed_030": {"adaptive": False, "fixed_mutation_rate": 0.30},
    "Adaptive": {"adaptive": True},
}


def check_schedule(schedule, patients):
    # Use the partner's validator, then independently verify patient order.
    valid, message = validate_schedule(schedule, patients)
    if not valid:
        raise ValueError(message)

    last_end = {patient: 0 for patient in patients}
    for operation in schedule:
        patient = operation["patient"]
        if operation["start_time"] < last_end[patient]:
            raise ValueError(f"Operation order violated for {patient}")
        last_end[patient] = operation["end_time"]


def save_chart(plot_function, args, filename, title):
    # Call the partner's original plotting function and save its figure.
    plt.close("all")
    plot_function(*args)
    fig = plt.gcf()
    if not fig.axes:
        raise RuntimeError("Visualizer did not create a figure")
    ax = fig.axes[0]
    ax.set_title(title)
    if plot_function is plot_gantt_chart:
        fig.set_size_inches(15, 6)
        ax.set_xlabel("Time (minutes)")
        for label in ax.texts:
            label.set_ha("center")
            label.set_va("center")
            label.set_fontsize(7)
    else:
        fig.set_size_inches(10, 5)
        ax.set_ylabel("Makespan (minutes)")
    fig.tight_layout()
    fig.savefig(OUTPUT / filename, dpi=220)
    plt.close(fig)


def plot_comparison(name, summaries, suffix="Mutation"):
    fig, ax = plt.subplots(figsize=(10, 5))
    for method, summary in summaries.items():
        result = summary["best"]
        ax.plot(result["best_history"],
                label=f"{method} (seed {result['seed']})")
    ax.set(title=f"{suffix} comparison - Instance {name}",
           xlabel="Generation", ylabel="Best makespan (minutes)")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUTPUT / f"Comparison_{name}_{suffix}.png", dpi=220)
    plt.close(fig)


def print_schedule(schedule):
    stations = sorted({operation["station"] for operation in schedule})
    for station in stations:
        print(f"\n{station}")
        operations = sorted(
            (op for op in schedule if op["station"] == station),
            key=lambda op: op["start_time"]
        )
        for op in operations:
            print(f"  {op['patient']} | Start: {op['start_time']} | End: {op['end_time']}")


def run_experiments(name, patients, method, options, seeds, rows):
    print(f"\n=== Instance {name} | {method} ===")
    results = []
    lb = calculate_lowerbound(patients)

    for seed in seeds:
        result = genetic_algorithm(patients, seed=seed, **options)
        chromosome = result["best_chromosome"]
        if not validate_chromosome(chromosome, patients):
            raise ValueError("Invalid chromosome")

        schedule, makespan = schedule_decode(chromosome, patients)
        check_schedule(schedule, patients)

        if makespan != result["best_makespan"] or makespan < lb:
            raise ValueError("Invalid makespan or inconsistent fitness")

        results.append(result)
        print(f"Seed: {seed} | Makespan: {makespan} | "
              f"Generations: {result['generations']} | Valid: True")

        rows.append({
            "instance": name, "method": method, "seed": seed,
            "patience": result["patience"], "makespan": makespan,
            "generations": result["generations"],
            "fitness_evaluations": result["fitness_evaluations"],
            "valid": True
        })

    best = min(results, key=lambda result: result["best_makespan"])
    average = mean(result["best_makespan"] for result in results)
    print(f"Best: {best['best_makespan']} | Mean: {average:.2f}")
    save_chart(
        plot_convergence_chart,
        (best["best_history"], best["average_history"]),
        f"Convergence_{name}_{method}.png",
        f"Instance {name} - {method} (seed {best['seed']})"
    )
    return {"best": best, "mean": average}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--instance", choices=["A", "B", "C", "all"], default="all")
    parser.add_argument("--seed", type=int, nargs="+", default=[1, 2, 3, 4, 5])
    args = parser.parse_args()

    with (ROOT / "patient_data.json").open(encoding="utf-8") as file:
        instances = json.load(file)

    OUTPUT.mkdir(exist_ok=True)
    rows = []
    summary_rows = []
    names = list(instances) if args.instance == "all" else [args.instance]

    for name in names:
        patients = instances[name]
        # Use identical seeds and GA settings for all three mutation methods.
        summaries = {
            method: run_experiments(name, patients, method, options, args.seed, rows)
            for method, options in SETTINGS.items()
        }
        plot_comparison(name, summaries)

        if name == "B":
            # Change only patience to study the effect of early stopping.
            longer = run_experiments(name, patients, "Adaptive_P50",
                                     {"adaptive": True, "patience": 50},
                                     args.seed, rows)
            plot_comparison(name, {"Adaptive_P20": summaries["Adaptive"],
                                   "Adaptive_P50": longer}, "Patience")
            summaries["Adaptive_P50"] = longer

        lb = calculate_lowerbound(patients)
        for method, summary in summaries.items():
            best = summary["best"]
            gap, gap_percentage = calculate_gap(best["best_makespan"], lb)
            summary_rows.append({
                "instance": name, "method": method,
                "best": best["best_makespan"], "mean": summary["mean"],
                "lower_bound": lb, "gap": gap,
                "gap_percent": round(gap_percentage, 4),
                "best_seed": best["seed"]
            })

        method, summary = min(summaries.items(),
                              key=lambda item: item[1]["best"]["best_makespan"])
        best = summary["best"]
        schedule, makespan = schedule_decode(best["best_chromosome"], patients)
        check_schedule(schedule, patients)
        gap, gap_percentage = calculate_gap(makespan, lb)

        print(f"\nBEST SCHEDULE - Instance {name} | {method}")
        print(f"Chromosome: {best['best_chromosome']}")
        print(f"Makespan: {makespan} | Lower Bound: {lb} | Gap: {gap_percentage:.2f}%")
        print("Valid schedule: True")
        print_schedule(schedule)
        save_chart(plot_gantt_chart, (schedule,), f"Gantt_{name}.png",
                   f"Instance {name} - {method} | Makespan: {makespan}")

    for filename, data in [("runs.csv", rows), ("summary.csv", summary_rows)]:
        with (OUTPUT / filename).open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)

    print(f"\nResults saved in: {OUTPUT}")


if __name__ == "__main__":
    main()
