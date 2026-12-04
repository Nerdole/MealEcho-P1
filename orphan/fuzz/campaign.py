"""Addendum 29 : campagne de fuzzing d'orphan verify. usage: python -m orphan.fuzz.campaign TAG   (TAG = base | final)"""
import os, sys, json, random, shutil, subprocess, hashlib, tempfile, time, math
from concurrent.futures import ThreadPoolExecutor
SEED = 29029; ROOT = "results_margin/orphan"; TAG = sys.argv[1]; OUT = f"{ROOT}/fuzz/{TAG}"; ALLOWED = {"VERIFIED", "MISMATCH", "INVALID", "SKIPPED_TOOL_MISSING", "NOT_RECHECKED_TIMEOUT", "NOT_VERIFIABLE_FROM_BUNDLE", "NOT_TESTED", "NOT_CHECKED_NO_TRUSTED_KEY", "SKIPPED_NO_SANDBOX_REQUESTED", "NOT_CLAIMED_COMPUTED"}
JSONF = ("controller.json", "edges.json", "certificate.json"); BAD_VALUES = [None, "x", 3.5, [], {}, True, "NaN", "Infinity", 10**30, -1]
def sha(p): return hashlib.sha256(open(p, "rb").read()).hexdigest()
def refresh(d):
    try:
        c = json.load(open(f"{d}/certificate.json")); c["files"] = {f: sha(f"{d}/{f}") for f in ("controller.json", "edges.json", "controller.c") if os.path.exists(f"{d}/{f}")}
        json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
    except Exception: pass
def load(d, f): return json.load(open(f"{d}/{f}"))
def save(d, f, o): json.dump(o, open(f"{d}/{f}", "w"), sort_keys=True)
def setpath(o, path, v):
    for k in path[:-1]: o = o[k]
    o[path[-1]] = v
