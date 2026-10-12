"""Mutation and scoring contracts independent of a checker executable."""
import copy
import unittest
import checker
import mutations
import run_trial


def ref(key, sequence):
    return {'store_epoch': 'store', 'global_write_sequence': sequence, 'key': key}


def version(key, sequence, value):
    return {'schema_version': 2, '$tag': 'Knowledge', 'payload': {
        'arrival': {'journal_time': 0.0}, 'version': {'ref': ref(key, sequence),
        'value': {'$tag': key, 'payload': value}, 'written_by': {'$tag': 'Node', 'payload': {'name': 'Monitor'}}}}}


def event(topic, sequence, values):
    return {'schema_version': 2, '$tag': 'Phase', 'payload': {
        'arrival': {'journal_time': 1.0}, 'knowledge': {'$tag': 'Several', 'payload': values},
        'activation': {'run_id': 'run', 'activation_id': 'a', 'role': 'Analysis', 'caused_by': {'$tag': 'None'}},
        'step': {'$tag': 'Event', 'payload': {'name': topic, 'emission': {'activation_id': 'a', 'ordinal': sequence}}}}}


class PortContracts(unittest.TestCase):
    def test_coherent_value_edit_changes_single_definition_and_preserves_reference(self):
        raw = [version('Detections', 5, {'screw_entropy': {'$tag': 'Some', 'payload': 0.2}}),
               event('detection_completed', 1, [ref('Detections', 5)])]
        changed = mutations.out_of_range_entropy(raw)
        self.assertEqual(changed[1], raw[1])
        self.assertEqual(changed[0]['payload']['version']['ref'], raw[0]['payload']['version']['ref'])
        self.assertEqual(changed[0]['payload']['version']['value']['payload']['screw_entropy']['payload'], 7.5)
        self.assertEqual(raw[0]['payload']['version']['value']['payload']['screw_entropy']['payload'], 0.2)

    def test_missing_slot_removes_reference_only(self):
        raw = [event('observation_recorded', 1, [ref('FrameRef', 1), ref('Detections', 2)])]
        changed = mutations.drop_required_slot(raw)
        self.assertEqual(mutations.refs(changed[0]), [ref('Detections', 2)])
        self.assertEqual(changed[0]['payload']['step'], raw[0]['payload']['step'])

    def test_conflicting_definition_keeps_same_identity(self):
        raw = [version('Detections', 5, {'screw_entropy': {'$tag': 'Some', 'payload': 0.2}})]
        changed = mutations.conflicting_definition(raw)
        self.assertEqual(changed[0], raw[0])
        self.assertEqual(changed[0]['payload']['version']['ref'], changed[1]['payload']['version']['ref'])
        self.assertNotEqual(changed[0]['payload']['version']['value'], changed[1]['payload']['version']['value'])

    def test_compiler_error_never_source_integrity_credit(self):
        result = {name: {'status': 'runtime-or-compile-error'} for name in checker.ROOTS}
        self.assertEqual(checker.score('source-integrity', None, {}, result), 'inconclusive')

    def test_partial_root_rejection_is_inconclusive(self):
        result = {name: {'status': 'source-integrity-rejected'} for name in checker.ROOTS}
        result['pv-a']['status'] = 'timeout'
        self.assertEqual(checker.score('source-integrity', None, {}, result), 'inconclusive')

    def test_unchanged_hazard_is_not_new_detection(self):
        result = {name: {'status': 'complete', 'findings': {'bad_uncertainty': [9]}} for name in checker.ROOTS}
        self.assertEqual(checker.score('property', 'bad_uncertainty', result, copy.deepcopy(result)), 'property-missed')

    def test_duplicate_output_rows_retained_as_failure_evidence(self):
        rows, duplicates = checker.parse('violation[0] = false\nviolation[0] = true\n')
        self.assertEqual(duplicates, [['violation', 0]])

    def test_failure_disposition_survives_time_limit(self):
        self.assertTrue(run_trial.failed({'inconclusive': 1, 'property-detected': 50}))
        self.assertFalse(run_trial.failed({'property-detected': 5, 'source-integrity-detected': 3}))


if __name__ == '__main__':
    unittest.main()
