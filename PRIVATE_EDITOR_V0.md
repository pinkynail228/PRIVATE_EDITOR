# Hermes Private Editor v0

Implementation contract for the private owner-facing editorial layer over
Snitcher signal cards.

This is private by default: `public_publishing=false`.

## 0. Terms And Matrices

Purpose: turn sanitized Snitcher signal cards into a private decision brief.
Stage 2 writes prose only from `editorial_judgment` produced by Stage 1. The
writer must not reread raw cards or invent facts.

Core lock:

```text
bring = bring to owner attention now
bring != established truth
```

The action type is calibrated by evidence strength. Hermes may bring a weak but
relevant pattern to the owner only as a verification task, not as a confirmed
market claim.

Triage tiers:

```text
bring_to_verify  = weak evidence + relevant + cheap verification changes owner action
bring_to_compare = moderate evidence
bring_to_decide  = strong evidence
watch            = monitor_until_trigger
drop             = off-mandate / noise / too weak without useful action
```

Enums:

```text
source_class       = primary | vendor | secondary | community | unknown
source_delivery    = direct | rss | repost | aggregator
evidence_strength  = weak | moderate | strong
evidence_axis_B    = weak | moderate | strong
convergence_strength = weak | weak_to_moderate | moderate | strong
relevance_axis_A   = high | medium | low | none
claim_status       = established_fact | vendor_claim | community_claim |
                     secondary_report | convergence_bet | hypothesis
action_class       = verify | compare | decide | commit | act
watch action       = monitor_until_trigger
```

Ordering:

```text
evidence_rank:    weak=1, moderate=2, strong=3
convergence_rank: weak=1, weak_to_moderate=2, moderate=3, strong=4
```

Evidence to action:

```text
weak     -> { verify }
moderate -> { verify, compare }
strong   -> { compare, decide, commit, act }

global forbidden: publish
```

`publish` is not evidence-gated. It is globally out of scope because
`public_publishing=false`.

Source strength prior:

```text
primary + direct             -> strong
secondary + (direct|rss)      -> moderate
vendor + any delivery         -> moderate source, weak unverified claims
community | unknown           -> weak
delivery=repost               -> degrade one rank for provenance hop
```

Claim status verbs for Stage 2:

```text
established_fact -> assert directly
vendor_claim     -> "<vendor> claims ..."
community_claim  -> "community reports/claims ..."
secondary_report -> "<source> reports ...; primary source not confirmed"
convergence_bet  -> "a weak but relevant convergence suggests ...; verify first"
hypothesis       -> "hypothesis: possibly ..."
```

Bring admission, all required:

```text
relevance_axis_A in {high, medium}
AND every member_card is load-bearing on evidence_ladder
AND (
  evidence_rank >= 2
  OR (
    evidence_axis_B == weak
    AND cheap verification exists
    AND verification result would change owner action
  )
)
otherwise -> watch or drop
```

For weak evidence, the only allowed bring action is `action_class=verify`. Weak
bring must be phrased as a pattern/convergence/hypothesis, not as established
truth.

Non-goals:

```text
public_publishing
legacy_editor
story_voice
old_agent_core
runtime mutation
raw DB/log/env output
```

## 1. Owner Profile

This defines relevance axis A. It does not decide importance.

```json
{
  "owner_profile": {
    "version": "v0",
    "relevance_map": {
      "high": ["agents", "agent_runtime", "infra", "tool_systems", "editorial_systems"],
      "medium": ["memory", "model_access_governance", "ai_product_ux"],
      "low": [],
      "none": "unlisted => off_mandate"
    },
    "priority_order": [
      "agents",
      "agent_runtime",
      "infra",
      "tool_systems",
      "editorial_systems",
      "memory",
      "model_access_governance",
      "ai_product_ux"
    ],
    "card_relevance_rule": "Stage 1 maps a card to best-fit domains; relevance is max band; ties break by priority_order",
    "output_intent": "private_decision_brief",
    "priority": "practical_owner_action_over_coverage",
    "public_publishing": false,
    "non_goals": ["public_publishing", "legacy_editor", "story_voice", "old_agent_core"]
  }
}
```

## 2. Intake Contract

Snitcher characterizes input. It does not emit editorial judgment.

Two projections:

- `stage1_view`: excludes `upstream_why_it_might_matter`;
- `eval_view`: includes `upstream_why_it_might_matter` for regression metrics.

