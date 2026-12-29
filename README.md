# Applications Home Assistant d’Ezrian

Cette branche contient une application expérimentale pour Home Assistant OS. Aucune version stable n’est publiée.

## Paradox Alarm Interface Enhanced

L’application utilise le [fork de PAI](https://github.com/Ezrian/pai/tree/enhanced) basé sur la version 3.8.1. Elle relie un module PRT3 ASCII à MQTT à 9 600, 19 200 ou 57 600 bauds.

La [bêta 6](pai_enhanced/CHANGELOG.md) regroupe huit entités de diagnostic sur l’appareil PRT3. Elle compte les lectures récupérées et permet de choisir le niveau de journalisation. **Connection uptime** indique désormais la date de connexion. Vérifier les automatisations qui utilisent la durée en secondes avant la mise à jour. Voir le [guide de configuration et des essais](pai_enhanced/DOCS.md).

Le Dockerfile construit l’application à partir d’une révision précise du fork. La vérification automatisée lance les tests Linux et charge la configuration dans le conteneur final sans ouvrir de port série ni contacter de courtier MQTT.

- [Projet PAI d’origine](https://github.com/ParadoxAlarmInterface/pai)
- [Application Home Assistant d’origine](https://github.com/ParadoxAlarmInterface/hassio-repository)
