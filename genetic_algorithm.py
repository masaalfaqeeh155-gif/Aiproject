"""Genetic algorithm implemented from scratch."""
import random
from collections import Counter
from schedule_decoder import schedule_decode


def validate_chromosome(chromosome, patients):
    # Every patient ID must appear exactly once per required operation.
    expected = Counter({p: len(ops) for p, ops in patients.items() if ops})
    return Counter(chromosome) == expected


def fitness(chromosome, patients):
    # Use the makespan returned by the existing decoder.
    _, makespan = schedule_decode(chromosome, patients)
    return makespan


def create_chromosome(patients):
    chromosome = []
    for patient, operations in patients.items():
        chromosome.extend([patient] * len(operations))
    # Shuffle so the initial population explores different patient orderings.
    random.shuffle(chromosome)
    return chromosome


def calculate_population_size(patients):
    total_operations = sum(len(ops) for ops in patients.values())
    # Larger instances need more search diversity, but a cap limits runtime.
    return max(20, min(300, total_operations * 2))


def create_population(patients, population_size, evaluate,
                      smart_ratio=0.30, candidate_multiplier=3):
    # Select some promising candidates for a strong start, then add random
    # chromosomes to preserve diversity and reduce premature convergence.
    candidates = [create_chromosome(patients)
                  for _ in range(candidate_multiplier * population_size)]
    candidates.sort(key=evaluate)
    smart_count = int(population_size * smart_ratio)
    population = candidates[:smart_count]
    population += [create_chromosome(patients)
                   for _ in range(population_size - smart_count)]
    return population


def selection(sorted_population, parent_ratio=0.50):
    # Prefer a fitter subset to preserve useful traits, but sample randomly
    # rather than always choosing the best two, to maintain diversity.
    top_half = sorted_population[:max(2, int(len(sorted_population) * parent_ratio))]
    return random.sample(top_half, 2)


def crossover(parent1, parent2, patients):
    if len(parent1) < 2:
        return parent1.copy()
    # Keep a prefix of one parent and fill from the other without exceeding
    # patient operation counts, so offspring remain valid.
    cut_point = random.randint(1, len(parent1) - 1)
    child = parent1[:cut_point]
    for patient in parent2:
        if child.count(patient) < len(patients[patient]):
            child.append(patient)
    return child


def mutation(chromosome):
    child = chromosome.copy()
    if len(set(child)) < 2:
        return child
    i, j = random.sample(range(len(child)), 2)
    # Swap different patients to change the ordering without changing counts.
    while child[i] == child[j]:
        i, j = random.sample(range(len(child)), 2)
    child[i], child[j] = child[j], child[i]
    return child


def adaptive_mutation_rate(no_improvement):
    # Increase mutation during stagnation to explore new orderings; use a
    # lower rate after improvement to retain useful chromosome structure.
    if no_improvement >= 15:
        return 0.50
    if no_improvement >= 10:
        return 0.30
    if no_improvement >= 5:
        return 0.20
    return 0.10


def genetic_algorithm(patients, seed=1, max_generations=100,
                      crossover_rate=0.80, fixed_mutation_rate=0.30,
                      patience=20, adaptive=True,
                      smart_ratio=0.30, candidate_multiplier=3,
                      parent_ratio=0.50):
    random.seed(seed)
    population_size = calculate_population_size(patients)

    # Repeated chromosomes have the same fitness for this instance and
    # decoder. Cache locally to avoid redundant decoding across generations.
    fitness_cache = {}

    def evaluate(chromosome):
        key = tuple(chromosome)
        if key not in fitness_cache:
            fitness_cache[key] = fitness(chromosome, patients)
        return fitness_cache[key]

    population = create_population(
        patients, population_size, evaluate,
        smart_ratio=smart_ratio, candidate_multiplier=candidate_multiplier
    )
    population.sort(key=evaluate)
    best_chromosome = population[0].copy()
    best_makespan = evaluate(best_chromosome)
    initial_best = best_makespan
    best_history = [best_makespan]
    average_history = [sum(map(evaluate, population)) / population_size]
    mutation_history = []
    no_improvement = 0
    stopping_reason = "Maximum generations reached"

    for generation in range(1, max_generations + 1):
        rate = (adaptive_mutation_rate(no_improvement)
                if adaptive else fixed_mutation_rate)
        mutation_history.append(rate)

        # Elitism prevents crossover or mutation from losing the best
        # solution, ensuring the best makespan cannot worsen.
        new_population = [population[0].copy()]

        while len(new_population) < population_size:
            parent1, parent2 = selection(population, parent_ratio)
            if random.random() < crossover_rate:
                child = crossover(parent1, parent2, patients)
            else:
                child = parent1.copy()
            if random.random() < rate:
                child = mutation(child)
            if not validate_chromosome(child, patients):
                raise ValueError("Invalid offspring")
            new_population.append(child)

        population = new_population
        population.sort(key=evaluate)
        scores = [evaluate(chromosome) for chromosome in population]
        best_index = min(range(population_size), key=lambda i: scores[i])
        if scores[best_index] < best_makespan:
            best_makespan = scores[best_index]
            best_chromosome = population[best_index].copy()
            no_improvement = 0
        else:
            no_improvement += 1

        best_history.append(best_makespan)
        average_history.append(sum(scores) / population_size)
        # Stop after sustained stagnation to avoid spending time on a search
        # that has not improved (not a proof of optimality).
        if no_improvement >= patience:
            stopping_reason = f"No improvement for {patience} generations"
            break

    return {
        "seed": seed,
        "best_chromosome": best_chromosome,
        "best_makespan": best_makespan,
        "initial_best": initial_best,
        "improvement": initial_best - best_makespan,
        "population_size": population_size,
        "generations": len(best_history) - 1,
        "stopping_reason": stopping_reason,
        "best_history": best_history,
        "average_history": average_history,
        "mutation_history": mutation_history,
        "fitness_evaluations": len(fitness_cache),
        "patience": patience
    }
