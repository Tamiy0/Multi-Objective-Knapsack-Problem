import numpy as np

import nsga2 as ns


def nondominated_unique(points):
    """Return the distinct non-dominated rows of points (2-D array or list of tuples, minimisation),
    rounded to 10 decimals.
    The rows come back sorted by f1 ascending (so f2 descending), because np.unique(axis=0) sorts the rows
    and the mask keeps that order. hypervolume_2d relies on this order.
    """
    points = np.asarray(points)
    rounded_points = np.unique(points.round(10), axis=0)
    return rounded_points[ns.pareto_front(rounded_points)]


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


def hypervolume_mc(points, ref, n_samples, rng):
    """Compute the HV the approximate HV of points (k objectives, minimisation)for the reference point ref,
    using a Monte Carlo estimation 
    """
    points = np.asarray(points)
    ref = np.asarray(ref)

    is_ref_dominated_mask = np.all( points <= ref, axis=1) & np.any( points < ref , axis=1)
    points = nondominated_unique(points[is_ref_dominated_mask])

    l = np.min(points, axis= 0)
    box_volume = np.prod(ref-l)

    b = np.zeros(n_samples, dtype=bool)
    samples = rng.uniform(l, ref, size=(n_samples, len(ref)))
    for point in points:
        a = np.all(point <= samples, axis=1)
        b |= a
    is_dominated_count = np.count_nonzero(b)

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
    X_star must be the output of union_fronts (distinct, non-dominated, rounded to 10 decimals).
    """
    X = nondominated_unique(X)
    union = np.concatenate((X, X_star), axis=0)
    inter_count = len(union) - len(np.unique(union, axis=0))
    return inter_count / len(X_star)