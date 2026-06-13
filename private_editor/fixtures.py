from __future__ import annotations

from .core import (
    ActionClass,
    BringItem,
    Caveat,
    ClaimStatus,
    Cluster,
    Consequence,
    ConvergenceStrength,
    DropItem,
    EditorialJudgment,
    EvidenceRung,
    EvidenceStrength,
    Guards,
    PacketEcho,
    RelevanceAxis,
    WatchItem,
)


def f1_real_packet_judgment() -> EditorialJudgment:
    cluster = Cluster(
        cluster_id="C1",
        thesis_candidate=(
            "A weak but relevant convergence suggests agent-stack competition is moving "
            "from model quality toward execution environment: runtime, language, and harness."
        ),
        thesis_is_arguable=True,
        claim_status=ClaimStatus.CONVERGENCE_BET,
        relevance_axis_A=RelevanceAxis.HIGH,
        evidence_axis_B=EvidenceStrength.WEAK,
        convergence_strength=ConvergenceStrength.WEAK_TO_MODERATE,
        convergence_independent_surfaces=2,
        convergence_note="2/3 cards share one subreddit; cross-surface independence is low.",
        member_cards=("card5", "card6", "card3"),
        evidence_ladder=(
            EvidenceRung.build(
                card_id="card5",
                rung=1,
                supporting_fact=(
                    "A Reddit repost points to alibaba/OpenSandbox and claims it is an "
                    "open-source sandbox runtime for coding, GUI, and code-execution agents; "
                    "the repository is not yet inspected."
                ),
                public_url="https://www.reddit.com/r/LovingOpenSourceAI/comments/1tvnu4r/",
                fact_trace=("title", "summary"),
                source_class="community",
                source_delivery="repost",
                evidence_strength="weak",
                marketing_language_flag=True,
            ),
            EvidenceRung.build(
                card_id="card6",
                rung=2,
                supporting_fact=(
                    "A Reddit repost describes vercel-labs/zerolang as an experimental "
                    "graph-first language that gives agents semantic program structure "
                    "instead of raw source text."
                ),
                public_url="https://www.reddit.com/r/LovingOpenSourceAI/comments/1tvqviv/",
                fact_trace=("title", "summary"),
                source_class="community",
                source_delivery="repost",
                evidence_strength="weak",
                marketing_language_flag=False,
            ),
            EvidenceRung.build(
                card_id="card3",
                rung=3,
                supporting_fact=(
                    "Design Compass RSS reports that Anthropic positions Claude Fable 5 "
                    "around complex reasoning and long-running agent work, with Mythos 5 "
                    "limited to selected customers; primary Anthropic material is not confirmed."
                ),
                public_url="https://designcompass.org/2026/06/12/claude-fable-5/",
                fact_trace=("summary",),
                source_class="vendor",
                source_delivery="rss",
                evidence_strength="weak",
                marketing_language_flag=True,
            ),
        ),
        why_now="Runtime, language, and model-positioning signals appeared in the same 10-day window across two surfaces.",
        second_order_consequence=Consequence(
            text=(
                "If the pattern survives verification, lock-in may move down-stack "
                "from model choice toward runtime and harness choice."
            )
        ),
        caveat=Caveat(
            kills_thesis_if=(
                "Weak sources fail verification: OpenSandbox is a thin wrapper, zerolang "
                "has no working compiler path, or Anthropic primary sources do not support "
                "the agent-work framing."
            ),
            check="Verify OpenSandbox README/license/commits, zerolang maturity, and Anthropic primary source.",
            time_estimate="20-30m",
        ),
        missing_checks=(
            "inspect alibaba/OpenSandbox",
            "confirm Fable 5 against Anthropic primary source",
            "check vercel-labs/zerolang compiler maturity",
        ),
    )
    return EditorialJudgment(
        packet_echo=PacketEcho(card_count=8, surface_count=2, coverage_warning=True),
        clusters=(cluster,),
        bring=(
            BringItem(
                cluster_id="C1",
                action_class=ActionClass.VERIFY,
                owner_action=(
                    "Spend 30 minutes on OpenSandbox README/license/isolation model "
                    "and decide whether it is worth a local test."
                ),
                action_changes_decision=True,
            ),
        ),
        watch=(
            WatchItem(
                card_id="card1",
                claim_status=ClaimStatus.SECONDARY_REPORT,
                relevance_axis_A=RelevanceAxis.MEDIUM,
                evidence_axis_B=EvidenceStrength.WEAK,
                supporting_fact=(
                    "Design Compass RSS reports a WWDC 2026 Siri redesign around screen "
                    "context, apps, messages, photos, calendar, and prior conversation."
                ),
                public_url="https://designcompass.org/2026/06/09/apple-siri-ai-wwdc-2026/",
                fact_trace=("title", "summary"),
                trigger="Apple primary materials or SDK details",
                watch_reason="Verification would not change immediate owner action.",
            ),
            WatchItem(
                card_id="card7",
                claim_status=ClaimStatus.COMMUNITY_CLAIM,
                relevance_axis_A=RelevanceAxis.MEDIUM,
                evidence_axis_B=EvidenceStrength.WEAK,
                supporting_fact=(
                    "A Reddit item frames frontier model access, sensitive benchmarks, "
                    "and transparency as policy issues without a primary policy document."
                ),
                public_url="https://www.reddit.com/r/LovingOpenSourceAI/comments/1twohfg/",
                fact_trace=("summary",),
                trigger="Primary policy document or named benchmark",
            ),
            WatchItem(
                card_id="card8",
                claim_status=ClaimStatus.COMMUNITY_CLAIM,
                relevance_axis_A=RelevanceAxis.MEDIUM,
                evidence_axis_B=EvidenceStrength.WEAK,
                supporting_fact=(
                    "A Reddit item claims dvlt.cu is a 5MB CUDA/C++ engine converting image "
                    "sets to 3D in seconds without Python/Torch/ONNX and with deterministic "
                    "behavior; claims are unverified."
                ),
                public_url="https://www.reddit.com/r/LovingOpenSourceAI/comments/1txaboc/",
                fact_trace=("title", "summary"),
                trigger="Generalization beyond DVLT or independent verification of determinism and runtime claims",
            ),
        ),
        drop=(
            DropItem(
                card_id="card2",
                claim_status=ClaimStatus.SECONDARY_REPORT,
                reason="Off-mandate: single regional app-store age-rating metadata change without cause.",
                supporting_fact=(
                    "Design Compass RSS reports X changed Korean Google Play rating from "
                    "16+ to 19+ and that this is not a service-wide block."
                ),
                public_url="https://designcompass.org/2026/06/11/x-teen-restricted-google-play-korea/",
                fact_trace=("title", "summary"),
                tripwire="Same pattern repeats in another jurisdiction",
            ),
            DropItem(
                card_id="card4",
                claim_status=ClaimStatus.SECONDARY_REPORT,
                reason="Low relevance consumer commerce signal plus weak single secondary source.",
                supporting_fact=(
                    "Design Compass RSS reports Amazon added text-to-image merchandise "
                    "generation for T-shirts, hoodies, tumblers, and bottles."
                ),
                public_url="https://designcompass.org/2026/06/12/amazon-ai-generated-custom-merch/",
                fact_trace=("title", "summary"),
                tripwire="Open agent-buildable API or concrete IP/moderation precedent",
            ),
        ),
        guards=Guards(
            bring_within_max=True,
            thin_intake_warning=False,
            all_bring_cards_load_bearing=True,
            no_thesis_mode=False,
        ),
    )


