"""Compile numbered Markdown and editorial records using only project data."""
import argparse
from html import escape
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

import effect
import intent
import ledger
from storytest import load, require, run


def read(path):
    return path.read_text(encoding="utf8")


def section(text, heading):
    lines = text.splitlines()
    require(lines.count(heading) == 1 and heading.startswith("#"), f"Check heading {heading}")
    depth = len(heading.split()[0])
    block = []
    for line in lines[lines.index(heading)+1:]:
        if re.match(r"^#{1," + str(depth) + r"} ", line):
            break
        block.append(line)
    require("".join(block).strip(), f"Empty section {heading}")
    return "\n".join(block).strip()


def scenes(text):
    return re.split(r"(?m)^[ \t]*\* \* \*[ \t]*$", text)


def compile_project(root):
    config = load(root/"project.json")
    ref = root/"reference"
    guide = read(ref/"Bible.md") if (ref/"Bible.md").exists() else ""
    doc = dict(version="0.2", title=config["title"], cast=dict(config.get("cast", {})),
               events={}, chapters=[], identities={}, extensions={}, ideas=config.get("ideas", []))
    for field in ("premise", "style"):
        doc[field] = config[field] if field in config else section(guide, config[field+"_heading"])
    for name, heading in config.get("profiles", {}).items():
        doc["cast"][name] = section(guide, heading)
    if "ideas_heading" in config:
        bank = section(guide, config["ideas_heading"])
        for entry in bank.split("\n\n"):
            if entry.startswith("**"):
                title, _, body = entry.partition("\n")
                label, sep, _ = title[2:].partition("**")
                require(sep and body.strip(), "Expected bold proposal title and body")
                if "superseded" not in label.casefold():
                    doc["ideas"].append(label + " — " + body.strip())
    if (ref/"Identities.json").exists():
        doc["identities"] = load(ref/"Identities.json")
    for file, key in [("Effects", "x-reader-effect"), ("Intent", "x-intent"), ("Recall", "x-recall")]:
        path = ref/(file+".json")
        if path.exists():
            doc["extensions"][key] = load(path)
    sources = sorted(p for p in (root/"chapters").glob("*.md") if p.stem.isdigit())
    records = sorted(p for p in (root/"records").glob("*.json") if p.stem.isdigit())
    require(sources and len(sources) == len(records), "Pair each numbered chapter with one record")
    prose = []
    for i, (source, record) in enumerate(zip(sources, records), 1):
        require(source.stem == record.stem == f"{i:03}", "Number chapter pairs from 001 without gaps")
        text = read(source).strip()
        header, _, body = text.partition("\n")
        parts = scenes(body)
        require(header.startswith("## ") and all(s.strip() for s in parts), f"Check {source}")
        prose.append(text)
        row = load(record)
        chapter = {k: row[k] for k in ("summary","time","state","facts","focus","review")}
        chapter.update(id=row["chapter_id"], title=header[3:], scenes=[])
        require(len(parts) == len(row["scenes"]) == len(row["events"]), f"Scene count in {record}")
        for j, (line, events) in enumerate(zip(row["scenes"], row["events"]), 1):
            who, place, beat = map(str.strip, line.split("|", 2))
            require(isinstance(events, dict) and not doc["events"].keys() & events.keys(),
                    f"Invalid or repeated events at {i}.{j}")
            chapter["scenes"].append(dict(pov=None if who.lower()=="external" else who.lower(),
                place=place, beat=beat, source=f"chapters/{source.name} · scene {j}", events=list(events)))
            doc["events"].update(events)
        doc["chapters"].append(chapter)
    if "related" in config:
        doc["extensions"]["x-related"] = config["related"]
    ledger.check(doc)
    return doc, prose


def packet(root, doc, prose):
    config = load(root/"project.json")
    last = doc["chapters"][-1]
    cast = list(dict.fromkeys(config.get("leads", []) + list(last["state"])))
    ref = root/"reference"
    parts = [ledger.brief(doc, doc["chapters"], cast, 3, True)]
    if "rules_heading" in config:
        parts.append(section(read(ref/"Bible.md"), config["rules_heading"]))
    if (ref/"Style.md").exists():
        parts.append(read(ref/"Style.md"))
    parts.extend(["## Ending", "\n\n".join(prose[-1].split("\n\n")[-10:])])
    refs = sorted(ref.glob("Review-[0-9]*.md"))
    for path in [ref/"Review.md"] + refs[-1:]:
        if path.exists():
            parts.append("Review before continuing · reference/" + path.name)
    return "\n\n".join(parts)


def reader(doc, prose):
    out = ['<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
           '<style>body{margin:3rem auto;padding:0 6%;max-width:35em;font:1.25rem/1.65 Georgia,serif;background:#faf5ea;color:#30251f}a{color:#75462f}h1,h2,hr{text-align:center}h2{margin-top:3em}p{margin:0}p+p{text-indent:1.4em}hr{width:16%;margin:2em auto}</style>',
           '<title>'+escape(doc["title"])+'</title><h1>'+escape(doc["title"])+'</h1>']
    for i,c in enumerate(doc["chapters"],1):
        out.append(f'<a href="#ch{i}">'+escape(c["title"])+'</a><br>')
    for i,text in enumerate(prose,1):
        head, body = text.split("\n",1)
        out.append(f'<h2 id="ch{i}">'+escape(head[3:])+'</h2>')
        for para in body.strip().split("\n\n"):
            out.append('<hr>' if para.strip()=='* * *' else '<p>'+escape(para)+'</p>')
    return "\n".join(out)


