"""Extra plots for Step 3, on top of the two plots of step3.py.

1. Duplicates: rank-1 individuals vs distinct rank-1 points, per generation.
2. Size of front 1 of R_t per generation, compared to POP_SIZE.
3. Count curves over several seeds (same initial population for both algorithms).
4. The NSGA-II survivor selection on the course example (8 points, N = 4).

Standalone file: the problem and the EA functions are copied from step3.py (same instance, seed 42).
Run it from the Step3-nsga2 folder: python plots.py
"""
import matplotlib.pyplot as plt
import numpy as np

SEED = 42
rng = np.random.default_rng(SEED)
N_SEEDS = 5


# 0 - PROBLEM AND EA (copied from step3.py)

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

# EA parameters
N_ITEMS = len(VALUES)
POP_SIZE = 50
RECOMBINATION_RATE = 0.7
MUTATION_RATE = 1 / N_ITEMS
MAX_GENERATION = 50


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


def survivor_selection(objective_vectors, ranks, crowding, n_survivors=POP_SIZE):
    """Return the index of the n_survivors survivors among the objective_vectors given,
    first choosing the ranks and then the crowding distance for the last front.
    (Only change from step3.py: n_survivors is an argument instead of always POP_SIZE, for the example of plot 4.)"""
    count_cut = 0
    cutting_front = 1
    for r in range(1, ranks.max() + 1):
        count = np.count_nonzero(ranks == r)
        if count_cut + count <= n_survivors:
            count_cut += count
        else :
            cutting_front = r
            break
    order_rank = np.flatnonzero(ranks < cutting_front)

    front_idx = np.flatnonzero((ranks == cutting_front))
    order_front = np.argsort(crowding[front_idx])
    order_front_idx = front_idx[order_front]

    survivors_idx = np.concatenate((order_rank, order_front_idx[::-1][:(n_survivors - count_cut)]))
    return survivors_idx


def parents_selection(pop, ranks, crowding):
    """Binary tournament selection on Pareto ranks (lower rank wins, best crowding dist if same rank), all tournaments at once."""
    n = len(pop)
    potential_parents_idx = rng.choice(n, size=(n, 2))
    key = ranks + 0.5 / (1 + crowding)
    parents_idx = potential_parents_idx[np.arange(n), np.argmin(key[potential_parents_idx], axis=1)]
    return pop[parents_idx]


def recombination(parents):
    """One-point crossover on a whole population of parents, all couples at once (first half x second half)."""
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


def naive_parents_selection(pop, ranks):
    """Binary tournament selection on Pareto ranks (lower rank wins), all tournaments at once."""
    n = len(pop)
    potential_parents_idx = rng.choice(n, size=(n, 2))
    parents_idx = potential_parents_idx[np.arange(n), np.argmin(ranks[potential_parents_idx], axis=1)]
    return pop[parents_idx]


def run_naive_ea():
    """Run the naive EA (Step 2) once. Return the rank-1 objective vectors of each generation."""
    population = initialise_pop()
    objective_vectors = evaluate_pop(population)
    ranks = fitness(objective_vectors)

    best_points_history = [objective_vectors[ranks == 1]]
    for _ in range(MAX_GENERATION):
        population = recombination(naive_parents_selection(population, ranks))
        mutation(population)

        objective_vectors = evaluate_pop(population)
        ranks = fitness(objective_vectors)

        best_points_history.append(objective_vectors[ranks == 1])

    return best_points_history


def run_nsga2():
    """Run NSGA-II once.

    Return (best_points_history, front1_sizes):
    - best_points_history: the rank-1 objective vectors of each generation (index 0 = initial population), as in step3.py;
    - front1_sizes: the size of front 1 of R_t at each generation (new, for plot 2).
    """
    population = initialise_pop()
    objective_vectors = evaluate_pop(population)
    ranks = fitness(objective_vectors)
    crowding = crowding_all(objective_vectors, ranks)

    best_points_history = [objective_vectors[ranks == 1]]
    front1_sizes = []

    for _ in range(MAX_GENERATION):
        children = recombination(parents_selection(population, ranks, crowding))
        mutation(children)

        all_population = np.concatenate((children, population))
        all_objective_vectors = np.concatenate((evaluate_pop(children), objective_vectors))
        all_ranks = fitness(all_objective_vectors)
        all_crowding = crowding_all(all_objective_vectors, all_ranks)
        front1_sizes.append(np.count_nonzero(all_ranks == 1))

        survivors_idx = survivor_selection(all_objective_vectors, all_ranks, all_crowding)
        objective_vectors = all_objective_vectors[survivors_idx]
        ranks = all_ranks[survivors_idx]
        crowding = all_crowding[survivors_idx]
        population = all_population[survivors_idx]

        best_points_history.append(objective_vectors[ranks == 1])

    return best_points_history, front1_sizes


# Brute force on all 2**10 bit strings: the true front
RESULTS = evaluate_pop(ALL_POP)
PARETO_FRONT_POINTS = RESULTS[pareto_front(RESULTS)]
FRONT_SIZE = len(np.unique(np.round(PARETO_FRONT_POINTS, 6), axis=0))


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


def reset_rng(seed):
    """Restart the random generator used by all the functions above.

    `global rng` means: assign the variable rng of the whole file, not a new local variable of this function.
    Resetting it with the same seed before two runs gives both runs the same initial population.
    """
    global rng
    rng = np.random.default_rng(seed)


# 1 - DUPLICATES

