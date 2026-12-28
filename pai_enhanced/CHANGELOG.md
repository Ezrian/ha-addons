# 3.8.1-beta.2

- Lecture des indicateurs de mémoire, de programmation, d’alarme active et de stroboscope aux positions du protocole PRT3.
- Fin du délai de sortie sur confirmation du mode par le panneau, même sans événement d’armement par code utilisateur.
- Effacement du mode précédent au désarmement. Une ancienne lecture reçue avant un événement du clavier ne doit plus écraser ce changement pendant la lecture des zones.
- Tests du chemin entre les trames simulées et les messages MQTT. Validation physique en attente.

# 3.8.1-beta.1

- Première version expérimentale du pont PRT3 ASCII avec prise en charge de 57 600 bauds.
