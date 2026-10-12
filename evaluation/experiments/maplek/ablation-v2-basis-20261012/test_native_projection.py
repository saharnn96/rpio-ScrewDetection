"""Integrity checks independent of checker output and business workload capture."""
import copy
import unittest

from native_projection import SourcePremiseError, normalized_records


def definition():
    return {'$tag': 'Knowledge', 'schema_version': 2, 'payload': {
        'arrival': {'journal_time': 1.0}, 'version': {
            'ref': {'store_epoch': 'run', 'global_write_sequence': 7, 'key': 'ActiveModel'},
            'value': {'$tag': 'ActiveModel', 'payload': {'model_id': 1}},
            'written_by': {'$tag': 'Node', 'payload': {'run_id': 'run', 'name': 'Monitor'}}}}}


def phase(kind, payload, reference=None, cause=None):
    return {'$tag': 'Phase', 'schema_version': 2, 'payload': {
        'arrival': {'journal_time': 2.0},
        'activation': {'run_id': 'run', 'activation_id': 'actual-uuid', 'producer': 'Analysis',
                       'role': 'Analysis', 'loop': 'MAPLE-K',
                       'caused_by': {'$tag': 'None'} if cause is None else {'$tag': 'Some', 'payload': cause}},
        'knowledge': {'$tag': 'Nothing'} if reference is None else {'$tag': 'One', 'payload': reference},
        'step': {'$tag': kind, 'payload': payload}}}


class NativeProjectionIntegrity(unittest.TestCase):
    def test_identical_repeat_keeps_first_admission_without_new_commit(self):
        k = definition()
        r = phase('Read', {'key': 'ActiveModel'}, k['payload']['version']['ref'])
        joined = list(normalized_records([k, r, copy.deepcopy(k), r]))
        self.assertEqual(len(joined), 4)
        self.assertTrue(joined[2]['_hidden'])
        for at in (1, 3):
            value = joined[at]['payload']['step']['payload']['value']
            self.assertEqual(value['_rank'], 1)
            self.assertEqual(value['ref']['global_write_sequence'], 7)
        self.assertEqual(joined[3]['payload']['activation']['start_seq'], 'actual-uuid')

    def test_conflicting_value_and_writer_are_rejected(self):
        for field in ('value', 'written_by'):
            with self.subTest(field=field):
                k, duplicate = definition(), definition()
                if field == 'value':
                    duplicate['payload']['version'][field]['payload']['model_id'] = 2
                else:
                    duplicate['payload']['version'][field]['payload']['name'] = 'Other'
                with self.assertRaisesRegex(SourcePremiseError, 'conflicting definition'):
                    list(normalized_records([k, duplicate]))

    def test_one_global_counter_cannot_name_two_keys(self):
        k, collision = definition(), definition()
        collision['payload']['version']['ref']['key'] = 'FrameRef'
        collision['payload']['version']['value'] = {'$tag': 'FrameRef', 'payload': {}}
        with self.assertRaisesRegex(SourcePremiseError, 'two different keys'):
            list(normalized_records([k, collision]))

    def test_unknown_reference_cannot_be_resolved_from_later_definition(self):
        k = definition()
        r = phase('Read', {'key': 'ActiveModel'}, k['payload']['version']['ref'])
        with self.assertRaisesRegex(SourcePremiseError, 'unresolved reference'):
            list(normalized_records([r, k]))

    def test_unknown_cause_is_a_source_premise_error(self):
        start = phase('Start', {'trigger': {'$tag': 'ObservationRecorded', 'payload': {'message': {}}}},
                      cause={'activation_id': 'never-published', 'ordinal': 1})
        with self.assertRaisesRegex(SourcePremiseError, 'no prior admitted publication'):
            list(normalized_records([definition(), start]))


if __name__ == '__main__':
    unittest.main()