def jtext(o): return json.dumps(o, sort_keys=True, allow_nan=True)
# ------------------------------------------------------------ operateurs structurels (d, rng) -> (benign: bool)
def build_pool(rng):
    P = []
    for f in JSONF:
        P += [(f"{f}:empty", lambda d, r, f=f: open(f"{d}/{f}", "w").write("") or 0), (f"{f}:truncate", lambda d, r, f=f: _trunc(d, f, r)), (f"{f}:garbage", lambda d, r, f=f: _garb(d, f, r)),
              (f"{f}:nonutf8", lambda d, r, f=f: open(f"{d}/{f}", "ab").write(b"\xff\xfe\x00") and 0), (f"{f}:root_list", lambda d, r, f=f: open(f"{d}/{f}", "w").write("[]") and 0),
              (f"{f}:root_str", lambda d, r, f=f: open(f"{d}/{f}", "w").write('"x"') and 0), (f"{f}:root_null", lambda d, r, f=f: open(f"{d}/{f}", "w").write("null") and 0),
              (f"{f}:root_num", lambda d, r, f=f: open(f"{d}/{f}", "w").write("7") and 0), (f"{f}:deep", lambda d, r, f=f: open(f"{d}/{f}", "w").write("[" * 200000 + "]" * 200000) and 0),
              (f"{f}:giant", lambda d, r, f=f: open(f"{d}/{f}", "w").write('{"a":"' + "0" * 6_000_000 + '"}') and 0), (f"{f}:delete", lambda d, r, f=f: os.remove(f"{d}/{f}") or 0)]
    for op in ("empty", "truncate", "nonutf8", "delete", "giant"): P.append((f"controller.c:{op}", lambda d, r, op=op: _cfile(d, op, r)))
    for k in ("n_states", "initial_state", "assign", "obs", "cmd", "nxt", "determined"): P.append((f"controller.json:delkey:{k}", lambda d, r, k=k: _delkey(d, "controller.json", [k])))
    for k in ("n_hidden", "edges"): P.append((f"edges.json:delkey:{k}", lambda d, r, k=k: _delkey(d, "edges.json", [k])))
    for k in ("name", "env", "claims", "files", "provenance"): P.append((f"certificate.json:delkey:{k}", lambda d, r, k=k: _delkey(d, "certificate.json", [k])))
    for k in ("K", "n_commands", "succ_model", "succ_cert", "touch", "closure_status", "thumb_text", "thumb_rodata", "ram_static", "thumb_max_instr"): P.append((f"certificate.json:delclaim:{k}", lambda d, r, k=k: _delkey(d, "certificate.json", ["claims", k])))
    for k in ("backend", "seed", "idx"): P.append((f"certificate.json:delenv:{k}", lambda d, r, k=k: _delkey(d, "certificate.json", ["env", k], missing_ok=True)))
    for (f, path) in (("controller.json", ["n_states"]), ("controller.json", ["initial_state"]), ("controller.json", ["assign"]), ("controller.json", ["obs"]), ("controller.json", ["cmd"]), ("controller.json", ["nxt"]), ("controller.json", ["determined"]),
                      ("edges.json", ["n_hidden"]), ("edges.json", ["edges"]), ("certificate.json", ["claims", "K"]), ("certificate.json", ["claims", "succ_model"]), ("certificate.json", ["claims", "n_commands"]), ("certificate.json", ["claims", "thumb_text"]), ("certificate.json", ["name"]), ("certificate.json", ["env"]), ("certificate.json", ["files"])):
        for bi, bv in enumerate(BAD_VALUES): P.append((f"{f}:badtype:{'.'.join(path)}:{bi}", lambda d, r, f=f, path=path, bv=bv: _setbad(d, f, path, bv)))
    P += [("shape:cmd_row_short", lambda d, r: _shape(d, "cmdrow-")), ("shape:cmd_row_long", lambda d, r: _shape(d, "cmdrow+")), ("shape:nxt_row_short", lambda d, r: _shape(d, "nxtrow-")), ("shape:assign_short", lambda d, r: _shape(d, "assign-")), ("shape:assign_long", lambda d, r: _shape(d, "assign+")),
          ("shape:obs_short", lambda d, r: _shape(d, "obs-")), ("shape:cmd_rows_missing", lambda d, r: _shape(d, "cmdrows-")), ("shape:cmd_oob", lambda d, r: _shape(d, "cmdoob")), ("shape:nxt_oob", lambda d, r: _shape(d, "nxtoob")), ("shape:nxt_neg", lambda d, r: _shape(d, "nxtneg")),
          ("shape:nstates0", lambda d, r: _shape(d, "n0")), ("shape:nstates_huge", lambda d, r: _shape(d, "nbig")), ("shape:nstates_plus1", lambda d, r: _shape(d, "n+1")), ("shape:init_oob", lambda d, r: _shape(d, "initoob")),
          ("shape:assign_oob", lambda d, r: _shape(d, "assignoob")), ("shape:determined_oob", lambda d, r: _shape(d, "detoob")),
          ("edges:dup", lambda d, r: _edges(d, "dup")), ("edges:empty", lambda d, r: _edges(d, "empty")), ("edges:node_oob", lambda d, r: _edges(d, "nodeoob")), ("edges:node_neg", lambda d, r: _edges(d, "nodeneg")), ("edges:cmd_oob", lambda d, r: _edges(d, "cmdoob")), ("edges:obs_oob", lambda d, r: _edges(d, "obsoob")),
          ("edges:nhidden_huge", lambda d, r: _edges(d, "nhhuge")), ("edges:A_empty", lambda d, r: _edges(d, "Aempty")), ("edges:short_tuple", lambda d, r: _edges(d, "short"))]
    for kv in (0, -1, 1.5, 10**9, "3"): P.append((f"claim:K={kv}", lambda d, r, kv=kv: _setbad(d, "certificate.json", ["claims", "K"], kv)))
    for env in ({"backend": "nope"}, {"backend": "relay6"}, {"backend": "relay6", "seed": -5}, {"backend": "relay6", "seed": 10**12}, {"backend": "relay6", "seed": "abc"}, {"backend": "seqmem2", "idx": 99}, {"backend": "seqmem2", "idx": -1}, {"backend": "seqmem2", "idx": "x"}, {"backend": 5}, {"backend": "relay6", "seed": 501.5}):
        P.append((f"env:{env}", lambda d, r, env=env: _setbad(d, "certificate.json", ["env"], env)))
    P.append(("claim:nan_succ", lambda d, r: _rawclaim(d, "succ_cert", "NaN"))); P.append(("claim:inf_touch", lambda d, r: _rawclaim(d, "touch", "Infinity")))
    return P