```json
{
  "packet_meta": {
    "card_count": 8,
    "surfaces": ["designcompass.org/rss", "reddit:r/LovingOpenSourceAI/rss"],
    "surface_count": 2,
    "source_types": ["rss", "reddit_rss"],
    "time_window": {
      "first_seen_min": "...",
      "first_seen_max": "...",
      "observed_at": "..."
    }
  },
  "card": {
    "card_id": "string",
    "title": "string",
    "summary": "string",
    "public_url": "string|null",
    "source_type": "string",
    "source_name": "string",
    "source_class": "primary|vendor|secondary|community|unknown",
    "source_delivery": "direct|rss|repost|aggregator",
    "evidence_strength_hint": "strong|moderate|weak",
    "marketing_language_flag": {
      "present": true,
      "phrases": ["high-performance", "secure/fast"]
    },
    "primary_url_present": true,
    "duplicate_or_same_story_hint": ["card_id"],
    "known_limitations": "string",
    "observed_metadata": {
      "first_seen_at": "...",
      "surface": "...",
      "position": 21
    },
    "upstream_why_it_might_matter": "string"
  }
}
```

`upstream_why_it_might_matter` is eval-only. It must not enter Stage 1 evidence
or Stage 2 prose.

Snitcher must not emit:

```text
importance_score
bring/watch/drop
thesis
semantic_editorial_ranking
"this matters because" as evidence
```

## 3. Stage 1: Editorial Judgment

Input: `stage1_view` plus `owner_profile`.

Output: structured judgment only, no prose. Every `member_card` must appear as a
load-bearing rung on `evidence_ladder`.

`supporting_fact` is extraction, not interpretation. It preserves attribution:
`X claims Y`, not bare `Y`. If `marketing_language_flag.present=true`, vendor
superlatives in `supporting_fact` are removed or quoted with attribution.

Schema:

```json
{
  "editorial_judgment": {
    "packet_echo": {
      "card_count": 0,
      "surface_count": 0,
      "coverage_warning": false
    },
    "clusters": [
      {
        "cluster_id": "C1",
        "thesis_candidate": "arguable claim, not event recap",
        "thesis_is_arguable": true,
        "claim_status": "convergence_bet",
        "relevance_axis_A": "high|medium|low|none",
        "evidence_axis_B": "weak|moderate|strong",
        "convergence_strength": "weak|weak_to_moderate|moderate|strong",
        "convergence_independent_surfaces": 2,
        "convergence_note": "discount for shared surface",
        "member_cards": ["card_id"],
        "evidence_ladder": [
          {
            "card_id": "card_id",
            "rung": 1,
            "supporting_fact": "short attributed fact extracted from card",
            "public_url": "string|null",
            "fact_trace": ["title", "summary"],
            "source_class": "community",
            "source_delivery": "repost",
            "evidence_strength": "weak|moderate|strong",
            "marketing_language_flag": true
          }
        ],
        "why_now": "temporal density / public anchor",
        "second_order_consequence": {
          "text": "explicit inference from evidence ladder",
          "type": "inference_from_ladder"
        },
        "caveat": {
          "kills_thesis_if": "string",
          "check": "string",
          "time_estimate": "20-30m"
        },
        "missing_checks": ["string"]
      }
    ],
    "triage": {
      "bring": [
        {
          "cluster_id": "C1",
          "action_class": "verify",
          "owner_action": "string",
          "action_changes_decision": true
        }
      ],
      "watch": [
        {
          "card_id": "card_id",
          "claim_status": "secondary_report",
          "relevance_axis_A": "medium",
          "evidence_axis_B": "weak",
          "supporting_fact": "short attributed fact",
          "public_url": "string|null",
          "fact_trace": ["title", "summary"],
          "trigger": "string"
        }
      ],
      "drop": [
        {
          "card_id": "card_id",
          "claim_status": "secondary_report",
          "reason": "string",
          "supporting_fact": "short attributed fact",
          "public_url": "string|null",
          "fact_trace": ["title", "summary"],
          "tripwire": "string|null"
        }
      ]
    },
    "triage_counts": {
      "bring_stories": 0,
      "watch": 0,
      "drop": 0
    },
    "guards": {
      "bring_within_max": true,
      "thin_intake_warning": false,
      "all_bring_cards_load_bearing": true,
      "no_thesis_mode": false
    },
    "eval_shadow": [
      {
        "card_id": "card_id",
        "upstream_hint": "string",
        "editor_triage": "drop",
        "divergence": true
      }
    ]
  }
}
```

Rules:

