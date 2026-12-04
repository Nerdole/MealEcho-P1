"""Tests de orphan.behavior. usage: python -m orphan.test_behavior  (code de retour 0 si tout passe)."""
import os, json, shutil, tempfile
from . import behavior as B
R = "results_margin/orphan/bundles_a42"; SEQ = "results_margin/orphan/bundles_seq"


def ok(c, m):
    print(("PASS " if c else "FAIL ") + m); return bool(c)


def main():
    r = []
    names = sorted(os.listdir(R)); fps = {B.fingerprint(B.load(os.path.join(R, n)))["fingerprint"] for n in names}
    r.append(ok(len(names) == 6 and len(fps) == 1, "six paquets a42 : une seule empreinte"))
    a, b = B.load(os.path.join(R, "s0_3_t0")), B.load(os.path.join(R, "s109_3_t0"))
    r.append(ok(a["cmd"] != b["cmd"], "tables brutes differentes entre s0 et s109"))
    r.append(ok(B.diff(a, b)["verdict"] == "EQUIVALENT", "diff s0 / s109 : EQUIVALENT"))
    t = tempfile.mkdtemp(); d = os.path.join(t, "alt"); shutil.copytree(os.path.join(R, "s0_3_t0"), d)
    j = json.load(open(d + "/controller.json")); j["cmd"][2][1] = 0; json.dump(j, open(d + "/controller.json", "w"))
    x = B.diff(a, B.load(d)); shutil.rmtree(t)
    r.append(ok(x["verdict"] == "DIFFERENT" and len(x["shortest_distinguishing_input"]) == 2, "copie alteree : DIFFERENT, sequence de 2 observations"))
    k = lambda tag, th: {B.fingerprint(B.load(os.path.join(SEQ, n)))["fingerprint"] for n in os.listdir(SEQ) if n.split("_")[1] in tag and n.endswith("_" + th)}
    r.append(ok(len(k({"0", "1", "2", "3"}, "t0")) == 1, "tache first, theta 0 : une machine"))
    r.append(ok(len(k({"4", "5", "6", "7"}, "t0")) == 1, "tache parity, theta 0 : une machine"))
    r.append(ok(len(k({"8", "9", "10", "11"}, "t0")) == 1, "tache echo3, theta 0 : une machine"))
    r.append(ok(len(k({"4", "5", "6", "7"}, "q25")) == 4, "tache parity, quantile 25 : 4 machines"))
    raise SystemExit(0 if all(r) else 1)


if __name__ == "__main__": main()
