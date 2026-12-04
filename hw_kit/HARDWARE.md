# Kit de validation matérielle du modèle de temps (Addendum 45 / A32bis)

**Statut** : le firmware est construit et son harnais a été exécuté dans un émulateur avec périphériques factices (test de fumée : il tourne jusqu'au bout et remplit correctement la structure de résultats). **Il n'a jamais tourné sur une vraie carte** : aucun temps n'a été mesuré. Le protocole et les critères sont dans `prereg_next_domain.md` (Addendum 45), figés avant toute mesure.

## Matériel
Une carte STM32F4 avec ST-Link intégré, par exemple NUCLEO-F446RE, NUCLEO-F411RE ou STM32F4DISCOVERY (F407). Tous ont un cœur Cortex-M4, au moins 128 Ko de RAM (adresse 0x20000000) et 512 Ko de flash. Je n'ai pas vérifié prix ni disponibilité. Les registres de latence de flash et d'accélérateur ART utilisés (FLASH_ACR à 0x40023C00 : latence bits 3:0, prefetch bit 8, cache instructions bit 9, cache données bit 10) viennent de ma connaissance de la famille F4 : le firmware relit ACR et le relevé sera déclaré NON CONCLUANT si la valeur relue ne correspond pas, donc une erreur de ma part ne produira pas un faux résultat.

## Outils
`openocd` (et un câble USB). Rien d'autre n'est nécessaire : l'image `firmware.elf` est déjà construite (compilation identique à celle des contrôleurs certifiés : `clang --target=thumbv7em-none-eabi -mcpu=cortex-m4 -Os ...`).

## Exécution
1. Brancher la carte en USB (sans autre montage). Ne pas la faire fonctionner sous débogueur interactif, ne pas modifier l'horloge : la mesure suppose l'état de reset (oscillateur interne 16 MHz, interruptions masquées par le firmware).
2. Dans ce dossier : `./run_hw.sh` (ou `./run_hw.sh board/stm32f4discovery.cfg` pour la Discovery). Le script programme la carte, la laisse tourner 20 s, la met en pause et copie la zone de résultats dans `hw_results.bin`.
3. Si le script se termine sur une erreur de connexion, vérifier le câble et le nom du fichier de carte d'OpenOCD.
4. Me renvoyer : `hw_results.bin`, `openocd_log.txt`, le modèle exact de la carte, la référence imprimée sur le microcontrôleur si lisible, et si possible la tension d'alimentation (USB, ~5 V → 3,3 V).
5. Je lance l'analyse (`python -m orphan.hw.analyze_hw hw_kit hw_results.bin`) et j'applique le critère pré-enregistré, sans le modifier.

## Ce que le résultat pourra dire
- **NON RÉFUTÉ** : sur cette carte, ces 12 contrôleurs, ces configurations, le temps mesuré (différentiel avec une fonction vide) ne dépasse pas la borne du modèle. Cela autorise le mot « borne validée » sous ces hypothèses, pas « WCET garanti » en général.
- **RÉFUTÉ** : le modèle sous-estime au moins un cas ; l'écart est rapporté tel quel, et la révision du modèle sera un nouvel addendum.
- **NON CONCLUANT** : un contrôle d'intégrité a échoué (compteur de cycles, relecture de ACR, écart fonctionnel, mesure incomplète). Refaire la mesure ou corriger l'installation.
Ce qui n'est pas couvert : interruptions, DMA, autre microcontrôleur (même cœur M4 mais autre accélérateur flash), autre fréquence, autre compilateur.
