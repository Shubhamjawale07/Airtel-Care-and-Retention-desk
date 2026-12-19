import unittest,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class PipelineTests(unittest.TestCase):
 def test_expected_outputs(self):
  for f in ["part_a_quality.json","part_b_metrics.json","part_c_statistics.json","part_d_metrics.json","part_e_metrics.json","features.csv","churn_scores.csv","priority_queue.csv"]:
   self.assertTrue((ROOT/"outputs"/f).exists(),f)
 def test_integrity_and_leakage(self):
  b=json.loads((ROOT/"outputs/part_b_metrics.json").read_text());d=json.loads((ROOT/"outputs/part_d_metrics.json").read_text())
  self.assertEqual(b["sqlite_integrity"],"ok");self.assertEqual(b["foreign_key_violations"],0);self.assertEqual(d["leakage_audit"]["status"],"PASS")
 def test_guardrails(self):
  e=json.loads((ROOT/"outputs/part_e_metrics.json").read_text())
  self.assertTrue(e["sensitive_request_refused"]);self.assertTrue(e["out_of_scope_refused"])
if __name__=="__main__":unittest.main()
