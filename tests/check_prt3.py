"""Check the installed PAI package with simulated Supervisor options."""

import json
import logging
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from paradox.config import Config, PRT3_DEVICE_CLASSES
from paradox.connections.prt3.connection import PRT3SerialConnection
from paradox.hardware.prt3.adapter import (
    build_flat_status, labels_dict_from_replies, partition_status_from_area,
)
from paradox.hardware.prt3.event import PRT3Event
from paradox.hardware.prt3.panel import PRT3Panel
from paradox.hardware.prt3.parser import parse_line
from paradox.interfaces.mqtt.basic import BasicMQTTInterface
from paradox.interfaces.mqtt.entities.device import Device
from paradox.interfaces.mqtt.entities.factory import MQTTAutodiscoveryEntityFactory
from paradox.data.model import DetectedPanel
from paradox.interfaces.mqtt.homeassistant import HomeAssistantMQTTInterface
from paradox.main import RECONNECT_DELAYS
from paradox.parsers.status import convert_raw_status
import paradox.paradox as core


def check_partition_states():
    with patch.object(core.time, "monotonic", return_value=0) as clock, patch.object(
        core.ps, "subscribe"
    ), patch.object(core.ps, "sendEvent"), patch.object(
        core.ps, "sendChange"
    ):
        alarm = core.Paradox()
        partitions = alarm.storage.get_container("partition")
        partitions[1] = {"id": 1, "key": "home", "label": "Home"}
        for line, expected in (
            ("RA001DOOOOOO", "disarmed"),
            ("G012N002A001", "disarmed"),
            ("G065N001A001", "arming"),
            ("G012N000A001", "armed_away"),
            ("G065N002A001", "pending"),
            ("RA001AOOOOOO", "pending"),
            ("RA001DOOOOOO", "disarmed"),
            ("G064N002A001", "disarmed"),
            ("G065N000A015", "disarmed"),
            ("G065N001A001", "arming"),
            ("RA001SOOOOOO", "arming"),
        ):
            message = parse_line(line)
            if line.startswith("RA"):
                alarm._on_status_update(convert_raw_status(build_flat_status([message], [])))
            else:
                alarm.handle_prt3_event_message(message)
            assert partitions[1]["current_state"] == expected, line
        assert partitions[1]["target_state"] == "armed_home"
        for elapsed, expected in ((10, "arming"), (44, "arming"), (45, "armed_home")):
            clock.return_value = elapsed
            reply = parse_line("RA001SOOOOOO")
            alarm._on_status_update(convert_raw_status(build_flat_status([reply], [])))
            assert partitions[1]["current_state"] == expected, elapsed
    assert RECONNECT_DELAYS == (5, 5, 8, 16, 30)
    print("PRT3 partition states and reconnect delays OK")


def check_user_logs():
    with patch.object(core.ps, "subscribe"), patch.object(
        core.ps, "sendEvent"
    ) as events, patch.object(core.ps, "sendChange"):
        alarm = core.Paradox()
        alarm._on_labels_load(labels_dict_from_replies([
            parse_line("AL001" + "Home".ljust(16)),
            parse_line("UL001" + "Camille".ljust(16)),
            parse_line("UL002" + "Sam".ljust(16)),
        ]))
        with TestCase().assertLogs(core.logger, level="INFO") as logs:
            for frame in ("G005N001A000", "G010N002A001", "G014N003A001"):
                alarm.handle_prt3_event_message(parse_line(frame))
        messages = [record.getMessage() for record in logs.records]
        assert "PRT3 system event: G005N001A000 - code entered, user: Camille (#001)" in messages
        assert "PRT3 system event: G010N002A001 - partition 1 armed, user: Sam (#002)" in messages
        assert "PRT3 system event: G014N003A001 - partition 1 disarmed, user: #003" in messages
        assert events.call_count == 3
        for event in events.call_args_list:
            raw = str(event.args[0].props)
            assert "Camille" not in raw and "Sam" not in raw
    print("PRT3 panel user names, independent events and unnamed slots OK")


