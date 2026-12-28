# Paradox Alarm Interface Enhanced

Version expérimentale réservée aux essais du PRT3 ASCII. La validation sur matériel reste à faire, notamment pour les états d’alarme et la fin du délai de sortie. Garder le clavier physique accessible.

## Préparer un essai

1. Vérifier que le PRT3 est présenté à Home Assistant OS. Une seule application peut utiliser le port série à la fois. Arrêter le pont précédent avant de transférer le périphérique.
2. Régler `PRT3_SERIAL_PORT` sur le chemin indiqué par Home Assistant. Préférer un chemin stable sous `/dev/serial/by-id/` s’il est disponible.
3. Saisir le débit actuel dans `PRT3_SERIAL_BAUD`. L’application propose `57600` par défaut. PAI accepte aussi `9600` et `19200`. Le formulaire accepte un intervalle, puis PAI vérifie la valeur exacte au démarrage.
4. Régler les limites de lecture. `PRT3_MAX_ZONES` correspond au numéro le plus élevé. `LIMITS.zone` permet de filtrer des numéros ou des plages séparés par des virgules.
5. Renseigner les identifiants du courtier MQTT dans les options. Réserver le préfixe MQTT à cette instance. Restreindre l’accès aux commandes aux clients autorisés.
6. Démarrer manuellement et vérifier le débit indiqué dans le journal. Comparer les états reçus aux indications du clavier avant d’activer des automatisations.

## Commandes et confidentialité

Un code saisi dans `PRT3_USER_CODE` est conservé dans les options de l’application. En YAML, le placer entre guillemets pour préserver les zéros initiaux. La saisie à chaque commande reste à développer. Avec un code vide, PAI refuse le désarmement mais peut demander un armement rapide si le panneau le permet.

Ne pas publier les options, les sauvegardes ou les journaux contenant des données personnelles. Pour revenir au pont précédent, arrêter cette application avant de lui retirer le port série.
