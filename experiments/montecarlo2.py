import random, json, statistics as st
exec(open("montecarlo.py").read().split("random.seed")[0].split("print(")[0])
random.seed(20261128); N = 200000; out = {}
cells = [(i, j) for i in range(3) for j in range(3)]
for d in (0.5, 1.0, 1.5, 2.0, 3.0):
    c = dict(ne=0, p22=0, p23=0, p11=0, ms=0, delta=[])
    for _ in range(N):
        u = [[U[i][j] + random.uniform(-d, d) for j in range(3)] for i in range(3)]
        v = [[V[i][j] + random.uniform(-d, d) for j in range(3)] for i in range(3)]
        ne = pure_nash(u, v); c["ne"] += ne == [(1, 2)]
        par = pareto(u, v); c["p22"] += (1, 1) in par; c["p23"] += (1, 2) in par; c["p11"] += (0, 0) in par
        c["ms"] += max(cells, key=lambda t: u[t[0]][t[1]] + v[t[0]][t[1]]) == (1, 1)
        c["delta"].append(v[1][2] - v[1][1])      # threshold delta* = owner's gain from V3 over V2 against U2
    dl = sorted(c["delta"]); q = lambda p: dl[int(p * (N - 1))]
    out[d] = dict(ne_only=c["ne"]/N, par22=c["p22"]/N, par23=c["p23"]/N, par11=c["p11"]/N, maxsum22=c["ms"]/N, delta_mean=st.mean(dl), delta_p5=q(.05), delta_p95=q(.95), delta_pos=sum(x > 0 for x in dl)/N)
    o = out[d]; print(f"d=±{d}: NE={{(U2,V3)}} {o['ne_only']*100:5.1f}% | Pareto∋(U2,V2) {o['par22']*100:5.1f}% | ∋(U2,V3) {o['par23']*100:5.1f}% | ∋(U1,V1) {o['par11']*100:5.1f}% | max-sum=(U2,V2) {o['maxsum22']*100:5.1f}% | delta* mean {o['delta_mean']:.2f}, 90% [{o['delta_p5']:.2f}; {o['delta_p95']:.2f}], P(delta*>0) {o['delta_pos']*100:.1f}%")
json.dump(dict(N=N, seed=20261128, results={str(k): v for k, v in out.items()}), open("data/mc_results.json", "w"), indent=1)