def check_code_entry(path, options, factory):
    partition = {"id": 1, "key": "home", "label": "Home"}

    def discovery():
        return factory.make_alarm_control_panel_config(partition).serialize()

    previous = dict(options, PRT3_COMMAND_TIMEOUT_MS=1750, PRT3_USER_CODE="091762")
    del previous["PRT3_PROMPT_FOR_CODE"]
    path.write_text(json.dumps(previous))
    core.cfg.load(str(path))
    assert core.cfg.PRT3_PROMPT_FOR_CODE is False
    assert core.cfg.PRT3_COMMAND_TIMEOUT_MS == 1750
    assert core.cfg.PRT3_USER_CODE == "091762"
    original = discovery()
    assert "code" not in original and "command_template" not in original
    assert not original["code_arm_required"] and not original["code_disarm_required"]

    path.write_text(json.dumps(dict(previous, PRT3_PROMPT_FOR_CODE=True)))
    core.cfg.load(str(path))
    assert core.cfg.PRT3_COMMAND_TIMEOUT_MS == 1750
    keypad = discovery()
    assert keypad["code"] == "REMOTE_CODE"
    assert keypad["code_arm_required"] and keypad["code_disarm_required"]
    assert keypad["retain"] is False
    assert "action" in keypad["command_template"] and "code" in keypad["command_template"]
    assert "091762" not in str(keypad)
    for field in ("unique_id", "state_topic", "command_topic"):
        assert keypad[field] == original[field]

    path.write_text(json.dumps(dict(previous, PRT3_PROMPT_FOR_CODE=False)))
    core.cfg.load(str(path))
    assert core.cfg.PRT3_COMMAND_TIMEOUT_MS == 1750
    assert core.cfg.PRT3_USER_CODE == "091762"
    assert discovery() == original
    print("PRT3 previous options, code entry and return to saved-code mode OK")


def check_option_labels(schema, translations, path):
    """Catch settings that would fall back to a raw key in the native form."""
    assert translations.keys() == schema.keys(), (path, translations.keys() ^ schema.keys())
    for key, field in schema.items():
        label = translations[key]["name"].strip()
        assert label and label != key, f"{path}.{key}"
        if isinstance(field, dict):
            check_option_labels(field, translations[key]["fields"], f"{path}.{key}")


