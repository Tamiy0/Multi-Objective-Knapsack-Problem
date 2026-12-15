import numpy as np


def make_multi_knapsack(n_items, n_knapsacks, seed):
    rng = np.random.default_rng(seed)

    problem = {}
    problem["name"] = f"multi-{n_knapsacks}"
    problem["kind"] = "multi"
    problem["n_objectives"] = n_knapsacks
    problem["n_item"] = n_items

    profits = rng.uniform(0.1, 100, size=(n_knapsacks, n_items)).round(2)
    constraints = rng.uniform(0.1, 5, size=(n_knapsacks, n_items)).round(2)
    capacities = constraints.sum(axis=1)/2

    problem["profits"] = profits
    problem["constraints"] = constraints
    problem["capacities"] = capacities

    problem["best"] = -profits.sum(axis = 1)
    problem["worst"] = np.zeros(n_knapsacks)

    return problem


def make_balanced_knapsack(n_items, n_objectives, seed):
    rng = np.random.default_rng(seed)

    problem = {}
    problem["name"] = f"balanced-{n_objectives}"
    problem["kind"] = "balanced"
    problem["n_objectives"] = n_objectives
    problem["n_item"] = n_items

    values = rng.uniform(0.1, 100, size=(n_items)).round(2)
    weights = rng.uniform(0.1, 5, size=(n_items)).round(2)
    volumes = rng.uniform(0.1, 10, size=(n_items)).round(2)
    w_capacity = weights.sum()/2
    v_capacity = volumes.sum()/2

    problem["values"] = values
    problem["weights"] = weights
    problem["volumes"] = volumes
    problem["constraints"] = np.stack((weights, volumes))         # (2, D): row 0 = weights, row 1 = volumes
    problem["capacities"] = np.array([w_capacity, v_capacity])    

    best = [-values.sum(), 0, 0]                  
    worst = [0, w_capacity, v_capacity]           
    if n_objectives == 5:
        best += [0, 0]                            
        worst += [2 * (n_items - 1) * w_capacity, 2 * (n_items - 1) * v_capacity]   
    problem["best"] = np.array(best)
    problem["worst"] = np.array(worst)

    return problem

def decode(pop, problem):
    """Return a feasible copy of pop (pop itself is not changed).
    Each infeasible row is decoded left to right: a selected item is kept only if it
    still fits in every constraint. All infeasible rows are processed together, item by item.
    """
    phenotype = pop.copy()
    W, c = problem["constraints"], problem["capacities"]       
    feasibles = np.all(pop @ W.T <= c, axis=1)                  

    rows = np.flatnonzero(~feasibles)                           
    sub = phenotype[rows]                                       
    loads = np.zeros((len(rows), len(c)))                       

    for j in range(pop.shape[1]):                               
        bit = sub[:, j] == 1                                    
        fits = np.all(loads + W[:, j] <= c, axis=1)             
        take = bit & fits
        loads[take] += W[:, j]                                  
        sub[bit & ~fits, j] = 0                                 

    phenotype[rows] = sub                                       
    return phenotype


def balance(z):
    """"""
    D = np.shape(z)[1]
    sorted_z = np.sort(z, axis=1)
    coefs = 2 * np.arange(1, D + 1) - D - 1
    balances = 2 * sorted_z @ coefs
    return balances


def objectives(bits, problem):
    """"""
    if problem["kind"] == "multi":
        return - bits @ problem["profits"].T
    
    values = problem["values"]
    weights = problem["weights"]
    volumes = problem["volumes"]
    coefs = np.stack((-values, weights, volumes))
    result = bits @ coefs.T
    if problem["n_objectives"] == 5:
        return np.column_stack((result, balance(bits * weights), balance(bits * volumes)))
    return result

def evaluate_pop(pop, problem, constraint_handling="decoder"):
    """"""
    if constraint_handling == "decoder":
        return objectives(decode(pop, problem), problem)
    elif constraint_handling == "penalty":
        W, c = problem["constraints"], problem["capacities"]       
        feasibles = np.all(pop @ W.T <= c + 1e-9, axis=1)           # +1e-9 for decimals addition in python : (0.1 + 0.2 == 0.3) = False
        points = objectives(pop, problem) 
        points[~feasibles] = problem["worst"]
        return points

def normalise(points, problem):
    """"""
    best = problem["best"]
    worst = problem["worst"]
    return (points - best) / (worst - best)