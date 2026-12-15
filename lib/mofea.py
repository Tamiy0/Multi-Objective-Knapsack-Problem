#%% 
import numpy as np

import problems as pb
import nsga2 as ns

def contiguous_groups(n_items, group_size):
    """Split the items 0 … n_items-1 into consecutive blocks of group_size items"""
    items = np.arange(n_items)
    groups = []
    for start in range(0, n_items, group_size):            
        groups.append(items[start:start + group_size])      
    return groups

def insert(context, group, sub_bits):
    """Complete each individual of a sub-pop with the context."""
    full = np.tile(context, (len(sub_bits), 1))   
    full[:, group] = sub_bits                     
    return full

def run_sub_nsga2(sub_pop, sub_objectives, context, group, problem, settings, rng):
    """"""
    pop = sub_pop
    objective_vectors = sub_objectives
    ranks = ns.fitness_fast(objective_vectors)          # Claude (D13): was ns.fitness, same ranks
    crowding = ns.crowding_all(objective_vectors, ranks)

    for _ in range(settings["n_generations"]):
        children = ns.recombination(ns.parents_selection(pop, ranks, crowding, settings["tournament_size"], rng), settings["crossover_rate"], rng)
        ns.mutation(children, settings["mutation_ind_prob"], settings["mutation_bit_prob"], rng)

        all_sub_pop = np.concatenate((children, pop))
        all_objective_vectors = np.concatenate((pb.evaluate_pop(insert(context, group, children), problem, settings["constraint_handling"]), objective_vectors))
        all_ranks = ns.fitness_fast(all_objective_vectors)          # Claude (D13): was ns.fitness, same ranks
        all_crowding = ns.crowding_all(all_objective_vectors, all_ranks)

        survivors_idx = ns.survivor_selection(all_objective_vectors, all_ranks, all_crowding, settings["pop_size"])
        objective_vectors = all_objective_vectors[survivors_idx]
        ranks = all_ranks[survivors_idx]
        crowding = all_crowding[survivors_idx]
        pop = all_sub_pop[survivors_idx]

    return pop, objective_vectors, ranks

def select_best(objective_vectors):
    """Index of the best row (NSGA-II criterion). All rows belong to ONE front (rank 1),
    so only the crowding distance decides: the largest one wins (ties: the first row)."""
    crowding = ns.crowding_dist(objective_vectors)       
    return np.argmax(crowding)

def select_worst(objective_vectors):
    """Index of the worst row (NSGA-II criterion): highest rank, then smallest crowding.
    Ranks and crowding are computed on all the rows given."""
    ranks = ns.fitness_fast(objective_vectors)          # Claude (D13): was ns.fitness, same ranks
    crowding = ns.crowding_all(objective_vectors, ranks)
    key = ranks + 0.5 / (1 + crowding)                   
    return np.argmax(key)

def nondominated_solutions(pop, objective_vectors):
    """Keep the non-dominated full solutions, one per distinct objective vector (minimisation).
    Return (pop, objective_vectors) of the kept rows, still aligned, with the raw (unrounded) vectors.
    """
    distincts, distincts_idx = np.unique(objective_vectors.round(10), axis=0, return_index=True)
    pareto_mask = ns.pareto_front(distincts)

    keep_idx = distincts_idx[pareto_mask]           
    nondom_pop = pop[keep_idx]                      
    nondom_vect = objective_vectors[keep_idx]
    return nondom_pop, nondom_vect


