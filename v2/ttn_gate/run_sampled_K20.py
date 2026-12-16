"""K=20: balanced cuts (|S|=10). Natural-order cut, structured alternatives, and random subsets."""
import json, sys, time, numpy as np
import bipartitions as bp
K=20; R=2; NRAND=int(sys.argv[1]) if len(sys.argv)>1 else 150
rng=np.random.default_rng(20261216)
named={"natural (coarsest 10 | finest 10)":tuple(range(10)),
       "interleaved (even | odd scales)":tuple(range(0,20,2)),
       "5 coarsest + 5 finest | middle 10":tuple(range(5))+tuple(range(15,20)),
       "pairs (0,1,4,5,8,9,...)":tuple(i for i in range(20) if (i//2)%2==0)}
rand=[]
while len(rand)<NRAND:
    S=tuple(sorted(rng.choice(20,10,replace=False).tolist()))
    if 0 in S: rand.append(S)
res={}
for law,x in [("lognormal",0.3),("binomial",0.2)]:
    t=time.time(); cell={"named":{}, "random":[]}
    for r in range(R):
        psi=bp.amplitude(K,law,x,r)
        for nm,S in named.items():
            m=bp.measure(psi,K,S); cell["named"].setdefault(nm,[]).append(m)
        for S in rand:
            cell["random"].append(bp.measure(psi,K,S))
    A=np.array([[m[k]/1024 for k in ("1e-02","1e-03","1e-06")]+[m["exact"]/1024,m["S_nats"]] for m in cell["random"]])
    print(f"{law} {x}  ({time.time()-t:.0f}s)   columns: @1e-2  @1e-3  @1e-6  exact  entropy")
    for nm,ms in cell["named"].items():
        a=np.array([[m[k]/1024 for k in ("1e-02","1e-03","1e-06")]+[m["exact"]/1024,m["S_nats"]] for m in ms]).mean(0)
        print(f"   {nm:36s} {a[0]:.3f}  {a[1]:.3f}  {a[2]:.3f}  {a[3]:.3f}  {a[4]:.2f}")
    print(f"   {str(NRAND)+' random balanced cuts: min':36s} {A[:,0].min():.3f}  {A[:,1].min():.3f}  {A[:,2].min():.3f}  {A[:,3].min():.3f}  {A[:,4].min():.2f}")
    print(f"   {'                           median':36s} {np.median(A[:,0]):.3f}  {np.median(A[:,1]):.3f}  {np.median(A[:,2]):.3f}  {np.median(A[:,3]):.3f}  {np.median(A[:,4]):.2f}",flush=True)
    res[f"{law}|{x}"]={"named":{nm:{k:float(np.mean([m[k] for m in ms])) for k in ("1e-02","1e-03","1e-06","exact","S_nats")} for nm,ms in cell["named"].items()},
                       "random_min":A.min(0).tolist(),"random_median":np.median(A,0).tolist(),"n_random":NRAND,"R":R}
    json.dump(res,open("results_E2_sampled_K20.json","w"),indent=1)
