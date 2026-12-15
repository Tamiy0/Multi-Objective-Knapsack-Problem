import numpy as np

import problems as pb


### 1 - FUNCTIONS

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


# Written by Claude (decision D13): same ranks as fitness, faster.
def fitness_fast(objective_vectors):
    """Return the Pareto rank of each point (1 = best), same output as fitness.

    fitness calls pareto_front once per front, and pareto_front loops over the points:
    with 48 fronts of 1000 points, that is 48 000 Python iterations. Here the dominance
    relation is computed ONCE, as an (n, n) boolean matrix, then the fronts are peeled off
    with counts (Deb's "fast non-dominated sort"):
    - dominates[a, b] = True if point a dominates point b;
    - n_dominators[b] = number of points that dominate b;
    - front 1 = the points with n_dominators == 0; remove them, which lowers the count of
      every point they dominate; the points that reach 0 form front 2; and so on.
    A point reaches 0 exactly when no remaining point dominates it, i.e. when pareto_front
    of the remaining points would mark it: so the ranks are identical to fitness.
    """
    P = np.asarray(objective_vectors)
    n, n_obj = P.shape

    # Built objective by objective with (n, n) arrays (not one (n, n, n_obj) array: less memory).
    # P[:, j][:, None] has shape (n, 1) (row a), P[:, j][None, :] has shape (1, n) (column b):
    # broadcasting compares every pair (a, b).
    all_le = np.ones((n, n), dtype=bool)        # all_le[a, b]: a <= b in every objective
    any_lt = np.zeros((n, n), dtype=bool)       # any_lt[a, b]: a < b in at least one objective
    for j in range(n_obj):
        col = P[:, j]
        all_le &= col[:, None] <= col[None, :]
        any_lt |= col[:, None] < col[None, :]
    dominates = all_le & any_lt                 # dominates[a, b]: a dominates b

    n_dominators = dominates.sum(axis=0)        # sum over the rows a → one count per column b
    ranks = np.zeros(n, dtype=int)
    remaining = np.ones(n, dtype=bool)
    r = 0
    while np.any(remaining):
        r += 1
        front = remaining & (n_dominators == 0)
        ranks[front] = r
        remaining &= ~front
        # remove the front: every point dominated by a front member loses one dominator per such member
        n_dominators -= dominates[front].sum(axis=0)
    return ranks


def survivor_selection(objective_vectors, ranks, crowding, pop_size):
    """Return the index of the N survivors (N = pop_size) among the 2N objective_vectors given, first chossing the ranks and then the crowding distance for the last front"""
    count_cut = 0
    cutting_front = 1
    for r in range(1, ranks.max() + 1):
        count = np.count_nonzero(ranks == r)
        if count_cut + count <= pop_size:
            count_cut += count
        else :
            cutting_front = r
            break
    order_rank = np.flatnonzero(ranks < cutting_front)

    front_idx = np.flatnonzero((ranks == cutting_front))
    order_front = np.argsort(crowding[front_idx])
    order_front_idx = front_idx[order_front]

    survivors_idx = np.concatenate((order_rank, order_front_idx[::-1][:(pop_size - count_cut)]))
    return survivors_idx


def parents_selection(pop, ranks, crowding, k, rng):
    """k tournament selection on Pareto ranks (lower rank wins, best crowding dist if same rank), all tournaments at once."""
    n = len(pop)
    potential_parents_idx = rng.choice(n, size=(n, k))
    key = ranks + 0.5 / (1 + crowding) # the key include a calcul so same ranks count the crowding distance. The minimum between two same rank is the best crowdong distance
    parents_idx = potential_parents_idx[np.arange(n), np.argmin(key[potential_parents_idx], axis=1)]
    return pop[parents_idx]


def recombination(parents, recombination_rate, rng):
    """One-point crossover on a whole population of parents, all couples at once.

    parents: 2-D array, one parent per row, shape (n, n_items). n must be even (else the last parent is dropped).
    Couples: row i of the first half with row i of the second half.
    Each couple crosses with probability RECOMBINATION_RATE (cut drawn in 1..n_items-1),
    otherwise its two children are copies of the parents (cut = 0).
    Return the children, shape (n, n_items): first the children 1 of every couple, then the children 2.
    """
    n_items = parents.shape[1]
    p = len(parents)//2
    mothers = parents[:p]
    fathers = parents[p:2*p]
 
    is_crosses_mask = rng.random(p) < recombination_rate

    cut_values = rng.integers(1, n_items, size = p)[:, None]
    cut_values[~is_crosses_mask] = 0
    cuts = np.arange(n_items) < cut_values


    children1 = np.where(cuts, fathers, mothers)
    children2 = np.where(cuts, mothers, fathers)

    return np.concatenate((children1, children2))


def mutation(pop, ind_prob, bit_prob, rng):
    """Bit-flip mutation, in place (DEAP convention).
    Each row is mutated with probability ind_prob; in a mutated row, each bit flips with probability bit_prob."""
    is_mutant_mask = rng.random(len(pop)) < ind_prob
    is_bit_fliped_mask = rng.random((np.count_nonzero(is_mutant_mask), pop.shape[1])) < bit_prob
    pop[is_mutant_mask] ^= is_bit_fliped_mask


### 2 - NGSA2 RUN

def run_nsga2(problem, settings, rng):
    """Run NSGA-II once on problem, for settings["n_generations"] generations.

    settings: dict (see ARTICLE_SETTINGS). rng: numpy Generator (all random draws come from it).
    Return (population, objective_vectors, rank1_history, front1_sizes):
    - population, objective_vectors: the final population and its raw objective vectors (minimisation);
    - rank1_history: one array per generation (index 0 = initial population),
      the raw objective vectors of the rank-1 individuals of that generation;
    - front1_sizes: index t = number of rank-1 individuals in R_t (children + parents, 2N) at generation t;
      index 0 is np.nan (no R_0).
    """

    population = rng.integers(0, 2, size=(settings["pop_size"], problem["n_item"]))
    objective_vectors = pb.evaluate_pop(population, problem, settings["constraint_handling"])
    ranks = fitness_fast(objective_vectors)          # Claude (D13): was fitness, same ranks
    crowding = crowding_all(objective_vectors, ranks)

    rank1_history = [objective_vectors[ranks == 1]]
    front1_sizes = [np.nan]

    for _ in range(settings["n_generations"]):
        children = recombination(parents_selection(population, ranks, crowding, settings["tournament_size"], rng), settings["crossover_rate"], rng)
        mutation(children, settings["mutation_ind_prob"], settings["mutation_bit_prob"], rng)

        all_population = np.concatenate((children, population))
        all_objective_vectors = np.concatenate((pb.evaluate_pop(children, problem, settings["constraint_handling"]), objective_vectors))
        all_ranks = fitness_fast(all_objective_vectors)          # Claude (D13): was fitness, same ranks
        all_crowding = crowding_all(all_objective_vectors, all_ranks)

        survivors_idx = survivor_selection(all_objective_vectors, all_ranks, all_crowding, settings["pop_size"])
        objective_vectors = all_objective_vectors[survivors_idx]
        ranks = all_ranks[survivors_idx]
        crowding = all_crowding[survivors_idx]
        population = all_population[survivors_idx]

        rank1_history.append(objective_vectors[ranks == 1])
        front1_sizes.append(np.count_nonzero(all_ranks == 1))

    return population, objective_vectors, rank1_history, front1_sizes