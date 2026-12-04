# results_margin

Generated data, not hand-written code.

- `orphan/bundles*`, `orphan/scoped*`, `orphan/bundles_a42` : packages (`certificate.json`, `controller.json`, `edges.json`, `controller.c`, `signature.json`) produced by the experiment campaigns. Each folder is one package.
- `orphan/*.json` : stored result files that the analyses recompute and compare (`python -m orphan.reproduce`).
- `taxi/` : packages of the first public domain (Taxi), a pre-registered failure (A43).
- `orphan/keys/` : **public** keys only. Private signing keys are never committed.

These files exist so that the counts in `STATUS.md` can be replayed. Nothing here is a claim by itself.