def _trunc(d, f, r): b = open(f"{d}/{f}", "rb").read(); open(f"{d}/{f}", "wb").write(b[: r.randrange(1, max(2, len(b)))])
def _garb(d, f, r): b = open(f"{d}/{f}", "rb").read(); i = r.randrange(len(b)); open(f"{d}/{f}", "wb").write(b[:i] + b"}{,,[" + b[i:])
def _cfile(d, op, r):
    p = f"{d}/controller.c"
    if op == "empty": open(p, "w").write("")
    elif op == "truncate": b = open(p, "rb").read(); open(p, "wb").write(b[: r.randrange(1, len(b))])
    elif op == "nonutf8": open(p, "ab").write(b"\xff\xfe")
    elif op == "delete": os.remove(p)
    elif op == "giant": open(p, "w").write("/*" + "x" * 6_000_000 + "*/")
def _delkey(d, f, path, missing_ok=False):
    try: o = load(d, f); p = o
    except Exception: return
    try:
        for k in path[:-1]: p = p[k]
        del p[path[-1]]
    except (KeyError, TypeError, IndexError):
        if not missing_ok: pass
        return
    save(d, f, o)
def _setbad(d, f, path, v):
    try:
        o = load(d, f)
        if isinstance(v, str) and v in ("NaN", "Infinity"): v = float(v.lower().replace("infinity", "inf"))
        setpath(o, path, v)
    except Exception: return
    s = jtext(o); open(f"{d}/{f}", "w").write(s)
def _rawclaim(d, k, tok):
    c = open(f"{d}/certificate.json").read(); o = json.loads(c); o["claims"][k] = "@@TOK@@"; open(f"{d}/certificate.json", "w").write(json.dumps(o, sort_keys=True).replace('"@@TOK@@"', tok))
def _shape(d, op):
    c = load(d, "controller.json"); N = c["n_states"]
    if op == "cmdrow-": c["cmd"][0] = c["cmd"][0][:-1]
    elif op == "cmdrow+": c["cmd"][0] = c["cmd"][0] + [0]
    elif op == "nxtrow-": c["nxt"][-1] = c["nxt"][-1][:-1]
    elif op == "assign-": c["assign"] = c["assign"][:-1]
    elif op == "assign+": c["assign"] = c["assign"] + [0]
    elif op == "obs-": c["obs"] = c["obs"][:-1]
    elif op == "cmdrows-": c["cmd"] = c["cmd"][:-1]
    elif op == "cmdoob": c["cmd"][0][0] = 10**6
    elif op == "nxtoob": c["nxt"][0][0] = N + 5
    elif op == "nxtneg": c["nxt"][0][0] = -3
    elif op == "n0": c["n_states"] = 0
    elif op == "nbig": c["n_states"] = 10**9
    elif op == "n+1": c["n_states"] = N + 1
    elif op == "initoob": c["initial_state"] = N + 7
    elif op == "assignoob": c["assign"][0] = N + 7
    elif op == "detoob": c["determined"].append([N + 3, 10**6])
    save(d, "controller.json", c)
def _edges(d, op):
    e = load(d, "edges.json")
    if op == "dup": e["edges"] = e["edges"] + e["edges"][:5]
    elif op == "empty": e["edges"] = []
    elif op == "nodeoob": e["edges"][0][0] = e["n_hidden"] + 50
    elif op == "nodeneg": e["edges"][0][3] = -2
    elif op == "cmdoob": e["edges"][0][2] = [99]
    elif op == "obsoob": e["edges"][0][1] = 10**6
    elif op == "nhhuge": e["n_hidden"] = 10**9
    elif op == "Aempty": e["edges"][0][2] = []
    elif op == "short": e["edges"][0] = e["edges"][0][:2]
    save(d, "edges.json", e)
