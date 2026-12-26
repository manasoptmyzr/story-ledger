"""Story Ledger 0.2. Standard library only."""
import argparse
import json
import re
from pathlib import Path

SCHEMA = json.loads(Path(__file__).with_name("schema.json").read_text(encoding="utf8"))


def unique(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate key {k}")
        out[k] = v
    return out


def invalid(value):
    raise ValueError(f"Invalid JSON constant {value}")


def shape(value, rule, path="$"):
    """Only the keywords used by the bundled schema are implemented."""
    if "$ref" in rule:
        rule = SCHEMA["$defs"][rule["$ref"].split("/")[-1]]
    if "enum" in rule and value not in rule["enum"]:
        raise ValueError(f"Unexpected value at {path}")
    if "const" in rule and value != rule["const"]:
        raise ValueError(f"{path} must be {rule['const']}")
    if "type" not in rule:
        return
    kind = rule["type"]
    if value is None and "null" in kind:
        return
    if isinstance(kind, list):
        kind = kind[0]
    if kind in ("integer", "boolean"):
        if type(value) is not (int if kind == "integer" else bool):
            raise ValueError(f"Wrong type at {path}")
        if kind == "integer" and not rule.get("minimum",value) <= value <= rule.get("maximum",value):
            raise ValueError(f"Out of range at {path}")
        return
    if not isinstance(value, {"array": list, "object": dict, "string": str}[kind]):
        raise ValueError(f"{path} must be {kind}")
    if kind == "string":
        if len(value) < rule.get("minLength", 0) or (
            "pattern" in rule and not re.fullmatch(rule["pattern"], value)
        ):
            raise ValueError(f"Invalid string at {path}")
    if kind == "array":
        if len(value) < rule.get("minItems", 0):
            raise ValueError(f"{path} is too short")
        for i, item in enumerate(value):
            shape(item, rule["items"], f"{path}[{i}]")
        if rule.get("uniqueItems") and len(set(value)) != len(value):
            raise ValueError(f"Duplicate at {path}")
    if kind == "object":
        for key in rule.get("required", []):
            if key not in value:
                raise ValueError(f"Missing {path}.{key}")
        for key, item in value.items():
            if "propertyNames" in rule:
                shape(key, rule["propertyNames"], f"{path} key {key!r}")
            sub = rule.get("properties", {}).get(key, rule.get("additionalProperties", {}))
            if sub is False:
                raise ValueError(f"Unknown field {path}.{key}")
            if sub is True:
                continue
            shape(item, sub, f"{path}.{key}")


def check(doc):
    shape(doc, SCHEMA)
    ids, facts = set(), set()
    for c in doc["chapters"]:
        name = c["id"]
        if name in ids:
            raise ValueError(f"Duplicate chapter {name}")
        ids.add(name)
        people = set(c["state"]) | {s["pov"] for s in c["scenes"] if s["pov"]}
        facts.update(c["facts"])
        for group, missing in [("cast", people - doc["cast"].keys()),
                               ("facts", set(c["focus"]) - facts)]:
            if missing:
                raise ValueError(f"{name}: unknown {group} {sorted(missing)}")


    if 'x-recall' in doc.get('extensions', {}):
        import recall
        recall.validate(doc['extensions']['x-recall'], doc['events'], facts)
    if "x-related" in doc.get("extensions", {}):
        links = doc["extensions"]["x-related"]
        if not isinstance(links, dict) or not all(
                event in doc["events"] and isinstance(terms, list) and terms
                and all(isinstance(t, str) and t.strip() for t in terms)
                for event, terms in links.items()):
            raise ValueError("x-related requires known events with nonempty search terms")
    from continuity import plan
    runs = plan(doc)
    if "x-intent" in doc.get("extensions", {}):
        import intent
        intent.validate(doc)
    if "x-reader-effect" in doc.get("extensions", {}):
        import effect
        effect.validate(doc)
    return runs


def replay(chapters):
    state, facts = {}, {}
    for c in chapters:
        for field, table in [("state", state), ("facts", facts)]:
            for key, text in c[field].items():
                table[key] = f"{text} [{c['id']}]"
    return state, facts


def brief(doc, chapters, cast, recent, with_recall=False):
    state, facts = replay(chapters)
    lines = ["# " + doc["title"], doc["premise"], doc["style"], "## People"]
    data = doc.get("extensions", {}).get("x-intent")
    if data:
        import intent
        lines.insert(3, intent.handoff(data, chapters, facts, chapters[-1]["focus"] if chapters else []))
    for name in cast or doc["cast"]:
        if name not in doc["cast"]:
            raise ValueError(f"Unknown character {name}")
        lines.append(f"**{name}** — {doc['cast'][name]} {state.get(name, '')}".strip())
    if chapters:
        last = chapters[-1]
        lines.append("## Through " + last["time"])
        lines.extend(c["title"] + " — " + c["summary"] for c in chapters[-recent:])
        lines.append("## Carry forward")
        lines.extend(f"{key} — {facts[key]}" for key in last["focus"])
        if with_recall:
            import recall
            notes = recall.render(doc.get("extensions", {}).get("x-recall", {}),
                                  recall.locations(chapters), facts, last["focus"])
            if notes:
                lines.extend(["## Related scenes", notes])
    return "\n\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "brief", "find", "audience", "recall", "direction", "effect"])
    parser.add_argument("ledger", type=Path)
    parser.add_argument("phrase", nargs="?")
    parser.add_argument("--through", type=int, help="Number of chapters to include")
    parser.add_argument("--recent", type=int, default=3)
    parser.add_argument("--cast", nargs="+")
    parser.add_argument("--with-recall", action="store_true",
                        help="Append related scene notes to the writer brief")
    parser.add_argument("--require-reviewed", action="store_true",
                        help="Fail direction if a completed interval has no editorial review")
    args = parser.parse_args()
    if args.require_reviewed and args.command != "direction":
        parser.error("--require-reviewed works only with direction")
    if args.with_recall and args.command != "brief":
        parser.error("--with-recall works only with brief")
    try:
        doc = json.loads(args.ledger.read_text(encoding="utf8"), object_pairs_hook=unique,
                         parse_constant=invalid)
        runs = check(doc)
        if args.command == "audience":
            if args.phrase not in runs:
                raise ValueError("Choose a release ID: " + ", ".join(runs))
            result = runs[args.phrase]
            for phase in ("entry", "new", "exit"):
                print(phase.upper())
                for key in result[phase]:
                    print(key, doc["events"][key])
            return
        if args.command == "check":
            print(f"Valid Story Ledger 0.2. {len(doc['chapters'])} chapters.")
            return
        if args.through is not None and not 0 <= args.through <= len(doc["chapters"]):
            raise ValueError("Chapter count outside ledger")
        chapters = doc["chapters"][:args.through]
        if args.command == "effect":
            import effect
            print(effect.report(doc, args.through))
        elif args.command == "direction":
            import intent
            print(intent.review(doc, chapters))
            if args.require_reviewed and intent.due(doc["extensions"]["x-intent"], chapters):
                raise ValueError("Editorial review missing at a completed checkpoint")
        elif args.command == "recall":
            import recall
            where = recall.locations(chapters)
            _, facts = replay(chapters)
            cards = doc.get('extensions', {}).get('x-recall', {})
            if args.phrase in where:
                print(where[args.phrase], args.phrase, doc['events'][args.phrase])
                return
            keys = [args.phrase] if args.phrase else (chapters[-1]['focus'] if chapters else [])
            text = recall.render(cards, where, facts, keys, explicit=bool(args.phrase))
            if not text and args.phrase in facts:
                text = facts[args.phrase]
            print(text or 'No linked notes through this chapter.')
        elif args.command == "brief":
            if args.recent < 1:
                raise ValueError("--recent must be positive")
            print(brief(doc, chapters, args.cast, args.recent, args.with_recall))
        else:
            if not args.phrase:
                raise ValueError("Supply a search phrase")
            for c in chapters:
                entries = [(k, c[k]) for k in ("title", "time", "summary")]
                for field in ("state", "facts"):
                    entries.extend((field + "." + k, v) for k, v in c[field].items())
                entries.extend(("event." + key, doc["events"][key])
                               for scene in c["scenes"] for key in scene.get("events", []))
                entries.extend(("/" + str(i), " · ".join(str(v) for v in s.values()))
                               for i, s in enumerate(c["scenes"], 1))
                for label, text in entries:
                    if args.phrase.casefold() in (label + " " + text).casefold():
                        print(c["id"], label, text)
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
