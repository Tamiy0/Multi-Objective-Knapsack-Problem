import matplotlib.pyplot as plt
import random as rd
import numpy as np

SEED = 42
rng = np.random.default_rng(SEED)
# We are going to work with (values in [0.1, 100], weights in [0.1, 5], capacity = total weight / 2)

def generate_instance(n):
    """Return a random instance of n items: [capacity, values, weights]."""
    values = rng.uniform(0.1, 100, size=n).round(2)
    weights = rng.uniform(0.1, 5, size=n).round(2)
    capacity = weights.sum()/2
    instance = [capacity, values, weights]
    return instance

def generate_all_pop(n):
    """Return all 2**n bit strings in a 2D numpy array"""
    all_pop = np.zeros((2**n, n), dtype=int)
    for i in range(2**n):
        number = i 
        for j in range(n):
            if number >= 2**(n-1-j):
                all_pop[i,j] = 1
                number -= 2**(n-1-j)
    return all_pop

ALL_POP = generate_all_pop(10)

CAPACITY, VALUES, WEIGHTS = generate_instance(10) 
INSTANCE = [CAPACITY, VALUES, WEIGHTS]

# EA parameters
N_ITEMS = len(VALUES)
POP_SIZE = 50
RECOMBINATION_RATE = 0.7
MUTATION_RATE = 1 / N_ITEMS
MAX_GENERATION = 50

# 1-FUNCTIONS

def initialise_pop():
    return rng.integers(0, 2, size=(POP_SIZE, N_ITEMS))


def decode(ind):
    """Decode an individual: read the bits left to right, take an item only if it still fits.
    Return the objective vector (-total value, total weight) of the packed items.
    """
    weight = 0
    value = 0
    for i in np.flatnonzero(ind):
        if weight + WEIGHTS[i] <= CAPACITY:
            weight += WEIGHTS[i]
            value += VALUES[i]
    return -value, weight


def evaluate_pop(pop):
    """Evaluate a population (2-D array, one individual per row).

    Return an array of shape (len(pop), 2): row i = (-value, weight) of individual i.
    """
    results = np.zeros((len(pop), 2))

    total_values = pop @ VALUES
    total_weights = pop @ WEIGHTS
    fits = total_weights <= CAPACITY

    results[fits, 0] = -total_values[fits]
    results[fits, 1] = total_weights[fits]

    for i in np.flatnonzero(~fits):          
        results[i] = decode(pop[i])
    return results


def pareto_front(objective_vectors):
    """Find the non-dominated rows of objective_vectors (2-D array, one objective vector per row, minimisation).
    Return a boolean mask: True for the non-dominated rows."""
    n = len(objective_vectors)
    is_non_dominated = np.zeros(n, dtype=bool)
    for i in range(n):
        p = objective_vectors[i]
        is_non_dominated[i] = not np.any(np.all(objective_vectors <= p, axis=1) & np.any(objective_vectors < p, axis=1))
    return is_non_dominated



def fitness(objective_vectors):
    """Return the Pareto rank of each point (1 = best), in the same order as points."""
    objective_vectors = np.asarray(objective_vectors)
    n = len(objective_vectors)
    ranks = np.zeros(n, dtype=int)
    remaining = np.ones(n, dtype=bool)
    while np.any(remaining):
        ranks[remaining] += 1
        mask = pareto_front(objective_vectors[remaining])
        remaining[remaining] = ~mask
    return ranks


def parents_selection(pop, ranks):
    """Binary tournament selection on Pareto ranks (lower rank wins), all tournaments at once.

    pop: 2-D array, one individual per row. ranks: Pareto rank of each individual.
    Draw n = len(pop) tournaments of 2 random individuals, with replacement
    (an individual can face itself); ties go to the first candidate.
    Return (parents, parents_ranks): shapes (n, N_ITEMS) and (n,).
    """
    n = len(pop)
    potential_parents_idx = rng.choice(n, size=(n, 2))
    parents_idx = potential_parents_idx[np.arange(n), np.argmin(ranks[potential_parents_idx], axis=1)]
    return pop[parents_idx]


