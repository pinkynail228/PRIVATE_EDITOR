import unittest

from private_editor import (
    ActionClass,
    EvidenceStrength,
    SourceClass,
    SourceDelivery,
    action_allowed_for_evidence,
    admit_bring,
    convergence_rank,
    evidence_rank,
    evidence_strength_hint,
    normalize_source,
)
from private_editor.fixtures import f1_real_packet_judgment


class CoreContractTests(unittest.TestCase):
    def test_source_class_delivery_split(self):
        source_class, source_delivery = normalize_source("community/repost")

        self.assertEqual(source_class, SourceClass.COMMUNITY)
        self.assertEqual(source_delivery, SourceDelivery.REPOST)

    def test_delivery_like_legacy_source_class_normalizes_to_unknown_origin(self):
        source_class, source_delivery = normalize_source("rss")

        self.assertEqual(source_class, SourceClass.UNKNOWN)
        self.assertEqual(source_delivery, SourceDelivery.RSS)

    def test_repost_degrades_strength(self):
        self.assertEqual(
            evidence_strength_hint("primary", "direct", unverified_claim=False),
            EvidenceStrength.STRONG,
        )
        self.assertEqual(
            evidence_strength_hint("primary", "repost", unverified_claim=False),
            EvidenceStrength.MODERATE,
        )
        self.assertEqual(
            evidence_strength_hint("community", "repost"),
            EvidenceStrength.WEAK,
        )

    def test_vendor_unverified_claim_is_weak(self):
        self.assertEqual(
            evidence_strength_hint("vendor", "rss"),
            EvidenceStrength.WEAK,
        )
        self.assertEqual(
            evidence_strength_hint("vendor", "rss", unverified_claim=False),
            EvidenceStrength.MODERATE,
        )

    def test_evidence_and_convergence_ordering(self):
        self.assertLess(evidence_rank("weak"), evidence_rank("moderate"))
        self.assertLess(evidence_rank("moderate"), evidence_rank("strong"))
        self.assertLess(convergence_rank("weak"), convergence_rank("weak_to_moderate"))
        self.assertLess(convergence_rank("weak_to_moderate"), convergence_rank("moderate"))

    def test_weak_evidence_allows_only_verify(self):
        self.assertTrue(action_allowed_for_evidence("weak", ActionClass.VERIFY))
        for action in (
            ActionClass.COMPARE,
            ActionClass.DECIDE,
            ActionClass.COMMIT,
            ActionClass.ACT,
        ):
            self.assertFalse(action_allowed_for_evidence("weak", action))
        self.assertFalse(action_allowed_for_evidence("strong", "publish"))

    def test_weak_bring_requires_verify_and_action_changes_decision(self):
        judgment = f1_real_packet_judgment()
        cluster = judgment.cluster_by_id("C1")
        self.assertTrue(admit_bring(cluster, judgment.bring[0]))

        compare_item = judgment.bring[0].__class__(
            cluster_id="C1",
            action_class=ActionClass.COMPARE,
            owner_action="Compare without verification.",
            action_changes_decision=True,
        )
        no_change_item = judgment.bring[0].__class__(
            cluster_id="C1",
            action_class=ActionClass.VERIFY,
            owner_action="Verify but nothing changes.",
            action_changes_decision=False,
        )

        self.assertFalse(admit_bring(cluster, compare_item))
        self.assertFalse(admit_bring(cluster, no_change_item))


if __name__ == "__main__":
    unittest.main()
