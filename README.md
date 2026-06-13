# PRIVATE_EDITOR

Isolated review packet for Hermes Private Editor v0.

This repository is intentionally separate from Hermes Lab production code. It is
for design review, tests, and external critique of the private editorial layer
only.

## What This Is

- `PRIVATE_EDITOR_V0.md`: implementation contract for a private owner-facing
  editor over sanitized Snitcher signal cards.
- `private_editor/`: stdlib-only prototype for contract enums, source
  normalization, evidence/action rules, deterministic gate checks, and fixtures.
- `tests/`: unit tests for the v0 contract behavior.

## What This Is Not

- No production deployment.
- No Telegram integration.
- No Snitcher database, logs, env files, credentials, or private data.
- No old Agent Core, Story Voice, legacy editor, or public publishing.
- No full Hermes Lab source tree.

## Review Focus

Reviewers should focus on:

- whether `bring/watch/drop` separates attention from truth;
- whether weak evidence is forced into verify-grade action;
- whether Stage 1 JSON carries enough traceable facts for Stage 2 prose;
- whether the anti-slop gate catches structural failures without becoming a
  forbidden-word filter;
- whether the fixtures are enough to test no-thesis, marketing-pass-through, and
  weak-evidence behavior.

## Current Status

This repo contains a standalone prototype for review. It does not call an LLM,
Telegram, Snitcher, prod, or Hermes Lab internals.

Implemented:

- source_class/source_delivery split and repost degradation;
- evidence/convergence ordering;
- weak evidence -> verify-grade action only;
- bring admission with `action_changes_decision`;
- deterministic runtime lints L1a-L6 plus action-class and evidence-honesty
  checks;
- eval-only L7 upstream leakage check;
- structural integrity checks for unknown clusters, guard consistency, and
  no-thesis invariants;
- `DETERMINISTIC_PASS`, which means contract checks passed, not that the brief
  has strong editorial judgment;
- fixtures F1/F2/F3.

Known gap:

- The prototype does not implement the future judge layer for J1/J2/J3/J5.
  A green deterministic gate means "well-formed and honestly hedged enough for
  this prototype", not "the brief is editorially good" or "not slop".

Run checks:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -q
python3 -m compileall -q private_editor
```