def build(root, doc, prose):
    out = root/"build"
    files = {"story.json":json.dumps(doc, ensure_ascii=False, indent=2),
             "Next.md":packet(root, doc, prose), "Read.html":reader(doc, prose)}
    if "x-reader-effect" in doc["extensions"]:
        files["Effects.md"] = effect.report(doc)
    if "x-intent" in doc["extensions"]:
        files["Direction.md"] = intent.review(doc, doc["chapters"])
    out.mkdir(exist_ok=True)
    for name, content in files.items():
        (out/name).write_text(content+"\n", encoding="utf8")
    return out


def matches(phrase, text):
    return re.search(r"(?<!\w)" + re.escape(phrase.strip()) + r"(?!\w)", text, re.I)


def retrieve(doc, prose, query, through=None, limit=5):
    """Prefer linked sources, then exact passages. Notes never become quotations."""
    require(query and query.strip() and limit > 0, "Give a query and positive limit")
    require(through is None or 0 <= through <= len(prose), "Invalid chapter cutoff")
    results = []
    visible = {e for c in doc["chapters"][:through] for scene in c["scenes"] for e in scene["events"]}
    aliases = {term.casefold() for event, terms in doc["extensions"].get("x-related", {}).items()
               if event in visible for term in terms}
    direct = query.strip().casefold() in aliases
    for i, chapter in enumerate(doc["chapters"][:through], 1):
        for j, (scene, body) in enumerate(zip(chapter["scenes"], scenes(prose[i-1])), 1):
            paras = body.strip().split("\n\n")
            linked = []
            for event in scene["events"]:
                terms = doc["extensions"].get("x-related", {}).get(event, [])
                if any(matches(t, query) for t in [event]+terms):
                    linked.append((event, terms))
            words = set(re.findall(r"\w{3,}", query.casefold())) - {"the","and","for","was","what","did","how","who"}
            def score(para):
                exact = bool(matches(query, para))
                hits = 0 if direct else sum(bool(matches(w, para)) for w in words)
                related = sum(len(t.split()) * bool(matches(t, para)) for _, terms in linked for t in terms)
                return (int(exact)*5 + hits + related, exact)
            (weight, exact), para = max(((score(p),p) for p in paras),key=lambda a:a[0])
            if not weight and not linked:
                continue
            label = "exact" if exact else "word overlap"
            if linked:
                label = "related via " + ", ".join(e for e,_ in linked)
                if not weight:
                    label += " · scene opening"
            line = f"{i}.{j} [{label}] {para}"
            for event, _ in linked:
                line += "\nEditorial note · " + doc["events"][event]
            results.append(((bool(linked), weight, i), line))
    return [line for _,line in sorted(results, key=lambda x:x[0], reverse=True)[:limit]]


def search(prose, phrase):
    require(phrase and phrase.strip(), "Give a word or quoted phrase")
    for i, text in enumerate(prose, 1):
        for j, scene in enumerate(scenes(text), 1):
            for para in scene.split("\n\n"):
                if matches(phrase, para):
                    yield f"{i}.{j} · {para.strip()}"


def bundle(root):
    # Only recognized source data travels. Exclude generated outputs and scripts.
    files = [root/"project.json"]
    for folder, suffix in [("chapters", ".md"), ("records", ".json")]:
        files += sorted(p for p in (root/folder).glob("*"+suffix) if p.stem.isdigit())
    ref = root/"reference"
    for name in ("Bible.md", "Style.md", "Review.md", "Intent.json", "Effects.json",
                 "Recall.json", "Identities.json", "Continuity.checks.json"):
        if (ref/name).is_file():
            files.append(ref/name)
    files += sorted(ref.glob("Review-[0-9]*.md"))
    target = root/"build"/"author-data.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", ZIP_DEFLATED) as z:
        for source in files:
            require(source.resolve() == root.resolve()/source.relative_to(root), "Refusing linked source")
            z.write(source, source.relative_to(root))
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["verify", "build", "packet", "scene", "plan", "search", "bundle", "retrieve"])
    parser.add_argument("root", type=Path)
    parser.add_argument("address", nargs="?")
    parser.add_argument("--through", type=int)
    parser.add_argument("--limit", type=int, default=5)
    args = parser.parse_args()
    if args.through is not None and args.command != "retrieve":
        parser.error("--through is only for retrieve")
    try:
        root = args.root
        doc, prose = compile_project(root)
        if args.command == "retrieve":
            print("\n\n".join(retrieve(doc, prose, args.address, args.through, args.limit)) or "No manuscript matches")
            return
        if args.command == "search":
            print("\n".join(search(prose, args.address)) or "No manuscript matches")
            return
        if args.command == "scene":
            i,j = map(int, (args.address or "").split("."))
            require(1 <= i <= len(prose) and 1 <= j <= len(scenes(prose[i-1])), "Unknown scene")
            print(scenes(prose[i-1])[j-1].strip())
            return
        if args.command == "packet":
            print(packet(root, doc, prose))
            return
        if args.command == "plan":
            print(effect.report(doc))
            return
        checks = root/"reference/Continuity.checks.json"
        if checks.exists() or args.command == "verify":
            report = run(doc, load(checks), prose, strict=True)
            print(json.dumps(report, indent=2))
            require(not report["failures"], "Review failed checks")
        else:
            print("Structural checks only. No continuity suite supplied.")
        if "x-intent" in doc["extensions"]:
            due = intent.due(doc["extensions"]["x-intent"], doc["chapters"])
            require(not due, f"Direction reviews due at {due}")
        if args.command == "bundle":
            print(bundle(root))
        if args.command == "build":
            print(build(root, doc, prose))
    except (ValueError, KeyError, TypeError, OSError, AttributeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
