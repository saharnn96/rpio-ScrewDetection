"""Whole-run membership is checked independently of projected verdicts."""
import copy
import unittest

from test_native_projection import definition, phase
from witnesses import classify, discover, verify


class RawWitnesses(unittest.TestCase):
    def test_snapshot_uses_actual_commit_positions_not_write_counters(self):
        first=definition();old=first['payload']['version']['ref']
        second=definition();new=second['payload']['version']['ref']
        new['global_write_sequence']=90
        second['payload']['version']['written_by']={'$tag':'Activation','payload':{'run_id':'run','activation_id':'other-uuid'}}
        write=phase('Write',{'key':'ActiveModel'},new)
        write['payload']['activation'].update(activation_id='other-uuid',role='Execute',producer='Execute')
        raw=[first,phase('Read',{'key':'ActiveModel'},old),second,write,phase('Read',{'key':'ActiveModel'},new)]
        found=discover(raw)
        snapshots=[c for c in found if c['property']=='p2']
        self.assertEqual(len(snapshots),1)
        self.assertEqual(snapshots[0]['reads'],[2,5])
        self.assertTrue(verify(raw,snapshots[0]))

    def test_permitted_write_can_change_later_handoff_membership(self):
        k=definition();ref=k['payload']['version']['ref']
        k['payload']['version']['ref']['key']='FrameRef'
        k['payload']['version']['value']={'$tag':'FrameRef','payload':{}}
        k['payload']['version']['written_by']={'$tag':'Activation','payload':{'run_id':'run','activation_id':'monitor-uuid'}}
        published=phase('Event',{'name':'observation_recorded','emission':{'activation_id':'monitor-uuid','ordinal':1},'payload':{}},ref)
        published['payload']['activation'].update(activation_id='monitor-uuid',role='Monitor',producer='Monitor')
        later=copy.deepcopy(k);later['payload']['version']['ref']['global_write_sequence']=8
        later['payload']['version']['written_by']={'$tag':'Activation','payload':{'run_id':'run','activation_id':'monitor-uuid'}}
        write=phase('Write',{'key':'FrameRef'},later['payload']['version']['ref'])
        write['payload']['activation']=copy.deepcopy(published['payload']['activation'])
        read=phase('Read',{'key':'FrameRef'},later['payload']['version']['ref'],{'activation_id':'monitor-uuid','ordinal':1})
        initial=phase('Write',{'key':'FrameRef'},ref)
        initial['payload']['activation']=copy.deepcopy(published['payload']['activation'])
        raw=[k,initial,published,later,write,read]
        truth,certificate,found=classify(raw,'valid-control',{'expected_property':'p5','expected_violation':False})
        self.assertEqual(truth,'fault')
        self.assertEqual([c['property'] for c in found],['p4'])
        self.assertEqual(certificate['targeted_certificate']['expected_violation'],False)


if __name__=='__main__':unittest.main()
