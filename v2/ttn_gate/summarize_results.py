"""Print the tables in FINDINGS.md from the saved result files (no recomputation)."""
import json
from structure_check import rho_analytic, D1
for K, f in ((12, "results_E2_all_bipartitions_K12.json"), (16, "results_E2_all_bipartitions_K16.json")):
    d = json.load(open(f)); lo = -(-K // 3); h = str(K // 2)
    tot = sum(c["n_measured"] for c in d.values()); bad = sum(c["exact_rank_deficient"] for c in d.values())
    print(f"K={K}: {tot} bipartition measurements, rank-deficient: {bad}")
    print(f"   smallest possible value of a network's largest bond dimension   [max possible {2 ** (K // 2)}]")
    print(f"   {'cell':16} {'D1':>5} {'rho':>6} | any chain order @1e-2 @1e-3 | any binary tree @1e-2 @1e-3 | natural chain @1e-2 @1e-3 | share of balanced cuts below natural @1e-2")
    for cell, c in d.items():
        law, x = cell.split("|"); x = float(x); b = c["by_size"]
        chain = [b[h]["all_min"][i] * 2 ** (K // 2) for i in (0, 1)]
        tree = [min(b[str(s)]["all_min"][i] * 2 ** s for s in range(lo, K // 2 + 1)) for i in (0, 1)]
        nat = [b[h]["prefix_mean"][i] * 2 ** (K // 2) for i in (0, 1)]
        print(f"   {law + ' ' + str(x):16} {D1(law, x):5.3f} {rho_analytic(law, x):6.4f} | {chain[0]:15.0f} {chain[1]:5.0f} | {tree[0]:15.0f} {tree[1]:5.0f} | {nat[0]:13.1f} {nat[1]:5.1f} | {b[h]['frac_cuts_below_prefix_1e-2']:.3f}")
    print()
d = json.load(open("results_E2_sampled_K20.json"))
print("K=20 balanced cuts, fraction of 1024  (columns: @1e-2  @1e-3  @1e-6  exact  entropy)")
for cell, c in d.items():
    print(" ", cell)
    for nm, v in c["named"].items():
        print(f"     {nm:36s} {v['1e-02'] / 1024:.3f}  {v['1e-03'] / 1024:.3f}  {v['1e-06'] / 1024:.3f}  {v['exact'] / 1024:.3f}  {v['S_nats']:.2f}")
    print(f"     {str(c['n_random']) + ' random: min':36s} " + "  ".join(f"{v:.3f}" for v in c["random_min"][:4]) + f"  {c['random_min'][4]:.2f}")
    print(f"     {'            median':36s} " + "  ".join(f"{v:.3f}" for v in c["random_median"][:4]) + f"  {c['random_median'][4]:.2f}")
