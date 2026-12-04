"""Addendum 21. usage: python margin21.py pilot | python margin21.py run SEED"""
import sys, json, random, numpy as np
from relay6 import make_instance, CMDS, GOAL, BAD, featurize
from kfid_status import extract_kfid
H = 16; G = 16; NC = len(CMDS); cmi = {c: i for i, c in enumerate(CMDS)}; sg = lambda a: 1 / (1 + np.exp(-a))
QS = [0.0, 0.10, 0.25, 0.50]
def gstep(P, h, o):
    x = np.array(featurize(o), dtype=np.float64); z = sg(x @ P["Wz"] + h @ P["Uz"] + P["bz"]); r = sg(x @ P["Wr"] + h @ P["Ur"] + P["br"])
    n = np.tanh(x @ P["Wn"] + r * (h @ P["Un"]) + P["bn"]); h2 = (1 - z) * n + z * h; lg = h2 @ P["Wo"] + P["bo"]
    return int(np.argmax(lg)), np.round(h2 * G) / G, lg
def edges(P, m):
    hid = {tuple(np.zeros(H)): 0}; oid = {}; E = {}
    def hx(h):
        k = tuple(h)
        if k not in hid: hid[k] = len(hid)
        return hid[k]
    for s in m.starts:
        h = np.zeros(H); x = s
        for t in range(200):
            o = m.out(x)
            if BAD(o) or GOAL(o): break
            c, h2, lg = gstep(P, h, o); key = (hx(h), oid.setdefault(o, len(oid)), c, hx(h2)); E[key] = lg; h = h2; x = m.delta(x, CMDS[c])
    return E, len(hid), len(oid)
def margin(lg): s = np.sort(lg); return float(s[-1] - s[-2])
def eligible():
    rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
    return rs, keep, [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
rs, keep, el = eligible()
if sys.argv[1] == "pilot":
    for s in keep:
        P = dict(np.load(f"results_margin/rl18/gru_{s}.npz")); ms = []
        for i in el: E, _, _ = edges(P, make_instance(501 + i)); ms += [margin(lg) for lg in E.values()]
        ms = np.array(ms); print(f"seed {s}: n_edges {len(ms)} min {ms.min():.4f} q10 {np.quantile(ms, .1):.4f} q25 {np.quantile(ms, .25):.4f} q50 {np.quantile(ms, .5):.4f} max {ms.max():.3f} frac<0.05 {np.mean(ms < .05):.3f} frac<0.5 {np.mean(ms < .5):.3f}")
else:
    S = int(sys.argv[2]); P = dict(np.load(f"results_margin/rl18/gru_{S}.npz")); out = []
    allm = []
    for i in el: E, _, _ = edges(P, make_instance(501 + i)); allm += [margin(lg) for lg in E.values()]
    TH = {q: float(np.quantile(allm, q)) if q > 0 else 0.0 for q in QS}
    for i in el:
        if rs[S]["held"][i]["K_fid"] == 12: continue   # cellule censuree a theta=0 (A19) : exclue des moyennes
        E, nh, no = edges(P, make_instance(501 + i)); keys = sorted(E); row = dict(inst=i, C=rs[S]["held"][i]["C"], K_H=rs[S]["held"][i]["K_H"], nh=nh, res={})
        for q in QS:
            th = TH[q]
            for kind in (("margin", "control") if q > 0 else ("margin",)):
                if kind == "margin": sel = [k for k in keys if margin(E[k]) < th]
                else:
                    rng = random.Random(12345 + S * 1000 + i); nsel = len([k for k in keys if margin(E[k]) < th]); sel = rng.sample(keys, nsel)
                Es = []
                for k in keys:
                    n, o, c, n2 = k
                    if k in sel:
                        if kind == "margin": A = tuple(a for a in range(NC) if E[k][c] - E[k][a] < th or a == c) if q > 0 else (c,)
                        else: A = tuple(sorted({c, random.Random(hash((S, i, k)) % 10**9).choice([a for a in range(NC) if a != c])}))
                    else: A = (c,)
                    Es.append((n, o, A, n2))
                r = extract_kfid(Es, nh, no, NC, kmax=20, timeout=300)
                row["res"][f"{kind}_{q}"] = dict(status=r["status"], value=r["value"], lb=r["lower_bound"], nrelax=len(sel))
        out.append(row); print(S, i, {k: (v["value"] if v["status"] == "EXACT" else f">={v['lb']}") for k, v in row["res"].items()}, flush=True)
        json.dump(dict(seed=S, thetas=TH, rows=out), open(f"results_margin/rl18/margin21_{S}.json", "w"))
    print("done", flush=True)
