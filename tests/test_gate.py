import unittest

from private_editor import GateStatus, run_eval_gate, run_runtime_gate
from private_editor.fixtures import (
    f1_private_brief,
    f1_real_packet_judgment,
    f2_no_thesis_judgment,
    f2_private_brief,
    f3_bad_brief,
    f3_marketing_heavy_judgment,
)


def codes(result):
    return {finding.code for finding in result.findings}


class GateContractTests(unittest.TestCase):
    def test_f1_triage_expectations(self):
        judgment = f1_real_packet_judgment()

        self.assertTrue(judgment.packet_echo.coverage_warning)
        self.assertEqual(judgment.triage_counts, {"bring_stories": 1, "watch": 3, "drop": 2})
        self.assertEqual({item.card_id for item in judgment.watch}, {"card1", "card7", "card8"})
        self.assertEqual({item.card_id for item in judgment.drop}, {"card2", "card4"})

    def test_f1_runtime_gate_passes_clean_brief(self):
        result = run_runtime_gate(f1_real_packet_judgment(), f1_private_brief())

        self.assertEqual(result.status, GateStatus.PASS)

    def test_f2_no_thesis_mode(self):
        judgment = f2_no_thesis_judgment()
        result = run_runtime_gate(judgment, f2_private_brief())

        self.assertTrue(judgment.guards.no_thesis_mode)
        self.assertEqual(judgment.triage_counts["bring_stories"], 0)
        self.assertEqual(result.status, GateStatus.PASS)

    def test_f3_marketing_heavy_hard_fail(self):
        result = run_runtime_gate(f3_marketing_heavy_judgment(), f3_bad_brief())

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("L1b", codes(result))

    def test_style_stoplist_is_warning_only(self):
        brief = (
            "Across 8 cards from 2 surfaces, a weak but relevant convergence suggests "
            "agent runtime claims need verification.\n\n"
            "Inference: if verified, harness choice may matter.\n\n"
            "- Verify OpenSandbox first!"
        )
        result = run_runtime_gate(f1_real_packet_judgment(), brief)

        self.assertIn("L1a", codes(result))
        self.assertNotEqual(result.status, GateStatus.FAIL)

    def test_unsupported_number_fails_trace(self):
        brief = f1_private_brief() + "\n\nThis proves 999 vendors are moving."
        result = run_runtime_gate(f1_real_packet_judgment(), brief)

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("L3", codes(result))

    def test_l7_is_eval_only_not_runtime(self):
        brief = (
            f1_private_brief()
            + "\n\nagent infrastructure converging on sandbox/runtime layers."
        )
        eval_view = [
            {
                "card_id": "card5",
                "upstream_why_it_might_matter": (
                    "agent infrastructure converging on sandbox/runtime layers."
                ),
            }
        ]

        runtime_result = run_runtime_gate(f1_real_packet_judgment(), brief)
        eval_result = run_eval_gate(f1_real_packet_judgment(), brief, eval_view)

        self.assertNotIn("L7", codes(runtime_result))
        self.assertIn("L7", codes(eval_result))
        self.assertEqual(eval_result.status, GateStatus.FAIL)


if __name__ == "__main__":
    unittest.main()
