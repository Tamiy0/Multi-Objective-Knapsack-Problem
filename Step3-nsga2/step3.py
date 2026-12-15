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

def crowding_dist(points):
    """Return the crowding distance of each point (all points belong to the same front)"""
    dist = np.zeros(len(points))
    for j in range(len(points[0])):
        order = np.argsort(points[:, j])
        ordered_points = points[order, j]

        dist[order[[0, -1]]] += np.inf
        
        _range = ordered_points[-1] - ordered_points[0]
        if _range == 0:
            continue
        
        dist[order[1:-1]] += (ordered_points[2:] - ordered_points[:-2]) / _range
    return dist

def crowding_all(points, rank):
    """Return the crowding distance of each point (front by front)"""
    dist_all = np.zeros(len(points))
    for r in range(1, rank.max() + 1):
        mask = rank == r
        dist_all[mask] = crowding_dist(points[mask])
    return dist_all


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


def survivor_selection(objective_vectors, ranks, crowding):
    """Return the index of the N survivors (N = POP_SIZE) among the 2N objective_vectors given, first chossing the ranks and then the crowding distance for the last front"""
    count_cut = 0
    cutting_front = 1
    for r in range(1, ranks.max() + 1):
        count = np.count_nonzero(ranks == r)
        if count_cut + count <= POP_SIZE:
            count_cut += count
        else :
            cutting_front = r
            break
    order_rank = np.flatnonzero(ranks < cutting_front)

    front_idx = np.flatnonzero((ranks == cutting_front))
    order_front = np.argsort(crowding[front_idx])
    order_front_idx = front_idx[order_front]

    survivors_idx = np.concatenate((order_rank, order_front_idx[::-1][:(POP_SIZE - count_cut)]))
    return survivors_idx


def parents_selection(pop, ranks, crowding):
    """Binary tournament selection on Pareto ranks (lower rank wins, best crowding dist if same rank), all tournaments at once."""
    n = len(pop)
    potential_parents_idx = rng.choice(n, size=(n, 2))
    key = ranks + 0.5 / (1 + crowding) # the key include a calcul so same ranks count the crowding distance. The minimum between two same rank is the best crowdong distance
    parents_idx = potential_parents_idx[np.arange(n), np.argmin(key[potential_parents_idx], axis=1)]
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
def naive_parents_selection(pop, ranks):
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


def run_naive_ea():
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
        population = recombination(naive_parents_selection(population, ranks))
        mutation(population)

        objective_vectors = evaluate_pop(population)
        ranks = fitness(objective_vectors)

        best_points_history.append(objective_vectors[ranks == 1])

    return best_points_history

def run_nsga2():
    """Run NSGA-II once, for MAX_GENERATION generations.

    Return best_points_history: a list with one array per generation (index 0 = initial population),
    holding the objective vectors (-value, weight) of the rank-1 individuals of that generation.
    """
    ### 1 - INITIALISE POPULATION
    population = initialise_pop()
    objective_vectors = evaluate_pop(population)
    ranks = fitness(objective_vectors)
    crowding = crowding_all(objective_vectors, ranks)

    best_points_history = [objective_vectors[ranks == 1]]

    ### 2 - LOOP
    for _ in range(MAX_GENERATION):
        children = recombination(parents_selection(population, ranks, crowding))
        mutation(children)

        all_population = np.concatenate((children, population))
        all_objective_vectors = np.concatenate((evaluate_pop(children), objective_vectors))
        all_ranks = fitness(all_objective_vectors)
        all_crowding = crowding_all(all_objective_vectors, all_ranks)

        survivors_idx = survivor_selection(all_objective_vectors, all_ranks, all_crowding)
        objective_vectors = all_objective_vectors[survivors_idx]
        ranks = all_ranks[survivors_idx]
        crowding = all_crowding[survivors_idx]
        population = all_population[survivors_idx]

        best_points_history.append(objective_vectors[ranks == 1])

    return best_points_history


# 3-PLOTTING

NAIVE_HISTORY = run_naive_ea()
NSGA2_HISTORY = run_nsga2()

# Brute force on all 2**10 bit strings: the true front, the same for both algorithms
RESULTS = evaluate_pop(ALL_POP)
FEASIBLE_RESULTS = RESULTS[RESULTS[:, 1] <= CAPACITY]
PARETO_FRONT_POINTS = RESULTS[pareto_front(RESULTS)]


def pareto_front_count(history):
    """For each generation, count the distinct true-front points among the EA's rank-1 points."""
    front = []
    for point in PARETO_FRONT_POINTS:
        front.append((round(point[0], 6), round(point[1], 6)))

    history_count = []
    for generation_points in history:
        generation_points = np.unique(np.round(generation_points, 6), axis=0)
        count = 0
        for point in generation_points:
            if (point[0], point[1]) in front:
                count += 1
        history_count.append(count)
    return history_count


def plot_pareto_front_count(naive_history, nsga2_history):
    """Plot, for each generation, the number of distinct true-front points among the rank-1 points of both algorithms."""
    front_size = len(np.unique(np.round(PARETO_FRONT_POINTS, 6), axis=0))

    plt.plot(pareto_front_count(naive_history), label="naive EA (Step 2)")
    plt.plot(pareto_front_count(nsga2_history), label="NSGA-II")
    plt.axhline(front_size, color="red", linestyle="--", label=f"true front size ({front_size})")

    plt.xlabel("generation")
    plt.ylabel("number of true-front points")
    plt.title(f"True-front points found per generation (POP_SIZE = {POP_SIZE})")
    plt.legend()
    plt.show()


def plot_run_comparaison(naive_history, nsga2_history):
    """3 x 2 panels: one row per generation (1, MAX_GENERATION // 5, MAX_GENERATION),
    left column = naive EA, right column = NSGA-II."""
    fig, axes = plt.subplots(3, 2, figsize=(12, 12), sharex=True, sharey=True)
    for row, g in zip(axes, [1, MAX_GENERATION // 5, MAX_GENERATION]):
        for ax, history, name in zip(row, [naive_history, nsga2_history], ["naive EA", "NSGA-II"]):
            ax.scatter(RESULTS[:, 1], -RESULTS[:, 0], color="grey", s=10, label="all solutions")
            ax.scatter(PARETO_FRONT_POINTS[:, 1], -PARETO_FRONT_POINTS[:, 0], color="red", s=30, label="Pareto front")
            ax.scatter(history[g][:, 1], -history[g][:, 0], color="blue", s=10, label=f"{name} rank 1")
            ax.axvline(CAPACITY, color="black", linestyle=":")
            ax.set_title(f"{name}, after {g} generations")
        row[0].set_ylabel("value")

    for ax in axes[-1]:
        ax.set_xlabel("weight")
    axes[0, 0].legend()
    axes[0, 1].legend()
    plt.tight_layout()
    plt.show()


plot_pareto_front_count(NAIVE_HISTORY, NSGA2_HISTORY)
plot_run_comparaison(NAIVE_HISTORY, NSGA2_HISTORY)
