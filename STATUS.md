# Status

Last updated: 2026-12-03. Rule used throughout: a result is *shown* only if a command in this repository recomputes it; everything else is a hypothesis or an open item.

## Shown (recomputable here)
| Item | Result | Where | Caveat |
| --- | --- | --- | --- |
| Package verification | frozen verifier, `orphan verify`, PASS on the demo package | `results_margin/orphan/scoped_d/S0/b0_10_t0` | one environment (`relay6`) |
| Tamper detection (A46) | 235/240 vs 40/240 with signature and integrity only | `prereg_next_domain.md` | faults designed by the authors |
| Scope falsification (A50) | 745/745 simulated falsifications detected, 0 false positives on 180 | same | simulated by the authors |
| Disturbance falsification (A58) | 1 720/1 720 simulated, 0 false positives on 268 | same | H3 open: GRU weights not in this repository |
| Certifiable domain (A51) | median maximal certifiable domain 21.7 % (8.1 to 33.3) | same | |
| Behaviour fingerprint and diff | six `first` packages share one canonical machine; 72 packages on `first`, `parity`, `echo3` give one machine per task in exact mode, 4 machines on `parity` in tolerant mode | `python -m orphan.test_behavior` | the task defines the machine (3, 2 and 8 states), so agreement in exact mode is expected; one architecture; does not check signatures |
| Static Explorer | one HTML file, four tabs, provenance label on each number | `examples/explorer_first_task.html`, `python -m orphan.explore` | tabs use different domains (`first`, `relay6`, Taxi); verdicts are replayed at generation time, not computed by the page |
| Reproduction guard (A57) | PASS, step A55 skipped (declared), 2 min 32 s | `python -m orphan.reproduce` | needs `results_margin/rl18/gru_0.npz` for A55; `freeze-check` runs without its golden test (needs the private test key, kept out of this repository), so the frozen-perimeter hash check is partial |

## Failed or negative, kept on purpose
- First public domain (Taxi), pre-registered failure (A43).
- A56: no robust intermediate threshold.
- A55: flash +205 %, modelled cycle bound +0 % (cap 37): a model, not a measurement.

## Not done (do not infer these)
- No measurement on a board. Kit: `hw_kit/` (A32bis), never run on hardware. Loop demo: `hw_kit/hil/` tested in emulation only; register addresses not verified on silicon.
- No external reader or reproducer yet (kit: `external_reader_kit/`).
- No physical system. No customer, partner or pilot.
- Producer and verifier are the same code base: the verification is not independent.
- Generalisation outside the studied regime (GRU to automaton, finite deterministic environment) is not tested.
- No regulatory or standards claim of any kind.

## Open items
- H3: re-attach the GRU weights (`results_margin/rl18/gru_0.npz`).
- A49 raw result file: only an addendum is indexed.
- Choice of license and of what code is published.
