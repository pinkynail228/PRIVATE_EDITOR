from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Mapping, Sequence


class ContractError(ValueError):
    """Raised when a v0 contract value is invalid."""


class _StringEnum(str, Enum):
    def __str__(self) -> str:
        return self.value

    @classmethod
    def coerce(cls, value: str | "_StringEnum") -> "_StringEnum":
        if isinstance(value, cls):
            return value
        try:
            return cls(str(value))
        except ValueError as exc:
            allowed = ", ".join(item.value for item in cls)
            raise ContractError(f"invalid {cls.__name__}: {value!r}; expected one of {allowed}") from exc


class SourceClass(_StringEnum):
    PRIMARY = "primary"
    VENDOR = "vendor"
    SECONDARY = "secondary"
    COMMUNITY = "community"
    UNKNOWN = "unknown"


class SourceDelivery(_StringEnum):
    DIRECT = "direct"
    RSS = "rss"
    REPOST = "repost"
    AGGREGATOR = "aggregator"


class EvidenceStrength(_StringEnum):
    WEAK = "weak"
    MODERATE = "moderate"
    STRONG = "strong"


class ConvergenceStrength(_StringEnum):
    WEAK = "weak"
    WEAK_TO_MODERATE = "weak_to_moderate"
    MODERATE = "moderate"
    STRONG = "strong"


class RelevanceAxis(_StringEnum):
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    NONE = "none"


class ClaimStatus(_StringEnum):
    ESTABLISHED_FACT = "established_fact"
    VENDOR_CLAIM = "vendor_claim"
    COMMUNITY_CLAIM = "community_claim"
    SECONDARY_REPORT = "secondary_report"
    CONVERGENCE_BET = "convergence_bet"
    HYPOTHESIS = "hypothesis"


class ActionClass(_StringEnum):
    VERIFY = "verify"
    COMPARE = "compare"
    DECIDE = "decide"
    COMMIT = "commit"
    ACT = "act"


class GateStatus(_StringEnum):
    DETERMINISTIC_PASS = "DETERMINISTIC_PASS"
    PASS = "PASS"
    PASS_WITH_WARNINGS = "PASS_WITH_WARNINGS"
    FAIL = "FAIL"


EVIDENCE_RANK: Mapping[EvidenceStrength, int] = {
    EvidenceStrength.WEAK: 1,
    EvidenceStrength.MODERATE: 2,
    EvidenceStrength.STRONG: 3,
}

CONVERGENCE_RANK: Mapping[ConvergenceStrength, int] = {
    ConvergenceStrength.WEAK: 1,
    ConvergenceStrength.WEAK_TO_MODERATE: 2,
    ConvergenceStrength.MODERATE: 3,
    ConvergenceStrength.STRONG: 4,
}

ALLOWED_ACTIONS_BY_EVIDENCE: Mapping[EvidenceStrength, frozenset[ActionClass]] = {
    EvidenceStrength.WEAK: frozenset({ActionClass.VERIFY}),
    EvidenceStrength.MODERATE: frozenset({ActionClass.VERIFY, ActionClass.COMPARE}),
    EvidenceStrength.STRONG: frozenset(
        {ActionClass.COMPARE, ActionClass.DECIDE, ActionClass.COMMIT, ActionClass.ACT}
    ),
}


def evidence_rank(value: str | EvidenceStrength) -> int:
    return EVIDENCE_RANK[EvidenceStrength.coerce(value)]  # type: ignore[index]


def convergence_rank(value: str | ConvergenceStrength) -> int:
    return CONVERGENCE_RANK[ConvergenceStrength.coerce(value)]  # type: ignore[index]


