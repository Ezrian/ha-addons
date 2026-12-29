# Paradox Alarm Interface Enhanced

Version expérimentale réservée aux essais du PRT3 ASCII. La validation sur matériel reste à faire, notamment pour les états d’alarme et la fin du délai de sortie. Garder le clavier physique accessible.

## Préparer un essai

1. Vérifier que le PRT3 est présenté à Home Assistant OS. Une seule application peut utiliser le port série à la fois. Arrêter le pont précédent avant de transférer le périphérique.
2. Régler `PRT3_SERIAL_PORT` sur le chemin indiqué par Home Assistant. Préférer un chemin stable sous `/dev/serial/by-id/` s’il est disponible.
3. Saisir le débit actuel dans `PRT3_SERIAL_BAUD`. L’application propose `57600` par défaut. PAI accepte aussi `9600` et `19200`. Le formulaire accepte un intervalle, puis PAI vérifie la valeur exacte au démarrage.
4. Régler les limites de lecture. `PRT3_MAX_ZONES` correspond au numéro le plus élevé. `LIMITS.zone` permet de filtrer des numéros ou des plages séparés par des virgules.
5. Renseigner les identifiants du courtier MQTT dans les options. Réserver le préfixe MQTT à cette instance. Restreindre l’accès aux commandes aux clients autorisés.
6. Démarrer manuellement et vérifier le débit indiqué dans le journal. Comparer les états reçus aux indications du clavier avant d’activer des automatisations.

## Passer de la bêta 6 à la bêta 7

Conserver la configuration et les entités MQTT. Vérifier les automatisations qui utilisent `armed_home` ou `armed_away`. Pendant le délai d’entrée, l’état courant devient `pending` (« En attente ») si le PRT3 signale le délai. L’état cible conserve le mode d’armement connu. Une alarme active reste prioritaire.

Après une perte de liaison, PAI attend 5, 5, 8, 16 puis 30 secondes entre les tentatives de reconnexion. Le délai reste à 30 secondes jusqu’à une connexion réussie. L’arrêt de l’application interrompt l’attente. Les commandes d’armement et de désarmement ne sont pas répétées.

## Mise à jour depuis la bêta 5 ou une version antérieure

Conserver les options et les entités MQTT. **Connection uptime** garde son identifiant et adopte la classe `timestamp`. Home Assistant reçoit la date et l’heure de la connexion série réussie en UTC. Cette valeur reste fixe jusqu’à la prochaine connexion. L’interface peut l’afficher en temps relatif.

Avant la mise à jour, vérifier les cartes et les automatisations qui lisent des secondes sur cette entité. Pour une condition « connecté depuis au moins cinq minutes », utiliser par exemple ce modèle en remplaçant l’identifiant par celui de l’entité locale.

```jinja
{% set debut = as_timestamp(states('sensor.prt3_connection_uptime'), none) %}
{{ debut is not none and as_timestamp(now()) - debut >= 300 }}
```

Le message JSON sur `<MQTT_BASE_TOPIC>/diagnostics/prt3` conserve le champ numérique `uptime` pour les clients MQTT existants. Home Assistant lit le champ `connected_since`. Les autres champs incluent désormais `recovered_reads`.

## Vérifier la communication du PRT3

Vérifier la ligne `PAI Enhanced 3.8.1-beta.7` dans le journal au niveau `INFO`. La version de base de PAI reste 3.8.1. Avec `LIMITS.zone` réglé sur `auto`, PAI interroge toutes les zones jusqu’à `PRT3_MAX_ZONES`. Avec une sélection telle que `'1-3,6'`, il demande les libellés et les états de ces quatre zones seulement. Les numéros du panneau sont conservés.

Dans Home Assistant, ouvrir **Paramètres → Appareils et services → MQTT → PRT3**. La version logicielle « PAI Enhanced » identifie le connecteur. Le micrologiciel du module reste inconnu. La section **Diagnostic** contient huit entités.

| Capteur | Valeur |
| --- | --- |
| PAI Status | État de fonctionnement de PAI |
| Connection uptime | Début de la connexion série actuelle |
| Last communication | Heure de la dernière trame valide reçue, hors refus et tampon plein |
| Reconnections | Nombre de reconnexions série réussies après la première connexion |
| Failed reads | Lectures périodiques de partition ou de zone sans réponse exploitable après deux tentatives pour délai dépassé ou tampon plein |
| Recovered reads | Lectures périodiques réussies à la deuxième tentative après un délai dépassé ou un tampon plein |
| Invalid frames | Trames non vides rejetées par le décodeur |
| Last poll duration | Durée du dernier cycle de lecture en secondes, nouvelle tentative comprise |

Les quatre compteurs repartent de zéro au redémarrage de l’application. Si une trame invalide est suivie d’un délai dépassé puis d’une deuxième lecture réussie, **Invalid frames** et **Recovered reads** augmentent chacun de un. **Failed reads** reste inchangé. Un refus explicite termine la demande sans augmenter ces deux compteurs de lecture. Les commandes de contrôle ne sont jamais répétées automatiquement.

