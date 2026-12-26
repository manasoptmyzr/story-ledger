"""Optional author plans and reader impressions. No inference from prose."""


def validate(doc):
    data = doc["extensions"]["x-reader-effect"]
    chapters = doc["chapters"]
    pos = {c["id"]: n for n, c in enumerate(chapters, 1)}
    if not isinstance(data, dict) or set(data) - {"stretches", "deltas"}:
        raise ValueError("Expected x-reader-effect object with stretches or deltas")

    def fields(item, required, extra=()):
        if (not isinstance(item, dict) or set(item) - set(required) - set(extra)
                or any(not isinstance(item.get(k), str) or not item[k].strip() for k in required)):
            raise ValueError("Reader effect requires text for " + ", ".join(required))

    plans = data.get("stretches", [])
    deltas = data.get("deltas", {})
    if not isinstance(plans, list) or not isinstance(deltas, dict):
        raise ValueError("Expected stretches array and deltas object")
    for plan in plans:
        fields(plan, ["entry", "aim", "open", "approach"], ["after", "through", "span", "reading"])
        start = plan.get("after")
        if "after" in plan and (not isinstance(start, str) or start not in pos):
            raise ValueError("Unknown stretch start")
        if "through" in plan:
            end = plan["through"]
            if (not isinstance(end, str) or pos.get(end, 0) <= pos.get(start, 0)
                    or "span" in plan):
                raise ValueError("Invalid stretch end")
            if "reading" in plan:
                fields(plan["reading"], ["source", "impression", "decision"])
        elif type(plan.get("span")) is not int or plan["span"] < 1 or "reading" in plan:
            raise ValueError("Open plans need a positive span and cannot claim a reading")
    for key, item in deltas.items():
        fields(item, ["shift"], ["events"])
        refs = item.get("events")
        if key not in pos or not isinstance(refs, list) or not refs:
            raise ValueError("Each delta needs a chapter and supporting events")
        local = {e for s in chapters[pos[key]-1]["scenes"] for e in s.get("events", [])}
        if any(not isinstance(e, str) or e not in local for e in refs):
            raise ValueError(f"Reader delta evidence must come from {key}")


def report(doc, through=None):
    data = doc.get("extensions", {}).get("x-reader-effect")
    if data is None:
        raise ValueError("No x-reader-effect plans in this ledger")
    pos = {c["id"]: n for n, c in enumerate(doc["chapters"][:through], 1)}
    out = ["# Reader experience · author notes"]
    for item in data.get("stretches", []):
        first = pos.get(item.get("after"), 0) + 1
        if "through" in item:
            if item["through"] not in pos:
                continue
            heading = f'{first}–{pos[item["through"]]}'
        elif through is None:
            heading = f'Proposed from {first} · about {item["span"]} chapters'
        else:
            continue
        out.append("## " + heading)
        for label, key in [("At entry", "entry"), ("By the end", "aim"),
                           ("Keep open", "open"), ("Approach", "approach")]:
            out.append(f'**{label}** · {item[key]}')
        if "reading" in item:
            r = item["reading"]
            out.extend([f'**{r["source"]}** · {r["impression"]}', "**Decision** · " + r["decision"]])
    out.append("## Changes supported by the text")
    for key, n in pos.items():
        d = data.get("deltas", {}).get(key)
        if d:
            out.append(f'{n}. {d["shift"]} ({" · ".join(d["events"])})')
    return "\n\n".join(out)
