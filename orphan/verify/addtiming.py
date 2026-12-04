"""Ajoute les revendications thumb_wcet_w0/w5 a un paquet (invalide une eventuelle signature : a re-signer)."""
import json, sys, tempfile, os
from ..compilation.c import generate_c
from ..target.cortexm import build
from ..target import timing
from .heavy import build_controller
def add_timing(d):
    cert = json.load(open(f"{d}/certificate.json")); cd = json.load(open(f"{d}/controller.json")); name = cert["name"]
    res, err = build(generate_c(build_controller(cd), name), name, tempfile.mkdtemp())
    for k, w in (("thumb_wcet_w0", 0), ("thumb_wcet_w5", 5)): cert["claims"][k] = timing.model(res[1], name + "_step", w)["bound"]
    json.dump(cert, open(f"{d}/certificate.json", "w"), sort_keys=True, indent=1)
if __name__ == "__main__": add_timing(sys.argv[1])
