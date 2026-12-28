# Applications Home Assistant d’Ezrian

Cette branche contient une application expérimentale pour Home Assistant OS. Aucune version stable n’est publiée.

## Paradox Alarm Interface Enhanced

L’application utilise le [fork de PAI](https://github.com/Ezrian/pai/tree/enhanced) basé sur la version 3.8.1. Elle relie un module PRT3 ASCII à MQTT à 9 600, 19 200 ou 57 600 bauds.

La [bêta 5](pai_enhanced/CHANGELOG.md) limite les lectures aux zones sélectionnées, réessaie une fois les lectures d’état sans réponse et ajoute six capteurs de diagnostic à l’appareil PRT3. Les essais automatisés utilisent des trames simulées. Voir le [guide de configuration et des essais](pai_enhanced/DOCS.md).

Le Dockerfile construit l’application à partir d’une révision précise du fork. La vérification automatisée lance les tests Linux et charge la configuration dans le conteneur final sans ouvrir de port série ni contacter de courtier MQTT.

- [Projet PAI d’origine](https://github.com/ParadoxAlarmInterface/pai)
- [Application Home Assistant d’origine](https://github.com/ParadoxAlarmInterface/hassio-repository)
