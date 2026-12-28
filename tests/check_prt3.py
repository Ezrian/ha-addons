"""Check the installed PAI package with simulated Supervisor options."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from paradox.config import Config
from paradox.connections.prt3.connection import PRT3SerialConnection
from paradox.interfaces.mqtt.basic import BasicMQTTInterface
from paradox.interfaces.mqtt.homeassistant import HomeAssistantMQTTInterface
import paradox.paradox as core


def check():
    root = Path(__file__).resolve().parents[1] / "pai_enhanced"
    app = json.loads((root / "config.json").read_text(encoding="utf-8"))
    options = app["options"]
    assert options.keys() == app["schema"].keys()
    assert options.keys() <= Config.DEFAULTS.keys()
    assert app["schema"]["PRT3_SERIAL_BAUD"] == "int(9600,57600)"
    assert options["PRT3_SERIAL_BAUD"] == 57600
    assert options["CONNECTION_TYPE"] == "PRT3"
    assert not any(options[k] for k in ("PRT3_USER_CODE", "MQTT_USERNAME", "MQTT_PASSWORD"))
    assert BasicMQTTInterface and HomeAssistantMQTTInterface
    with TemporaryDirectory() as folder:
        path = Path(folder) / "options.json"
        for baud in (57600, 9600, 19200):
            path.write_text(json.dumps(dict(options, PRT3_SERIAL_BAUD=baud)))
            core.cfg.load(str(path))
            connection = core.Paradox().connection
            assert isinstance(connection, PRT3SerialConnection)
            assert connection.baud == baud
            assert connection.port_path == options["PRT3_SERIAL_PORT"]
            assert not core.cfg.IP_INTERFACE_ENABLE
            print(f"PRT3 OK at {baud} baud")
        path.write_text(json.dumps(dict(options, PRT3_SERIAL_BAUD=38400)))
        try:
            Config().load(str(path))
        except Exception as error:
            assert "PRT3_SERIAL_BAUD" in str(error)
        else:
            raise AssertionError("Unsupported PRT3 baud accepted")


if __name__ == "__main__":
    check()
