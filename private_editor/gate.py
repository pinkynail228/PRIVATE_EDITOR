from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum
from typing import Mapping, Sequence

from .core import (
    ActionClass,
    ClaimStatus,
    EditorialJudgment,
    EvidenceStrength,
    GateStatus,
    SourceClass,
    action_allowed_for_evidence,
    admit_bring,
)


class FindingSeverity(str, Enum):
    FAIL = "FAIL"
    WARNING = "WARNING"


@dataclass(frozen=True)
class GateFinding:
    code: str
    severity: FindingSeverity
    message: str


@dataclass(frozen=True)
class GateResult:
    status: GateStatus
    findings: tuple[GateFinding, ...]

    @property
    def failed(self) -> bool:
        return self.status is GateStatus.FAIL


STYLE_STOPLIST = re.compile(
    r"(революцион|прорыв|меняет правила|в эпоху|стремительно|[!]|[\U0001F300-\U0001FAFF])",
    re.IGNORECASE,
)

VENDOR_SUPERLATIVES = (
    "revolutionary",
    "breakthrough",
    "game-changing",
    "high-performance",
    "secure/fast",
    "мощней",
)

ATTRIBUTION_RE = re.compile(
    r"\b(claims?|calls?|reports?|reported|describes?|positions?|positioned)\b"
    r"|заявля\w*|сообща\w*|называ\w*|позициониру\w*|описыва\w*",
    re.IGNORECASE,
)


def run_runtime_gate(judgment: EditorialJudgment, brief_text: str) -> GateResult:
    findings: list[GateFinding] = []
    findings.extend(_lint_style_stoplist(brief_text))
    findings.extend(_lint_vendor_superlatives(judgment, brief_text))
    findings.extend(_lint_form(brief_text))
    findings.extend(_lint_trace(judgment, brief_text))
    findings.extend(_lint_integrity(judgment))
    findings.extend(_lint_load_bearing(judgment))
    findings.extend(_lint_drop_reasons(judgment))
    findings.extend(_lint_denominator(judgment, brief_text))
    findings.extend(_lint_action_classes(judgment))
    findings.extend(_lint_evidence_honesty(judgment))
    return _result(findings)


def run_eval_gate(
    judgment: EditorialJudgment,
    brief_text: str,
    eval_view: Sequence[Mapping[str, object]],
) -> GateResult:
    findings = list(run_runtime_gate(judgment, brief_text).findings)
    findings.extend(_lint_upstream_leakage(brief_text, eval_view))
    return _result(findings)


def _result(findings: list[GateFinding]) -> GateResult:
    if any(finding.severity is FindingSeverity.FAIL for finding in findings):
        return GateResult(GateStatus.FAIL, tuple(findings))
    if findings:
        return GateResult(GateStatus.PASS_WITH_WARNINGS, tuple(findings))
    return GateResult(GateStatus.DETERMINISTIC_PASS, ())


def _warning(code: str, message: str) -> GateFinding:
    return GateFinding(code, FindingSeverity.WARNING, message)


def _fail(code: str, message: str) -> GateFinding:
    return GateFinding(code, FindingSeverity.FAIL, message)


def _lint_style_stoplist(text: str) -> list[GateFinding]:
    if STYLE_STOPLIST.search(text):
        return [_warning("L1a", "style stop-list matched; warning only")]
    return []


def _is_quoted(text: str, start: int, end: int) -> bool:
    before = text[max(0, start - 2) : start]
    after = text[end : min(len(text), end + 2)]
    left_quotes = {'"', "'", "«", "“", "`"}
    right_quotes = {'"', "'", "»", "”", "`"}
    return any(char in before for char in left_quotes) and any(char in after for char in right_quotes)


def _lint_vendor_superlatives(judgment: EditorialJudgment, text: str) -> list[GateFinding]:
    if not _has_marketing_provenance(judgment):
        return []
    findings: list[GateFinding] = []
    lower = text.lower()
    for phrase in VENDOR_SUPERLATIVES:
        for match in re.finditer(re.escape(phrase.lower()), lower):
            if not (
                _is_quoted(text, match.start(), match.end())
                or _has_local_attribution(text, match.start(), match.end())
            ):
                findings.append(
                    _fail("L1b", f"vendor superlative appears as unattributed fact: {phrase}")
                )
    return findings


def _has_marketing_provenance(judgment: EditorialJudgment) -> bool:
    for cluster in judgment.clusters:
        for rung in cluster.evidence_ladder:
            if rung.marketing_language_flag or rung.source_class is SourceClass.VENDOR:
                return True
    return False


def _has_local_attribution(text: str, start: int, end: int) -> bool:
    window = text[max(0, start - 90) : min(len(text), end + 35)]
    return ATTRIBUTION_RE.search(window) is not None


def _lint_form(text: str) -> list[GateFinding]:
    findings: list[GateFinding] = []
    bullet_lines = [line for line in text.splitlines() if re.match(r"^\s*[-*]\s+", line)]
    nested_bullets = [line for line in bullet_lines if re.match(r"^\s+[-*]\s+", line)]
    if len(bullet_lines) > 5:
        findings.append(_fail("L2", "brief has more than five bullet lines"))
    if nested_bullets:
        findings.append(_fail("L2", "brief has nested bullets"))
    first_nonempty = next((line for line in text.splitlines() if line.strip()), "")
    if re.match(r"^\s*[-*]\s+", first_nonempty):
        findings.append(_fail("L2", "thesis must be prose, not a bullet"))
    return findings


