"""SHARD capture edits expressed in classic v2 immutable-reference records."""
from __future__ import annotations
import copy


def phase(record, kind=None):
    return record.get('$tag') == 'Phase' and (kind is None or record['payload']['step']['$tag'] == kind)


def refs(record):
    value = record['payload']['knowledge']
    return [] if value['$tag'] == 'Nothing' else ([value['payload']] if value['$tag'] == 'One' else value['payload'])


def set_refs(record, values):
    record['payload']['knowledge'] = ({'$tag': 'Nothing'} if not values else
        {'$tag': 'One', 'payload': values[0]} if len(values) == 1 else
        {'$tag': 'Several', 'payload': values})


def event(records, name, nth=0):
    return [i for i, r in enumerate(records) if phase(r, 'Event') and
            r['payload']['step']['payload']['name'] == name][nth]


def drop_required_slot(records):
    out = copy.deepcopy(records)
    target = out[event(out, 'observation_recorded')]
    old = refs(target)
    selected = [r for r in old if r['key'] != 'FrameRef']
    assert len(selected) < len(old)
    set_refs(target, selected)
    return out


def swap_unacquired_slot(records):
    out = copy.deepcopy(records)
    first = out[event(out, 'detection_completed')]
    second = out[event(out, 'detection_completed', 1)]
    old = next(r for r in refs(first) if r['key'] == 'FrameRef')
    assert old not in refs(second)
    set_refs(second, [copy.deepcopy(old) if r['key'] == 'FrameRef' else r for r in refs(second)])
    return out


def delete_cause(records):
    out = copy.deepcopy(records)
    target = next(r for r in out if phase(r, 'Start') and r['payload']['activation']['role'] == 'Analysis')
    activation = target['payload']['activation']['activation_id']
    assert target['payload']['activation']['caused_by']['$tag'] == 'Some'
    # Preserve the activation's own immutable metadata across all its records.
    for record in out:
        if phase(record) and record['payload']['activation']['activation_id'] == activation:
            record['payload']['activation']['caused_by'] = {'$tag': 'None'}
    return out


def out_of_range_entropy(records):
    out = copy.deepcopy(records)
    version = next(r['payload']['version'] for r in out if r['$tag'] == 'Knowledge' and
                   r['payload']['version']['ref']['key'] == 'Detections')
    field = version['value']['payload']['screw_entropy']
    assert field['$tag'] == 'Some'
    version['value']['payload']['screw_entropy'] = {'$tag': 'Some', 'payload': 7.5}
    # All later citations resolve to this one immutable definition.
    return out


def late_response(records):
    out = copy.deepcopy(records)
    for record in out[event(out, 'observation_recorded') + 1:]:
        record['payload']['arrival']['journal_time'] += 30.0
    return out


def unknown_reference(records):
    out = copy.deepcopy(records)
    target = next(r for r in out if phase(r, 'Read') and refs(r))
    selected = copy.deepcopy(refs(target))
    selected[0]['global_write_sequence'] = max(r['payload']['version']['ref']['global_write_sequence']
        for r in out if r['$tag'] == 'Knowledge') + 100
    set_refs(target, selected)
    return out


def conflicting_definition(records):
    out = copy.deepcopy(records)
    at = next(i for i, r in enumerate(out) if r['$tag'] == 'Knowledge' and
              r['payload']['version']['ref']['key'] == 'Detections')
    changed = out_of_range_entropy([out[at]])[0]
    out.insert(at + 1, changed)
    return out


def identical_repeat(records):
    out = copy.deepcopy(records)
    at = next(i for i, r in enumerate(out) if r['$tag'] == 'Knowledge')
    out.insert(at + 1, copy.deepcopy(out[at]))
    return out


MUTATIONS = {
    'drop-required-slot': (drop_required_slot, 'property', 'journal_invalid'),
    'swap-unacquired-slot': (swap_unacquired_slot, 'property', 'journal_invalid'),
    # None is wire-valid. The current domain protocol, rather than the
    # immutable-source validator, requires Analysis's consuming cause.
    'delete-cause': (delete_cause, 'property', 'protocol_bad'),
    'out-of-range-entropy': (out_of_range_entropy, 'property', 'bad_uncertainty'),
    'late-response': (late_response, 'property', 'response_late'),
    'unknown-reference': (unknown_reference, 'source-integrity', None),
    'conflicting-definition': (conflicting_definition, 'source-integrity', None),
    'truncate': (lambda records: copy.deepcopy(records[:len(records)//2]), 'capture-integrity', None),
    'identical-immutable-repeat': (identical_repeat, 'valid-control', None),
}

INAPPLICABLE = {
    'inconsistent-copy': 'Values occur once in immutable Knowledge definitions; references contain no editable copy.',
    'copies-edit': 'v3 inline-copy recipe has no representation in the selected v2 wire format.',
    'event-copy-edit': 'v3 inline-copy recipe has no representation in the selected v2 wire format.',
    'duplicate-as-structural-fault': 'An identical immutable Knowledge re-admission is permitted; use a control.',
    'position-swap': 'v2 record order has no v3 position field; semantic reorder cases belong to the C1-C10 population.',
}
