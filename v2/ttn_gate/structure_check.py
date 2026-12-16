"""
Why the natural-order cut saturates: structure of the Schmidt spectrum.

At the prefix cut k the amplitude matrix factors EXACTLY as
    M[p, s] = a_p * b_p(s),   a_p = sqrt(mass of depth-k node p),
    b_p = unit-norm amplitude vector of the independent sub-cascade below node p.
Rows b_p are i.i.d.; their mean overlap is rho^(K-k) with rho = 2 (E sqrt W)^2 < 1
(W = split fraction). Model ("node-mass model"): replace the Gram matrix of the b_p
by its mean,  B B^T ~ (1 - rho^n) I + rho^n 1 1^T,  which gives
    M M^T ~ (1 - rho^n) diag(mu) + rho^n a a^T      (mu_p = node masses, a = sqrt(mu)).
This script tests that model against the measured spectrum.
"""
import json, sys, numpy as np
import bipartitions as bp

def rho_analytic(law, x):
    if law == "binomial":
        return 2 * ((np.sqrt(x) + np.sqrt(1 - x)) / 2) ** 2
    z, w = np.polynomial.hermite_e.hermegauss(200)          # Z ~ N(0, 2*lambda^2): log-ratio of two lognormals
    W = 1 / (1 + np.exp(np.sqrt(2 * x) * z))
    return 2 * (np.sum(w * np.sqrt(W)) / np.sum(w)) ** 2

def D1(law, x):
    """Information dimension = E[binary entropy of the split], in bits."""
    h = lambda W: -(W * np.log2(W) + (1 - W) * np.log2(1 - W))
    if law == "binomial":
        return float(h(x))
    z, w = np.polynomial.hermite_e.hermegauss(200)
    W = 1 / (1 + np.exp(np.sqrt(2 * x) * z))
    return float(np.sum(w * h(W)) / np.sum(w))

if __name__ == "__main__":
    K = int(sys.argv[1]); R = int(sys.argv[2]); k = K // 2; n = K - k
    cells = [("lognormal", 0.01), ("lognormal", 0.1), ("lognormal", 0.3), ("lognormal", 0.5),
             ("binomial", 0.45), ("binomial", 0.35), ("binomial", 0.2)]
    out = {}
    print(f"K={K}, centre cut k={k}.  measured vs node-mass model, mean over {R} realizations")
    print(f"{'cell':16} {'rho^n th':>8} {'meas':>7} | {'top eig':>7} {'model':>7} | {'S meas':>6} {'model':>6} | "
          f"{'chi@1e-2':>8} {'model':>7} | {'chi@1e-3':>8} {'model':>7} | {'log-corr tail':>13}")
    for law, x in cells:
        rn = rho_analytic(law, x) ** n
        acc = []
        for r in range(R):
            m = bp.cas.make_cascade(K, law, x, bp.cas.seed_for(K, law, x, r))
            M = np.sqrt(m).reshape(2 ** k, 2 ** n)
            mu = m.reshape(2 ** k, 2 ** n).sum(1); a = np.sqrt(mu)
            B = M / a[:, None]
            G = B @ B.T
            off = G[~np.eye(2 ** k, dtype=bool)]
            s = np.linalg.svd(M, compute_uv=False)
            model = np.linalg.eigvalsh((1 - rn) * np.diag(mu) + rn * np.outer(a, a))[::-1]
            sm = np.sqrt(np.clip(model, 0, None))
            lc = np.corrcoef(np.log(s[1:] ** 2), np.log(model[1:]))[0, 1]
            acc.append([off.mean(), s[0] ** 2, model[0], bp.entropy(s), bp.entropy(sm),
                        bp.chi(s, 1e-2), bp.chi(sm, 1e-2), bp.chi(s, 1e-3), bp.chi(sm, 1e-3), lc])
        A = np.array(acc).mean(0)
        print(f"{law+' '+str(x):16} {rn:8.4f} {A[0]:7.4f} | {A[1]:7.4f} {A[2]:7.4f} | {A[3]:6.3f} {A[4]:6.3f} | "
              f"{A[5]:8.1f} {A[6]:7.1f} | {A[7]:8.1f} {A[8]:7.1f} | {A[9]:13.3f}")
        out[f"{law}|{x}"] = dict(zip(["rho_n_theory","rho_n_measured","top_meas","top_model","S_meas","S_model",
                                      "chi1e-2_meas","chi1e-2_model","chi1e-3_meas","chi1e-3_model","logcorr_tail"],
                                     [float(rn)] + [float(v) for v in A]))
    json.dump(out, open(f"results_E3_structure_K{K}.json", "w"), indent=1)
