"""Check that bipartitions.py reproduces V1's centre-cut numbers from data/intermittency_sweep.jsonl."""
import json, numpy as np
import bipartitions as bp
rows = [json.loads(l) for l in open("../../data/intermittency_sweep.jsonl")]
def v1(K, law, x): return next(r for r in rows if r["K"] == K and r["law"] == law and r["intermittency"] == x)
print("Reproduce V1 centre cut (mean over the same 30 seeded realizations)")
ok = True
for K, law, x in [(16, "lognormal", 0.3), (16, "binomial", 0.4), (12, "binomial", 0.2), (20, "lognormal", 0.5)]:
    acc = {f"{e:.0e}": [] for e in bp.EPS}; ent = []
    for r in range(30):
        m = bp.measure(bp.amplitude(K, law, x, r), K, tuple(range(K // 2)))
        for k in acc: acc[k].append(m[k])
        ent.append(m["S_nats"])
    ref = v1(K, law, x); mine = {k: float(np.mean(v)) for k, v in acc.items()}
    same = all(abs(mine[k] - ref["center_bd_mean_by_eps"][k]) < 0.01 for k in mine) and abs(np.mean(ent) - ref["center_entropy_mean"]) < 1e-3
    ok &= same
    print(f" K={K} {law} {x}: mine={ {k: round(v, 2) for k, v in mine.items()} } S={np.mean(ent):.3f}")
    print(f"            V1  ={ {k: round(v, 2) for k, v in ref['center_bd_mean_by_eps'].items()} } S={ref['center_entropy_mean']:.3f}  {'MATCH' if same else 'DIFFERS'}")
print("ALL MATCH" if ok else "MISMATCH")
