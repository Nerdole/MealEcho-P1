# Package verified

`results_margin/taxi/bundles/taxi_B_200`

## Verifie

- ✓ Signature valide pour la cle fournie
- ✓ Schema : structure du paquet conforme a la specification
- ✓ Integrite : fichiers conformes aux empreintes declarees
- ✓ C = tables : le code C est regenere a l'identique depuis les tables
- ✓ Thumb = C : le binaire Cortex-M4 compile depuis le C se comporte comme le C (emulation)
- ✓ Minimalite pour les aretes declarees [K = 1]
- ✓ Fonction : controle fonctionnel du verificateur reussi sur le modele declare
- ✓ Fermeture : controle de fermeture du verificateur reussi sur le modele declare
- ✓ Aretes : controleur conforme a la table d'aretes declaree
- ✓ Aucune dependance interdite dans le code C
- ✓ Compilation hote conforme
- ✓ Verification executee dans un travailleur confine

## Bornes de preuve

- ⚠ Timing : modele statique de borne de cycles, non valide sur materiel (borne calculee : W=0 16 cycles, W=5 61 cycles)
- ⚠ Fidelite a la politique apprise : non verifiable depuis le paquet (necessite le modele)
- ⚠ Generalisation : non etablie

## Ce que ce rapport ne dit pas

- Ce rapport ne dit pas que le comportement est garanti hors des aretes declarees.
- Il ne dit pas que la borne de cycles est mesuree sur silicium (protocole A45 pret, mesure non faite).
- La cle fournie n'est pas authentifiee par une racine de confiance (cles de test) : la signature prouve la coherence avec cette cle, pas l'identite de l'auteur.
- Aucune revue independante n'a ete realisee.

_Verificateur v1.0, 0.3 s_