"""Optional x-recall scene references for a Story Ledger 0.2 file."""
import re


def locations(chapters):
    out = {}
    for n, chapter in enumerate(chapters, 1):
        for j, scene in enumerate(chapter['scenes'], 1):
            for event in scene.get('events', []):
                if event in out:
                    raise ValueError(f'Repeated event {event}')
                out[event] = f'{n}.{j}'
    return out


def validate(cards, events, facts):
    if not isinstance(cards, dict):
        raise ValueError('x-recall expects a table of topics')
    for key, card in cards.items():
        if not re.fullmatch('[a-z][a-z0-9_-]*', key) or not isinstance(card, dict):
            raise ValueError(f'Invalid topic {key}')
        if set(card) != {'facts', 'notes'}:
            raise ValueError(f'{key} needs facts and notes')
        links, notes = card['facts'], card['notes']
        if not isinstance(links, list) or not all(isinstance(k,str) and k in facts for k in links):
            raise ValueError(f'{key} has an unknown fact')
        if not isinstance(notes, dict) or not notes:
            raise ValueError(f'{key} needs notes keyed by event ID')
        for event, text in notes.items():
            if event not in events or not isinstance(text, str) or not text.strip():
                raise ValueError(f'{key} invalid event or note: {event}')


def render(cards, where, facts, keys, *, explicit=False, budget=480):
    """One hop from selected facts. Use only event locations in the selected prefix."""
    output = []
    skipped = []
    used = set(keys) if not explicit else set()
    if explicit:
        unknown = set(keys) - cards.keys() - where.keys() - facts.keys()
        if unknown:
            raise ValueError('No visible topic, fact or event for ' + ', '.join(sorted(unknown)))
    for topic, card in cards.items():
        if not (set(keys).intersection(card['facts']) or
                explicit and (topic in keys or set(keys).intersection(card['notes']))):
            continue
        lines = [f"{where[e]} [{e}] {card['notes'][e]}" for e in where if e in card['notes']]
        if not lines:
            continue
        extra = [k for k in card['facts'] if k in facts and k not in used]
        lines.extend(f'{k} — {facts[k]}' for k in extra)
        block = '**' + topic + '**\n\n' + '\n\n'.join(lines)
        count = len(block.split())
        if not explicit and count > budget:
            skipped.append(topic)
            continue
        output.append(block)
        budget -= count
        used.update(extra)
    if skipped:
        output.append("More topics available via ledger.py recall — " + ", ".join(skipped))
    return '\n\n'.join(output)
