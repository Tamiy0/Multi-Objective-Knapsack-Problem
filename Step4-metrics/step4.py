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


# METRICS

def nondominated_unique(points):
    """Return the distinct non-dominated rows of points (2-D array or list of tuples, minimisation),
    rounded to 6 decimals.
    The rows come back sorted by f1 ascending (so f2 descending), because np.unique(axis=0) sorts the rows
    and the mask keeps that order. hypervolume_2d relies on this order.
    """
    points = np.asarray(points)
    rounded_points = np.unique(points.round(6), axis=0)
    return rounded_points[pareto_front(rounded_points)]

def hypervolume_2d(points, ref):
    """Return the exact hypervolume(HV) of points (2 objectives, minimisation) for the reference point ref,
    with the strip method.
    """
    points = np.asarray(points)
    ref = np.asarray(ref)
    is_ref_dominated_mask = np.all( points <= ref, axis=1) & np.any( points < ref , axis=1)
    points = points[is_ref_dominated_mask]
    points = np.concatenate((nondominated_unique(points), ref[None, :]), axis=0)
    
    widths = points[1:, 0] - points[:-1, 0]
    heights = ref[1] - points[:-1, 1]
    return widths @ heights


def hypervolume_mc(points, ref, n_samples):
    """Compute the HV the approximate HV of points (k objectives, minimisation)for the reference point ref,
    using a Monte Carlo estimation 
    """
    points = np.asarray(points)
    ref = np.asarray(ref)

    is_ref_dominated_mask = np.all( points <= ref, axis=1) & np.any( points < ref , axis=1)
    points = nondominated_unique(points[is_ref_dominated_mask])

    l = np.min(points, axis= 0)
    box_volume = np.prod(ref-l)

    samples = rng.uniform(l, ref, size=(n_samples, len(ref)))
    is_dominated_count = np.count_nonzero(np.any(np.all(points[:, None, :] <= samples[None, :, :], axis=2), axis=0)) # weak dominance

    rate = is_dominated_count / n_samples
    hv = box_volume * rate
    se = box_volume * np.sqrt((rate * (1 - rate)) / n_samples)   # standard error of the estimate
    return hv, se

def spread(points):
    """Return the spread value of the given points"""
    points = nondominated_unique(points)
    min_obj = np.min(points, axis= 0)
    max_obj = np.max(points, axis= 0)
    return np.sum(max_obj - min_obj)

def coverage(X1, X2):
    """Return the coverage value (the fraction of X1 that is weakly dominated by some point of X2)"""
    X1, X2 = nondominated_unique(X1), nondominated_unique(X2)
    weakly_dominated_count = np.count_nonzero(np.any(np.all(X2[:, None, :] <= X1[None, :, :], axis=2), axis=0))
    return weakly_dominated_count / len(X1)

def union_fronts(fronts):
    """Return the best points found by all algorithms together"""
    return nondominated_unique(np.concatenate(fronts, axis=0))


def contribution(X, X_star):
    """Return the fraction of the union front X_star made of points of X: |X ∩ X_star| / |X_star|.
    X_star must be the output of union_fronts (distinct, non-dominated, rounded to 6 decimals).
    """
    X = nondominated_unique(X)
    union = np.concatenate((X, X_star), axis=0)
    inter_count = len(union) - len(np.unique(union, axis=0))
    return inter_count / len(X_star)

### PLOTTING NEW METRICS

REF = (0, CAPACITY)

SOLUTION_HV = hypervolume_2d(PARETO_FRONT_POINTS, REF)
SOLUTION_SPREAD = spread(PARETO_FRONT_POINTS)

N_SAMPLES = 100000
MC_SOLUTION_HV, MC_SE_HV = hypervolume_mc(PARETO_FRONT_POINTS, REF, N_SAMPLES)


def plot_hv_mc(naive_history, nsga2_history):
    """Plot, for each generation, the hypervolume calculated by the Monte Carlo estimation of both algorithms."""

    naive_HV = []
    nsga2_HV = []
    naive_SE = []
    nsga2_SE = []
    for naive_points, nsga2_points in zip(naive_history, nsga2_history):
        hv, se = hypervolume_mc(naive_points, REF, N_SAMPLES)
        naive_HV.append(hv)
        naive_SE.append(se)

        hv, se = hypervolume_mc(nsga2_points, REF, N_SAMPLES)
        nsga2_HV.append(hv)
        nsga2_SE.append(se)

    plt.plot(naive_HV, label="naive EA (Step 2)")
    plt.plot(nsga2_HV, label="NSGA-II")
    plt.axhline(MC_SOLUTION_HV.round(2), color="red", linestyle="--", label=f"HV of the solution (true front's HV) : ({MC_SOLUTION_HV.round(2)})")

    plt.xlabel("generation")
    plt.ylabel("Hypervolume (HV)")
    plt.title(f"Hypervolume per generation, (Monte Carlo estimation) (POP_SIZE = {POP_SIZE})")
    plt.legend()
    plt.show()


