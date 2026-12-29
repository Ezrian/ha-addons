# Paradox Alarm Interface Enhanced

Version expérimentale réservée aux essais du PRT3 ASCII. La validation sur matériel reste à faire, notamment pour les états d’alarme et la fin du délai de sortie. Garder le clavier physique accessible.

**Mise à jour depuis la bêta 12 ou une version antérieure** — lire la [procédure de migration MQTT](#migration-mqtt-des-zones) avant de démarrer. Les appareils et entités des zones changent d’identifiants une fois.

## Préparer un essai

1. Vérifier que le PRT3 est présenté à Home Assistant OS. Une seule application peut utiliser le port série à la fois. Arrêter le pont précédent avant de transférer le périphérique.
2. Régler **Port série du PRT3** (`PRT3_SERIAL_PORT`) sur le chemin indiqué par Home Assistant. Préférer un chemin stable sous `/dev/serial/by-id/` s’il est disponible.
3. Saisir le débit actuel dans **Débit du PRT3 (bauds)** (`PRT3_SERIAL_BAUD`). L’application propose `57600` par défaut. PAI accepte aussi `9600` et `19200`. Le formulaire accepte un intervalle, puis PAI vérifie la valeur exacte au démarrage.
4. Régler **Dernier numéro de zone à interroger** (`PRT3_MAX_ZONES`), puis vérifier les options de saisie du code et les délais d’armement.
5. Renseigner les identifiants du courtier MQTT dans les options. Réserver le préfixe MQTT à cette instance. Restreindre l’accès aux commandes aux clients autorisés.
6. Après les paramètres MQTT, ouvrir **Filtres des zones et des partitions** (`LIMITS`). Le champ **Zones à interroger** (`LIMITS.zone`) accepte `auto` ou des numéros et des plages séparés par des virgules. Le champ **Partitions à surveiller** (`LIMITS.partition`) permet de sélectionner les partitions.
7. Enregistrer, démarrer manuellement et vérifier le débit indiqué dans le journal. Comparer les états reçus aux indications du clavier avant d’activer des automatisations.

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

Vérifier la ligne `PAI Enhanced 3.8.1-beta.14` dans le journal au niveau `INFO`. La version de base de PAI reste 3.8.1. Avec `LIMITS.zone` réglé sur `auto`, PAI interroge toutes les zones jusqu’à `PRT3_MAX_ZONES`. Avec une sélection telle que `'1-3,6'`, il demande les libellés et les états de ces quatre zones seulement. Les numéros du panneau sont conservés.

Dans Home Assistant, ouvrir **Paramètres → Appareils et services → MQTT → PRT3**. La version logicielle « PAI Enhanced » identifie le connecteur. Le micrologiciel du module reste inconnu. La section **Diagnostic** contient neuf entités après synchronisation.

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
| Zones à vérifier | Problème si au moins un renommage reste à confirmer dans la sélection actuelle |

Les quatre compteurs repartent de zéro au redémarrage de l’application. Si une trame invalide est suivie d’un délai dépassé puis d’une deuxième lecture réussie, **Invalid frames** et **Recovered reads** augmentent chacun de un. **Failed reads** reste inchangé. Un refus explicite termine la demande sans augmenter ces deux compteurs de lecture. Les commandes de contrôle ne sont jamais répétées automatiquement.

Pour suivre la communication, vérifier que **Last communication** avance. Un état conservé dans MQTT peut dater d’un cycle précédent. En cas de doute, vérifier l’état au clavier physique.

## Niveau de journalisation

Dans **Configuration**, régler **Niveau de journalisation** (`LOGGING_LEVEL_CONSOLE`) puis enregistrer et redémarrer l’application. Garder `INFO` pour voir le démarrage et les événements. Choisir `WARNING` pour voir les avertissements et les erreurs ou `ERROR` pour ne garder que les erreurs. Réserver `DEBUG` aux diagnostics ponctuels. Les journaux détaillés peuvent contenir des données privées. Un arrêt demandé est signalé au niveau `INFO`, une perte série imprévue au niveau `ERROR`.

## Classes des capteurs par zone

1. Démarrer l’application et attendre la fin des lectures du panneau. Rouvrir **PAI Enhanced → Configuration** si la page était déjà ouverte.
2. Juste sous **Filtres des zones et des partitions**, choisir la classe dans **Zone 017 · Classe du capteur**, par exemple `window` pour une fenêtre. Les menus restent accessibles quand les filtres sont repliés. Le numéro est fixe. Pour personnaliser le nom, ouvrir la fiche de l’appareil MQTT dans Home Assistant.
3. Modifier les autres zones, enregistrer, puis redémarrer **PAI Enhanced** une fois. La classe publiée change à ce démarrage. Home Assistant peut rester en marche.

| Classe | Usage | Classe | Usage |
| --- | --- | --- | --- |
| `motion` | Mouvement, valeur initiale | `door` | Porte |
| `window` | Fenêtre | `opening` | Ouverture |
| `problem` | Problème | `safety` | Sécurité |
| `moisture` | Humidité | `smoke` | Fumée |
| `carbon_monoxide` | Monoxyde de carbone | `heat` | Chaleur |

Avec `LIMITS.zone` réglé sur `16-18,21` et un maximum de 18, PAI interroge les zones 016, 017 et 018. Une réponse vide crée un menu et s’affiche comme « Sans nom » dans les rappels. Sans réponse, PAI conserve les données antérieures. Il attend la première réponse pour ajouter une zone inconnue sans réglage. La [lecture du libellé](https://paradox.ee/wp-content/uploads/2024/02/ASCII.pdf#page=14) ne garantit pas la présence d’un détecteur.

Laisser désactivé l’affichage des options facultatives inutilisées. Cette commande du formulaire natif peut révéler les 384 champs possibles. Ajouter un champ manuellement ne réactive aucune zone exclue. Pour éviter les conflits, attendre le démarrage complet avant d’enregistrer des modifications. Si le journal indique que les options n’ont pas pu être synchronisées, rouvrir le formulaire et redémarrer après avoir vérifié la connexion au Supervisor.

La classe concerne uniquement `open`. L’autoprotection conserve `tamper`. PAI peut aussi signaler un contact ouvert en cas de sabotage. Vérifier le comportement du détecteur avant de choisir une classe de sécurité ou de modifier une automatisation.

## Vérifier un changement de nom

La première réponse sert de référence. À chaque démarrage, PAI compare les noms du panneau pour le même numéro, y compris la casse, la ponctuation, les espaces au début ou entre les mots et les passages à un nom vide. Le remplissage final du champ de 16 caractères rend certains espaces de fin indétectables. Un nom personnalisé dans Home Assistant ne déclenche aucune demande.

1. Dans **MQTT → PRT3 → Zones à vérifier**, lire les attributs ou consulter la notification. Par exemple, la zone 017 est passée de « Porte avant » à « Fenêtre bureau ».
2. Vérifier sur place le capteur, sa classe, sa pièce, son nom personnalisé et les automatisations. **Les états continuent d’être publiés pendant la vérification.** Une fenêtre réaffectée à la zone 017 peut encore allumer la lumière de l’entrée.
3. Dans **PAI Enhanced → Configuration**, ajuster éventuellement la classe puis choisir **Vérifiée** dans **Zone 017 · Vérification**. Enregistrer et redémarrer l’application. Chaque zone exige son propre choix. Modifier uniquement la classe ou fermer le rappel laisse la vérification ouverte.

Au redémarrage, le menu de vérification disparaît si le panneau confirme le même nom. Une autre modification remplace le changement à examiner et exige une nouvelle confirmation. En l’absence de réponse, vérifier à nouveau après le retour du panneau.

Le sujet `<MQTT_BASE_TOPIC>/diagnostics/prt3/zone_reviews` contient deux listes. Les entrées de `active` donnent `zone`, `old_name`, `new_name` et `device_class`. Les numéros de `suspended` correspondent aux vérifications exclues par `LIMITS.zone` ou `PRT3_MAX_ZONES`. Si seule la zone 017 reste suspendue, le diagnostic est normal et le rappel disparaît. Sa classe et sa demande reviennent à la réintégration.

Le fichier privé `/data/prt3_zones_<port>.json` conserve les classes et l’historique utile par chemin série. Les noms figurent aussi dans les messages MQTT conservés et les notifications. Limiter l’accès au courtier, aux sauvegardes et aux traces d’automatisation.

### Activer la notification persistante

1. [Importer le Blueprint dans Home Assistant](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FEzrian%2Fha-addons%2Fblob%2Fbeta%2Fblueprints%2Fautomation%2Fpai_enhanced%2Fzones_a_verifier.yaml). Pour une installation manuelle, copier [zones_a_verifier.yaml](https://github.com/Ezrian/ha-addons/blob/beta/blueprints/automation/pai_enhanced/zones_a_verifier.yaml) dans `/config/blueprints/automation/pai_enhanced/` et recharger les automatisations.
2. Créer une automatisation à partir du Blueprint **PAI Enhanced · Zones à vérifier** et sélectionner le diagnostic MQTT **Zones à vérifier** du bon PRT3.

Une seule notification regroupe les zones actives pour ce capteur. Elle se met à jour après une confirmation partielle et disparaît quand la liste active est vide.

## Migration MQTT des zones

Cette procédure concerne les mises à jour depuis la bêta 12 ou une version antérieure. Le passage de la bêta 13 à la bêta 14 conserve les appareils et les entités existants.

**Avant la mise à jour**, sauvegarder Home Assistant, les données de l’application et la configuration du courtier. Relever les numéros, les deux entités par zone, les noms personnalisés, les pièces et les références dans les automatisations, tableaux de bord et abonnements MQTT. Désactiver temporairement les règles qui pourraient agir sur le mauvais capteur.

1. Arrêter l’ancienne version. Garder le même chemin série et le même préfixe MQTT. Démarrer la nouvelle version avant de réenregistrer le formulaire. PAI convertit les anciens groupes `PRT3_ZONE_CLASSES` encore enregistrés dans le Supervisor. Par exemple, `2,4-6` avec `door` affecte cette classe à 002, 004, 005 et 006, y compris les numéros masqués. Vérifier les classes après cette première lecture. Le Supervisor peut signaler l’ancienne clé jusqu’à sa conversion.
2. Retrouver les appareils à partir de **Zone (017)** et du panneau associé. Vérifier individuellement les deux états. Les identifiants MQTT deviennent `Paradox_<centrale>_prt3_zone_017` et `paradox_<centrale>_prt3_zone_017_open` ou `…_tamper`. Les sujets deviennent `<MQTT_BASE_TOPIC>/states/prt3/zones/017/open` et `…/017/tamper`. Le segment `prt3` évite de confondre une ancienne zone nommée « 017 » avec l’entrée 017.
3. Remapper les références et rétablir les pièces et les noms personnalisés au besoin. L’historique peut être interrompu à cette migration. Les renommages suivants conservent l’identité du numéro sur la même centrale.
4. [Retirer les anciens appareils MQTT](#retirer-les-anciens-appareils-mqtt) une fois les correspondances vérifiées. PAI conserve les anciennes découvertes sur le courtier pour permettre cette vérification.
5. Redémarrer PAI, contrôler les états et les références, puis réactiver les règles vérifiées. En cas de retour à la version antérieure, restaurer la sauvegarde et les anciens réglages.

### Retirer les anciens appareils MQTT

Dans **Paramètres → Appareils et services → Appareils**, ouvrir les deux fiches d’une même zone et choisir **MQTT Info**. Pour le contact puis l’autoprotection, comparer les sujets sous **Subscribed topics** ou le champ `state_topic` dans **Payload**. Le nom, le numéro de modèle et les suffixes comme `_2` ne suffisent pas à identifier la version.

| Exemple pour le contact de la zone 017 | Ancienne fiche | Fiche à conserver depuis la bêta 13 |
| --- | --- | --- |
| Sujet d’état | `pai_enhanced/states/zones/Porte_avant/open` | `pai_enhanced/states/prt3/zones/017/open` |
| Fin du sujet de découverte | `/zone_porte_avant_open/config` | `/prt3_zone_017_open/config` |

Le préfixe et l’ancienne clé dépendent de l’installation. Vérifier que le contact de la nouvelle fiche réagit au bon détecteur. Si les deux fiches utilisent des sujets numériques sous `states/prt3/zones/`, suspendre le nettoyage et vérifier les instances, les préfixes et les chemins série.

Après sauvegarde et vérification des références, relever les identifiants des anciennes entités et les sujets de découverte exacts. Sur **l’ancienne fiche de zone**, choisir **⋮ → Supprimer**. Garder le PRT3 et l’intégration MQTT. Commencer par une seule paire et vérifier que la nouvelle zone fonctionne toujours.

Si un doublon revient, vérifier que l’ancienne instance est arrêtée. Dans la configuration de l’intégration MQTT, [publier un message vide avec conservation](https://www.home-assistant.io/actions/mqtt.publish/) sur chaque ancien sujet de découverte confirmé, pour `open` puis `tamper`. Recopier le sujet complet depuis **MQTT discovery data → Topic**. Un message vide contient zéro octet. Ne publier ni espace ni guillemets. Ne jamais effacer une branche entière de découverte.

Les anciens états conservés sur le courtier sont distincts des découvertes. Pour les effacer, écouter `pai_enhanced/states/zones/#` avec le préfixe de l’installation et traiter chaque ancien sujet exact de la même manière, après avoir vérifié qu’aucun autre client ne l’utilise. Le caractère `#` sert uniquement à l’écoute. Pour supprimer aussi l’historique, [Recorder permet une purge ciblée](https://www.home-assistant.io/actions/recorder.purge_entities/). Cette action est irréversible. Utiliser uniquement les anciens identifiants d’entité qui n’ont pas été réattribués. Les sauvegardes existantes restent intactes.

## Numéro de zone et nom de l’appareil

Dans **Paramètres → Appareils et services → MQTT**, ouvrir la fiche d’un appareil de zone. Dans les informations de l’appareil, **Zone (017)** correspond à la zone 17 du panneau. Le numéro conserve ses trois chiffres, même si certaines zones sont exclues des lectures.

PAI publie ce numéro dans le champ MQTT `model_id` lors de la découverte. Le modèle reste `Zone`. Même si plusieurs zones portent le même nom, chaque numéro conserve son appareil.

## Noms des entités et autoprotection

Depuis la bêta 4, l’appareil porte le nom de la zone et [Home Assistant nomme les entités selon leur classe](https://www.home-assistant.io/integrations/mqtt/#naming-of-mqtt-entities). Pour une zone de mouvement, la fiche en français présente deux capteurs.

- **Mouvement** (`open`) indique l’état du contact.
- **Manipulation** (`tamper`) indique que le panneau signale une atteinte à l’autoprotection de la zone. La disponibilité de ce signal dépend du détecteur, du câblage et de la configuration du panneau.

Un nom personnalisé dans Home Assistant peut continuer à s’afficher après un renommage sur le panneau. Vérifier le nom dans les paramètres de l’appareil et de l’entité. Le nom complet peut aussi inclure le nom de l’appareil selon la vue.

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
