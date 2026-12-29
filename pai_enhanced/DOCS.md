# Paradox Alarm Interface Enhanced

Version expérimentale réservée aux essais du PRT3 ASCII. La validation sur matériel reste à faire, notamment pour les états d’alarme et la fin du délai de sortie. Garder le clavier physique accessible.

## Préparer un essai

1. Vérifier que le PRT3 est présenté à Home Assistant OS. Une seule application peut utiliser le port série à la fois. Arrêter le pont précédent avant de transférer le périphérique.
2. Régler `PRT3_SERIAL_PORT` sur le chemin indiqué par Home Assistant. Préférer un chemin stable sous `/dev/serial/by-id/` s’il est disponible.
3. Saisir le débit actuel dans `PRT3_SERIAL_BAUD`. L’application propose `57600` par défaut. PAI accepte aussi `9600` et `19200`. Le formulaire accepte un intervalle, puis PAI vérifie la valeur exacte au démarrage.
4. Régler les limites de lecture. `PRT3_MAX_ZONES` correspond au numéro le plus élevé. `LIMITS.zone` permet de filtrer des numéros ou des plages séparés par des virgules.
5. Renseigner les identifiants du courtier MQTT dans les options. Réserver le préfixe MQTT à cette instance. Restreindre l’accès aux commandes aux clients autorisés.
6. Démarrer manuellement et vérifier le débit indiqué dans le journal. Comparer les états reçus aux indications du clavier avant d’activer des automatisations.

## Saisie du code dans Home Assistant

L’option **Demander le code dans Home Assistant** est désactivée par défaut. Elle s’applique à toutes les partitions. Les entités existantes conservent leurs identifiants et leurs sujets MQTT.

| Option | Armement | Désarmement |
| --- | --- | --- |
| Désactivée avec code enregistré | Code enregistré | Code enregistré |
| Désactivée sans code enregistré | Armement rapide si le panneau l’autorise | Refusé |
| Activée | Code saisi à chaque demande | Code saisi à chaque demande |