def check():
    root = Path(__file__).resolve().parents[1] / "pai_enhanced"
    app = json.loads((root / "config.json").read_text(encoding="utf-8"))
    options = app["options"]
    assert os.environ["PAI_ENHANCED_VERSION"] == app["version"]
    assert "PRT3_ZONE_CLASSES" not in options
    # Home Assistant renders fields in schema order. LIMITS is the expandable
    # separator. Zone menus must remain at the root for optional field filtering.
    fixed = [
        "CONNECTION_TYPE", "LOGGING_LEVEL_CONSOLE",
        "PRT3_SERIAL_PORT", "PRT3_SERIAL_BAUD", "PRT3_COMM_TIMEOUT",
        "PRT3_MAX_AREAS", "PRT3_MAX_ZONES", "PRT3_MAX_USERS",
        "PRT3_PROMPT_FOR_CODE", "PRT3_USER_CODE", "PRT3_EXIT_DELAY", "PRT3_COMMAND_TIMEOUT_MS",
        "MQTT_ENABLE", "MQTT_HOST", "MQTT_PORT", "MQTT_USERNAME", "MQTT_PASSWORD",
        "MQTT_BASE_TOPIC", "MQTT_HOMEASSISTANT_AUTODISCOVERY_ENABLE",
        "LIMITS",
    ]
    numbered = [f"PRT3_ZONE_{n:03d}_{field}" for n in range(1, 193) for field in ("CLASS", "REVIEW")]
    assert list(options) == fixed
    assert list(app["schema"]) == fixed + numbered
    assert app["schema"]["LIMITS"] == {"zone": "str?", "partition": "str?"}
    assert options["LIMITS"] == {"zone": "auto", "partition": "auto"}
    assert options.keys() <= Config.DEFAULTS.keys()
    assert app["schema"]["PRT3_SERIAL_BAUD"] == "int(9600,57600)"
    assert options["PRT3_SERIAL_BAUD"] == 57600
    assert options["PRT3_EXIT_DELAY"] == 120
    assert options["PRT3_PROMPT_FOR_CODE"] is False
    assert options["PRT3_MAX_USERS"] == 0
    assert app["schema"]["PRT3_MAX_USERS"] == "int(0,999)"
    assert app["schema"]["PRT3_PROMPT_FOR_CODE"] == "bool"
    assert app["schema"]["PRT3_EXIT_DELAY"] == "int(0,999)"
    assert options["PRT3_COMMAND_TIMEOUT_MS"] == 2000
    assert app["schema"]["PRT3_COMMAND_TIMEOUT_MS"] == "int(1,30000)"
    french = json.loads((root / "translations/fr.json").read_text(encoding="utf-8"))
    assert french["configuration"]["PRT3_MAX_USERS"]["name"] == "Dernier numéro d’utilisateur à lire"
    assert french["configuration"]["PRT3_PROMPT_FOR_CODE"]["name"] == "Demander le code dans Home Assistant"
    assert french["configuration"]["PRT3_EXIT_DELAY"]["name"] == "Délai de sortie (secondes)"
    assert french["configuration"]["PRT3_COMMAND_TIMEOUT_MS"]["name"].endswith("(ms)")
    assert options["CONNECTION_TYPE"] == "PRT3"
    assert options["LOGGING_LEVEL_CONSOLE"] == "INFO"
    assert app["schema"]["LOGGING_LEVEL_CONSOLE"] == "list(DEBUG|INFO|WARNING|ERROR)"
    english = json.loads((root / "translations/en.json").read_text(encoding="utf-8"))
    check_option_labels(app["schema"], french["configuration"], "fr")
    check_option_labels(app["schema"], english["configuration"], "en")
    assert french["configuration"]["LIMITS"]["name"] == "Filtres des zones et des partitions"
    assert english["configuration"]["LIMITS"]["name"] == "Zone and partition filters"
    for number in range(1, 193):
        prefix = f"PRT3_ZONE_{number:03d}_"
        assert app["schema"][prefix + "CLASS"] == "list(" + "|".join(PRT3_DEVICE_CLASSES) + ")?"
        assert app["schema"][prefix + "REVIEW"] == "list(À vérifier|Vérifiée)?"
        for translation in (english, french):
            for field in ("CLASS", "REVIEW"):
                assert translation["configuration"][prefix + field]["name"].startswith(f"Zone {number:03d} · ")
    assert not any(options[k] for k in ("PRT3_USER_CODE", "MQTT_USERNAME", "MQTT_PASSWORD"))
    assert BasicMQTTInterface and HomeAssistantMQTTInterface
    # Verify the installed wheel includes the state fixes alongside 57600 baud.
    assert partition_status_from_area(parse_line("RA001AOOOOAO"))["audible_alarm"]
    assert parse_line("\x00\x00RA001DOOOOOO") == parse_line("RA001DOOOOOO")
    mode = PRT3Event.from_prt3(parse_line("G064N002A001")).change
    assert mode["arm_stay"] and "exit_delay" not in mode and "arm" not in mode
    assert PRT3Event.from_prt3(parse_line("G014N001A001")).change["arm_stay"] is False
    with TemporaryDirectory() as folder:
        path = Path(folder) / "options.json"
        previous = options.copy()
        del previous["PRT3_PROMPT_FOR_CODE"]
        del previous["PRT3_COMMAND_TIMEOUT_MS"]
        del previous["PRT3_EXIT_DELAY"]
        path.write_text(json.dumps(previous))
        beta7 = Config()
        beta7.load(str(path))
        assert beta7.PRT3_EXIT_DELAY == 120
        assert beta7.PRT3_COMMAND_TIMEOUT_MS == 2000
        assert beta7.PRT3_PROMPT_FOR_CODE is False
        del previous["LOGGING_LEVEL_CONSOLE"]
        path.write_text(json.dumps(previous))
        old_config = Config()
        old_config.load(str(path))
        assert old_config.LOGGING_LEVEL_CONSOLE == logging.INFO
        for level in ("DEBUG", "INFO", "WARNING", "ERROR"):
            path.write_text(json.dumps(dict(options, LOGGING_LEVEL_CONSOLE=level)))
            core.cfg.load(str(path))
            assert core.cfg.LOGGING_LEVEL_CONSOLE == logging.getLevelName(level)
        print("PRT3 previous options and console levels OK")
        for baud in (57600, 9600, 19200):
            path.write_text(json.dumps(dict(options, PRT3_SERIAL_BAUD=baud)))
            core.cfg.load(str(path))
            connection = core.Paradox().connection
            assert isinstance(connection, PRT3SerialConnection)
            assert connection.baud == baud
            assert connection.port_path == options["PRT3_SERIAL_PORT"]
            assert not core.cfg.IP_INTERFACE_ENABLE
            print(f"PRT3 OK at {baud} baud")
        groups = [{"zones": "2,4-6", "device_class": "door"}]
        path.write_text(json.dumps(dict(
            options, PRT3_ZONE_CLASSES=groups, PRT3_EXIT_DELAY=45, PRT3_COMMAND_TIMEOUT_MS=1750
        )))
        core.cfg.load(str(path))
        assert core.cfg.PRT3_EXIT_DELAY == 45
        assert core.cfg.PRT3_COMMAND_TIMEOUT_MS == 1750
        check_partition_states()
        check_user_logs()
        panel = DetectedPanel(None, "PRT3", "N/A", "test")
        factory = MQTTAutodiscoveryEntityFactory("test/availability", Device(panel))
        status = factory.make_pai_status_sensor("test/status").serialize()
        assert status["entity_category"] == "diagnostic"
        assert status["device"].serialize()["sw_version"] == f"PAI Enhanced {app['version']}"
        assert status["unique_id"] == "paradox_test_pai_status"
        assert "availability_topic" not in status
        for number, expected in ((2, "door"), (3, "motion"), (6, "door"), (17, "motion")):
            reply = parse_line(f"ZL{number:03d}{'Zone ' + str(number):<16}")
            zone = labels_dict_from_replies([reply])["zone"][number]
            contact = factory.make_zone_status_binary_sensor(zone, "open").serialize()
            tamper = factory.make_zone_status_binary_sensor(zone, "tamper").serialize()
            assert contact["device_class"] == expected
            assert tamper["device_class"] == "tamper"
            for prop, payload in (("open", contact), ("tamper", tamper)):
                assert "name" not in payload
                assert payload["device"]["name"] == f"Zone {number}"
                assert payload["device"]["model"] == "Zone"
                assert payload["device"]["model_id"] == f"{number:03d}"
                assert payload["device"]["identifiers"] == [f"Paradox_test_prt3_zone_{number:03d}"]
                assert payload["unique_id"] == f"paradox_test_prt3_zone_{number:03d}_{prop}"
                assert payload["state_topic"] == f"{options['MQTT_BASE_TOPIC']}/states/prt3/zones/{number:03d}/{prop}"
                assert (payload["payload_on"], payload["payload_off"]) == ("True", "False")
        print("PRT3 native naming, MQTT identity, zone classes and padded probe OK")
        check_code_entry(path, options, factory)
        path.write_text(json.dumps(dict(options, PRT3_MAX_ZONES=6, LIMITS={"zone": "1-3,6"})))
        core.cfg.load(str(path))
        driver = PRT3Panel(core.Paradox())
        assert list(driver._zone_ids()) == [1, 2, 3, 6]
        assert driver.parse_message(b"RR002COOOO") is None
        assert driver.parse_message(b"RZ002COOOO").zone == 2
        driver.diagnostics.connected()
        stats = driver.diagnostics.snapshot()
        assert stats["invalid_frames"] == 1
        assert stats["connected_since"].endswith("+00:00")
        assert stats["uptime"] >= 0
        assert stats["recovered_reads"] == 0
        sensors = [sensor.serialize() for sensor in factory.make_prt3_diagnostics()]
        assert len(sensors) == 7
        assert {s["value_template"] for s in sensors} == {
            "{{ value_json." + key + " | default(none) }}" for key in stats if key != "uptime"
        }
        uptime = next(s for s in sensors if s["unique_id"] == "paradox_test_diagnostic_prt3_uptime")
        assert uptime["device_class"] == "timestamp"
        assert "unit_of_measurement" not in uptime
        for sensor in sensors:
            assert sensor["entity_category"] == "diagnostic"
            assert sensor["state_topic"] == f"{options['MQTT_BASE_TOPIC']}/diagnostics/prt3"
            assert "command_topic" not in sensor
        review = factory.make_prt3_zone_reviews().serialize()
        assert review["entity_category"] == "diagnostic"
        assert review["device_class"] == "problem"
        assert review["json_attributes_topic"] == review["state_topic"]
        assert review["state_topic"] == f"{options['MQTT_BASE_TOPIC']}/diagnostics/prt3/zone_reviews"
        print(f"PRT3 Enhanced {app['version']} filtering and nine diagnostics OK")
        path.write_text(json.dumps(dict(options, PRT3_SERIAL_BAUD=38400)))
        try:
            Config().load(str(path))
        except Exception as error:
            assert "PRT3_SERIAL_BAUD" in str(error)
        else:
            raise AssertionError("Unsupported PRT3 baud accepted")


if __name__ == "__main__":
    check()
