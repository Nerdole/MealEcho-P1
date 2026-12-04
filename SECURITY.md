# Security

Mealecho is a research prototype. Do not use it to qualify software for a system where failure matters.

## Reporting a problem
- A way to make a modified package pass `orphan verify`: open an issue with the *Falsification report* template, or, if you prefer not to disclose it publicly, use GitHub's private vulnerability reporting on this repository once it is enabled (not enabled yet: set before the repository is made public).
- Do not send private keys. No private signing key is in this repository or its history; the packages are signed with the keys whose public halves are in `results_margin/orphan/keys/`.

## What is exposed
- The verifier reads package files, regenerates and compiles C, and runs the result in a confined worker (`orphan/verify/sandbox.py`). Package files are untrusted input. Fuzzing in `orphan/fuzz/` covers the file formats; it does not cover the whole path.
- `orphan.behavior` and `orphan.explore` only read JSON files; they do not verify signatures.
- Signatures prove consistency with a given key, not that the key is trustworthy (see `orphan/verify/truststore.py`).
