# Applications Home Assistant d’Ezrian

Cette branche contient une application expérimentale pour Home Assistant OS. Aucune version stable n’est publiée.

## Paradox Alarm Interface Enhanced

L’application utilise le [fork de PAI](https://github.com/Ezrian/pai/tree/enhanced) basé sur la version 3.8.1. Elle relie un module PRT3 ASCII à MQTT à 9 600, 19 200 ou 57 600 bauds.

La [bêta 14](pai_enhanced/CHANGELOG.md) réorganise le formulaire et complète les libellés en français et en anglais. Après les paramètres MQTT, le bloc repliable **Filtres des zones et des partitions** précède les [menus de classe par zone](pai_enhanced/DOCS.md#classes-des-capteurs-par-zone).

Depuis la bêta 13, les réglages et les identifiants MQTT restent inchangés. **Depuis la bêta 12 ou une version antérieure**, lire la [procédure de migration MQTT](pai_enhanced/DOCS.md#migration-mqtt-des-zones) avant la mise à jour.

Si le dépôt bêta est déjà installé, rechercher les mises à jour dans Home Assistant. Pour un premier essai, [ajouter le dépôt bêta](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FEzrian%2Fha-addons%23beta) ou saisir `https://github.com/Ezrian/ha-addons#beta` dans le magasin des applications.

Le [Blueprint de notification](blueprints/automation/pai_enhanced/zones_a_verifier.yaml) regroupe les vérifications actives du PRT3. [Importer le Blueprint](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FEzrian%2Fha-addons%2Fblob%2Fbeta%2Fblueprints%2Fautomation%2Fpai_enhanced%2Fzones_a_verifier.yaml) puis suivre les [instructions d’installation](pai_enhanced/DOCS.md#activer-la-notification-persistante) pour le configurer.

Le [journal PAI](pai_enhanced/DOCS.md#utilisateurs-dans-le-journal) affiche le nom de l’utilisateur quand le panneau l’identifie lors d’une saisie de code, d’un armement ou d’un désarmement.

La [saisie du code dans Home Assistant](pai_enhanced/DOCS.md#saisie-du-code-dans-home-assistant) est désactivée par défaut. Vérifier la confidentialité des commandes MQTT avant de l’activer.

Le [délai de confirmation des commandes](pai_enhanced/DOCS.md#délai-de-confirmation-des-commandes) s’applique dans les deux modes (2 000 ms par défaut). Le [délai de sortie](pai_enhanced/DOCS.md#délai-de-sortie) reste réglé séparément selon le décompte du clavier (120 secondes par défaut).

Le Dockerfile vérifie l’empreinte SHA-256 de l’archive source de PAI avant de construire l’application. La vérification automatisée lance les tests Linux et charge la configuration dans le conteneur final sans ouvrir de port série ni contacter de courtier MQTT.

Pour le développement local, `python tools/generate_zone_fields.py` régénère les champs natifs et les traductions. Exécuter `python tools/generate_zone_fields.py --check` pour vérifier les fichiers générés.

- [Projet PAI d’origine](https://github.com/ParadoxAlarmInterface/pai)
- [Application Home Assistant d’origine](https://github.com/ParadoxAlarmInterface/hassio-repository)