def recombination(parents):
    """One-point crossover on a whole population of parents, all couples at once.

    parents: 2-D array, one parent per row, shape (n, N_ITEMS). n must be even (else the last parent is dropped).
    Couples: row i of the first half with row i of the second half.
    Each couple crosses with probability RECOMBINATION_RATE (cut drawn in 1..N_ITEMS-1),
    otherwise its two children are copies of the parents (cut = 0).
    Return the children, shape (n, N_ITEMS): first the children 1 of every couple, then the children 2.
    """
    p = len(parents)//2
    mothers = parents[:p]
    fathers = parents[p:2*p]
 
    is_crosses_mask = rng.random(p) < RECOMBINATION_RATE

    cut_values = rng.integers(1, N_ITEMS, size = p)[:, None]
    cut_values[~is_crosses_mask] = 0
    cuts = np.arange(N_ITEMS) < cut_values


    children1 = np.where(cuts, fathers, mothers)
    children2 = np.where(cuts, mothers, fathers)

    return np.concatenate((children1, children2))


def mutation(pop):
    """Flip each bit of all the population with probability MUTATION_RATE."""
    is_mutant_mask = rng.random(pop.shape) < MUTATION_RATE
    pop ^= is_mutant_mask


# 2-EA run

def run_ea():
    """Run the EA once, until MAX_GENERATION generations pass.

    Return (best_fitness_history, mean_fitness_history): the best and the mean fitness of the population,
    one value per generation (index 0 = initial population).
    """
    ### 1 - INITIALISE POPULATION
    population = initialise_pop()
    objective_vectors = evaluate_pop(population)
    ranks = fitness(objective_vectors)

    best_points_history = [objective_vectors[ranks == 1]]
    ### 2 - LOOP
    for _ in range(MAX_GENERATION):
        population = recombination(parents_selection(population, ranks))
        mutation(population)

        objective_vectors = evaluate_pop(population)
        ranks = fitness(objective_vectors)

        best_points_history.append(objective_vectors[ranks == 1])

    return best_points_history

# 3-PLOTTING

HISTORY = run_ea()

RESULTS = evaluate_pop(ALL_POP)
FEASIBLE_RESULTS = RESULTS[RESULTS[:, 1] <= CAPACITY]
PARETO_FRONT_POINTS = RESULTS[pareto_front(RESULTS)]

def plot_pareto_rank():
    pareto_rank = fitness(FEASIBLE_RESULTS)

    sc = plt.scatter(FEASIBLE_RESULTS[:, 1], -FEASIBLE_RESULTS[:, 0], c=pareto_rank, cmap="viridis")
    plt.colorbar(sc, label="Pareto rank")
    plt.axvline(CAPACITY, color="black", linestyle=":", label="capacity")

    plt.xlabel("weight")
    plt.ylabel("value")
    plt.legend()
    plt.show()


def pareto_front_count():
    """For each generation, count the distinct true-front points among the EA's rank-1 points."""
    front = []
    for point in PARETO_FRONT_POINTS:
        front.append((round(point[0], 6), round(point[1], 6)))

    history_count = []
    for generation_points in HISTORY:
        generation_points = np.unique(np.round(generation_points, 6), axis=0)
        count = 0
        for point in generation_points:
            if (point[0], point[1]) in front:
                count += 1
        history_count.append(count)
    return history_count

def plot_pareto_front_count():
    """Plot, for each generation, the number of distinct true-front points among the EA's rank-1 points."""
    front_size = len(np.unique(np.round(PARETO_FRONT_POINTS, 6), axis=0))

    plt.plot(pareto_front_count(), label="true-front points found (among rank 1)")
    plt.axhline(front_size, color="red", linestyle="--", label=f"true front size ({front_size})")

    plt.xlabel("generation")
    plt.ylabel("number of true-front points")
    plt.title(f"True-front points found per generation (POP_SIZE = {POP_SIZE})")
    plt.legend()
    plt.show()




def plot_run_comparaison():
    """"""                     
    fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharex=True, sharey=True)

    for ax, g in zip(axes, [1, 10, 50]):
        ax.scatter(RESULTS[:, 1], -RESULTS[:, 0], color="grey", s=10, label="all solutions")
        ax.scatter(PARETO_FRONT_POINTS[:, 1], -PARETO_FRONT_POINTS[:, 0], color="red", s=30, label="Pareto front")
        ax.scatter(HISTORY[g][:, 1], -HISTORY[g][:, 0], color="blue", s=10, label="EA rank 1")
        ax.axvline(CAPACITY, color="black", linestyle=":")
        ax.set_title(f"after {g} generations")
        ax.set_xlabel("weight")

    axes[0].set_ylabel("value")
    axes[0].legend()                                      
    plt.show()





plot_pareto_front_count()


        
