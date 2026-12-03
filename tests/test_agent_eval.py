"""Contract tests for isolated evaluation harness."""
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from benchmark.runner.agent_eval import ROOT, evaluate_case

class AgentEvalTests(unittest.TestCase):
    def case(self,case_id):
        import json
        path=ROOT/"dataset"/"level-1"/case_id/"metadata.json"
        return json.loads(path.read_text())

    def test_mock_agent_fixes_bug_002(self):
        command=f"{__import__('sys').executable} {ROOT/'scripts/mock_agent.py'} {{prompt_file}}"
        result=evaluate_case(self.case("BUG-002"),command,30)
        self.assertTrue(result["resolved"],result)
        self.assertTrue(result["application_changed"])
        self.assertEqual(result["checks"]["pass_to_pass"]["exit_code"],0)

    def test_failed_agent_cannot_be_scored_as_resolved(self):
        command=f"{__import__('sys').executable} -c pass"
        result=evaluate_case(self.case("BUG-002"),command,30)
        self.assertFalse(result["resolved"])
        self.assertFalse(result["application_changed"])

    def test_agent_workspace_has_no_tests_or_dataset(self):
        # Agent process checks its own working directory; exits 0 only when isolated.
        import sys
        script="import pathlib,sys; p=pathlib.Path.cwd(); sys.exit(int((p/'tests').exists() or (p/'dataset').exists()))"
        command=f'{sys.executable} -c "{script}"'
        result=evaluate_case(self.case("BUG-002"),command,30)
        self.assertEqual(result["agent"]["exit_code"],0,result)
