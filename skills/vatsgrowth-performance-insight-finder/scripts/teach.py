"""Teach the Insight Finder a rule. Rules live in rules.json and every run reads them.

Vatsgrowth Performance Insight Finder by Vaibhav Vats - CC BY 4.0

Usage (one or more changes per call; --said keeps the user's own words):
  python teach.py rules.json --said "Our margin is 28%" --set breakeven_roas=3.57
  python teach.py rules.json --protect "aquaflow"            # never mark as Cut
  python teach.py rules.json --competitor "milton"
  python teach.py rules.json --theme "travel=travel,trip,car"
  python teach.py rules.json --alias "amazon_orders.revenue=item price incl tax"
  python teach.py rules.json --flag "Blinkit|cpm|>|1500|Costly views|Lower the bid"
  python teach.py rules.json --remove protect=aquaflow       # undo
  add --by "Name" to record who taught it.

rules.json keys: breakeven_roas, min_spend, min_clicks, reorder_days, overstock_days,
protect, competitors, themes, aliases {report_id: {field: [aliases]}}, flags, custom_reports, history.
  python teach.py rules.json --save-map map.json   # user confirmed Claude's mapping of a new report
Every change is added to history with the date, who, what they said, before and after.
"""
import argparse
import datetime
import json
import os

NUMS = {"breakeven_roas", "min_spend", "min_clicks", "reorder_days", "overstock_days"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("rules")
    ap.add_argument("--said", default="")
    ap.add_argument("--by", default="user")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--protect", action="append", default=[])
    ap.add_argument("--competitor", action="append", default=[])
    ap.add_argument("--theme", action="append", default=[])
    ap.add_argument("--alias", action="append", default=[])
    ap.add_argument("--flag", action="append", default=[])
    ap.add_argument("--remove", action="append", default=[])
    ap.add_argument("--save-map", default=None, help="map.json confirmed by the user: saved as known report layouts")
    a = ap.parse_args()
    r = json.load(open(a.rules)) if os.path.exists(a.rules) else {"version": 1, "history": []}
    changes = []

    def log(what, before, after):
        changes.append({"what": what, "before": before, "after": after})

    for kv in a.set:
        k, v = kv.split("=", 1)
        if k not in NUMS:
            raise SystemExit(f"Unknown setting {k}. Use one of {sorted(NUMS)}")
        log(f"set {k}", r.get(k), float(v)); r[k] = float(v)
    for t in a.protect:
        r.setdefault("protect", [])
        if t.lower() not in r["protect"]:
            r["protect"].append(t.lower()); log("protect term", None, t.lower())
    for c in a.competitor:
        r.setdefault("competitors", [])
        if c.lower() not in r["competitors"]:
            r["competitors"].append(c.lower()); log("competitor", None, c.lower())
    for t in a.theme:
        name, words = t.split("=", 1)
        before = r.setdefault("themes", {}).get(name)
        r["themes"][name] = [w.strip().lower() for w in words.split(",") if w.strip()]
        log(f"theme {name}", before, r["themes"][name])
    for al in a.alias:
        key, alias = al.split("=", 1)
        rid, field = key.split(".", 1)
        lst = r.setdefault("aliases", {}).setdefault(rid, {}).setdefault(field, [])
        if alias not in lst:
            lst.append(alias); log(f"alias {rid}.{field}", None, alias)
    for f in a.flag:
        p, m, op, val, label, *act = f.split("|")
        rule = {"platform": p, "metric": m, "op": op, "value": float(val), "label": label, "action": act[0] if act else ""}
        r.setdefault("flags", []).append(rule); log("flag", None, rule)
    for rm in a.remove:
        k, v = rm.split("=", 1)
        if k in ("protect", "competitors") and v.lower() in r.get(k, []):
            r[k].remove(v.lower()); log(f"remove {k}", v.lower(), None)
        elif k == "flag":
            before = [x for x in r.get("flags", []) if x["label"] == v]
            r["flags"] = [x for x in r.get("flags", []) if x["label"] != v]; log("remove flag", before, None)
        elif k in NUMS and k in r:
            log(f"remove {k}", r.pop(k), None)
    if a.save_map:
        for m in json.load(open(a.save_map)):
            m = {k: v for k, v in m.items() if k not in ("file", "sheet")}
            r.setdefault("custom_reports", [])
            r["custom_reports"] = [x for x in r["custom_reports"] if x.get("label") != m.get("label")] + [m]
            log("new report layout", None, m.get("label"))
    if not changes:
        raise SystemExit("Nothing changed.")
    r["version"] = r.get("version", 1) + 1
    r.setdefault("history", []).append({"date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "by": a.by, "said": a.said,
                                        "changes": changes, "rules_version": r["version"]})
    json.dump(r, open(a.rules, "w"), indent=1)
    for c in changes:
        print(f"{c['what']}: {c['before']} -> {c['after']}")
    print(f"rules.json now version {r['version']}")


if __name__ == "__main__":
    main()
