"""Run author-written continuity assertions against a ledger and optional prose."""
import argparse
import json
import re
import sys
from pathlib import Path

import ledger


def load(path):
    return json.loads(path.read_text(encoding="utf8"), object_pairs_hook=ledger.unique,
                      parse_constant=ledger.invalid)


def require(test, message):
    if not test:
        raise ValueError(message)


def normalized(text):
    return " ".join(text.casefold().replace("’", "'").split())


def run(doc, suite, prose=None, *, strict=False):
    ledger.check(doc)
    require(isinstance(suite, dict) and set(suite) <= {"events", "watch", "final"},
            "Expected events, watch and/or final")
    rules = suite.get("events", {})
    watch = suite.get("watch", {})
    final = suite.get("final", {})
    require(all(isinstance(v, dict) for v in (rules, watch, final)) and (rules or watch),
            "Provide at least one event or watch rule")
    require(prose is None or len(prose) == len(doc["chapters"]), "Prose chapter count differs")
    require(not strict or prose is not None, "Strict coverage needs --chapters")
    known = doc["events"].keys()
    require(rules.keys() <= known, f"Unknown events {rules.keys() - known}")
    for path, ids in watch.items():
        group, sep, key = path.partition(".")
        require(sep and group in ("facts", "state") and isinstance(ids, list) and ids
                and all(isinstance(e, str) and e in known for e in ids)
                and any(key in c[group] for c in doc["chapters"]), f"Invalid watch {path}")
    failures = []
    total = 0
    seen = {}
    sources = {}
    previous = []
    count = 0
    covered = 0

    def test(ok, message):
        nonlocal total
        total += 1
        if not ok:
            failures.append(message)

    for n, c in enumerate(doc["chapters"], 1):
        chapter_events = {e for s in c["scenes"] for e in s.get("events", [])}
        for path, ids in watch.items():
            group, key = path.split(".", 1)
            if key in c[group]:
                test(chapter_events.intersection(ids),
                     f'{n} [{c["id"]}] {path} updated without a listed event. Check {ids}')
        parts = None
        if prose is not None:
            parts = re.split(r"(?m)^[ \t]*\* \* \*[ \t]*$", prose[n-1])
            test(len(parts) == len(c["scenes"]) and all(t.strip() for t in parts),
                 f'{n} [{c["id"]}] manuscript scene count or empty scene')
        for j, scene in enumerate(c["scenes"], 1):
            count += 1
            matched = False
            for e in scene.get("events", []):
                if e not in rules:
                    continue
                rule = rules[e]
                at = f'{n}.{j} [{e}]'
                require(isinstance(rule, dict) and rule and set(rule) <= {"expect","set","pov","text","record","first"},
                        f"{at} invalid event rule")
                if "pov" in rule:
                    test(rule["pov"] == scene["pov"], f'{at} expected viewpoint {rule["pov"]}')
                for mode in ("text", "first"):
                    if mode not in rule:
                        continue
                    require(parts is not None, f"{at} needs --chapters")
                    lines = rule[mode]
                    require(isinstance(lines, list) and lines and all(isinstance(v,str) and v.strip() for v in lines),
                            f"{at} expected nonempty text fragments")
                    body = normalized(parts[j-1]) if j <= len(parts) else ""
                    matched = True
                    for line in lines:
                        needle = normalized(line)
                        test(needle in body, f"{at} check prose for {line!r}")
                        if mode == "first":
                            earlier = next((addr for addr, text in previous if needle in text), None)
                            test(earlier is None, f"{at} {line!r} already appears in scene {earlier}")
                for op in ("expect", "set", "record"):
                    entries = rule.get(op, {})
                    require(isinstance(entries,dict) and (op not in rule or entries), f"{at} empty {op}")
                    for key, value in entries.items():
                        require(isinstance(value,str) and value.strip(), f"{at} invalid {key}")
                        if op == "expect":
                            test(seen.get(key) == value,
                                 f"{at} {key} expected {value}, got {seen.get(key)} from {sources.get(key)}")
                        elif op == "set":
                            seen[key], sources[key] = value, at
                        else:
                            group, _, name = key.partition(".")
                            require(group in ("facts","state") and name, f"{at} invalid record key")
                            test(normalized(value) in normalized(c[group].get(name,"")),
                                 f"{at} chapter {key} needs {value!r}")
            if parts is not None and j <= len(parts):
                previous.append((f"{n}.{j}", normalized(parts[j-1])))
            if strict:
                test(matched, f"{n}.{j} add a text anchor or first-use check")
            covered += int(matched)
    for key,value in final.items():
        require(isinstance(value,str) and value.strip(), f"Invalid final {key}")
        test(seen.get(key) == value, f"end {key} expected {value}, got {seen.get(key)} from {sources.get(key)}")
    return dict(chapters=len(doc["chapters"]), scenes=count, prose_scenes=covered,
                assertions=total, failures=failures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("suite", type=Path)
    parser.add_argument("--chapters", type=Path, help="Folder of 001.md, 002.md, ...")
    parser.add_argument("--json", action="store_true", help="Machine-readable report")
    parser.add_argument("--strict", action="store_true", help="Require a prose assertion in every scene")
    args = parser.parse_args()
    try:
        doc, suite = load(args.ledger), load(args.suite)
        prose = None
        if args.chapters:
            files = sorted((p for p in args.chapters.glob("*.md") if p.stem.isdigit()),
                           key=lambda p:int(p.stem))
            require(files and all(p.name == f"{i:03}.md" for i,p in enumerate(files,1)),
                    "Expected contiguous numbered chapters starting at 001.md")
            prose = [p.read_text(encoding="utf8") for p in files]
        report = run(doc, suite, prose, strict=args.strict)
    except (OSError,ValueError,TypeError,KeyError) as exc:
        if args.json:
            print(json.dumps({"error":str(exc)}))
        else:
            print(str(exc), file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False))
    else:
        print("{chapters} chapters, {scenes} scenes, {prose_scenes} with prose anchors, "
              "{assertions} checks".format(**report))
        for item in report["failures"]:
            print("FAIL",item)
        print(f'{len(report["failures"])} failed')
    return int(bool(report["failures"]))


if __name__ == "__main__":
    sys.exit(main())