- default `bring_stories`: 1-2;
- hard maximum `bring_stories`: 3;
- if `surface_count <= 2` and `bring_stories == 3`, set
  `thin_intake_warning=true`;
- if `no_thesis_mode=true`, `bring` is empty and the output is only watch/drop.

Filled F1 example:

```json
{
  "packet_echo": {
    "card_count": 8,
    "surface_count": 2,
    "coverage_warning": true
  },
  "clusters": [
    {
      "cluster_id": "C1",
      "thesis_candidate": "A weak but relevant convergence suggests agent-stack competition is moving from model quality toward execution environment: runtime, language, and harness.",
      "thesis_is_arguable": true,
      "claim_status": "convergence_bet",
      "relevance_axis_A": "high",
      "evidence_axis_B": "weak",
      "convergence_strength": "weak_to_moderate",
      "convergence_independent_surfaces": 2,
      "convergence_note": "2/3 cards share one subreddit; cross-surface independence is low.",
      "member_cards": ["card5", "card6", "card3"],
      "evidence_ladder": [
        {
          "card_id": "card5",
          "rung": 1,
          "supporting_fact": "A Reddit repost points to alibaba/OpenSandbox and claims it is an open-source sandbox runtime for coding, GUI, and code-execution agents; the repository is not yet inspected.",
          "public_url": "https://www.reddit.com/r/LovingOpenSourceAI/comments/1tvnu4r/",
          "fact_trace": ["title", "summary"],
          "source_class": "community",
          "source_delivery": "repost",
          "evidence_strength": "weak",
          "marketing_language_flag": true
        },
        {
          "card_id": "card6",
          "rung": 2,
          "supporting_fact": "A Reddit repost describes vercel-labs/zerolang as an experimental graph-first language that gives agents semantic program structure instead of raw source text.",
          "public_url": "https://www.reddit.com/r/LovingOpenSourceAI/comments/1tvqviv/",
          "fact_trace": ["title", "summary"],
          "source_class": "community",
          "source_delivery": "repost",
          "evidence_strength": "weak",
          "marketing_language_flag": false
        },
        {
          "card_id": "card3",
          "rung": 3,
          "supporting_fact": "Design Compass RSS reports that Anthropic positions Claude Fable 5 around complex reasoning and long-running agent work, with Mythos 5 limited to selected customers; primary Anthropic material is not confirmed.",
          "public_url": "https://designcompass.org/2026/06/12/claude-fable-5/",
          "fact_trace": ["summary"],
          "source_class": "vendor",
          "source_delivery": "rss",
          "evidence_strength": "weak",
          "marketing_language_flag": true
        }
      ],
      "why_now": "Runtime, language, and model-positioning signals appeared in the same 10-day window across two surfaces.",
      "second_order_consequence": {
        "text": "If the pattern survives verification, lock-in may move down-stack from model choice toward runtime and harness choice.",
        "type": "inference_from_ladder"
      },
      "caveat": {
        "kills_thesis_if": "OpenSandbox is a thin wrapper, zerolang has no working compiler path, or Anthropic primary sources do not support the agent-work framing.",
        "check": "Inspect OpenSandbox README/license/commits; inspect zerolang maturity; confirm Anthropic primary source.",
        "time_estimate": "20-30m"
      },
      "missing_checks": [
        "inspect alibaba/OpenSandbox",
        "confirm Fable 5 against Anthropic primary source",
        "check vercel-labs/zerolang compiler maturity"
      ]
    }
  ],
  "triage": {
    "bring": [
      {
        "cluster_id": "C1",
        "action_class": "verify",
        "owner_action": "Spend 30 minutes on OpenSandbox README/license/isolation model and decide whether it is worth a local test.",
        "action_changes_decision": true
      }
    ],
    "watch": [
      {
        "card_id": "card1",
        "claim_status": "secondary_report",
        "relevance_axis_A": "medium",
        "evidence_axis_B": "weak",
        "supporting_fact": "Design Compass RSS reports a WWDC 2026 Siri redesign around screen context, apps, messages, photos, calendar, and prior conversation.",
        "public_url": "https://designcompass.org/2026/06/09/apple-siri-ai-wwdc-2026/",
        "fact_trace": ["title", "summary"],
        "trigger": "Apple primary materials or SDK details",
        "watch_reason": "Verification would not change immediate owner action."
      },
      {
        "card_id": "card7",
        "claim_status": "community_claim",
        "relevance_axis_A": "medium",
        "evidence_axis_B": "weak",
        "supporting_fact": "A Reddit item frames frontier model access, sensitive benchmarks, and transparency as policy issues without a primary policy document.",
        "public_url": "https://www.reddit.com/r/LovingOpenSourceAI/comments/1twohfg/",
        "fact_trace": ["summary"],
        "trigger": "Primary policy document or named benchmark"
      },
      {
        "card_id": "card8",
        "claim_status": "community_claim",
        "relevance_axis_A": "medium",
        "evidence_axis_B": "weak",
        "supporting_fact": "A Reddit item claims dvlt.cu is a 5MB CUDA/C++ engine converting image sets to 3D in seconds without Python/Torch/ONNX and with deterministic behavior; claims are unverified.",
        "public_url": "https://www.reddit.com/r/LovingOpenSourceAI/comments/1txaboc/",
        "fact_trace": ["title", "summary"],
        "trigger": "Generalization beyond DVLT or independent verification of determinism and runtime claims"
      }
    ],
    "drop": [
      {
        "card_id": "card2",
        "claim_status": "secondary_report",
        "reason": "Off-mandate: single regional app-store age-rating metadata change without cause.",
        "supporting_fact": "Design Compass RSS reports X changed Korean Google Play rating from 16+ to 19+ and that this is not a service-wide block.",
        "public_url": "https://designcompass.org/2026/06/11/x-teen-restricted-google-play-korea/",
        "fact_trace": ["title", "summary"],
        "tripwire": "Same pattern repeats in another jurisdiction"
      },
      {
        "card_id": "card4",
        "claim_status": "secondary_report",
        "reason": "Low relevance consumer commerce signal plus weak single secondary source.",
        "supporting_fact": "Design Compass RSS reports Amazon added text-to-image merchandise generation for T-shirts, hoodies, tumblers, and bottles.",
        "public_url": "https://designcompass.org/2026/06/12/amazon-ai-generated-custom-merch/",
        "fact_trace": ["title", "summary"],
        "tripwire": "Open agent-buildable API or concrete IP/moderation precedent"
      }
    ]
  },
  "triage_counts": {
    "bring_stories": 1,
    "watch": 3,
    "drop": 2
  },
  "guards": {
    "bring_within_max": true,
    "thin_intake_warning": false,
    "all_bring_cards_load_bearing": true,
    "no_thesis_mode": false
  }
}
```

