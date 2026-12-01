import numpy as np

def topsis(matrix, weights, benefit):
    """
    Classical vector-normalised TOPSIS.
    matrix: alternatives x criteria; all values are non-negative scores.
    benefit: True for criteria where higher is better.
    Returns closeness coefficients in [0, 1].
    """
    x = np.asarray(matrix, dtype=float)
    w = np.asarray(weights, dtype=float)
    benefit = np.asarray(benefit, dtype=bool)
    if x.ndim != 2 or x.shape[1] != len(w) or len(w) != len(benefit):
        raise ValueError("Invalid TOPSIS dimensions")
    if np.any(w < 0) or w.sum() <= 0:
        raise ValueError("Weights must be non-negative and non-zero")
    denom = np.sqrt((x ** 2).sum(axis=0))
    norm = np.divide(x, denom, out=np.zeros_like(x), where=denom != 0)
    weighted = norm * (w / w.sum())
    ideal_best = np.where(benefit, weighted.max(axis=0), weighted.min(axis=0))
    ideal_worst = np.where(benefit, weighted.min(axis=0), weighted.max(axis=0))
    d_best = np.sqrt(((weighted - ideal_best) ** 2).sum(axis=1))
    d_worst = np.sqrt(((weighted - ideal_worst) ** 2).sum(axis=1))
    denom_c = d_best + d_worst
    return np.divide(d_worst, denom_c, out=np.zeros_like(d_worst), where=denom_c != 0)
