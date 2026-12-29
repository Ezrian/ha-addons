"""Generate the optional native Supervisor dropdowns. Run with --check in CI."""

import argparse
import json
from pathlib import Path
import re

APP = Path(__file__).resolve().parents[1] / "pai_enhanced"
CLASSES = "motion|door|window|opening|problem|safety|moisture|smoke|carbon_monoxide|heat"
TEXT = {
    "fr": (
        "Classe du capteur", "Vérification",
        "Nom modifié sur le panneau. Consulter « Zones à vérifier », puis choisir « Vérifiée », enregistrer et redémarrer PAI Enhanced.",
    ),
    "en": (
        "Sensor class", "Review",
        "Panel name changed. Check the zone review diagnostic, select Vérifiée, save and restart PAI Enhanced.",
    ),
}


def generate(path, section, language=None):
    obj = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {section: {}}
    fields = obj[section]
    for key in list(fields):
        if re.fullmatch("PRT3_ZONE_[0-9]{3}_(CLASS|REVIEW)", key):
            del fields[key]
    for n in range(1, 193):
        prefix = f"PRT3_ZONE_{n:03d}_"
        if language:
            label, review, help_text = TEXT[language]
            fields[prefix + "CLASS"] = {"name": f"Zone {n:03d} · {label}"}
            fields[prefix + "REVIEW"] = {
                "name": f"Zone {n:03d} · {review}",
                "description": help_text,
            }
        else:
            fields[prefix + "CLASS"] = f"list({CLASSES})?"
            fields[prefix + "REVIEW"] = "list(À vérifier|Vérifiée)?"
    return obj


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = [(APP / "config.json", "schema", None)]
    files.extend((APP / "translations" / f"{lang}.json", "configuration", lang) for lang in TEXT)
    for path, section, language in files:
        expected = generate(path, section, language)
        content = json.dumps(expected, ensure_ascii=False, indent=2) + "\n"
        if args.check:
            if content != path.read_text(encoding="utf-8"):
                raise SystemExit(f"Run tools/generate_zone_fields.py to update {path}")
        else:
            path.write_bytes(content.encode("utf-8"))


if __name__ == "__main__":
    main()