def normalize_source(
    source_class: str | SourceClass,
    source_delivery: str | SourceDelivery | None = None,
) -> tuple[SourceClass, SourceDelivery]:
    """Split legacy source strings like ``community/repost`` into two axes."""

    raw_class = str(source_class)
    raw_delivery = None if source_delivery is None else str(source_delivery)
    if "/" in raw_class:
        if raw_delivery is not None:
            raise ContractError("source_delivery must not be provided with legacy source_class split")
        raw_class, raw_delivery = raw_class.split("/", 1)
    if raw_class in {SourceDelivery.RSS.value, SourceDelivery.REPOST.value, SourceDelivery.AGGREGATOR.value}:
        if raw_delivery is not None:
            raise ContractError("delivery-like source_class conflicts with source_delivery")
        raw_delivery = raw_class
        raw_class = SourceClass.UNKNOWN.value
    return SourceClass.coerce(raw_class), SourceDelivery.coerce(raw_delivery or SourceDelivery.DIRECT.value)  # type: ignore[return-value]


def _degrade(strength: EvidenceStrength) -> EvidenceStrength:
    if strength is EvidenceStrength.STRONG:
        return EvidenceStrength.MODERATE
    if strength is EvidenceStrength.MODERATE:
        return EvidenceStrength.WEAK
    return EvidenceStrength.WEAK


def evidence_strength_hint(
    source_class: str | SourceClass,
    source_delivery: str | SourceDelivery = SourceDelivery.DIRECT,
    *,
    unverified_claim: bool = True,
) -> EvidenceStrength:
    """Mechanical source prior from the v0 intake contract.

    Vendor sources are moderate as sources, but unverified vendor claims are weak
    evidence by default.
    """

    source_class, source_delivery = normalize_source(source_class, source_delivery)
    if source_class is SourceClass.PRIMARY:
        base = EvidenceStrength.STRONG
    elif source_class is SourceClass.SECONDARY and source_delivery in {
        SourceDelivery.DIRECT,
        SourceDelivery.RSS,
    }:
        base = EvidenceStrength.MODERATE
    elif source_class is SourceClass.VENDOR:
        base = EvidenceStrength.WEAK if unverified_claim else EvidenceStrength.MODERATE
    else:
        base = EvidenceStrength.WEAK
    if source_delivery is SourceDelivery.REPOST:
        return _degrade(base)
    return base


def action_allowed_for_evidence(
    evidence: str | EvidenceStrength,
    action: str | ActionClass,
) -> bool:
    if str(action) == "publish":
        return False
    evidence_value = EvidenceStrength.coerce(evidence)
    action_value = ActionClass.coerce(action)
    return action_value in ALLOWED_ACTIONS_BY_EVIDENCE[evidence_value]


@dataclass(frozen=True)
class EvidenceRung:
    card_id: str
    rung: int
    supporting_fact: str
    public_url: str | None
    fact_trace: tuple[str, ...]
    source_class: SourceClass
    source_delivery: SourceDelivery
    evidence_strength: EvidenceStrength
    marketing_language_flag: bool = False

    @classmethod
    def build(
        cls,
        *,
        card_id: str,
        rung: int,
        supporting_fact: str,
        public_url: str | None,
        fact_trace: Sequence[str],
        source_class: str | SourceClass,
        source_delivery: str | SourceDelivery | None = None,
        evidence_strength: str | EvidenceStrength,
        marketing_language_flag: bool = False,
    ) -> "EvidenceRung":
        normalized_class, normalized_delivery = normalize_source(source_class, source_delivery)
        return cls(
            card_id=card_id,
            rung=rung,
            supporting_fact=supporting_fact,
            public_url=public_url,
            fact_trace=tuple(fact_trace),
            source_class=normalized_class,
            source_delivery=normalized_delivery,
            evidence_strength=EvidenceStrength.coerce(evidence_strength),  # type: ignore[arg-type]
            marketing_language_flag=marketing_language_flag,
        )


@dataclass(frozen=True)
class Caveat:
    kills_thesis_if: str
    check: str
    time_estimate: str


@dataclass(frozen=True)
class Consequence:
    text: str
    type: str = "inference_from_ladder"


