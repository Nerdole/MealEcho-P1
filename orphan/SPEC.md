# Orphane — spécification v1.0 (gel d'architecture, Addendum 33)

## 1. Chaîne
Politique → modèle comportemental → contrôleur compilé → certificat → paquet (signé) → `orphan verify`.
Le vérificateur ne dépend ni du GRU, ni de l'extraction, ni de l'extracteur K_fid ; il ne compile jamais le `controller.c` du paquet (il régénère le C depuis `controller.json`).

## 2. Paquet (répertoire)
Fichiers : `certificate.json`, `controller.json`, `edges.json`, `controller.c` ; optionnel : `signature.json`.
Bornes : chaque fichier ≤ 5 000 000 octets ; états ≤ 256 ; observations ≤ 512 ; arêtes ≤ 100 000 ; états cachés ≤ 100 000 ; commandes ≤ 16.

## 3. Certificat (`certificate.json`)
Champs de premier niveau : `name` (identifiant C), `env`, `claims`, `files`, `provenance`, et optionnellement `format_version` (entier ; absent = paquet hérité ; seule la valeur 1 est acceptée).
`env` : `backend` (`relay6` ou `seqmem2`) et le paramètre de l'environnement (`seed` pour relay6 ; `idx` et `which` pour seqmem2).
`files` : empreintes sha256 de `controller.c`, `controller.json`, `edges.json`.
`provenance` : `note`, `policy_weights_sha256`.
`claims` : `K`, `n_commands`, `succ_model`, `succ_cert`, `touch`, `closure_status`, `theta`, `thumb_text`, `thumb_rodata`, `ram_static`, `thumb_max_instr`, `cflags`, `toolchain`, `generalization` ; optionnels `thumb_wcet_w0`, `thumb_wcet_w5` (entiers).

## 4. Sortie du vérificateur
`{verdict, claims, seconds, verifier_version, formats_supported, format_version_seen}` ; `verdict` ∈ {PASS, FAIL} ; PASS ssi aucune revendication n'est MISMATCH ou INVALID. Aucune exception ne sort : toute erreur interne devient `internal_error` INVALID.
Revendications (nom → rôle) : `authenticity` (signature), `schema`, `integrity` (empreintes), `c_regeneration`, `fidelity_edges`, `no_forbidden_deps`, `sandbox` (isolement du travailleur), `function`, `closure`, `compilation_host`, `implementation_thumb`, `minimality` (UNSAT à K−1), `timing` (borne de cycles), `fidelity_to_policy`, `generalization`, `internal_error`.
Statuts : `VERIFIED`, `MISMATCH`, `INVALID`, `SKIPPED_TOOL_MISSING`, `NOT_RECHECKED_TIMEOUT`, `NOT_VERIFIABLE_FROM_BUNDLE`, `NOT_TESTED`, `NOT_CHECKED_NO_TRUSTED_KEY`, `SKIPPED_NO_SANDBOX_REQUESTED`, `NOT_CLAIMED_COMPUTED`.

## 5. CLI
`python -m orphan.cli verify PAQUET [--pubkey FICHIER] [--no-sandbox]` ; code de sortie 0 = PASS, 1 = FAIL. `verify` accepte aussi `--trust-store FICHIER [--at AAAA-MM-JJ]` (incompatible avec `--pubkey`, voir section 6bis). `keygen PREFIXE`, `sign PAQUET CLE_PRIVEE [--signed-at AAAA-MM-JJ]`, `freeze-make CLE_PRIVEE`, `freeze-check --pubkey CLE [--no-golden]`.

## 6. Signature
Ed25519 ; `signature.json` = `{alg, key_id, payload, signature}` (aucun autre champ) ; `key_id` = sha256 de la clé publique brute ; la charge utile canonique contient la version, le nom, le `key_id` et les sha256 de `controller.json`, `edges.json`, `controller.c`, `certificate.json`.

## 6bis. Trust store (v1.1, évolution compatible)
`trust.json` = `{version: 1, keys: [{key_id, alg: ed25519, public_key_b64, label, status: active|revoked, not_before?, not_after?}]}`, aucun autre champ. Échec fermé : toute violation (version, champs, doublons, `key_id` ≠ sha256 de la clé, dates invalides, not_before > not_after, > 256 clés, fichier > 1 Mo) rend `authenticity` INVALID. Politique : `key_id` absent du magasin → MISMATCH ; clé `revoked` → MISMATCH (quelle que soit la date) ; date de vérification (`--at`, défaut : date UTC du jour) hors [not_before, not_after] → MISMATCH. L'expiration et la révocation s'appliquent à la date de vérification, pas à celle de signature (pas d'horodatage). Le magasin n'est pas authentifié : sa provenance relève de l'opérateur.

## 6ter. Signature v2 et horodatage déclaré (v1.2, évolution compatible)
Charge utile de version 2 = charge utile v1 + `signed_at` (date UTC `AAAA-MM-JJ`) ; produite par `sign PAQUET CLE --signed-at DATE` ; sans l'option, la signature reste v1. Une signature v1 est vérifiée comme avant. Pour une signature v2 : `signed_at` invalide → INVALID ; `signed_at` postérieure à la date de vérification (`--at`) → MISMATCH ; en mode trust store, la fenêtre [not_before, not_after] de la clé s'applique à `signed_at` (en v1 : à la date de vérification) ; une clé `revoked` est rejetée quelle que soit la date. La charge utile doit être exactement celle reconstruite.
**Limite essentielle** : `signed_at` est une déclaration du signataire, pas une preuve de temps. Le détenteur d'une clé non révoquée peut antidater un paquet pour le faire accepter malgré l'expiration de la clé (démontré, Addendum 35, W4). L'horodatage ne protège que contre l'usage involontaire d'une clé échue ; une preuve de temps exige un tiers (horodatage RFC 3161, journal de transparence), hors périmètre. Une signature v2 est donc, face à une clé expirée, moins stricte qu'une signature v1.

## 7. Règle de compatibilité
Évolution COMPATIBLE : vecteurs dorés (`orphan/freeze/golden.json`) reproduits à l'identique et paquets v1 valides toujours PASS ; elle régénère le manifeste (version mineure). Sinon INCOMPATIBLE : nouvel addendum et version majeure.

## 8. Limites
Spécification écrite par le même auteur que le code ; le gel par empreintes détecte la dérive, pas une modification malveillante accompagnée du manifeste ; la fidélité des arêtes au GRU n'est pas vérifiable depuis le paquet.

## Note de version 1.3 (Addendum 43)
Backend d'environnement `taxi` ajouté (clé `idx` entière, 0 à 3) ; borne d'observations portée de 256 à 512. Règle de compatibilité respectée : vecteurs d'or inchangés, bundles v1 existants toujours PASS.
