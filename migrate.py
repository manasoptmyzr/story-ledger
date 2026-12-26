"""Upgrade a 0.1 ledger. Review provisional event descriptions before release."""
import json
import argparse
from pathlib import Path
import ledger


def upgrade(doc):
    if doc['version'] != '0.1':
        raise ValueError('Expected version 0.1')
    doc.update(version='0.2', events={}, identities={})
    addresses = {}
    for c in doc['chapters']:
        for i, scene in enumerate(c['scenes'], 1):
            key = f"{c['id']}_{i}"
            addresses[f"{c['id']}/{i}"] = key
            scene['events'] = [key]
            doc['events'][key] = scene['beat']
    series = doc.get('extensions', {}).get('x-series')
    if series is not None:
        if series['version'] != '0.1':
            raise ValueError('Unsupported series version')
        series.update(version='0.2', profiles={})
        for item in series.pop('characters'):
            key = item.pop('id')
            if key in doc['identities']:
                raise ValueError('Duplicate identity')
            doc['identities'][key] = item
        lookup = {}
        for shot in series['shots']:
            key = addresses[shot.pop('source')]
            shot.update(event=key, reveals=[key])
            lookup[shot['id']] = key
        for cut in series['cuts']:
            medium = cut.pop('medium')
            cut.pop('from')
            cut.pop('through')
            cut.update(profile=medium, allow=list(dict.fromkeys(lookup[k] for k in cut['shots'])))
            series['profiles'][medium] = dict(medium=medium, aspect='7:10' if medium=='comic' else '16:9',
                rating='Unrated', distribution='Internal draft', direction='Review before release.', blocked_tags=[])
    ledger.check(doc)
    return doc


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('old', type=Path)
    parser.add_argument('new', type=Path)
    args = parser.parse_args()
    try:
        data = upgrade(json.loads(args.old.read_text(encoding='utf8'), object_pairs_hook=ledger.unique,
                                  parse_constant=ledger.invalid))
        with args.new.open('x', encoding='utf8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print('Draft only. Review event boundaries, assumed reveals, permissions and distribution profiles.')
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.error(str(exc))
