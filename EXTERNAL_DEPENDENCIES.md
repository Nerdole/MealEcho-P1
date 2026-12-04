# External dependencies and what each one is trusted for

Nothing in this file has been reviewed by a third party. "Trusted for" means the claim would fail if the item were wrong.

| Dependency | Used for | Trusted for | Checked how |
| --- | --- | --- | --- |
| `cryptography` (Ed25519) | package signature | `authenticity` | not independently checked here; standard library of the Python ecosystem |
| Unicorn (ARM emulation) | emulated Thumb run of the compiled controller | `implementation_thumb` | emulation, not silicon; no board measurement yet |
| clang 18 and `ld.lld` | compile the generated C to Thumb (Cortex-M4 flags in the certificate) | build reproducibility | toolchain string recorded in the certificate |
| `pyelftools` | read ELF sections | size and symbol claims | |
| `python-sat` | satisfiability steps in analyses | some research scripts | |
| `relay6` environment (`relay6.py`) | the finite deterministic domain | all behavioural claims | written by the authors; one dominant environment |

Published theory the work relates to, not relied on for any claim in this repository: automata extraction from recurrent networks, policy extraction, shielding, neural-network verification. No comparison against sources has been done in this repository yet; see the competitive analysis kept outside it.
