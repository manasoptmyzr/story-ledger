"""Cross-reference checks and per-profile audience replay."""


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def index(items):
    result = {item['id']: item for item in items}
    require(len(result) == len(items), 'Duplicate production ID')
    return result


def anchors(doc):
    result = {}
    for n, chapter in enumerate(doc['chapters']):
        for i, scene in enumerate(chapter['scenes'], 1):
            for key in scene.get('events', []):
                require(key not in result, f'{key}: repeated event anchor')
                result[key] = (n, f"{chapter['id']}/{i}")
    require(result.keys() == doc['events'].keys(), 'Unanchored or unknown events: ' +
            str(result.keys() ^ doc['events'].keys()))
    return result


def plan(doc):
    source = anchors(doc)
    identities = doc['identities']
    require(identities.keys() <= doc['cast'].keys(), 'Unknown identity')
    if 'x-series' not in doc.get('extensions', {}):
        return {}
    series = doc['extensions']['x-series']
    shots, props = index(series['shots']), index(series['props'])
    index(series['cuts'])
    for key, s in shots.items():
        require(s['event'] in source, f'{key}: unknown event')
        require(set(s['cast']) <= identities.keys(), f'{key}: missing identity')
        require(set(s['props']) <= props.keys(), f'{key}: missing prop')
        require(set(s['reveals'] + s.get('requires', [])) <= source.keys(), f'{key}: unknown reveal or prerequisite')
        if 'dialogue' in s:
            require(s['dialogue']['character_ref'] in s['cast'], f'{key}: speaker missing')
        for person, look in s.get('looks', {}).items():
            require(person in s['cast'] and look in identities[person].get('looks', {}), f'{key}: invalid look')
    tracks, numbers, results = {}, set(), {}
    for cut in series['cuts']:
        key, track = cut['id'], cut['profile']
        require(track in series['profiles'], f'{key}: missing profile')
        profile = series['profiles'][track]
        number = track, cut['season'], cut['episode']
        require(number not in numbers, f'{key}: duplicate release number')
        numbers.add(number)
        entry = [] if cut.get('standalone') else tracks.get(track, [])
        known = entry.copy()
        require(set(cut['allow']) <= source.keys(), f'{key}: unknown permission')
        duration = 0
        low, high = len(doc['chapters']), -1
        for sid in cut['shots']:
            require(sid in shots, f'{key}: unknown shot {sid}')
            shot = shots[sid]
            n = source[shot['event']][0]
            low, high = min(low, n), max(high, n)
            duration += shot['ms']
            blocked = set(shot.get('tags', [])) & set(profile['blocked_tags'])
            require(not blocked, f'{key}/{sid}: prohibited tags {blocked}')
            missing = set(shot.get('requires', [])) - set(known)
            require(not missing, f'{key}/{sid}: audience lacks {missing}')
            for event in shot['reveals']:
                if event not in known:
                    require(event in cut['allow'], f'{key}/{sid}: undeclared spoiler {event}')
                    known.append(event)
        pages = cut.get('panels_per_page', 3)
        pages = (len(cut['shots']) + pages - 1) // pages
        if profile['medium'] == 'comic':
            require(pages <= profile.get('max_pages', pages), f'{key}: page budget exceeded')
        else:
            require(duration <= profile.get('max_ms', duration), f'{key}: duration budget exceeded')
        results[key] = dict(entry=entry, new=known[len(entry):], exit=known, low=low, high=high)
        if not cut.get('standalone'):
            tracks[track] = known
    return results
