"""Render the Blueprint's actual templates with simulated MQTT state changes."""

from pathlib import Path

from jinja2 import Environment, StrictUndefined
import yaml


class BlueprintLoader(yaml.SafeLoader):
    pass


BlueprintLoader.add_constructor("!input", lambda loader, node: loader.construct_scalar(node))
root = Path(__file__).resolve().parents[1]
path = root / "blueprints/automation/pai_enhanced/zones_a_verifier.yaml"
bp = yaml.load(path.read_text(encoding="utf-8"), Loader=BlueprintLoader)
assert bp["blueprint"]["domain"] == "automation"
assert bp["variables"]["sensor"] == "diagnostic"
assert {"trigger": "state", "entity_id": "diagnostic"} in bp["triggers"]
assert {"trigger": "homeassistant", "event": "start"} in bp["triggers"]
env = Environment(undefined=StrictUndefined)


def render(state, active, sensor="binary_sensor.zones_a_verifier"):
    env.globals.update(
        sensor=sensor,
        is_state=lambda entity, expected: entity == sensor and state == expected,
        state_attr=lambda entity, key: active if entity == sensor and key == "active" else None,
    )
    env.globals["reminder_id"] = env.from_string(bp["variables"]["reminder_id"]).render()
    for case in bp["actions"][0]["choose"]:
        condition = env.from_string(case["conditions"]).render()
        assert condition in ("True", "False")
        if condition == "True":
            action, = case["sequence"]
            data = {k: env.from_string(v).render().strip() for k, v in action["data"].items()}
            return action["action"], data
    return None


a = dict(zone="017", old_name="Porte avant", new_name="Fenêtre bureau", device_class="window")
b = dict(zone="021", old_name="Garage", new_name="", device_class="motion")
create, first = render("on", [a, b])
assert create == "persistent_notification.create"
assert "2 zones" in first["title"]
assert "Zone 017" in first["message"] and "Zone 021" in first["message"]
assert "Porte avant" in first["message"].replace("\u00a0", " ")
assert "Fenêtre" in first["message"] and "Sans nom" in first["message"]
assert "Une confirmation est requise dans la configuration de PAI Enhanced." in first["message"]
update, second = render("on", [b])
assert update == create and "Zone 021" in second["title"]
assert "017" not in second["message"] and "021" in second["message"]
dismiss, last = render("off", [])
assert dismiss == "persistent_notification.dismiss"
assert first["notification_id"] == second["notification_id"] == last["notification_id"]
assert render("off", [], "binary_sensor.other")[1]["notification_id"] != last["notification_id"]
for state in ("unavailable", "unknown", "off", "on"):
    assert render(state, None) is None
assert render("off", [a]) is None
assert render("on", []) is None
print("Blueprint triggers, grouped updates, missing data and dismissal OK")
