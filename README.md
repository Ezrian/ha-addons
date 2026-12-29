# Applications Home Assistant d’Ezrian

Cette branche contient une application expérimentale pour Home Assistant OS. Aucune version stable n’est publiée.

## Paradox Alarm Interface Enhanced

L’application utilise le [fork de PAI](https://github.com/Ezrian/pai/tree/enhanced) basé sur la version 3.8.1. Elle relie un module PRT3 ASCII à MQTT à 9 600, 19 200 ou 57 600 bauds.

La [bêta 9](pai_enhanced/CHANGELOG.md) permet de [saisir le code dans Home Assistant](pai_enhanced/DOCS.md#saisie-du-code-dans-home-assistant) pour chaque armement ou désarmement. L’option est désactivée par défaut. Vérifier la confidentialité des commandes MQTT avant de l’activer.

Le Dockerfile vérifie l’empreinte SHA-256 de l’archive source de PAI avant de construire l’application. La vérification automatisée lance les tests Linux et charge la configuration dans le conteneur final sans ouvrir de port série ni contacter de courtier MQTT.

Cette branche d’essai applique le correctif local de PAI au code vérifié de la bêta 8. Pour le régénérer depuis le dépôt PAI voisin, exécuter cette commande à la racine du dépôt des applications.

~~~sh
git -C ../pai -c diff.suppressBlankEmpty=true diff --output=../ha-addons/pai_enhanced/prt3-ha-code.patch fa12657 61be27a -- paradox tests
~~~

- [Projet PAI d’origine](https://github.com/ParadoxAlarmInterface/pai)
- [Application Home Assistant d’origine](https://github.com/ParadoxAlarmInterface/hassio-repository)
