"""Per-cut values for all 6,435 balanced cuts at K=16 (data behind fig1). About 5 minutes."""
import json, numpy as np
import bipartitions as bp
K = 16; out = {}
cuts = list(bp.all_bipartitions(K, sizes=[8])); nat = tuple(range(8))
for law, x in [("lognormal", 0.3), ("binomial", 0.2)]:
    rows = []
    for r in range(3):
        psi = bp.amplitude(K, law, x, r)
        for S in cuts:
            s = bp.sigma_for(psi, K, S)
            rows.append([r, int(S == nat), bp.chi(s, 1e-2) / 256, bp.chi(s, 1e-3) / 256, bp.entropy(s)])   # realization, is_natural, chi@1e-2/max, chi@1e-3/max, entropy
    out[f"{law}|{x}"] = rows
    a = np.array(rows); n = a[a[:, 1] == 1]
    print(law, x, "all cuts @1e-2: min %.3f  5%% %.3f  median %.3f  max %.3f | natural mean %.3f" % (a[:, 2].min(), np.quantile(a[:, 2], .05), np.median(a[:, 2]), a[:, 2].max(), n[:, 2].mean()))
json.dump(out, open("results_E2_balanced_cuts_K16_per_cut.json", "w"))
