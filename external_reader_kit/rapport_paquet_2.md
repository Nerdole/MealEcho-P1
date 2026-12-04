# Package verified

`paquet_2`

## Verifie

- ✓ Signature valide pour la cle fournie
- ✓ Schema : structure du paquet conforme a la specification
- ✓ Integrite : fichiers conformes aux empreintes declarees
- ✓ C = tables : le code C est regenere a l'identique depuis les tables
- ✓ Thumb = C : le binaire Cortex-M4 compile depuis le C se comporte comme le C (emulation)
- ✓ Minimalite pour les aretes declarees [UNSAT a K-1=2]
- ✓ Fonction : controle fonctionnel du verificateur reussi sur le modele declare
- ✓ Aretes : controleur conforme a la table d'aretes declaree
- ✓ Aucune dependance interdite dans le code C
- ✓ Compilation hote conforme
- ✓ Verification executee dans un travailleur confine

## Portée (domaine de vérification D)

- ✓ Portee verifiee : D = 6 departs listes (empreinte 0d5719b72495) ; fermeture recalculee par parcours exhaustif depuis D : NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN ; protocole A50-1 ; hypotheses : environnement fini et deterministe ; observation = env.out(etat) ; atteignabilite exhaustive du graphe produit, sans horizon ; observation inconnue du controleur : commande 0, etat inchange (cellule non declaree) ; portee limitee aux departs listes dans domain.starts

## Bornes de preuve

- ⚠ Fermeture NON certifiee sur le domaine D declare (6 departs) : des cellules non declarees sont atteintes depuis D (statut NOT_CERTIFIED_OUTSIDE_CONSTRAINED_DOMAIN) ; la fermeture certifiee pour les departs de l'environnement du verificateur ne s'etend pas a D
- ⚠ Timing : modele statique de borne de cycles, non valide sur materiel (borne calculee : W=0 28 cycles, W=5 98 cycles)
- ⚠ Fidelite a la politique apprise : non verifiable depuis le paquet (necessite le modele)
- ⚠ Generalisation : non etablie

## Ce que ce rapport ne dit pas

- Ce rapport ne dit pas que le comportement est garanti hors des aretes declarees.
- Il ne dit pas que la borne de cycles est mesuree sur silicium (protocole A45 pret, mesure non faite).
- La cle fournie n'est pas authentifiee par une racine de confiance (cles de test) : la signature prouve la coherence avec cette cle, pas l'identite de l'auteur.
- Aucune revue independante n'a ete realisee.
- Il ne dit pas que le domaine de verification D (departs) correspond aux departs reels du systeme : c'est une question d'integration, hors du verificateur.

_Verificateur v1.0, 0.3 s_