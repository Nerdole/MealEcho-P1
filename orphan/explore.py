"""Explorer statique : un fichier HTML autonome, sans serveur, a partir de paquets.

usage: python -m orphan.explore --a PAQUET --b PAQUET [--altered PAQUET] --pubkey CLE.pub.json
                                [--a51 a51_m.json] [--a46 a46_table.json] -o explorer.html

Chaque nombre porte une etiquette : Observed (lu dans un fichier), Derived (calcule a la generation),
Experimental (une construction a tester), Not validated. L'Explorer n'affiche jamais « verifie » de
lui-meme : le verdict de `orphan.cli verify` est calcule A LA GENERATION et date dans la page.
"""
import sys, os, json, subprocess, argparse, datetime, collections
from . import behavior as B

# A46 (Taxi, K=1) : table de prereg_next_domain.md, section "Resultats A46". B0s = recalcul post hoc (graine independante).
A46 = dict(source="prereg_next_domain.md, Resultats A46 (Taxi, fautes simulees par les auteurs)", n=40, rows=[
    ["F1 table+C coherents", 40, 0, 40, 10], ["F2 C seul", 40, 0, 40, 10], ["F3 commentaire dans le C", 40, 0, 0, 0],
    ["F4 specification falsifiee", 35, 0, 40, 10], ["F5 revendication thumb_text", 40, 0, 0, 0], ["F6 mauvaise cle", 40, 40, 0, 0]])


def hidden_graph(bundle):
    c = json.load(open(os.path.join(bundle, "controller.json"))); e = json.load(open(os.path.join(bundle, "edges.json")))
    adj = collections.defaultdict(list)
    for n, o, A, n2 in e["edges"]: adj[n].append(n2)
    dep = {0: 0}; q = [0]
    for u in q:
        for v in adj[u]:
            if v not in dep: dep[v] = dep[u] + 1; q.append(v)
    cnt = collections.Counter(); pos = {}
    for n in sorted(dep, key=lambda k: (dep[k], k)): pos[n] = (dep[n], cnt[dep[n]]); cnt[dep[n]] += 1
    return dict(n_hidden=e["n_hidden"], nodes=[[pos[n][0], pos[n][1], c["assign"][n]] for n in range(e["n_hidden"]) if n in pos],
                idx={n: i for i, n in enumerate(sorted(pos))}, edges=[[n, n2] for n, o, A, n2 in e["edges"] if n in pos and n2 in pos], width=max(cnt.values()), depth=max(cnt))


def bundle_info(path, pubkey):
    c = B.load(path); fp = B.fingerprint(c); raw = json.load(open(os.path.join(path, "controller.json")))
    cert = json.load(open(os.path.join(path, "certificate.json")))
    r = subprocess.run([sys.executable, "-m", "orphan.cli", "verify", path, "--pubkey", pubkey], capture_output=True, text=True)
    try: v = json.loads(r.stdout)
    except Exception: v = dict(verdict="ERROR", claims={})
    hg = hidden_graph(path); idx = hg.pop("idx"); hg["edges"] = [[idx[a], idx[b]] for a, b in hg["edges"]]
    return dict(name=os.path.basename(path.rstrip("/")), fingerprint=fp["fingerprint"], minimal=fp["minimal_states"], K=raw["n_states"],
                obs=raw["obs"], cmd=raw["cmd"], nxt=raw["nxt"], assign_counts=dict(collections.Counter(raw["assign"])),
                determined=len(raw["determined"]), cells=raw["n_states"] * len(raw["obs"]), canonical=fp["canonical"],
                claims=cert["claims"], provenance=cert["provenance"], hidden=hg,
                verify=dict(verdict=v.get("verdict"), claims={k: x.get("status") for k, x in v.get("claims", {}).items()},
                            command="python -m orphan.cli verify <paquet> --pubkey <cle>", at=datetime.date.today().isoformat()))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--a", required=True); ap.add_argument("--b", required=True); ap.add_argument("--altered")
    ap.add_argument("--pubkey", required=True); ap.add_argument("--a51", default="results_margin/orphan/a51_m.json"); ap.add_argument("-o", required=True)
    a = ap.parse_args()
    A = bundle_info(a.a, a.pubkey); Bn = bundle_info(a.b, a.pubkey); alt = bundle_info(a.altered, a.pubkey) if a.altered else None
    d = dict(A=A, B=Bn, diff_AB=B.diff(B.load(a.a), B.load(a.b)), altered=alt, diff_A_alt=B.diff(B.load(a.a), B.load(a.altered)) if a.altered else None)
    r51 = json.load(open(a.a51)); by = collections.defaultdict(dict)
    for r in r51: by[(r["S"], r["inst"])][r["theta"]] = r["cov"]
    pts = [[v["t0"], v["q25"]] for v in by.values() if "t0" in v and "q25" in v]
    cause = collections.Counter()
    for r in r51:
        for k in ("unk", "und", "both"): cause[k] += r["cause"][k]
    d["a51"] = dict(points=pts, n_rows=len(r51), cause=dict(cause), cov_t0=sorted(v["t0"] for v in by.values() if "t0" in v))
    d["a46"] = A46
    html = TEMPLATE.replace("__DATA__", json.dumps(d, separators=(",", ":")).replace("</", "<\\/"))
    open(a.o, "w").write(html); print("ecrit", a.o, len(html), "octets")


TEMPLATE = open(os.path.join(os.path.dirname(__file__), "explore_template.html")).read() if os.path.exists(os.path.join(os.path.dirname(__file__), "explore_template.html")) else ""
if __name__ == "__main__": main()
