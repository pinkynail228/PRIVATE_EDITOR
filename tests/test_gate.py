import unittest
from dataclasses import replace

from private_editor import ActionClass, GateStatus, run_eval_gate, run_runtime_gate
from private_editor.core import BringItem
from private_editor.fixtures import (
    f1_private_brief,
    f1_private_brief_ru,
    f1_real_packet_judgment,
    f2_no_thesis_judgment,
    f2_private_brief_ru,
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

    def test_f1_russian_brief_deterministic_pass(self):
        result = run_runtime_gate(f1_real_packet_judgment(), f1_private_brief_ru())

        self.assertEqual(result.status, GateStatus.DETERMINISTIC_PASS)

    def test_f2_russian_no_thesis_mode_deterministic_pass(self):
        judgment = f2_no_thesis_judgment()
        result = run_runtime_gate(judgment, f2_private_brief_ru())

        self.assertTrue(judgment.guards.no_thesis_mode)
        self.assertEqual(judgment.triage_counts["bring_stories"], 0)
        self.assertEqual(result.status, GateStatus.DETERMINISTIC_PASS)

    def test_f3_marketing_heavy_hard_fail(self):
        result = run_runtime_gate(f3_marketing_heavy_judgment(), f3_bad_brief())

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("L1b", codes(result))

    def test_fake_denominator_numbers_fail_l6(self):
        brief = (
            "In 2026 and 2028, a weak but relevant convergence suggests runtime matters.\n\n"
            "Inference: if verified, harness choice may matter."
        )
        result = run_runtime_gate(f1_real_packet_judgment(), brief)

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("L6", codes(result))

    def test_missing_canonical_denominator_token_fails_l6(self):
        brief_without_token = "\n".join(f1_private_brief_ru().splitlines()[1:])
        result = run_runtime_gate(f1_real_packet_judgment(), brief_without_token)

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("L6", codes(result))

    def test_unknown_bring_cluster_fails_without_crash(self):
        judgment = f1_real_packet_judgment()
        bad = replace(
            judgment,
            bring=(
                BringItem(
                    cluster_id="ghost",
                    action_class=ActionClass.VERIFY,
                    owner_action="Verify ghost.",
                    action_changes_decision=True,
                ),
            ),
        )
        result = run_runtime_gate(bad, f1_private_brief_ru())

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("integrity", codes(result))

    def test_no_thesis_mode_rejects_clusters_or_bring(self):
        f1 = f1_real_packet_judgment()
        f2 = f2_no_thesis_judgment()
        bad = replace(f2, clusters=f1.clusters)
        result = run_runtime_gate(bad, f2_private_brief_ru())

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("no_thesis", codes(result))

    def test_empty_clusters_and_bring_require_no_thesis_mode(self):
        judgment = f2_no_thesis_judgment()
        bad = replace(judgment, guards=replace(judgment.guards, no_thesis_mode=False))
        result = run_runtime_gate(bad, f2_private_brief_ru())

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("no_thesis", codes(result))

    def test_guard_values_are_verified_against_recomputed_truth(self):
        judgment = f1_real_packet_judgment()
        bad = replace(
            judgment,
            packet_echo=replace(judgment.packet_echo, coverage_warning=False),
            guards=replace(judgment.guards, all_bring_cards_load_bearing=False),
        )
        result = run_runtime_gate(bad, f1_private_brief_ru())

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("integrity", codes(result))

    def test_attributed_superlative_does_not_hard_fail_l1b(self):
        brief = (
            f1_private_brief()
            + "\n\nAnthropic calls Fable 5 high-performance; this remains an unverified vendor claim."
        )
        result = run_runtime_gate(f1_real_packet_judgment(), brief)

        self.assertNotIn("L1b", codes(result))
        self.assertNotEqual(result.status, GateStatus.FAIL)

    def test_unattributed_marketing_phrase_hard_fails_l1b(self):
        result = run_runtime_gate(f3_marketing_heavy_judgment(), f3_bad_brief())

        self.assertEqual(result.status, GateStatus.FAIL)
        self.assertIn("L1b", codes(result))

    def test_russian_style_word_is_warning_not_l1b(self):
        brief = f1_private_brief_ru() + "\n\nЭто прорывной сигнал."
        result = run_runtime_gate(f1_real_packet_judgment(), brief)

        self.assertEqual(result.status, GateStatus.PASS_WITH_WARNINGS)
        self.assertIn("L1a", codes(result))
        self.assertNotIn("L1b", codes(result))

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

    @unittest.expectedFailure
    def test_known_gap_recap_thesis_can_pass_until_judge_layer_exists(self):
        recap = (
            "[denominator: cards=8 surfaces=2]\n"
            "Apple unveiled Siri changes, Anthropic shipped a model, and Reddit discussed "
            "agent tools.\n\n"
            "The evidence is weak and should be verified before action.\n\n"
            "Inference: if verified, these items may matter to agent work.\n\n"
            "- Verify OpenSandbox first."
        )
        result = run_runtime_gate(f1_real_packet_judgment(), recap)

        self.assertEqual(result.status, GateStatus.FAIL)


if __name__ == "__main__":
    unittest.main()