Pour suivre la communication, vérifier que **Last communication** avance. Un état conservé dans MQTT peut dater d’un cycle précédent. En cas de doute, vérifier l’état au clavier physique.

## Niveau de journalisation

Dans **Configuration**, régler `LOGGING_LEVEL_CONSOLE` puis enregistrer et redémarrer l’application. Garder `INFO` pour voir le démarrage et les événements. Choisir `WARNING` pour voir les avertissements et les erreurs ou `ERROR` pour ne garder que les erreurs. Réserver `DEBUG` aux diagnostics ponctuels. Les journaux détaillés peuvent contenir des données privées. Un arrêt demandé est signalé au niveau `INFO`, une perte série imprévue au niveau `ERROR`.

## Classes des capteurs par zone

Dans **Configuration**, ouvrir **Classes des capteurs par zone** et ajouter une ligne par groupe. Saisir les numéros du panneau et sélectionner la classe dans la liste. En mode YAML, remplacer uniquement la section `PRT3_ZONE_CLASSES`. Cet exemple fictif attribue la classe porte aux zones 2, 4, 5 et 6, et fenêtre à la zone 10.

```yaml
PRT3_ZONE_CLASSES:
  - zones: '2,4-6'
    device_class: door
  - zones: '10'
    device_class: window
```

Les numéros doivent être compris entre 1 et 192, sans doublons ni plages inversées. PAI vérifie ces règles au démarrage. Les limites de lecture et le filtre `LIMITS.zone` restent indépendants. Utiliser `PRT3_ZONE_CLASSES: []` pour revenir aux classes de la bêta 2.

Enregistrer puis redémarrer l’application pour republier la découverte MQTT. Vérifier la classe de l’entité `open` et l’état du contact dans Home Assistant. Les identifiants uniques, les sujets MQTT et les valeurs publiées restent inchangés.

Une classe modifie la présentation du contact. PAI peut aussi signaler un contact ouvert en cas de sabotage. Vérifier le comportement du détecteur avant de choisir une classe de sécurité ou de modifier une automatisation. La classe `problem` permet de signaler un problème sans en préciser la cause.

## Noms des entités et autoprotection

Depuis la bêta 4, l’appareil porte le nom de la zone et [Home Assistant nomme les entités selon leur classe](https://www.home-assistant.io/integrations/mqtt/#naming-of-mqtt-entities). Pour une zone de mouvement, la fiche en français présente deux capteurs.

- **Mouvement** (`open`) indique l’état du contact.
- **Manipulation** (`tamper`) indique que le panneau signale une atteinte à l’autoprotection de la zone. La disponibilité de ce signal dépend du détecteur, du câblage et de la configuration du panneau.

Pour la mise à jour, conserver les options et les entités MQTT existantes. Un nom personnalisé dans Home Assistant peut continuer à s’afficher. Dans ce cas, vérifier le nom personnalisé dans les paramètres de l’entité. Le nom complet peut aussi inclure le nom de l’appareil selon la vue.

## États attendus au clavier

| Situation | État Home Assistant | Libellé français de Home Assistant 2026.12.4 |
| --- | --- | --- |
| Désarmement confirmé | `disarmed` | Désactivée |
| Délai de sortie signalé par le PRT3 | `arming` | Activation |
| Armement absent confirmé | `armed_away` | Activée (absence) |
| Armement présent confirmé | `armed_home` | Activée (présence) |
| Délai d’entrée signalé par le PRT3 | `pending` | En attente |
| Alarme active | `triggered` | Déclenchée |

Le module doit transmettre le début du délai pour que l’état intermédiaire apparaisse. L’application ne calcule pas de compte à rebours. Un simple message « prêt » ne termine pas le délai.

- **À l’entrée**, le signal `G065N002` active `pending`. La partition peut encore se déclarer armée pendant ce délai. Un désarmement au clavier ou une lecture confirmant le désarmement ramène l’état à `disarmed`.
- **À la sortie**, l’avertissement de retard d’armement `G012N002` laisse l’état inchangé. Si le clavier annule le délai sans signaler l’annulation, une lecture « désarmé » seule ne permet pas de distinguer cette situation d’un délai de sortie encore en cours.
- **Avec plusieurs partitions**, si le PRT3 indique un délai sans préciser la partition concernée (`A255`), PAI demande une nouvelle lecture et évite d’afficher le délai sur toutes les partitions. La lecture peut confirmer le mode d’armement, mais elle ne précise pas le délai.

Lors des essais, comparer le clavier et l’historique Home Assistant pendant les utilisations habituelles. Vérifier aussi le passage du mode présent au mode absent après désarmement. Ne pas provoquer d’alarme pour tester la remontée des états.

## Commandes et confidentialité

Un code saisi dans `PRT3_USER_CODE` est conservé dans les options de l’application. En YAML, le placer entre guillemets pour préserver les zéros initiaux. La saisie à chaque commande reste à développer. Avec un code vide, PAI refuse le désarmement mais peut demander un armement rapide si le panneau le permet.

Ne pas publier les options, les sauvegardes ou les journaux contenant des données personnelles. Pour revenir au pont précédent, arrêter cette application avant de lui retirer le port série.