def plot_duplicates(naive_history, nsga2_history):
    """For each generation: number of rank-1 individuals (solid) and of distinct rank-1 points (dashed)."""
    for history, name, color in [(naive_history, "naive EA", "tab:blue"), (nsga2_history, "NSGA-II", "tab:orange")]:
        n_individuals = [len(points) for points in history]
        n_distinct = [len(np.unique(np.round(points, 6), axis=0)) for points in history]
        plt.plot(n_individuals, color=color, label=f"{name}: rank-1 individuals")
        plt.plot(n_distinct, color=color, linestyle="--", label=f"{name}: distinct rank-1 points")

    plt.axhline(FRONT_SIZE, color="red", linestyle=":", label=f"true front size ({FRONT_SIZE})")
    plt.axhline(POP_SIZE, color="black", linestyle=":", label=f"POP_SIZE ({POP_SIZE})")

    plt.xlabel("generation")
    plt.ylabel("number of rank-1 individuals / points")
    plt.title("Duplicates among the rank-1 individuals")
    plt.legend()
    plt.show()


# 2 - SIZE OF FRONT 1 OF R_t

def plot_front1_sizes(front1_sizes):
    """Size of front 1 of R_t per generation. Above POP_SIZE, the crowding distance decides who survives inside F1."""
    generations = np.arange(1, len(front1_sizes) + 1)
    plt.plot(generations, front1_sizes, color="tab:orange", label="|F1 of R_t|")
    plt.axhline(POP_SIZE, color="black", linestyle=":", label=f"POP_SIZE ({POP_SIZE})")
    plt.axhline(2 * POP_SIZE, color="grey", linestyle=":", label=f"size of R_t ({2 * POP_SIZE})")

    plt.xlabel("generation")
    plt.ylabel("number of individuals in front 1 of R_t")
    plt.title("NSGA-II: size of the first front of R_t = parents + children")
    plt.legend()
    plt.show()


# 3 - SEVERAL SEEDS

def plot_seeds():
    """Count curves of both algorithms for N_SEEDS seeds. For each seed, both start from the same initial population."""
    for seed in range(N_SEEDS):
        reset_rng(seed)
        naive_count = pareto_front_count(run_naive_ea())
        reset_rng(seed)
        nsga2_history, _ = run_nsga2()
        nsga2_count = pareto_front_count(nsga2_history)

        # Label only the first seed, otherwise the legend has N_SEEDS copies of each line
        plt.plot(naive_count, color="tab:blue", alpha=0.5, label="naive EA" if seed == 0 else None)
        plt.plot(nsga2_count, color="tab:orange", alpha=0.5, label="NSGA-II" if seed == 0 else None)

    plt.axhline(FRONT_SIZE, color="red", linestyle="--", label=f"true front size ({FRONT_SIZE})")

    plt.xlabel("generation")
    plt.ylabel("number of true-front points")
    plt.title(f"True-front points found per generation, {N_SEEDS} seeds")
    plt.legend()
    plt.show()


# 4 - SURVIVOR SELECTION ON THE COURSE EXAMPLE

def plot_selection_example():
    """The 8 points A..I of the course (minimisation), N = 4: points coloured by front,
    survivors circled, crowding distance written next to the points of the cut front."""
    names = ["A", "B", "C", "D", "E", "G", "H", "I"]
    points = np.array([(1, 1), (2, 10), (3, 6), (4, 5), (8, 3), (10, 2), (5, 7), (9, 9)], dtype=float)
    n_survivors = 4

    ranks = fitness(points)
    crowding = crowding_all(points, ranks)
    survivors_idx = survivor_selection(points, ranks, crowding, n_survivors)

    # Cut front = the first front with at least one point that does not survive
    is_survivor = np.zeros(len(points), dtype=bool)
    is_survivor[survivors_idx] = True
    cut_front = ranks[~is_survivor].min()

    fig, ax = plt.subplots(figsize=(7, 7))
    for r in range(1, ranks.max() + 1):
        front = points[ranks == r]
        ax.scatter(front[:, 0], front[:, 1], s=60, label=f"front {r}")
    ax.scatter(points[survivors_idx, 0], points[survivors_idx, 1], s=400, facecolors="none",
               edgecolors="black", linewidths=1.5, label=f"survivors (N = {n_survivors})")

    for i, name in enumerate(names):
        text = name
        if ranks[i] == cut_front:
            d = "∞" if np.isinf(crowding[i]) else f"{crowding[i]:.3f}"
            text = f"{name}  d = {d}"
        ax.annotate(text, (points[i, 0], points[i, 1]), xytext=(10, 8), textcoords="offset points")

    ax.margins(0.15)   # empty space around the points, so the labels on the edges are not cut
    ax.set_xlabel("$f_1$ (minimise)")
    ax.set_ylabel("$f_2$ (minimise)")
    ax.set_title(f"NSGA-II survivor selection: R_t = 8 points, N = {n_survivors}, cut front = F{cut_front}")
    ax.legend()
    plt.show()


# 5 - RUN

# Both algorithms start from the same initial population (same seed before each run)
reset_rng(SEED)
NAIVE_HISTORY = run_naive_ea()
reset_rng(SEED)
NSGA2_HISTORY, FRONT1_SIZES = run_nsga2()

plot_duplicates(NAIVE_HISTORY, NSGA2_HISTORY)
plot_front1_sizes(FRONT1_SIZES)
plot_seeds()
plot_selection_example()
