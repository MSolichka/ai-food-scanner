import json, re
S = "data/"
def kcal(r): return 4*r["protein_g"] + 4*r["carbs_g"] + 9*r["fat_g"]
res = {}
for tag, f in (("t1", "ins_a.json"), ("t2", "ins_b.json")):
    rows = json.load(open(S + f))["rows"]; valid = [r for r in rows if r["valid"]]; nonfood = [r for r in rows if not r["valid"]]
    n_ins = 0; ok_all = 0; c = dict(len=0, dash=0, period=0, sentence=0); struct_ok = 0; viol = []
    for r in valid:
        ins = r["insights"]; types = [i["type"] for i in ins]; k = kcal(r)
        # R1: reinforcement present exactly once; R2: suggestion iff kcal >= 50; R5: no duplicates
        s_ok = types.count("reinforcement") == 1 and types.count("suggestion") == (1 if k >= 50 else 0)
        struct_ok += s_ok
        if not s_ok: viol.append((r["dish"], k, types))
        for i in ins:
            b = i["body"]; n_ins += 1
            f = dict(len=len(b) >= 135, dash="—" in b, period=b.rstrip().endswith("."), sentence=not b[:1].isupper())
            for key, bad in f.items(): c[key] += bad
            ok_all += not any(f.values())
    res[tag] = dict(n_inputs=len(rows), n_valid=len(valid), n_nonfood=len(nonfood), nonfood_ok=all(not r["insights"] for r in nonfood), n_insights=n_ins,
                    struct_ok=struct_ok, viol=viol, **{f"bad_{k}": v for k, v in c.items()}, ok_all=ok_all,
                    k4=ok_all / n_ins if n_ins else None, struct_share=struct_ok / len(valid),
                    avg_len=sum(len(i["body"]) for r in valid for i in r["insights"]) / n_ins, max_len=max(len(i["body"]) for r in valid for i in r["insights"]))
    print(tag, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res[tag].items()})
    low = [(r["dish"], kcal(r), [i["type"][:4] for i in r["insights"]]) for r in rows if r["dish"] in ("water_low_kcal", "lettuce_low_kcal", "nonfood")]
    print("   edge cases:", low)
json.dump(res, open(S + "k4_results.json", "w"), ensure_ascii=False, indent=1)
a = json.load(open(S + "ins_a.json"))["rows"]
print("\nsample insights (t1):")
for r in a[:3]: print(" ", r["dish"], [(i["type"][:4], i["body"]) for i in r["insights"]])
