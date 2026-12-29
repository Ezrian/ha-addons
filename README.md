# Applications Home Assistant d’Ezrian

Cette branche contient une application expérimentale pour Home Assistant OS. Aucune version stable n’est publiée.

## Paradox Alarm Interface Enhanced

L’application utilise le [fork de PAI](https://github.com/Ezrian/pai/tree/enhanced) basé sur la version 3.8.1. Elle relie un module PRT3 ASCII à MQTT à 9 600, 19 200 ou 57 600 bauds.

La [bêta 11](pai_enhanced/CHANGELOG.md) permet de [saisir le code dans Home Assistant](pai_enhanced/DOCS.md#saisie-du-code-dans-home-assistant) à chaque armement ou désarmement. L’option est désactivée par défaut. Vérifier la confidentialité des commandes MQTT avant de l’activer.

Le [délai de confirmation des commandes](pai_enhanced/DOCS.md#délai-de-confirmation-des-commandes) s’applique dans les deux modes (2 000 ms par défaut). Le [délai de sortie](pai_enhanced/DOCS.md#délai-de-sortie) reste réglé séparément selon le décompte du clavier (120 secondes par défaut).

Le Dockerfile vérifie l’empreinte SHA-256 de l’archive source de PAI avant de construire l’application. La vérification automatisée lance les tests Linux et charge la configuration dans le conteneur final sans ouvrir de port série ni contacter de courtier MQTT.

- [Projet PAI d’origine](https://github.com/ParadoxAlarmInterface/pai)
- [Application Home Assistant d’origine](https://github.com/ParadoxAlarmInterface/hassio-repository)