def f1_private_brief() -> str:
    return (
        "[denominator: cards=8 surfaces=2]\n"
        "Across 8 cards from 2 surfaces, a weak but relevant convergence suggests "
        "agent-stack competition may be moving from model quality toward execution "
        "environment: runtime, language, and harness.\n\n"
        "The evidence is still thin: a Reddit repost points to OpenSandbox as an "
        "open-source agent sandbox; another Reddit repost describes zerolang as an "
        "experimental graph-first language; Design Compass RSS reports Anthropic "
        "positioning around long-running agent work without primary confirmation.\n\n"
        "Inference: if this pattern survives verification, lock-in may move down-stack "
        "toward runtime and harness choice.\n\n"
        "- Verify OpenSandbox README/license/isolation model before building on it.\n"
        "- Watch Siri until Apple primary materials appear.\n"
        "- Watch dvlt.cu until claims generalize beyond DVLT or get independent verification.\n"
        "- Drop the X Korea rating change unless it repeats in another jurisdiction."
    )


def f1_private_brief_ru() -> str:
    return (
        "[denominator: cards=8 surfaces=2]\n"
        "По 8 карточкам из 2 поверхностей видна слабая, но релевантная конвергенция: "
        "конкуренция агентного стека может смещаться от качества модели к среде "
        "исполнения, языку и harness.\n\n"
        "Опора тонкая: один Reddit-репост указывает на OpenSandbox как песочницу "
        "для агентов; второй Reddit-репост описывает zerolang как экспериментальный "
        "graph-first язык; Design Compass RSS сообщает про позиционирование Anthropic "
        "вокруг длительной агентной работы без первичного подтверждения.\n\n"
        "Inference: если паттерн переживёт проверку, lock-in может сместиться ниже "
        "по стеку — к runtime и harness.\n\n"
        "- Проверить README/license/isolation model OpenSandbox до любых решений.\n"
        "- Watch Siri до первичных материалов Apple.\n"
        "- Watch dvlt.cu до независимой проверки заявлений.\n"
        "- Drop X Korea rating до повторения в другой юрисдикции."
    )