def compete(subpops, groups, global_pop, problem, settings, rng):
    """Compete phase: build new full solutions from the sub-pops' work, item by item.

    subpops: list of dicts ("bits", "objectives", "ranks", "context"), after OPTIMISE.
    groups: list of index arrays (groups[j] = items of sub-pop j). global_pop: (g, D) current global set.
    settings: the sub-pop settings (only "constraint_handling" is used). rng: numpy Generator.
    For each item i: X = copy of a random global solution; for each sub-pop j containing i,
    two candidates: best[j], and X with bit i replaced by best[j][i].
    Return (global_pop, global_objectives): the distinct non-dominated candidates (the new global set).
    """
    n_items = problem["n_item"]

    # A. best full solution of each sub-pop: the most extreme of its rank-1 individuals, completed with its context
    best = []
    for j in range(len(subpops)):
        rank1 = subpops[j]["ranks"] == 1                                              # mask (n,)
        rank1_full = insert(subpops[j]["context"], groups[j], subpops[j]["bits"][rank1])   # N''_j, (r, D)
        b = select_best(subpops[j]["objectives"][rank1])                              # objectives already known
        best.append(rank1_full[b])                                                    # one full solution (D,)

    # B. owners[i] = list of the sub-pops whose group contains item i
    owners = [[] for _ in range(n_items)]          # D DIFFERENT empty lists (not [[]] * n_items)
    for j in range(len(groups)):
        for i in groups[j]:
            owners[i].append(j)

    # C. candidates, item by item
    candidates = []
    for i in range(n_items):
        X = global_pop[rng.integers(len(global_pop))].copy()   # copy: X is modified below
        for j in owners[i]:                                    # CC: exactly one j; F: one or two
            candidates.append(best[j])
            X[i] = best[j][i]
            candidates.append(X.copy())                        # copy: X may be modified again (F)

    # D. evaluate all candidates at once, keep the distinct non-dominated ones
    candidates = np.array(candidates)                          # list of (D,) arrays → (n_candidates, D)
    objectives = pb.evaluate_pop(candidates, problem, settings["constraint_handling"])
    return nondominated_solutions(candidates, objectives)


# ---------------------------------------------------------------------------------------------
# Written by Claude (2026-11-25): share, run_mofea (Step 6, Tasks 7-8),
# linear_groups (Step 7, decisions D2-D3), count_evaluations (Step 6 cost formula).
# ---------------------------------------------------------------------------------------------

def share(subpops, groups, global_pop, global_objectives, problem, settings, rng):
    """Share phase (Algorithm 1, lines 18-22), in place: modifies subpops, returns nothing.

    For each sub-pop j: a global solution becomes its new context (drawn WITHOUT replacement;
    if there are fewer global solutions than sub-pops, the draw restarts once all have been used:
    thesis Sec. 3.2). The sub-pop is re-evaluated with that context (thesis), then its worst
    individual (NSGA-II criterion, select_worst) is replaced by the context's bits on group j.
    settings: the sub-pop settings (only "constraint_handling" is used).
    """
    n_sub = len(subpops)
    n_global = len(global_pop)

    # 1. which global solution goes to which sub-pop
    if n_global >= n_sub:
        picks = rng.choice(n_global, size=n_sub, replace=False)     # n_sub different indices
    else:
        # e.g. 3 global solutions, 7 sub-pops: [2 0 1] + [1 2 0] + [0 2 1] → first 7 = [2 0 1 1 2 0 0]
        permutations = []
        n_drawn = 0
        while n_drawn < n_sub:
            permutations.append(rng.permutation(n_global))           # every index once, shuffled
            n_drawn += n_global
        picks = np.concatenate(permutations)[:n_sub]

    # 2. new context, re-evaluation, worst individual replaced by the context
    for j in range(n_sub):
        k = picks[j]
        context = global_pop[k].copy()            # copy: the sub-pop must not share memory with global_pop
        sub = subpops[j]
        sub["context"] = context
        sub["objectives"] = pb.evaluate_pop(insert(context, groups[j], sub["bits"]),
                                            problem, settings["constraint_handling"])
        worst = select_worst(sub["objectives"])
        sub["bits"][worst] = context[groups[j]]                  # the context's own bits on this group
        sub["objectives"][worst] = global_objectives[k]          # insert(context, group, context[group]) = context