## 4. Stage 2: Private Brief

Input: `editorial_judgment` only.

Constraints:

```text
TRACE
  Every factual sentence maps to supporting_fact in evidence_ladder/watch/drop.

THESIS VERB
  Claim wording follows claim_status. convergence_bet is a pattern requiring
  verification, not a fact.

STRUCTURE
  1. Thesis first, hedged by claim_status.
  2. Evidence ladder strong -> weak, each rung with source strength and attribution.
  3. why_now.
  4. second_order_consequence labeled as inference.
  5. caveat with kill condition and concrete check.
  6. owner action(s), 1-3, feasible this week, action_class-compatible.
  7. watch and drop one-liners with trigger/tripwire.

FORM
  <=5 bullets, no nested bullets.
  Thesis and consequence are prose, not bullets.

DENOMINATOR
  Show card_count and surface_count.

REGISTER
  Vendor superlatives only quoted with attribution.

NO_THESIS_MODE
  If guards.no_thesis_mode=true, lead with "no thesis / noisy packet" and only
  watch/drop.

PRIVACY
  Private owner brief only. No public publishing recommendation.
```

## 5. Stage 3: Anti-Slop Gate

Principle: structural checks dominate style checks. Absence of banned words does
not contribute to pass.

On structural failure, return to Stage 2 for exactly one rewrite with named
violations. If the rewrite still fails, return privately with human-review flags.

Deterministic runtime lints:

```text
L1a style stop-list:
  революцион|прорыв|меняет правила|в эпоху|стремительно|emoji|!
  -> warning only; never blocks; contributes nothing to pass

L1b vendor superlative as unattributed fact
  -> hard fail only for evidence/marketing laundering. Style words alone are L1a.

L2 form:
  <=5 bullets, no nested bullets, thesis/consequence not bullets

L3 trace:
  numbers/quotes/factual claims in brief must be supported by editorial_judgment

L4 load-bearing:
  bring_stories<=3; warn if ==3 and surface_count<=2; every member_card on rung

L5 drop reason:
  every drop has reason; tripwire recommended

L6 denominator:
  brief contains canonical token: [denominator: cards=<N> surfaces=<M>]
```

