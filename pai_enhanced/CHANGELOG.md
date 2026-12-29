# 3.8.1-beta.14

- Dans **Configuration**, les réglages de connexion et du PRT3 précèdent la saisie du code, le délai de sortie, le délai de confirmation des commandes et les paramètres MQTT.
- Le bloc repliable **Filtres des zones et des partitions** sépare les paramètres MQTT des [classes des capteurs](DOCS.md#classes-des-capteurs-par-zone). Les menus de classe restent visibles quand le bloc est fermé. Seules les zones sélectionnées et les vérifications actives apparaissent par défaut.
- Tous les réglages du formulaire ont un libellé en français et en anglais, y compris les deux filtres. Les valeurs de classe comme `motion` et `door` restent celles de Home Assistant.
- **Depuis la bêta 13**, aucune migration. Les options enregistrées, les appareils, les identifiants et les sujets MQTT sont conservés. Depuis la bêta 12 ou une version antérieure, suivre la [procédure de migration](DOCS.md#migration-mqtt-des-zones).

# 3.8.1-beta.13

- **Migration MQTT des zones requise.** Avant de démarrer, suivre la [procédure de migration](DOCS.md#migration-mqtt-des-zones). Les identifiants des appareils, les entités et les sujets des zones PRT3 passent à une numérotation fixe. Vérifier les automatisations, pièces, noms personnalisés et tableaux de bord. La continuité de l’historique à cette mise à jour dépend de Home Assistant.
- Chaque zone connue et sélectionnée a son [menu de classe](DOCS.md#classes-des-capteurs-par-zone). Le premier démarrage reprend les anciens groupes enregistrés. L’autoprotection conserve sa classe.
- Un changement de nom du panneau ouvre une [vérification individuelle](DOCS.md#vérifier-un-changement-de-nom). Enregistrer et redémarrer PAI Enhanced pour appliquer les modifications. Les zones exclues conservent leurs réglages et leurs vérifications suspendues.
- Le diagnostic MQTT **Zones à vérifier** s’accompagne d’un Blueprint facultatif de notification persistante.

# 3.8.1-beta.12

- Le [journal PAI](DOCS.md#utilisateurs-dans-le-journal) affiche le nom et le numéro de l’utilisateur indiqué par le panneau. La saisie du code et la confirmation d’armement ou de désarmement sont des événements distincts.
- La mention `user: None` disparaît des lignes de commande PRT3. Le format des messages MQTT reste inchangé.
- Les réglages existants sont conservés. Si le nom est indisponible, PAI affiche le numéro d’utilisateur fourni par le panneau. Masquer les noms avant de partager un journal.

# 3.8.1-beta.11

- L’option [Demander le code dans Home Assistant](DOCS.md#saisie-du-code-dans-home-assistant) est désactivée par défaut. Une fois activée, chaque armement ou désarmement nécessite un code. Le panneau Paradox le valide.
- Vérifier les droits d’accès MQTT et les automatisations avant d’activer l’option. Le code transite par MQTT, sans chiffrement par défaut. Les commandes sans code sont alors refusées, même si un code est enregistré.
- Les entités existantes conservent leurs identifiants. PAI omet le contenu brut des commandes MQTT dans ses journaux.
- Le délai de confirmation configuré en bêta 10 est conservé. Si la réponse manque, PAI indique `unconfirmed` et vérifie l’état du panneau sans répéter la commande.

# 3.8.1-beta.10

- Le [délai de confirmation des commandes (ms)](DOCS.md#délai-de-confirmation-des-commandes) est réglable de 1 à 30 000 ms. Par défaut, PAI attend jusqu’à 2 000 ms pour recevoir la réponse à un armement ou à un désarmement. Le délai de sortie reste inchangé.
- Sans réponse, le journal indique désormais `unconfirmed`. PAI vérifie l’état du panneau sans renvoyer la commande. Un refus explicite conserve la mention `refused`.
- Les configurations existantes utilisent automatiquement la nouvelle valeur par défaut. Les identifiants MQTT restent inchangés.

# 3.8.1-beta.8

- Le mode présence peut être annoncé dès le début de l’armement. Home Assistant conserve « Activation » pendant le délai de sortie, y compris lors des lectures périodiques du panneau.
- Le réglage [Délai de sortie (secondes)](DOCS.md#délai-de-sortie) vaut 120 par défaut. Si la confirmation d’armement manque, PAI vérifie l’état du panneau à la fin du délai. Les options existantes et les identifiants MQTT sont conservés.
- La fiche de chaque appareil de zone indique son numéro sur trois chiffres, par exemple « Zone (017) ». Les noms restent inchangés et aucune entité supplémentaire n’est créée.

# 3.8.1-beta.7

- Pendant le délai d’entrée, Home Assistant affiche « En attente » (`pending`). Une lecture confirmant le désarmement suffit à quitter cet état si le message du clavier manque. Une alarme active reste prioritaire.
- L’avertissement de retard d’armement (`G012N002`) ne fait plus passer la partition à « Activée (absence) » avant le début du délai de sortie.
- Après un échec de connexion, PAI attend 5, 5, 8, 16 puis 30 secondes entre les tentatives. Une demande d’arrêt interrompt cette attente.
- Les options et identifiants MQTT sont inchangés. Vérifier les automatisations qui supposent que la partition reste armée dans Home Assistant pendant le délai d’entrée.

# 3.8.1-beta.6

- **Avant la mise à jour**, vérifier les automatisations et les cartes qui utilisent `Connection uptime`. Son identifiant reste le même. Sa valeur dans Home Assistant devient la date et l’heure de début de connexion. Le champ MQTT brut `uptime` reste en secondes.
- La section Diagnostic regroupe désormais huit entités, dont `PAI Status`. Des icônes identifient les compteurs et le statut. Les autres capteurs gardent les icônes natives.
- Le nouveau compteur `Recovered reads` mesure les lectures d’état réussies à la deuxième tentative. La fréquence des lectures et les commandes d’alarme restent inchangées.
- La fiche PRT3 affiche la version du connecteur PAI Enhanced.
- Le journal distingue un arrêt demandé d’une perte de liaison imprévue. Le niveau de journalisation est configurable et reste à `INFO` par défaut.

# 3.8.1-beta.5

- Le pilote applique `LIMITS.zone` avant de demander les libellés et les états des zones. Il avertit si la durée mesurée du cycle dépasse l’intervalle prévu.
- En cas de délai dépassé ou de tampon plein, le pilote effectue une seconde tentative pour les lectures périodiques des partitions et des zones. Les commandes d’armement et de désarmement restent limitées à un seul envoi.
- Les événements reçus juste après une réponse ne sollicitent plus les attentes déjà terminées. Le client MQTT reçoit ses paramètres avant le lancement de sa boucle réseau.
- Le journal affiche la version de PAI Enhanced. Six capteurs de diagnostic en lecture seule apparaissent sous PRT3. Aucune nouvelle option à remplir.

# 3.8.1-beta.4

- Home Assistant traduit les noms des capteurs de contact et d’autoprotection selon leur classe. L’appareil conserve le libellé de la zone fourni par le panneau.
- Le capteur d’autoprotection utilise la classe native `tamper`. Les identifiants uniques, les sujets MQTT et les valeurs publiées restent inchangés.
- Les classes configurées dans la bêta 3 sont conservées. Aucune nouvelle option à remplir.

# 3.8.1-beta.3

- Nouvelle option `PRT3_ZONE_CLASSES` pour choisir les classes des capteurs par numéro ou plage de zones. Les zones sans attribution conservent la classe `motion`.
- Conservation des identifiants MQTT, des valeurs et des entités de sabotage.
- Le pilote ignore les octets nuls qui précèdent une trame PRT3. La vérification des indicateurs d’état reste active.

# 3.8.1-beta.2

- Lecture des indicateurs de mémoire, de programmation, d’alarme active et de stroboscope aux positions du protocole PRT3.
- Fin du délai de sortie sur confirmation du mode par le panneau, même sans événement d’armement par code utilisateur.
- Effacement du mode précédent au désarmement. Une ancienne lecture reçue avant un événement du clavier ne doit plus écraser ce changement pendant la lecture des zones.
- Tests du chemin entre les trames simulées et les messages MQTT. Validation physique en attente.

# 3.8.1-beta.1

- Première version expérimentale du pont PRT3 ASCII avec prise en charge de 57 600 bauds.
