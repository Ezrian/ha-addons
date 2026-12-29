# Applications Home Assistant d’Ezrian

Cette branche contient une application expérimentale pour Home Assistant OS. Aucune version stable n’est publiée.

## Paradox Alarm Interface Enhanced

L’application utilise le [fork de PAI](https://github.com/Ezrian/pai/tree/enhanced) basé sur la version 3.8.1. Elle relie un module PRT3 ASCII à MQTT à 9 600, 19 200 ou 57 600 bauds.

La [bêta 8](pai_enhanced/CHANGELOG.md) garde « Activation » pendant le délai de sortie. Dans la [configuration de l’application](pai_enhanced/DOCS.md#délai-de-sortie), régler **Délai de sortie (secondes)** selon le décompte du clavier. La valeur par défaut est de 120 secondes.

Le Dockerfile vérifie l’empreinte SHA-256 de l’archive source de PAI avant de construire l’application. La vérification automatisée lance les tests Linux et charge la configuration dans le conteneur final sans ouvrir de port série ni contacter de courtier MQTT.

- [Projet PAI d’origine](https://github.com/ParadoxAlarmInterface/pai)
- [Application Home Assistant d’origine](https://github.com/ParadoxAlarmInterface/hassio-repository)
