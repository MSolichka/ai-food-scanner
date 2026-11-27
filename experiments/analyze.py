import json, statistics as st
S = "data/"
idx = json.load(open(S + "usda_index.json")); V = idx["vals"]; F = idx["foods"]
ref = {"rice":(168878,200),"chicken":(171477,150),"banana":(173944,120),"apple":(171688,180),"egg":(173424,100),"oatmeal":(173905,250),
 "milk":(171265,250),"salmon":(175168,150),"broccoli":(169967,150),"bread":(174924,60),"potato":(170093,200),"pasta":(169737,200),
 "cheddar":(173414,40),"almonds":(170567,30),"avocado":(171705,150),"beef":(174033,150),"yogurt":(170894,170),"olive_oil":(171413,14),
 "pizza":(173292,107),"fries":(170698,117)}
m = json.load(open(S + "measure.json")); rows = m["rows"]
print("rows:", len(rows), "| dishes:", len({r['dish'] for r in rows}), "| model:", m["model"])
# K2 latency of successful calls
lat = sorted(r["secs"] for r in rows)
def pct(a, p): return a[min(len(a)-1, int(round(p*(len(a)-1))))]
print(f"K2 latency s: mean {st.mean(lat):.2f} median {st.median(lat):.2f} p95 {pct(lat,.95):.2f} min {lat[0]:.2f} max {lat[-1]:.2f} | n={len(lat)}")
# K7
inp = [r["input_tokens"] for r in rows]; out = [r["output_tokens"] for r in rows]
cost = [i*0.25e-6 + o*1.50e-6 for i, o in zip(inp, out)]
print(f"tokens in mean {st.mean(inp):.0f} out mean {st.mean(out):.0f} | cost/request ${st.mean(cost):.6f} | per 1000 requests ${st.mean(cost)*1000:.3f}")
print(f"  input share of cost: {st.mean(inp)*0.25e-6/st.mean(cost)*100:.0f}%")
# K1: deterministic? use mean over reps per dish
print("\ndish | ref P/F/C kcal | model P/F/C kcal | APE kcal %")
apes = []; maeP=[]; maeF=[]; maeC=[]; per=[]
for dish, (fid, g) in ref.items():
    v = V[str(fid)]; k = g/100
    rp, rf, rc = v["protein_g"]*k, v["fat_g"]*k, v["carbs_g"]*k; rk = 4*rp + 4*rc + 9*rf
    rs = [r for r in rows if r["dish"] == dish]
    mp, mf, mc = (st.mean(r[x] for r in rs) for x in ("protein_g", "fat_g", "carbs_g")); mk = 4*mp + 4*mc + 9*mf
    ape = abs(mk - rk)/rk*100; apes.append(ape); maeP.append(abs(mp-rp)); maeF.append(abs(mf-rf)); maeC.append(abs(mc-rc))
    per.append((dish, round(rp,1), round(rf,1), round(rc,1), round(rk), round(mp,1), round(mf,1), round(mc,1), round(mk), round(ape,1)))
    print(f"{dish:9} | {rp:5.1f}/{rf:5.1f}/{rc:5.1f} {rk:4.0f} | {mp:5.1f}/{mf:5.1f}/{mc:5.1f} {mk:4.0f} | {ape:5.1f}")
print(f"\nK1: MAPE(kcal) mean {st.mean(apes):.1f}% median {st.median(apes):.1f}% max {max(apes):.1f}% | MAE g: protein {st.mean(maeP):.1f} fat {st.mean(maeF):.1f} carbs {st.mean(maeC):.1f}")
print("within-dish repeat variance (kcal) max:", max(max(4*r['protein_g']+4*r['carbs_g']+9*r['fat_g'] for r in rows if r['dish']==d) - min(4*r['protein_g']+4*r['carbs_g']+9*r['fat_g'] for r in rows if r['dish']==d) for d in ref))
json.dump(dict(per=per, mape=st.mean(apes), lat=dict(mean=st.mean(lat), median=st.median(lat), p95=pct(lat,.95)), cost=st.mean(cost), tok=dict(inp=st.mean(inp), out=st.mean(out))), open(S + "results.json", "w"))
