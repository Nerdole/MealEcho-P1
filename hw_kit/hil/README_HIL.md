# Démo en boucle (HIL) : contrôleur sur la carte, environnement sur l'ordinateur

**Statut : testé uniquement en émulation (Unicorn, UART factice). Jamais sur une vraie carte.** Les adresses des registres RCC / GPIOA / USART2 viennent de ma connaissance de la famille STM32F4 et ne sont pas vérifiées sur silicium. Si la carte ne répond pas, c'est probablement là qu'il faut regarder.

## Principe
Le `controller.c` du paquet, vérifié et signé, est compilé dans un firmware minimal. L'environnement relay6 tourne sur l'ordinateur et envoie chaque observation à la carte par la liaison série du ST-Link (USART2, PA2/PA3, 115200 8N1, horloge interne 16 MHz). La carte répond par la commande, son nouvel état et le nombre de cycles DWT du seul appel `step`.

## Utilisation (depuis la racine du dépôt)
1. `pip install pyserial` (le build nécessite `clang` et `ld.lld`).
2. `python hw_kit/hil/build_hil.py results_margin/orphan/scoped_d/S0/b0_10_t0 hil_build` : refuse de construire si le paquet n'est pas vérifié PASS avec authenticité VERIFIED (un paquet falsifié ne devient donc jamais un firmware).
3. Flasher `hil_build/hil.elf` avec openocd (voir `hw_kit/run_hw.sh` pour la commande de programmation, sans la partie mesure).
4. `python hw_kit/hil/hil_run.py --bundle results_margin/orphan/scoped_d/S0/b0_10_t0 --port /dev/ttyACM0` (nom du port variable : `ls /dev/tty*` avant/après branchement ; sous Windows `COMx`).
5. Option `--perturb 0.3` : 30 % des observations sont remplacées par une observation hors table ; la carte répond commande 0 et état inchangé, ce qui est le comportement déclaré du contrôleur.

Sans carte : `--elf hil_build/hil.elf --emulate`. Les « temps » affichés sont alors des instructions émulées, jamais des cycles.

## Ce que ça montre / ne montre pas
Montre : la boucle complète observation, automate compilé sur la carte, commande, effet ; accord carte / référence logicielle ; refus d'un paquet falsifié avant flash.
Ne montre pas : un système physique (l'environnement est simulé) ; la validité du modèle de temps (c'est le kit A32bis, `run_hw.sh`).