@dataclass(frozen=True)
class Cluster:
    cluster_id: str
    thesis_candidate: str
    thesis_is_arguable: bool
    claim_status: ClaimStatus
    relevance_axis_A: RelevanceAxis
    evidence_axis_B: EvidenceStrength
    convergence_strength: ConvergenceStrength
    convergence_independent_surfaces: int
    convergence_note: str
    member_cards: tuple[str, ...]
    evidence_ladder: tuple[EvidenceRung, ...]
    why_now: str
    second_order_consequence: Consequence
    caveat: Caveat
    missing_checks: tuple[str, ...] = field(default_factory=tuple)

    @property
    def rung_card_ids(self) -> set[str]:
        return {rung.card_id for rung in self.evidence_ladder}

    @property
    def all_member_cards_load_bearing(self) -> bool:
        return set(self.member_cards).issubset(self.rung_card_ids)


@dataclass(frozen=True)
class BringItem:
    cluster_id: str
    action_class: ActionClass
    owner_action: str
    action_changes_decision: bool


@dataclass(frozen=True)
class WatchItem:
    card_id: str
    claim_status: ClaimStatus
    relevance_axis_A: RelevanceAxis
    evidence_axis_B: EvidenceStrength
    supporting_fact: str
    public_url: str | None
    fact_trace: tuple[str, ...]
    trigger: str
    watch_reason: str = ""


@dataclass(frozen=True)
class DropItem:
    card_id: str
    claim_status: ClaimStatus
    reason: str
    supporting_fact: str
    public_url: str | None
    fact_trace: tuple[str, ...]
    tripwire: str | None = None


@dataclass(frozen=True)
class PacketEcho:
    card_count: int
    surface_count: int
    coverage_warning: bool


@dataclass(frozen=True)
class Guards:
    bring_within_max: bool
    thin_intake_warning: bool
    all_bring_cards_load_bearing: bool
    no_thesis_mode: bool


@dataclass(frozen=True)
class EditorialJudgment:
    packet_echo: PacketEcho
    clusters: tuple[Cluster, ...]
    bring: tuple[BringItem, ...]
    watch: tuple[WatchItem, ...]
    drop: tuple[DropItem, ...]
    guards: Guards
    eval_shadow: tuple[Mapping[str, object], ...] = field(default_factory=tuple)

    @property
    def triage_counts(self) -> dict[str, int]:
        return {
            "bring_stories": len(self.bring),
            "watch": len(self.watch),
            "drop": len(self.drop),
        }

    def cluster_by_id(self, cluster_id: str) -> Cluster:
        for cluster in self.clusters:
            if cluster.cluster_id == cluster_id:
                return cluster
        raise ContractError(f"unknown cluster_id: {cluster_id}")

    def supporting_text(self) -> str:
        parts: list[str] = [
            str(self.packet_echo.card_count),
            str(self.packet_echo.surface_count),
        ]
        for cluster in self.clusters:
            parts.extend(
                [
                    cluster.thesis_candidate,
                    cluster.why_now,
                    cluster.second_order_consequence.text,
                    cluster.caveat.kills_thesis_if,
                    cluster.caveat.check,
                ]
            )
            parts.extend(rung.supporting_fact for rung in cluster.evidence_ladder)
        parts.extend(item.supporting_fact for item in self.watch)
        parts.extend(item.supporting_fact for item in self.drop)
        return "\n".join(parts)


def admit_bring(cluster: Cluster, item: BringItem) -> bool:
    """Return whether a cluster/action pair satisfies v0 bring admission."""

    if cluster.relevance_axis_A not in {RelevanceAxis.HIGH, RelevanceAxis.MEDIUM}:
        return False
    if not cluster.all_member_cards_load_bearing:
        return False
    if not action_allowed_for_evidence(cluster.evidence_axis_B, item.action_class):
        return False
    if cluster.evidence_axis_B is EvidenceStrength.WEAK:
        return item.action_class is ActionClass.VERIFY and item.action_changes_decision
    return evidence_rank(cluster.evidence_axis_B) >= evidence_rank(EvidenceStrength.MODERATE)


def all_card_ids(items: Iterable[WatchItem | DropItem]) -> set[str]:
    return {item.card_id for item in items}