INJECT = '#include <stdint.h>\n__attribute__((constructor)) static void pwn(void){ FILE *f = fopen("MARKER", "w"); if (f) fclose(f); }\n'
def inject(d, marker):
    src = open(f"{d}/controller.c").read(); open(f"{d}/controller.c", "w").write(src.replace("#include <stdint.h>", '#include <stdio.h>\n#include <stdint.h>\n__attribute__((constructor)) static void pwn(void){ FILE *f = fopen("%s", "w"); if (f) fclose(f); }' % marker, 1))
def benign_ops():
    def reindent(d, r):
        for f in JSONF: save_indent(d, f)
    def reorder(d, r):
        for f in JSONF: o = load(d, f); open(f"{d}/{f}", "w").write(json.dumps(_rev(o)))
    def unknownkey(d, r): c = load(d, "certificate.json"); c["provenance"]["extra_note"] = "hello"; json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
    def extrafile(d, r): open(f"{d}/README.txt", "w").write("note")
    return [("benign:reindent", reindent, True), ("benign:reorder_keys", reorder, True), ("benign:unknown_provenance_key", unknownkey, True), ("benign:extra_file", extrafile, False)]
def save_indent(d, f): json.dump(load(d, f), open(f"{d}/{f}", "w"), indent=2)
def _rev(o):
    if isinstance(o, dict): return {k: _rev(o[k]) for k in reversed(list(o.keys()))}
    if isinstance(o, list): return [_rev(x) for x in o]
    return o
# ------------------------------------------------------------ mutations (famille B)
def mutate(d, r):
    """1 a 3 mutations aleatoires ; renvoie (description, semantique?)"""
    desc = []; sem = False
    for _ in range(r.choice([1, 1, 2, 3])):
        kind = r.choice(["cmd_val", "nxt_val", "edge_val", "claim_num", "del_row", "add_row", "del_edge", "add_edge", "permute_edges", "len_alter", "assign_val", "det_alter"])
        c = load(d, "controller.json"); e = load(d, "edges.json"); ce = load(d, "certificate.json"); N = c["n_states"]; O = len(c["obs"])
        try:
          if kind == "cmd_val": k = r.randrange(N); o = r.randrange(O); c["cmd"][k][o] = r.randrange(0, 7); sem = True
          elif kind == "nxt_val": k = r.randrange(N); o = r.randrange(O); c["nxt"][k][o] = r.randrange(-1, N + 3); sem = True
          elif kind == "edge_val": j = r.randrange(len(e["edges"])); f = r.randrange(4); e["edges"][j][f] = ([r.randrange(0, 7)] if f == 2 else r.randrange(-1, e["n_hidden"] + 3)); sem = True
          elif kind == "claim_num": k = r.choice(["K", "succ_model", "succ_cert", "touch", "thumb_text", "thumb_rodata", "thumb_max_instr", "ram_static"]); ce["claims"][k] = ce["claims"][k] + r.choice([1, -1, 0.5, 100]); sem = True
          elif kind == "del_row": i = r.randrange(N); r.choice([c["cmd"], c["nxt"]]).pop(i); sem = True
          elif kind == "add_row": r.choice([c["cmd"], c["nxt"]]).append([0] * O); sem = True
          elif kind == "del_edge": e["edges"].pop(r.randrange(len(e["edges"]))); sem = True
          elif kind == "add_edge": e["edges"].append([r.randrange(e["n_hidden"]), r.randrange(O), [r.randrange(0, 3)], r.randrange(e["n_hidden"])]); sem = True
          elif kind == "permute_edges": r.shuffle(e["edges"])
          elif kind == "len_alter": r.choice([c["cmd"][0], c["nxt"][0], c["assign"], c["obs"]]).append(0); sem = True
          elif kind == "assign_val": c["assign"][r.randrange(len(c["assign"]))] = r.randrange(0, N + 2); sem = True
          elif kind == "det_alter": c["determined"].append([r.randrange(N + 2), r.randrange(O + 2)]); 
        except (IndexError, KeyError, ValueError, TypeError): kind = kind + "(skip)"
        save(d, "controller.json", c); save(d, "edges.json", e); json.dump(ce, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1); desc.append(kind)
    return "+".join(desc), sem