def run_mofea(problem, groups, settings, rng):
    """Run MOFEA (Algorithm 1) once. Disjoint groups → CC-NSGA-II, overlapping groups → F-NSGA-II.

    settings: {"n_iterations": T, "sub": sub-pop settings (same keys as ARTICLE_SETTINGS;
              pop_size = n, n_generations = it)}.
              The sub settings' "mutation_bit_prob" is REPLACED, for each group, by 1 / len(group)
              (decision D4: 1 / length of the chromosome being mutated).
    Return (archive_pop, archive_objectives, archive_history, global_sizes):
    - archive_pop, archive_objectives: the final archive N (genotypes, raw objective vectors);
    - archive_history[t]: raw objective vectors of the archive after iteration t + 1;
    - global_sizes[t]: size of the global set after Compete of iteration t + 1.
    """
    sub_settings = settings["sub"]
    n = sub_settings["pop_size"]
    handling = sub_settings["constraint_handling"]
    n_items = problem["n_item"]

    # one settings dict per group (D4): only the per-bit mutation probability differs
    group_settings = [dict(sub_settings, mutation_bit_prob=1 / len(group)) for group in groups]

    # Initialisation: one random full solution X, global set {X}, empty archive,
    # every sub-pop = n random bit strings on its group, evaluated with context X.
    X = rng.integers(0, 2, size=n_items)
    global_pop = X[None, :].copy()                                # shape (1, D)
    global_objectives = pb.evaluate_pop(global_pop, problem, handling)
    subpops = []
    for group in groups:
        bits = rng.integers(0, 2, size=(n, len(group)))
        subpops.append({
            "bits": bits,
            "objectives": pb.evaluate_pop(insert(X, group, bits), problem, handling),
            "ranks": None,                        # computed by run_sub_nsga2
            "context": X.copy(),
        })
    archive_pop = np.zeros((0, n_items), dtype=global_pop.dtype)                # empty archive
    archive_objectives = np.zeros((0, problem["n_objectives"]))

    archive_history = []
    global_sizes = []
    for _ in range(settings["n_iterations"]):
        # 1. OPTIMISE: `it` generations of NSGA-II per sub-pop, with its own context
        for j, group in enumerate(groups):
            sub = subpops[j]
            sub["bits"], sub["objectives"], sub["ranks"] = run_sub_nsga2(
                sub["bits"], sub["objectives"], sub["context"], group, problem, group_settings[j], rng)

        # 2. COMPETE: new global set; archive ← non-dominated(archive ∪ new global set)
        global_pop, global_objectives = compete(subpops, groups, global_pop, problem, sub_settings, rng)
        global_sizes.append(len(global_pop))
        archive_pop, archive_objectives = nondominated_solutions(
            np.concatenate((archive_pop, global_pop)),
            np.concatenate((archive_objectives, global_objectives)))
        archive_history.append(archive_objectives.copy())

        # 3. SHARE: new contexts, re-evaluation, worst individual replaced
        share(subpops, groups, global_pop, global_objectives, problem, sub_settings, rng)

    return archive_pop, archive_objectives, archive_history, global_sizes


def linear_groups(n_items, group_size, overlap):
    """Overlapping linear grouping (thesis Sec. 5.2.1, decision D2): group k starts at k * offset,
    with offset = group_size - overlap, and has group_size consecutive items.
    The last group stops at the last item, so it may be shorter (decision D3: kept short).

    (1000, 100, 20): offset 80 → 0-99, 80-179, …, 880-979, 960-999 (13 groups, the last one has 40 items).
    (1000, 200, 40): offset 160 → 0-199, 160-359, …, 800-999 (6 groups of 200).
    overlap = 0 gives the same groups as contiguous_groups.
    """
    items = np.arange(n_items)
    offset = group_size - overlap
    groups = []
    start = 0
    while True:
        groups.append(items[start:start + group_size])     # slicing stops at the end of items
        if start + group_size >= n_items:                   # this group reached the last item
            break
        start += offset
    return groups


def count_evaluations(groups, settings):
    """Number of objective-function evaluations of run_mofea (formula of the Step 6 README).

    Return (after_compete, total):
    - after_compete[t]: evaluations done when the archive of iteration t + 1 is complete
      (after Compete, before Share), used to plot HV against evaluations;
    - total: evaluations of the whole run (the last Share included).
    Each item of a group gives 2 candidates in Compete (n'' and X with bit i replaced).
    """
    n_sub = len(groups)
    n = settings["sub"]["pop_size"]
    it = settings["sub"]["n_generations"]
    n_candidates = 2 * sum(len(group) for group in groups)

    init = n_sub * n + 1
    optimise = n_sub * n * it          # children only: the starting sub-pops were evaluated before
    share_cost = n_sub * n
    after_compete = []
    done = init
    for t in range(settings["n_iterations"]):
        done += optimise + n_candidates
        after_compete.append(done)
        done += share_cost
    return after_compete, done
