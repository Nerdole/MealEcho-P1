"""Modele de hasard en temps discret (Addendum 37) : regression logistique par Newton (IRLS)."""
import numpy as np
def design(t, z, bins_start=5, width=4, merge_upto=2):
    b = np.maximum((t.astype(np.int64) - bins_start) // width - merge_upto, 0); nb = int(b.max()) + 1   # classes 0,1 (sans evenement) fusionnees dans la classe 2
    cols = [np.ones(len(t)), z.astype(np.float64)]
    for k in range(1, nb): cols.append((b == k).astype(np.float64))
    return np.column_stack(cols)   # [intercept, z, bins 1..]
def fit_logit(X, y, w=None, beta=None, iters=100, tol=1e-8):
    n, p = X.shape; w = np.ones(n) if w is None else w
    def ll(b):
        eta = np.clip(X @ b, -35, 35); return np.sum(w * (y * eta - np.log1p(np.exp(eta))))
    if beta is None:
        beta = np.zeros(p); beta[0] = np.log((np.sum(w * y) + 0.5) / (np.sum(w * (1 - y)) + 0.5))
    else: beta = beta.copy()
    cur = ll(beta)
    for it in range(iters):
        pr = 1 / (1 + np.exp(-np.clip(X @ beta, -35, 35))); W = w * pr * (1 - pr); g = X.T @ (w * (y - pr)); H = X.T @ (X * W[:, None]) + 1e-10 * np.eye(p)
        step = np.linalg.solve(H, g); a = 1.0
        while a > 1e-6:
            nb = beta + a * step; v = ll(nb)
            if v >= cur: break
            a /= 2
        beta, dv = nb, v - cur; cur = v
        if abs(dv) < tol and np.max(np.abs(a * step)) < 1e-6: break
    pr = 1 / (1 + np.exp(-np.clip(X @ beta, -35, 35))); W = w * pr * (1 - pr); H = X.T @ (X * W[:, None]) + 1e-10 * np.eye(p)
    return beta, np.linalg.inv(H), it + 1
def auc(score, y):
    """AUC (score eleve => evenement) par rangs."""
    from scipy.stats import rankdata
    r = rankdata(score); n1 = int(y.sum()); n0 = len(y) - n1
    return (r[y.astype(bool)].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
