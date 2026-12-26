"""Editorial intent, kept independent of chapter focus and optional recall."""
import re
from continuity import anchors


def require(ok, message):
    if not ok:
        raise ValueError("x-intent: " + message)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def validate(doc):
    data = doc.get("extensions", {}).get("x-intent", {})
    fields = {"audience", "promise", "goals", "interval", "protect", "reviews"}
    require(isinstance(data, dict) and set(data) == fields, "expected " + ", ".join(sorted(fields)))
    for key in ("audience", "promise"):
        require(text(data[key]), "missing " + key)
    interval = data["interval"]
    require(type(interval) is int and interval >= 2, "review interval must span multiple chapters")
    goals = data["goals"]
    require(isinstance(goals, dict) and goals and all(
        re.fullmatch("[a-z][a-z0-9_-]*", k) and text(v) for k,v in goals.items()), "invalid goals")
    facts = {k for c in doc["chapters"] for k in c["facts"]}
    keys = data["protect"]
    require(isinstance(keys, list) and all(text(k) and k in facts for k in keys)
            and len(set(keys)) == len(keys), "unknown or duplicate protected fact")
    ends = {c["id"]: i for i,c in enumerate(doc["chapters"],1)}
    refs = anchors(doc)
    require(isinstance(data["reviews"], dict), "reviews must be keyed by chapter ID")
    for end, review in data["reviews"].items():
        require(end in ends and ends[end] % interval == 0, f"{end} is not a review boundary")
        require(isinstance(review,dict) and review.keys() == goals.keys(), f"{end} must address every goal")
        for key, row in review.items():
            label = end + "/" + key
            require(isinstance(row, dict) and set(row) == {"reading","events","note"}, label)
            require(row["reading"] in ("present","resting","watch") and text(row["note"]), label)
            events = row["events"]
            require(isinstance(events,list) and all(text(e) and e in refs and
                    ends[end]-interval <= refs[e][0] < ends[end] for e in events),
                    label + " needs event IDs from this interval")
            require(row["reading"] != "present" or events, label + " needs evidence")


def due(data, chapters):
    return [c["id"] for i,c in enumerate(chapters,1)
            if i % data["interval"] == 0 and c["id"] not in data["reviews"]]


def handoff(data, chapters, facts, active):
    if not data:
        return ""
    lines = ["## Across the whole work", data["audience"], data["promise"],
             "A chapter can leave any of these qualities offstage. Follow the immediate scene."]
    keep = [k for k in data["protect"] if k in facts and k not in active]
    if keep:
        lines.append("## Remember even when offstage")
        lines.extend(f"{k} — {facts[k]}" for k in keep)
    missing = due(data, chapters)
    if missing:
        lines.append("Separate editorial review due through " + ", ".join(missing) + ".")
    return "\n\n".join(lines)


def review(doc, chapters):
    data = doc.get("extensions", {}).get("x-intent")
    if not data:
        raise ValueError("No x-intent. See INTENT.md.")
    interval = data["interval"]
    refs = anchors(doc)
    lines = ["# Direction review", data["audience"], data["promise"],
             "Read the sequence as a whole. An absence can be deliberate. No chapter owes a particular beat."]
    for key, goal in data["goals"].items():
        lines.append("## " + key + " — " + goal)
        last_present = None
        for n in range(interval, len(chapters)+1, interval):
            end = chapters[n-1]["id"]
            label = f"{n-interval+1}–{n}"
            if end not in data["reviews"]:
                lines.append(label + " · unreviewed")
                continue
            row = data["reviews"][end][key]
            if row["reading"] == "present":
                last_present = label
            evidence = ", ".join(f"{refs[e][1]} [{e}]" for e in row["events"])
            lines.append(f"{label} · {row['reading']} · {row['note']}" + ("\n\n" + evidence if evidence else ""))
        if len(chapters) >= interval:
            lines.append("Last marked present · " + (last_present or "no reviewed example yet"))
    missing = due(data, chapters)
    lines.append("Outstanding reviews · " + (", ".join(missing) if missing else "none"))
    lines.append(f"Next checkpoint after chapter {(len(chapters)//interval+1)*interval}.")
    return "\n\n".join(lines)
