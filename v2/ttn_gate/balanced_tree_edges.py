"""Every edge of the balanced binary tree network (natural order) at K=16, incl. the interior blocks V1 did not measure."""
import json, numpy as np
import bipartitions as bp
K = 16; R = 10
blocks = bp.dyadic_blocks(K)
print(f"Balanced binary tree, natural order, K={K}: {len(blocks)} distinct edges;",
      sum(k.startswith('prefix') for _, k in blocks), "are chain cuts,", sum(k.startswith('interior') for _, k in blocks), "are not\n")
res = {}
for law, x in [("lognormal", 0.01), ("lognormal", 0.3), ("lognormal", 0.5), ("binomial", 0.45), ("binomial", 0.4), ("binomial", 0.2)]:
    agg = {}
    for r in range(R):
        psi = bp.amplitude(K, law, x, r)
        for S, kind in blocks:
            agg.setdefault((len(S), kind.split()[0]), []).append(bp.measure(psi, K, S))
    print(f"{law} {x}   (ratio = bond dim / max possible on that edge; mean over edges of that type x {R} realizations)")
    print(f"   {'block':>5} {'type':>14} {'max':>4} {'exact':>6} {'@1e-6':>6} {'@1e-3':>6} {'@1e-2':>6} {'min@1e-2':>8}")
    for (size, kind), ms in sorted(agg.items(), key=lambda t: (-t[0][0], t[0][1])):
        mx = ms[0]["max"]; f = lambda k: np.mean([m[k] / mx for m in ms])
        print(f"   {size:>5} {kind:>14} {mx:>4} {f('exact'):>6.3f} {f('1e-06'):>6.3f} {f('1e-03'):>6.3f} {f('1e-02'):>6.3f} {min(m['1e-02'] / mx for m in ms):>8.3f}")
        res[f"{law}|{x}|{size}|{kind}"] = {"max": mx, **{k: float(f(k)) for k in ("exact", "1e-06", "1e-03", "1e-02")}}
    print()
json.dump(res, open("results_E1_balanced_ttn_edges_K16.json", "w"), indent=1)
