"""The 'jump at zero': bond dimension vs very small intermittency (lognormal, K=16, centre cut)."""
import json, numpy as np
import bipartitions as bp
from structure_check import rho_analytic
K = 16; k = 8; R = 5; out = {}
print(f"Lognormal, K={K}, centre cut (max 256), mean over {R} realizations")
print(f"{'lambda^2':>9} {'bulk weight 1-rho^n':>20} {'exact':>6} {'chi@1e-6':>9} {'chi@1e-3':>9} {'chi@1e-2':>9}")
for x in (0.0, 1e-9, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2):
    acc = []
    for r in range(R):
        m = bp.measure(bp.amplitude(K, "lognormal", x, r), K, tuple(range(k)))
        acc.append([m["exact"], m["1e-06"], m["1e-03"], m["1e-02"]])
    a = np.mean(acc, 0); bw = 1 - rho_analytic("lognormal", x) ** (K - k) if x > 0 else 0.0
    print(f"{x:9.0e} {bw:20.2e} {a[0]:6.0f} {a[1]:9.1f} {a[2]:9.1f} {a[3]:9.1f}")
    out[str(x)] = {"bulk_weight": float(bw), "exact": float(a[0]), "1e-06": float(a[1]), "1e-03": float(a[2]), "1e-02": float(a[3])}
json.dump(out, open("results_E5_small_intermittency_K16.json", "w"), indent=1)
