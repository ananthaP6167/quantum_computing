"""Exhaustive: every bipartition of the K scale qubits, V1 seeds. Usage: K R out.json [law:x ...]"""
import json, sys, time, numpy as np
import bipartitions as bp
K=int(sys.argv[1]); R=int(sys.argv[2]); out=sys.argv[3]
cells=[(c.split(":")[0],float(c.split(":")[1])) for c in sys.argv[4:]] or \
      [("lognormal",x) for x in (0.01,0.05,0.1,0.15,0.3,0.5)]+[("binomial",p) for p in (0.45,0.4,0.35,0.3,0.2)]
parts=list(bp.all_bipartitions(K))
prefix={s:tuple(range(s)) for s in range(1,K//2+1)}        # coarsest s qubits | rest
suffix={s:tuple(range(K-s,K)) for s in range(1,K//2+1)}    # finest s qubits | rest
res={}
for law,x in cells:
    t=time.time(); per={}   # size -> list of dict per (realization, S)
    pre={}; suf={}; deficient=0; n=0
    for r in range(R):
        psi=bp.amplitude(K,law,x,r)
        for S in parts:
            m=bp.measure(psi,K,S); s=len(S); n+=1
            deficient += (m["exact"]<m["max"])
            per.setdefault(s,[]).append([m[k]/m["max"] for k in ("1e-02","1e-03","1e-06")]+[m["S_nats"]])
            if S==prefix[s]: pre.setdefault(s,[]).append([m[k]/m["max"] for k in ("1e-02","1e-03","1e-06")]+[m["S_nats"]])
            if S==suffix[s] or (2*s==K and S==prefix[s]): suf.setdefault(s,[]).append([m[k]/m["max"] for k in ("1e-02","1e-03","1e-06")]+[m["S_nats"]])
    cell={"n_measured":n,"exact_rank_deficient":int(deficient),"by_size":{}}
    for s,v in sorted(per.items()):
        a=np.array(v); p=np.array(pre[s]).mean(0); q=np.array(suf[s]).mean(0)
        cell["by_size"][s]={"n_cuts":len(v)//R,
            "all_min":a.min(0).tolist(),"all_median":np.median(a,0).tolist(),"all_mean":a.mean(0).tolist(),
            "prefix_mean":p.tolist(),"suffix_mean":q.tolist(),
            "frac_cuts_below_prefix_1e-2":float((a[:,0]<p[0]-1e-12).mean())}
    res[f"{law}|{x}"]=cell
    b=cell["by_size"][K//2]
    print(f"{law:9s} {x:<5}  {n} SVDs  rank-deficient: {deficient}   |S|={K//2}: "
          f"@1e-2 min {b['all_min'][0]:.3f} median {b['all_median'][0]:.3f} natural-order cut {b['prefix_mean'][0]:.3f} | "
          f"@1e-3 min {b['all_min'][1]:.3f} natural {b['prefix_mean'][1]:.3f} | "
          f"entropy: median {b['all_median'][3]:.2f} natural {b['prefix_mean'][3]:.2f}   ({time.time()-t:.0f}s)",flush=True)
    json.dump(res,open(out,"w"),indent=1)