**Avant d’activer la saisie**, vérifier qui peut lire et publier sur les sujets de commande. Le [clavier numérique de Home Assistant](https://www.home-assistant.io/integrations/alarm_control_panel.mqtt/#configurations-with-remote-code-validation) envoie le code dans le message MQTT. La connexion par défaut de l’application au courtier sur le port 1883 est en clair. Réserver ce mode à un environnement de confiance. Les abonnements MQTT, les traces d’automatisation et les journaux de débogage MQTT de Home Assistant peuvent exposer le code.

1. Vérifier les automatisations. Une commande sans code sera refusée, même si un code est enregistré. Les automatisations doivent fournir le code sous forme de texte pour préserver les zéros initiaux.
2. Dans **Configuration**, activer **Demander le code dans Home Assistant** (`PRT3_PROMPT_FOR_CODE: true` en YAML). Garder la découverte MQTT activée. Vider **Code utilisateur du panneau** pour retirer l’ancien code des options. L’activation seule l’ignore et le laisse enregistré.
3. Enregistrer et redémarrer l’application. Ouvrir l’entité d’alarme habituelle dans Home Assistant et vérifier que le clavier numérique apparaît. Garder le clavier physique accessible.
4. Lors d’une utilisation normale, saisir le code du panneau, zéros initiaux compris. PAI transmet une seule fois les 1 à 6 chiffres saisis. Vérifier l’état au clavier physique. En cas de refus ou d’absence de réponse, PAI ne répète pas la commande et ne tente aucun autre code.

Pour revenir au fonctionnement précédent, désactiver l’option, rétablir le code enregistré si nécessaire, puis enregistrer et redémarrer l’application.

## Utilisateurs dans le journal

Au niveau `INFO`, PAI affiche le nom enregistré dans le panneau pour chaque événement qui identifie un utilisateur. Si plusieurs personnes utilisent le même code, elles apparaissent sous le même nom.

Dans **Configuration → Dernier numéro d’utilisateur à lire** (`PRT3_MAX_USERS`), conserver la valeur actuelle si elle couvre déjà les utilisateurs voulus. Pour inclure l’utilisateur 008, choisir au moins 8. La valeur 0 désactive la lecture des noms. Après une modification, enregistrer et redémarrer l’application.

Avec un utilisateur fictif nommé Camille, le journal peut afficher ces lignes.

```text
PRT3 system event: G005N003A000 - code entered, user: Camille (#003)
PRT3 system event: G010N003A001 - partition 1 armed, user: Camille (#003)
PRT3 system event: G014N003A001 - partition 1 disarmed, user: Camille (#003)
```

La ligne `G005` indique uniquement une saisie de code. Elle peut provenir du clavier physique et rester sans confirmation d’armement ou de désarmement. PAI utilise le numéro transmis avec chaque événement pour éviter d’attribuer une action à la dernière personne ayant saisi un code.

Si le nom est absent, entièrement numérique ou illisible, PAI affiche le numéro seul, par exemple `#003`. Les nouveaux libellés restent dans le journal local. PAI ne les ajoute ni aux résultats de commande ni aux événements bruts MQTT. Masquer les noms avant de partager le journal.

## Délai de sortie

Dans **Configuration → Délai de sortie (secondes)**, saisir la durée du décompte du clavier. Pour deux minutes, garder **120**. Enregistrer et redémarrer l’application. Cette valeur s’applique à toutes les partitions. Chaque partition suit son propre décompte. Le réglage ne modifie pas la programmation du panneau.

Le [guide ASCII du PRT3](https://paradox.ee/wp-content/uploads/2024/02/ASCII.pdf#page=21) distingue le mode présence (`G064N002`) du début du délai de sortie (`G065N001`). Le module peut déjà indiquer le mode présence pendant le décompte. Il ne transmet pas le temps restant.

Quand PAI reçoit `G065N001`, Home Assistant affiche « Activation ». Une confirmation d’armement ou de désarmement met fin à l’attente. Une alarme active reste prioritaire. Si la confirmation manque, PAI attend la durée configurée puis vérifie l’état du panneau. Sans réponse valide, l’écoulement du temps seul ne suffit pas à afficher « Activée ».

En YAML, `PRT3_EXIT_DELAY` accepte un nombre entier de 0 à 999 secondes. La valeur `0` permet de se fier à la première lecture. Une valeur trop courte peut faire apparaître « Activée » avant la fin du décompte au clavier.

## Délai de confirmation des commandes

Dans **Configuration → Délai de confirmation des commandes (ms)**, choisir le temps maximal accordé au module PRT3 pour répondre à un armement ou à un désarmement. La valeur par défaut est de **2 000 ms** (2 secondes). En YAML, `PRT3_COMMAND_TIMEOUT_MS` accepte un nombre entier de 1 à 30 000. Enregistrer et redémarrer l’application.

Ce délai s’applique avec ou sans saisie du code dans Home Assistant. PAI cesse d’attendre dès la réponse. Ce réglage ne change ni le décompte du clavier ni le délai de sortie. Une valeur trop élevée peut retarder les lectures suivantes si le module ne répond pas.

| Journal | Signification |
| --- | --- |
| `accepted` | Le module a répondu `&OK`. Le délai de sortie peut encore être en cours. |
| `refused` | La commande a été refusée, par exemple avec `&fail` ou lorsque la mémoire tampon du module est pleine. |
| `unconfirmed` | La réponse attendue manque. Le panneau peut avoir exécuté la commande. PAI demande une lecture de son état sans renvoyer la commande. |

## Vérifier la communication du PRT3

Vérifier la ligne `PAI Enhanced 3.8.1-beta.12` dans le journal au niveau `INFO`. La version de base de PAI reste 3.8.1. Avec `LIMITS.zone` réglé sur `auto`, PAI interroge toutes les zones jusqu’à `PRT3_MAX_ZONES`. Avec une sélection telle que `'1-3,6'`, il demande les libellés et les états de ces quatre zones seulement. Les numéros du panneau sont conservés.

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

## Numéro de zone et nom de l’appareil

Dans **Paramètres → Appareils et services → MQTT**, ouvrir la fiche d’un appareil de zone. Dans les informations de l’appareil, **Zone (017)** correspond à la zone 17 du panneau. Le numéro conserve ses trois chiffres, même si certaines zones sont exclues des lectures.

PAI publie ce numéro dans le champ MQTT `model_id` lors de la découverte. Le modèle reste `Zone`. Le nom de l’appareil, les identifiants et les sujets MQTT sont conservés. Aucun capteur supplémentaire n’est créé.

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

Le module doit transmettre le début du délai pour que l’état intermédiaire apparaisse. Si l’application démarre en cours de décompte, une lecture seule ne permet pas de le reconstituer. Un simple message « prêt » ne termine pas le délai.

- **À l’entrée**, le signal `G065N002` active `pending`. La partition peut encore se déclarer armée pendant ce délai. Un désarmement au clavier ou une lecture confirmant le désarmement ramène l’état à `disarmed`.
- **À la sortie**, l’avertissement de retard d’armement `G012N002` laisse l’état inchangé. Si une lecture « armé » est suivie d’une lecture « désarmé », PAI reconnaît l’annulation. Si toutes les lectures indiquent « désarmé » et qu’aucun événement ne confirme l’annulation, PAI attend la fin du délai configuré pour vérifier à nouveau.
- **Avec plusieurs partitions**, si le PRT3 indique un délai sans préciser la partition concernée (`A255`), PAI demande une nouvelle lecture et évite d’afficher le délai sur toutes les partitions. La lecture peut confirmer le mode d’armement, mais elle ne précise pas le délai.

Lors des essais, comparer le clavier et l’historique Home Assistant pendant les utilisations habituelles. Vérifier aussi le passage du mode présent au mode absent après désarmement. Ne pas provoquer d’alarme pour tester la remontée des états.

## Commandes et confidentialité

Un code saisi dans `PRT3_USER_CODE` est conservé dans les options de l’application. En YAML, le placer entre guillemets pour préserver les zéros initiaux. Un code saisi sur le clavier numérique de Home Assistant sert à une seule commande. PAI ne le recopie ni dans les options, ni dans la découverte MQTT, ni dans les messages de résultat.

Ne pas publier les options, les sauvegardes ou les journaux contenant des données personnelles. Pour revenir au pont précédent, arrêter cette application avant de lui retirer le port série.
