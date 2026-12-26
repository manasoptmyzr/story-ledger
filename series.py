"""Export Story Ledger series plans to Inkroom drafts or timed video handoffs."""
import argparse
import json
import re
import uuid
from pathlib import Path

import ledger
from continuity import anchors


def need(condition, message):
    if not condition:
        raise ValueError(message)


def index(items):
    out = {}
    for item in items:
        key = item["id"]
        need(re.fullmatch("[a-z][a-z0-9_-]*", key) and key not in out,
             f"Invalid or duplicate id {key}")
        out[key] = item
    return out


def build(doc, series, cut, run):
    profile = series["profiles"][cut["profile"]]
    cut = dict(cut, medium=profile["medium"],
               **{"from": doc["chapters"][run["low"]]["id"], "through": doc["chapters"][run["high"]]["id"]})
    sources = anchors(doc)
    medium = cut["medium"]
    need(medium in ("comic", "video", "short"), "Expected comic or video")
    chapters = doc["chapters"]
    ids = [c["id"] for c in chapters]
    start, end = ids.index(cut["from"]), ids.index(cut["through"])
    need(start <= end, "Reversed chapter range")
    addresses = {f"{c['id']}/{j}": scene for c in chapters[start:end+1]
                 for j, scene in enumerate(c["scenes"], 1)}
    library = index(series["shots"])
    selected = cut["shots"]
    need(selected and len(set(selected)) == len(selected), "Use distinct shot IDs per cut")
    props = index(series["props"])
    cast = {k: dict({f:v for f,v in data.items() if f in ("name","identity_lock","default_wardrobe","voice")}, id=k)
            for k,data in doc["identities"].items()}
    need(set(cast) <= doc["cast"].keys(), "Unknown cast member")
    for k in ("season", "episode"):
        need(type(cut[k]) is int and cut[k] > 0, f"Invalid {k}")
    ref = {"series_id": series["id"] + "-" + cut["profile"], "series_title": doc["title"],
           "season": cut["season"], "episode": cut["episode"]}
    link = {k: cut[k] for k in ("id", "medium", "from", "through")}
    link.update(version="0.2", series=series["id"], sources={}, events={}, style=series["style"],
                profile=cut["profile"], delivery=profile, identities={}, looks={})
    meta = {"story_id": str(uuid.uuid5(uuid.NAMESPACE_URL, series["id"] + "/" + cut["id"])),
            "title": cut["title"], "lifecycle": "draft", "series": ref,
            "extensions": {"x-story-ledger": link}}
    shots, scenes, pages, jobs = [], [], [], []
    used, seen, clock = set(), set(), 0
    previous = None
    for sid in selected:
        item = library[sid]
        src = sources[item["event"]][1]
        link["events"][sid] = item["event"]
        people = []
        for cid in item["cast"]:
            data = doc["identities"][cid]
            visible = {"assets":[a for a in data.get("assets",[]) if a["status"]=="approved"],
                       "mannerisms":data.get("mannerisms","")}
            link["identities"][cid] = visible
            person = dict(cast[cid], **visible)
            if cid in item.get("looks", {}):
                look = data["looks"][item["looks"][cid]]
                link["looks"].setdefault(sid,{})[cid] = look
                person["current_look"] = look
            people.append(person)
        need(src in addresses, f"{sid}: scene {src} outside cut")
        link["sources"][sid] = src
        if src != previous:
            loc = {"name": addresses[src]["place"], "type": item["where"], "tod": item["when"]}
            need(loc["type"] in ("INT","EXT","INT/EXT") and loc["tod"] in
                 "DAY NIGHT DAWN DUSK MORNING AFTERNOON EVENING LATER SAME CONT".split(),
                 f"{sid}: invalid location or time")
            scenes.append({"id": "scene_" + sid, "act_id": "main", "loc": loc,
                           "header": f"{loc['type']}. {loc['name']} - {loc['tod']}", "shot_refs": []})
        scene = scenes[-1]
        need((item["where"], item["when"]) == (scene["loc"]["type"], scene["loc"]["tod"]),
             f"{sid}: conflicting scene location or time")
        previous = src
        scene["shot_refs"].append(sid)
        ms = item["ms"]
        need(type(ms) is int and ms > 0, f"{sid}: invalid milliseconds")
        need(isinstance(item["action"], str) and item["action"].strip(), f"{sid}: empty action")
        shot = {"id": sid, "scene_id": scene["id"], "action": item["action"],
                "duration": ms/1000, "character_refs": item["cast"], "prop_refs": item["props"],
                "v_setup": {"size": item["size"], "angle": "eye"}}
        need(item["size"] in ("ws","ms","cu","ecu","ins"), f"{sid}: unsupported framing")
        used.update(item["cast"])
        seen.update(item["props"])
        if "dialogue" in item:
            line = item["dialogue"]
            need(line["character_ref"] in item["cast"] and line["text"].strip(),
                 f"{sid}: speaker must be in cast and line nonempty")
            shot["dialogue"] = {"character_ref": line["character_ref"], "text": line["text"]}
        shots.append(shot)
        jobs.append(dict(series=ref, cut=cut["id"], source=src, shot=shot, location=scene["loc"],
                         style=series["style"], start_ms=clock, end_ms=clock+ms,
                         characters=people, event=item["event"], delivery=profile,
                         caption=item.get("caption", ""),
                         props=[props[k] for k in item["props"]],
                         motion=item.get("motion",""), ambience=item.get("ambience","")))
        clock += ms
    if medium == "comic":
        count = cut.get("panels_per_page", 3)
        need(type(count) is int and 1 <= count <= 4, "Use 1 to 4 panels per page")
        for i in range(0, len(shots), count):
            group = shots[i:i+count]
            panels = []
            step = 96 // len(group)
            for j, shot in enumerate(group):
                sid = shot["id"]
                balloons = [{"shot_ref": sid, "line": 0, "anchor_pct": [48, 20]}] if "dialogue" in shot else []
                panels.append(dict(id="panel_"+sid, shot_refs=[sid], focus=shot["action"],
                                   rect_pct=[3, 3+j*step, 94, step-2], balloons=balloons))
            pages.append(dict(id="page_"+group[0]["id"], panels=panels))
        meta["extensions"]["x-comic"] = dict(version="0.1", style=series["style"]+" "+profile["direction"],
                                              assets={}, pages=pages)
    else:
        meta["extensions"]["x-video"] = dict(version="0.1", unit="ms", duration_ms=clock, aspect=profile["aspect"],
            timeline=[{k:t[k] for k in ("start_ms","end_ms","motion","ambience","caption")} |
                      {"shot_ref":t["shot"]["id"]} for t in jobs])
    project = dict(skel_version="2.10", metadata=meta, characters=[cast[k] for k in cast if k in used],
                   props=[props[k] for k in props if k in seen], shots=shots, scenes=scenes,
                   acts=[dict(id="main", title=cut["title"], scene_refs=[s["id"] for s in scenes])])
    return project, jobs


