"""Check the generated atlas and the public directory inventories together."""

from collections import Counter
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

import observatory as sky


REPORT = Path("art/atlas-review.json")
INTERVAL = timedelta(days=28)


def due(path, today):
    if path.is_symlink():
        raise ValueError("Unexpected linked atlas report")
    try:
        previous = json.loads(path.read_text(encoding="utf8"))
        last = date.fromisoformat(previous["checked_on"])
        return (previous["version"] != 1 or set(previous["directories"]) != set(sky.ORG_TOPICS)
                or last > today or today >= last + INTERVAL)
    except (FileNotFoundError, KeyError, ValueError, TypeError):
        return True


def directory(org):
    # Public reports only. The personal workflow cannot modify other owners.
    url = f"https://raw.githubusercontent.com/{org}/.github/main/.github/project-inventory.json"
    with urlopen(Request(url, headers={"User-Agent": "Myles-public-atlas-review"}), timeout=10) as reply:
        if reply.status != 200 or reply.url != url:
            raise ValueError("Unexpected inventory response")
        record = json.loads(reply.read(131072))
    if (record["owner"] != org or record["version"] != 1 or
            record["status"] not in ("ok", "review") or
            type(record["eligible_public_projects"]) is not int):
        raise ValueError("Unexpected inventory")
    return record


def verify(out, today, read):
    catalog = json.loads((out/"catalog.json").read_text(encoding="utf8"))
    names = [sky.full_name(p) for p in catalog]
    owners = Counter(n.split("/")[0] for n in names)
    if not names or len(set(names)) != len(names) or not owners.keys() <= sky.OWNER_IDS.keys():
        raise ValueError("Invalid atlas membership")
    for lang in ("", ".zh"):
        text = (out/f"README{lang}.md").read_text(encoding="utf8")
        if any(f"](https://github.com/{name})" not in text for name in names):
            raise ValueError("Missing project in the bilingual index")
    charts = 0
    for caption in ("", "-zh", "-ja"):
        kinds = ("", "-horizon") if caption == "-ja" else ("", "-mobile", "-horizon")
        for kind in kinds:
            svg = ElementTree.parse(out/f"libra{kind}{caption}.svg").getroot()
            if svg.tag != "{http://www.w3.org/2000/svg}svg":
                raise ValueError("Invalid atlas artwork")
            charts += 1
    checks = {}
    for org in sky.ORG_TOPICS:
        record = read(org)
        day = date.fromisoformat(record["checked_on"])
        age = (today - day).days
        status = record["status"] if 0 <= age <= 35 else "stale"
        checks[org] = {"directory_checked_on": day.isoformat(),
                       "projects_at_last_inventory": record["eligible_public_projects"],
                       "status": status}
    return {"version": 1, "checked_on": today.isoformat(),
            "next_review_from": (today+INTERVAL).isoformat(),
            "atlas_projects": len(names), "atlas_projects_by_owner": dict(owners),
            "pins": len([p for p in catalog if p.get("pin")]),
            "verified_indexes": ["en", "zh"], "verified_charts": charts,
            "directories": checks}


def refresh(out, report, today, read=directory):
    if not due(report, today):
        return False
    result = verify(out, today, read)
    for org, item in result["directories"].items():
        if item["status"] != "ok":
            print(f"::warning::{org} inventory needs attention ({item['status']}).")
    print("Atlas checked:", result["atlas_projects"], "projects and", result["verified_charts"], "illustrations.")
    report.write_bytes((json.dumps(result, indent=2, sort_keys=True) + "\n").encode("utf8"))
    return True


if __name__ == "__main__":
    refresh(sky.OUT, REPORT, datetime.now(timezone.utc).date())