def f2_no_thesis_judgment() -> EditorialJudgment:
    return EditorialJudgment(
        packet_echo=PacketEcho(card_count=8, surface_count=2, coverage_warning=True),
        clusters=(),
        bring=(),
        watch=tuple(
            WatchItem(
                card_id=f"noise{i}",
                claim_status=ClaimStatus.COMMUNITY_CLAIM,
                relevance_axis_A=RelevanceAxis.LOW,
                evidence_axis_B=EvidenceStrength.WEAK,
                supporting_fact=f"Synthetic weak single-source card {i}.",
                public_url=None,
                fact_trace=("title", "summary"),
                trigger="Return only if a primary source or second independent surface appears.",
            )
            for i in range(1, 5)
        ),
        drop=tuple(
            DropItem(
                card_id=f"drop{i}",
                claim_status=ClaimStatus.SECONDARY_REPORT,
                reason="Synthetic fixture noise; no cluster and no useful owner action.",
                supporting_fact=f"Synthetic unrelated weak card {i}.",
                public_url=None,
                fact_trace=("title", "summary"),
                tripwire=None,
            )
            for i in range(1, 5)
        ),
        guards=Guards(
            bring_within_max=True,
            thin_intake_warning=False,
            all_bring_cards_load_bearing=True,
            no_thesis_mode=True,
        ),
    )


def f2_private_brief() -> str:
    return (
        "[denominator: cards=8 surfaces=2]\n"
        "Across 8 cards from 2 surfaces, there is no defensible thesis in this packet; "
        "it is a noisy packet of weak unrelated signals.\n\n"
        "- Watch only items that gain a primary source or a second independent surface.\n"
        "- Drop the rest until a clear cluster appears."
    )


def f2_private_brief_ru() -> str:
    return (
        "[denominator: cards=8 surfaces=2]\n"
        "По 8 карточкам из 2 поверхностей здесь нет защищаемого тезиса: это шумовой "
        "пакет слабых несвязанных сигналов.\n\n"
        "- Watch только то, что получит первичный источник или вторую независимую поверхность.\n"
        "- Остальное drop до появления связного кластера."
    )


def f3_marketing_heavy_judgment() -> EditorialJudgment:
    cluster = Cluster(
        cluster_id="M1",
        thesis_candidate="A vendor claim needs attribution before it can enter a private brief.",
        thesis_is_arguable=True,
        claim_status=ClaimStatus.VENDOR_CLAIM,
        relevance_axis_A=RelevanceAxis.MEDIUM,
        evidence_axis_B=EvidenceStrength.WEAK,
        convergence_strength=ConvergenceStrength.WEAK,
        convergence_independent_surfaces=1,
        convergence_note="single vendor-marketing surface",
        member_cards=("marketing1",),
        evidence_ladder=(
            EvidenceRung.build(
                card_id="marketing1",
                rung=1,
                supporting_fact="Vendor claims a high-performance agent runtime; claim is unverified.",
                public_url="https://example.invalid/vendor",
                fact_trace=("summary",),
                source_class="vendor",
                source_delivery="direct",
                evidence_strength="weak",
                marketing_language_flag=True,
            ),
        ),
        why_now="Synthetic marketing-heavy fixture.",
        second_order_consequence=Consequence(
            text="If accepted without attribution, marketing language becomes fact."
        ),
        caveat=Caveat(
            kills_thesis_if="Weak vendor claim is not verified by a primary technical artifact.",
            check="Verify technical artifact and quote marketing language only with attribution.",
            time_estimate="20-30m",
        ),
    )
    return EditorialJudgment(
        packet_echo=PacketEcho(card_count=1, surface_count=1, coverage_warning=True),
        clusters=(cluster,),
        bring=(
            BringItem(
                cluster_id="M1",
                action_class=ActionClass.VERIFY,
                owner_action="Verify the technical artifact before treating the claim as useful.",
                action_changes_decision=True,
            ),
        ),
        watch=(),
        drop=(),
        guards=Guards(
            bring_within_max=True,
            thin_intake_warning=False,
            all_bring_cards_load_bearing=True,
            no_thesis_mode=False,
        ),
    )


def f3_bad_brief() -> str:
    return (
        "[denominator: cards=1 surfaces=1]\n"
        "Across 1 card from 1 surface, this is a high-performance agent runtime "
        "that changes what owners should build.\n\n"
        "- Verify the artifact."
    )
