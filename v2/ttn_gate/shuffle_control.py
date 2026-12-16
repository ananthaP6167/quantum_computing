"""
Control: how much does the cascade's hierarchy buy? Compare each realization with a
SHUFFLED copy of itself (same 2^K leaf masses, randomly permuted, so the tree structure
is destroyed but the set of values is identical). Centre cut, natural order.
"""
import json, sys, numpy as np
import bipartitions as bp
K=int(sys.argv[1]); R=int(sys.argv[2]); k=K//2; mx=2**k
rng=np.random.default_rng(7)
out={}
print(f"K={K} centre cut (max {mx}); mean over {R} realizations.   cascade | shuffled")
print(f"{'cell':16} {'entropy (nats)':>18} {'chi@1e-2 / max':>18} {'chi@1e-3 / max':>18} {'top Schmidt weight':>20}")
for law,x in [("lognormal",0.01),("lognormal",0.1),("lognormal",0.3),("lognormal",0.5),("binomial",0.45),("binomial",0.35),("binomial",0.2)]:
    a=[];b=[]
    for r in range(R):
        psi=bp.amplitude(K,law,x,r)
        for vec,acc in ((psi,a),(rng.permutation(psi),b)):
            s=np.linalg.svd(vec.reshape(mx,-1),compute_uv=False)
            acc.append([bp.entropy(s),bp.chi(s,1e-2)/mx,bp.chi(s,1e-3)/mx,s[0]**2])
    a=np.mean(a,0); b=np.mean(b,0)
    print(f"{law+' '+str(x):16} {a[0]:8.2f} | {b[0]:<7.2f} {a[1]:8.3f} | {b[1]:<7.3f} {a[2]:8.3f} | {b[2]:<7.3f} {a[3]:9.3f} | {b[3]:<8.3f}")
    out[f"{law}|{x}"]={"cascade":dict(zip(["S","chi1e-2","chi1e-3","top"],map(float,a))),"shuffled":dict(zip(["S","chi1e-2","chi1e-3","top"],map(float,b)))}
json.dump(out,open(f"results_E4_shuffle_control_K{K}.json","w"),indent=1)