def plot_hv_2d(naive_history, nsga2_history):
    """Plot, for each generation, the exact hypervolume of both algorithms."""

    naive_HV = []
    nsga2_HV = []

    for naive_points, nsga2_points in zip(naive_history, nsga2_history):
        naive_HV.append(hypervolume_2d(naive_points, REF))
        nsga2_HV.append(hypervolume_2d(nsga2_points, REF))

    plt.plot(naive_HV, label="naive EA (Step 2)")
    plt.plot(nsga2_HV, label="NSGA-II")
    plt.axhline(SOLUTION_HV, color="red", linestyle="--", label=f"HV of the solution (true front's HV) : ({SOLUTION_HV:.2f})")

    plt.xlabel("generation")
    plt.ylabel("Hypervolume (HV)")
    plt.title(f" Exact hypervolume per generation (POP_SIZE = {POP_SIZE})")
    plt.legend()
    plt.show()


def plot_spread(naive_history, nsga2_history):
    """Plot, for each generation, the spread of both algorithms."""

    naive_spread = []
    nsga2_spread = []

    for naive_points, nsga2_points in zip(naive_history, nsga2_history):
        naive_spread.append(spread(naive_points))
        nsga2_spread.append(spread(nsga2_points))


    plt.plot(naive_spread, label="naive EA (Step 2)")
    plt.plot(nsga2_spread, label="NSGA-II")
    plt.axhline(SOLUTION_SPREAD, color="red", linestyle="--", label=f"spread of the solution (true front's spread) : ({SOLUTION_SPREAD:.2f})")

    plt.xlabel("generation")
    plt.ylabel("Spread")
    plt.title(f"Spread per generation (POP_SIZE = {POP_SIZE})")
    plt.legend()
    plt.show()

### TABLES FOR THE LAST GENERATION

NAIVE_LAST_GENERATION = NAIVE_HISTORY[-1]
NSGA2_LAST_GENERATION = NSGA2_HISTORY[-1]
print()
print()
print("1 - Comparaisons for the NAIVE / NSGA2 solution")
print("============================")
print(f"NAIVE. number of distinct non-dominated points : {len(nondominated_unique(NAIVE_LAST_GENERATION))}")
print(f"NSGA2. number of distinct non-dominated points : {len(nondominated_unique(NSGA2_LAST_GENERATION))}")
print("----------------------------")
print(f"NAIVE. Exact HV : {hypervolume_2d(NAIVE_LAST_GENERATION, REF):.2f}")
print(f"NSGA2. Exact HV : {hypervolume_2d(NSGA2_LAST_GENERATION, REF):.2f}")
print("----------------------------")
print(f"NAIVE. Monte Carlo HV : {hypervolume_mc(NAIVE_LAST_GENERATION, REF, N_SAMPLES)[0]:.2f},  Standard error (SE) : {hypervolume_mc(NAIVE_LAST_GENERATION, REF, N_SAMPLES)[1]:.2f}")
print(f"NSGA2. Monte Carlo HV : {hypervolume_mc(NSGA2_LAST_GENERATION, REF, N_SAMPLES)[0]:.2f},  Standard error (SE) : {hypervolume_mc(NSGA2_LAST_GENERATION, REF, N_SAMPLES)[1]:.2f}")
print("----------------------------")
print(f"NAIVE. spread : {spread(NAIVE_LAST_GENERATION):.2f}")
print(f"NSGA2  spread : {spread(NSGA2_LAST_GENERATION):.2f}")
print()
print()
print("Coverage and contributions of the NAIVE / NSGA2 algorithms")
print("============================")
print(f"C(NAIVE, NSGA2) = {coverage(NAIVE_LAST_GENERATION, NSGA2_LAST_GENERATION):.2f}")
print(f"C(NSGA2, NAIVE) = {coverage(NSGA2_LAST_GENERATION, NAIVE_LAST_GENERATION):.2f}")
print("----------------------------")
print(f"NAIVE contribution : {contribution(NAIVE_LAST_GENERATION, union_fronts([NAIVE_LAST_GENERATION, NSGA2_LAST_GENERATION])):.2f}")
print(f"NSGA2 contribution : {contribution(NSGA2_LAST_GENERATION, union_fronts([NAIVE_LAST_GENERATION, NSGA2_LAST_GENERATION])):.2f}")