def _numbers(text: str) -> set[str]:
    return set(re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", text))


def _lint_trace(judgment: EditorialJudgment, text: str) -> list[GateFinding]:
    unsupported = _numbers(text) - _numbers(judgment.supporting_text())
    if unsupported:
        return [_fail("L3", f"brief contains unsupported numbers: {sorted(unsupported)}")]
    return []


def _lint_load_bearing(judgment: EditorialJudgment) -> list[GateFinding]:
    findings: list[GateFinding] = []
    if len(judgment.bring) > 3:
        findings.append(_fail("L4", "bring_stories exceeds hard max of 3"))
    if len(judgment.bring) == 3 and judgment.packet_echo.surface_count <= 2:
        findings.append(_warning("L4", "thin intake warning: 3 bring stories from <=2 surfaces"))
    for cluster in judgment.clusters:
        if not cluster.all_member_cards_load_bearing:
            findings.append(_fail("L4", f"{cluster.cluster_id} has non-load-bearing member_cards"))
    return findings


def _lint_integrity(judgment: EditorialJudgment) -> list[GateFinding]:
    findings: list[GateFinding] = []
    cluster_ids = {cluster.cluster_id for cluster in judgment.clusters}
    for item in judgment.bring:
        if item.cluster_id not in cluster_ids:
            findings.append(_fail("integrity", f"bring references unknown cluster_id: {item.cluster_id}"))

    expected_coverage_warning = judgment.packet_echo.surface_count <= 2
    if judgment.packet_echo.coverage_warning != expected_coverage_warning:
        findings.append(
            _fail(
                "integrity",
                "coverage_warning does not match surface_count<=2",
            )
        )

    expected_bring_within_max = len(judgment.bring) <= 3
    if judgment.guards.bring_within_max != expected_bring_within_max:
        findings.append(_fail("integrity", "bring_within_max guard disagrees with bring count"))

    expected_thin_intake = len(judgment.bring) == 3 and judgment.packet_echo.surface_count <= 2
    if judgment.guards.thin_intake_warning != expected_thin_intake:
        findings.append(_fail("integrity", "thin_intake_warning guard disagrees with recomputed value"))

    expected_load_bearing = all(cluster.all_member_cards_load_bearing for cluster in judgment.clusters)
    if judgment.guards.all_bring_cards_load_bearing != expected_load_bearing:
        findings.append(
            _fail("integrity", "all_bring_cards_load_bearing guard disagrees with evidence ladder")
        )

    if judgment.guards.no_thesis_mode and (judgment.clusters or judgment.bring):
        findings.append(_fail("no_thesis", "no_thesis_mode requires empty clusters and empty bring"))
    if not judgment.guards.no_thesis_mode and not judgment.clusters and not judgment.bring:
        findings.append(_fail("no_thesis", "empty clusters and bring require no_thesis_mode=true"))

    return findings


def _lint_drop_reasons(judgment: EditorialJudgment) -> list[GateFinding]:
    return [
        _fail("L5", f"{item.card_id} drop is missing reason")
        for item in judgment.drop
        if not item.reason.strip()
    ]


def _lint_denominator(judgment: EditorialJudgment, text: str) -> list[GateFinding]:
    if denominator_token(judgment) not in text:
        return [_fail("L6", "brief does not include canonical denominator token")]
    return []


def _lint_action_classes(judgment: EditorialJudgment) -> list[GateFinding]:
    findings: list[GateFinding] = []
    for item in judgment.bring:
        try:
            cluster = judgment.cluster_by_id(item.cluster_id)
        except ValueError:
            continue
        if not action_allowed_for_evidence(cluster.evidence_axis_B, item.action_class):
            findings.append(
                _fail(
                    "action_class",
                    f"{cluster.cluster_id} action {item.action_class.value} is not allowed for {cluster.evidence_axis_B.value}",
                )
            )
        if not admit_bring(cluster, item):
            findings.append(_fail("J4", f"{cluster.cluster_id} does not satisfy bring admission"))
    return findings


def _lint_evidence_honesty(judgment: EditorialJudgment) -> list[GateFinding]:
    findings: list[GateFinding] = []
    weak_allowed = {
        ClaimStatus.VENDOR_CLAIM,
        ClaimStatus.COMMUNITY_CLAIM,
        ClaimStatus.SECONDARY_REPORT,
        ClaimStatus.CONVERGENCE_BET,
        ClaimStatus.HYPOTHESIS,
    }
    weak_language = ("weak", "thin", "verify", "primary", "unverified", "слаб", "провер")
    for cluster in judgment.clusters:
        if cluster.evidence_axis_B is not EvidenceStrength.WEAK:
            continue
        if cluster.claim_status not in weak_allowed:
            findings.append(_fail("J6", f"{cluster.cluster_id} weak evidence uses overstrong claim_status"))
        for item in judgment.bring:
            if item.cluster_id == cluster.cluster_id and item.action_class is not ActionClass.VERIFY:
                findings.append(_fail("J6", f"{cluster.cluster_id} weak evidence bring is not verify-grade"))
        caveat_text = f"{cluster.caveat.kills_thesis_if} {cluster.caveat.check}".lower()
        if not any(marker in caveat_text for marker in weak_language):
            findings.append(_fail("J6", f"{cluster.cluster_id} caveat does not name weak-source dependence"))
    return findings


def _lint_upstream_leakage(
    text: str,
    eval_view: Sequence[Mapping[str, object]],
) -> list[GateFinding]:
    normalized_text = _normalize(text)
    findings: list[GateFinding] = []
    for card in eval_view:
        hint = str(card.get("upstream_why_it_might_matter") or "")
        if hint and _normalize(hint) in normalized_text:
            findings.append(_fail("L7", "upstream_why_it_might_matter leaked into brief"))
    return findings


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.casefold()).strip()


def denominator_token(judgment: EditorialJudgment) -> str:
    return (
        f"[denominator: cards={judgment.packet_echo.card_count} "
        f"surfaces={judgment.packet_echo.surface_count}]"
    )
