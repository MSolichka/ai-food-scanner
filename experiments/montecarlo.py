import random, json, itertools
U = [[10,8,3],[8,9,6],[7,8,5]]   # user payoffs  (rows U1..U3, cols V1..V3)
V = [[4,6,9],[5,8,10],[4,8,10]]  # owner payoffs
names_u = ["U1","U2","U3"]; names_v = ["V1","V2","V3"]
def pure_nash(u, v):
    ne = []
    for i in range(3):
        for j in range(3):
            if all(u[i][j] >= u[k][j] for k in range(3)) and all(v[i][j] >= v[i][l] for l in range(3)): ne.append((i, j))
    return ne
def pareto(u, v):
    cells = [(i, j) for i in range(3) for j in range(3)]
    res = []
    for (i, j) in cells:
        dom = any((u[a][b] >= u[i][j] and v[a][b] >= v[i][j]) and (u[a][b] > u[i][j] or v[a][b] > v[i][j]) for (a, b) in cells)
        if not dom: res.append((i, j))
    return res
base_ne = pure_nash(U, V); base_par = sorted(pareto(U, V))
print("base NE:", [(names_u[i], names_v[j]) for i, j in base_ne], "| Pareto:", [(names_u[i], names_v[j]) for i, j in base_par])
sums = [[U[i][j] + V[i][j] for j in range(3)] for i in range(3)]; best = max(((i, j) for i in range(3) for j in range(3)), key=lambda c: sums[c[0]][c[1]]); print("max-sum:", names_u[best[0]], names_v[best[1]], sums[best[0]][best[1]])
random.seed(20261128); N = 200000; out = {}
for d in (0.5, 1.0, 1.5, 2.0, 3.0):
    same_ne = ne_contains = ne_exists = par_same = maxsum_same = u2v2_ne = 0
    for _ in range(N):
        u = [[U[i][j] + random.uniform(-d, d) for j in range(3)] for i in range(3)]
        v = [[V[i][j] + random.uniform(-d, d) for j in range(3)] for i in range(3)]
        ne = pure_nash(u, v)
        same_ne += ne == base_ne; ne_exists += bool(ne); ne_contains += (1, 2) in ne; u2v2_ne += (1, 1) in ne
        par_same += sorted(pareto(u, v)) == base_par
        ms = max(((i, j) for i in range(3) for j in range(3)), key=lambda c: u[c[0]][c[1]] + v[c[0]][c[1]]); maxsum_same += ms == best
    out[d] = dict(only_U2V3=same_ne / N, contains_U2V3=ne_contains / N, any_pure_ne=ne_exists / N, U2V2_is_ne=u2v2_ne / N, pareto_same=par_same / N, maxsum_U2V2=maxsum_same / N)
    print(f"d=±{d}: NE exactly {{(U2,V3)}}: {same_ne/N*100:5.1f}% | (U2,V3) is among NE: {ne_contains/N*100:5.1f}% | any pure NE: {ne_exists/N*100:5.1f}% | Pareto set unchanged: {par_same/N*100:5.1f}% | max-sum still (U2,V2): {maxsum_same/N*100:5.1f}%")
json.dump(dict(N=N, seed=20261128, results={str(k): v for k, v in out.items()}), open("data/mc_results.json", "w"), indent=1)