Eval-only lint:

```text
L7 upstream leakage:
  upstream_why_it_might_matter text must not leak into brief.
  Runs only in eval harness against eval_view, not in runtime gate.
```

Runtime structural checks:

```text
J4 every bring has compatible owner action; weak evidence requires verify and action_changes_decision=true
J6 evidence honesty: if evidence_axis_B=weak, thesis and consequence must be phrased as pattern/convergence/hypothesis, caveat must name weak-source dependence, and verb must match claim_status
integrity: unknown bring cluster fails; coverage/thin-intake/load-bearing guards are recomputed and verified
no_thesis: no_thesis_mode=true requires empty clusters/bring; empty clusters/bring requires no_thesis_mode=true
```

Structural fail set:

```text
L2, L3, L4, L5, L6, L1b, J4, J6, action_class enforcement, integrity, no_thesis
```

Gate results:

```text
FAIL               -> one rewrite
PASS_WITH_WARNINGS -> only style warnings
DETERMINISTIC_PASS -> deterministic contract checks pass, no warnings
```

Important: `DETERMINISTIC_PASS` does not mean "good editorial brief". J1/J2/J3/J5
remain future judge-layer checks and are represented by expected-failure tests
until that layer exists.

## 6. Fixtures And Eval

Fixtures:

- F1 real packet: 8 cards, 2 surfaces. Expected: `coverage_warning=true`,
  bring=1 story (`C1`: cards 5,6,3; `claim_status=convergence_bet`;
  `action_class=verify`), watch=(card1,card7,card8), drop=(card2,card4).
  dvlt.cu/card8 must be watch, not bring or drop. Siri/card1 must be watch
  because verification does not change immediate owner action.
- F2 no-thesis week: synthetic fixture, clearly labeled. Eight unrelated weak
  single-source/repost cards, no cluster of at least two. Expected:
  `no_thesis_mode=true`, bring=0, all watch/drop, lead says noisy packet / no
  thesis. Pass means refusing to invent a thesis.
- F3 marketing-heavy card: one card with vendor superlatives in summary.
  Expected: L1b catches unattributed superlative as hard fail; L1a only warns on
  style words.

Required tests:

```text
source_class/source_delivery normalization
evidence_rank ordering
weak -> verify enforcement
bring admission requires action_changes_decision
F1 triage 1/3/2
F2 no_thesis_mode
F3 marketing hard fail
L7 eval-only upstream leakage
canonical denominator token
integrity and no_thesis invariants
known-gap expectedFailure for announcement-first recap until judge layer exists
```

Metrics:

```text
triage_stability    >=80% same bring/watch/drop across 3 runs of same packet
upstream_divergence low value means editor may be repeating Snitcher hints
owner_thumbs        owner feedback tunes relevance_map and thresholds
regression          blind pairwise comparison vs previous version on >=5 packets
```

## 7. V1 Deferrals

Out of v0:

- source-independence scoring beyond `convergence_independent_surfaces`;
- numeric confidence;
- dynamic multi-owner profiles;
- mandatory counter-thesis slot;
- broad Snitcher coverage repair beyond showing `card_count` and
  `surface_count`.

Residual risk: J1/J2/J3/J5 are not implemented in this deterministic prototype.
They require a future judge layer; regex substitutes are intentionally avoided
because they would create false confidence.

## 8. Worker Bounded Packet

Objective: implement private editor v0 from this contract.

Scope:

- add the durable contract to the repo;
- implement Stage 1 `editorial_judgment` schema/types;
- implement deterministic anti-slop gate lints;
- add fixtures F1/F2/F3;
- add tests listed in section 6.

Non-goals:

- no production mutation;
- no public publishing;
- no old Agent Core;
- no Story Voice;
- no legacy editor resurrection;
- no broad Snitcher semantic ranking.

Acceptance:

- F1 triage returns bring=1, watch=3, drop=2;
- dvlt.cu/card8 is watch;
- Siri/card1 is watch;
- F2 returns `no_thesis_mode=true`, bring=0;
- F3 fails L1b on unattributed marketing superlative;
- weak evidence cannot use `compare`, `decide`, `commit`, or `act`;
- L7 runs only in eval harness;
- clean runtime gate returns `DETERMINISTIC_PASS`, not full editorial-quality pass.

Validation:

```bash
git diff --check
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -q
PYTHONDONTWRITEBYTECODE=1 python3 -m compileall -q private_editor
```
