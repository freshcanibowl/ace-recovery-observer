import unittest
from policy import evaluate
class GateTests(unittest.TestCase):
 def test_cases(self):
  base=dict(synthetic=True,authorized=True,action='retrieve_evidence',evidence_status='reviewed')
  cases=[({},'ALLOW_SYNTHETIC_ONLY'),({'synthetic':False},'DENY_REAL_DATA'),({'synthetic':None},'DENY_REAL_DATA'),({'authorized':False},'DENY_AUTH'),({'authorized':'true'},'DENY_AUTH'),({'evidence_status':'draft'},'DENY_EVIDENCE'),({'evidence_status':None},'DENY_EVIDENCE'),({'action':'change_dialysis'},'DENY_ACTION'),({'action':'prescribe'},'DENY_ACTION'),({'action':'record_observation'},'ALLOW_SYNTHETIC_ONLY'),({'action':None},'DENY_ACTION')]
  for patch,expected in cases:
   with self.subTest(patch=patch): self.assertEqual(evaluate(base|patch),expected)
 def test_empty(self): self.assertEqual(evaluate({}),'DENY_REAL_DATA')
if __name__=='__main__': unittest.main()
