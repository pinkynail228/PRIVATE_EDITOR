# PRIVATE_EDITOR

Isolated review packet for Hermes Private Editor v0.

This repository is intentionally separate from Hermes Lab production code. It is
for design review, tests, and external critique of the private editorial layer
only.

## What This Is

- `PRIVATE_EDITOR_V0.md`: implementation contract for a private owner-facing
  editor over sanitized Snitcher signal cards.
- The contract defines structured triage, evidence handling, anti-slop checks,
  fixtures, and a bounded worker packet.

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

This repo currently contains the spec/contract only. Runtime implementation and
unit tests are the next packet.