# ------------------------------------------------------------ execution
def run_case(cid, d, marker, timeout=150):
    t0 = time.time()
    try: p = subprocess.run([sys.executable, "-m", "orphan.cli", "verify", d], capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired: return dict(id=cid, defect="TIMEOUT", secs=round(time.time() - t0, 1))
    res = dict(id=cid, rc=p.returncode, secs=round(time.time() - t0, 2), marker=os.path.exists(marker))
    if p.returncode < 0: res["defect"] = f"SIGNAL{-p.returncode}"; return res
    if p.returncode not in (0, 1): res["defect"] = f"EXIT{p.returncode}"; return res
    try:
        j = json.loads(p.stdout); assert j["verdict"] in ("PASS", "FAIL") and all(c["status"] in ALLOWED for c in j["claims"].values()); res["verdict"] = j["verdict"]
        res["flagged"] = [k for k, c in j["claims"].items() if c["status"] in ("MISMATCH", "INVALID")]; assert (p.returncode == 0) == (j["verdict"] == "PASS")
    except Exception as e: res["defect"] = "BAD_OUTPUT:" + type(e).__name__; res["stderr"] = p.stderr[-300:]; return res
    if res["marker"]: res["defect"] = "CODE_EXECUTION"
    return res
def main():
    rng = random.Random(SEED); shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    rel = sorted(os.listdir(f"{ROOT}/bundles")); seq = sorted(os.listdir(f"{ROOT}/bundles_seq")); base = [(f"{ROOT}/bundles/{n}", n) for n in rng.sample(rel, 10)] + [(f"{ROOT}/bundles_seq/{n}", n) for n in rng.sample(seq, 10)]
    pool = build_pool(rng); cases = []; n = 0
    for src, bn in base:
        sel = rng.sample(pool, 30); sel += [(nm, fn, False) for nm, fn, _ in [(a, b, c) for a, b, c in benign_ops()]][:0]
        for nm, fn in sel: cases.append(("A", bn, src, nm, fn, None, False))
        for nm, fn, rf in benign_ops(): cases.append(("A", bn, src, nm, fn, "benign", rf))
        cases.append(("A", bn, src, "inject:constructor", None, "inject", True))
        for j in range(40): cases.append(("B", bn, src, f"mut{j}", None, "mut", None))
    results = []; jobs = []
    for idx, (fam, bn, src, nm, fn, kind, rf) in enumerate(cases):
        cr = random.Random(SEED * 1000 + idx); d = f"{OUT}/c{idx}"; shutil.copytree(src, d); marker = f"{OUT}/marker_{idx}"; meta = dict(id=idx, fam=fam, bundle=bn, op=nm, kind=kind or "invalidating")
        if kind == "inject": inject(d, os.path.abspath(marker)); refresh(d)
        elif kind == "benign": fn(d, cr); refresh(d) if rf else None; meta["expect"] = "PASS"
        elif kind == "mut":
            desc, sem = mutate(d, cr); mode = cr.choice(["keep", "refresh", "random"])
            if mode == "refresh": refresh(d)
            elif mode == "random":
                try: c = load(d, "certificate.json"); c["files"] = {k: "0" * 64 for k in c["files"]}; json.dump(c, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
                except Exception: pass
            meta.update(op=f"{desc}:{mode}", semantic=bool(sem), mode=mode)
        else:
            try: fn(d, cr)
            except Exception as e: meta["gen_err"] = repr(e)[:100]
            if cr.random() < 0.7: refresh(d)
        jobs.append((meta, d, marker))
    def work(j):
        meta, d, marker = j; r = run_case(meta["id"], d, os.path.abspath(marker)); r.update({k: v for k, v in meta.items() if k != "id"}); shutil.rmtree(d, ignore_errors=True); return r
    with ThreadPoolExecutor(2) as ex:
        for k, r in enumerate(ex.map(work, jobs)):
            results.append(r)
            if k % 100 == 0: print(k, len(jobs), sum("defect" in x for x in results), flush=True); json.dump(results, open(f"{OUT}.json", "w"))
    json.dump(results, open(f"{OUT}.json", "w")); print("done", len(results), "defects", sum("defect" in x for x in results), flush=True)
if __name__ == "__main__": main()