def export(doc, folder):
    runs = ledger.check(doc)
    series = doc["extensions"]["x-series"]
    files = {}
    for cut in series["cuts"]:
        key = cut["id"]
        run = runs[key]
        project, jobs = build(doc, series, cut, run)
        files[key+".skel.json"] = json.dumps(project, ensure_ascii=False, indent=2)+"\n"
        if series["profiles"][cut["profile"]]["medium"] != "comic":
            files[key+".jobs.jsonl"] = "".join(json.dumps(j, ensure_ascii=False)+"\n" for j in jobs)
        blocks = ["# "+cut["title"]]
        for phase in ("entry", "new", "exit"):
            blocks.append("## "+phase.title())
            blocks.extend(doc["events"][k] for k in run[phase])
            if not run[phase]:
                blocks.append("None recorded.")
        files[key+".audience.md"] = "\n\n".join(blocks)+"\n"
        people = [p["id"] for p in project["characters"]]
        files[key+".private.md"] = "# Author only · before source range\n\n"+ledger.brief(doc,doc["chapters"][:run["low"]],people,3)+\
            "\n\n# Through source range\n\n"+ledger.brief(doc,doc["chapters"][:run["high"]+1],people,3)+"\n"
    need(not folder.exists() or not any(folder.iterdir()), "Choose an empty destination to protect edited projects")
    folder.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        (folder/name).write_text(content, encoding="utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        export(json.loads(args.ledger.read_text(encoding="utf8"),object_pairs_hook=ledger.unique,
                          parse_constant=ledger.invalid), args.folder)
    except (ValueError, TypeError, OSError, KeyError, AttributeError) as error:
        parser.error(f"Series export: {error}")
