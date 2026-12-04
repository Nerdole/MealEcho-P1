"""Addendum 22: evaluation des automates relaches comme controleurs. usage: python margin22.py SEED"""
import sys, json, random, numpy as np
from relay6 import make_instance, CMDS, GOAL, BAD, featurize
from kfid_status import extract_kfid
H = 16; G = 16; NC = len(CMDS); sg = lambda a: 1 / (1 + np.exp(-a)); QS = [0.0, 0.10, 0.25, 0.50]; S = int(sys.argv[1]); T = 80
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
            c, h2, lg = gstep(P, h, o); E[(hx(h), oid.setdefault(o, len(oid)), c, hx(h2))] = lg; h = h2; x = m.delta(x, CMDS[c])
    return E, len(hid), oid
def margin(lg): s = np.sort(lg); return float(s[-1] - s[-2])
def evaluate(m, mach, E, oid):
    assign, cmd, nxt = mach; det = {(assign[n], o) for (n, o, c, n2) in E}; ok = cert = touch = 0
    for s in m.starts:
        k = assign[0]; x = s; touched = False; succ = False
        for _ in range(T):
            o = m.out(x)
            if BAD(o): break
            if GOAL(o): succ = True; break
            if o not in oid: touched = True; c = 0
            else:
                oi = oid[o]
                if (k, oi) not in det: touched = True
                c = cmd[(k, oi)]; k = nxt[(k, oi)]
            x = m.delta(x, CMDS[c])
        ok += succ; cert += (succ and not touched); touch += touched
    n = len(m.starts); return ok / n, cert / n, touch / n
rs = [json.load(open(f"results_margin/rl18/rl_{s}.json")) for s in range(5)]; keep = [s for s in range(5) if rs[s]["crit"] >= 0.85]
el = [i for i in range(24) if all(rs[s]["held"][i]["P_GRU"] == 1.0 and rs[s]["held"][i]["worst"] <= 30 for s in keep)]
P = dict(np.load(f"results_margin/rl18/gru_{S}.npz")); allm = []
for i in el: E, _, _ = edges(P, make_instance(501 + i)); allm += [margin(lg) for lg in E.values()]
TH = {q: float(np.quantile(allm, q)) if q > 0 else 0.0 for q in QS}; out = []
for i in el:
    if rs[S]["held"][i]["K_fid"] == 12: continue
    m = make_instance(501 + i); E, nh, oid = edges(P, m); keys = sorted(E); row = dict(inst=i, C=rs[S]["held"][i]["C"], K_H=rs[S]["held"][i]["K_H"], res={})
    for q in QS:
        th = TH[q]
        for kind in (("margin", "control") if q > 0 else ("margin",)):
            nsel = len([k for k in keys if margin(E[k]) < th])
            sel = set([k for k in keys if margin(E[k]) < th]) if kind == "margin" else set(random.Random(12345 + S * 1000 + i).sample(keys, nsel))
            Es = []
            for k in keys:
                n, o, c, n2 = k
                if k in sel:
                    A = tuple(a for a in range(NC) if E[k][c] - E[k][a] < th or a == c) if kind == "margin" else tuple(sorted({c, random.Random(hash((S, i, k)) % 10**9).choice([a for a in range(NC) if a != c])}))
                else: A = (c,)
                Es.append((n, o, A, n2))
            r = extract_kfid(Es, nh, len(oid), NC, kmax=20, timeout=300)
            d = dict(status=r["status"], value=r["value"], lb=r["lower_bound"], nrelax=nsel)
            if r["status"] == "EXACT": d["succ_model"], d["succ_cert"], d["touch"] = evaluate(m, r["machine"], Es, oid)
            row["res"][f"{kind}_{q}"] = d
    out.append(row); print(S, i, {k: (v["value"], round(v.get("succ_model", -1), 2), round(v.get("succ_cert", -1), 2)) for k, v in row["res"].items() if k in ("margin_0.0", "margin_0.25", "control_0.25")}, flush=True)
    json.dump(dict(seed=S, thetas=TH, rows=out), open(f"results_margin/rl18/margin22_{S}.json", "w"))
print("done", flush=True)
