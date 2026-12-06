# Learning improvements implementation plan

> Execute inline, in order, without intermediate approval (user instruction).

**Goal:** Make the lab measure demonstrated behavior, guide independent practice, and carry one project through the course.
**Architecture:** Keep existing URLs and three required activities per lesson. Extend authored grading cases, attach honest assessment evidence to saved drafts, add a first-ten-module learning sequence, synchronize project records using the existing account database, and derive coding review from activity contracts.
**Tech stack:** Vanilla browser JavaScript, Python/SQLite, shared Sites/Vercel worker and SQL migrations.
**Spec:** The five prioritized improvements in the audit, accepted by the user on 2026-12-06.

## Constraints and decisions
- Preserve existing uncommitted edits, accounts, progress, certificates, and lesson links.
- No deployment, remote database migration, or committing unrelated work.
- Browser checks are browser-assessed evidence; never call them secure server verification. Do not execute learner Python in the account server.
- Existing saved passes remain legacy evidence until rechecked; editing a saved draft clears its current pass.
- Use the existing visual system for learning UI; no unrelated visual redesign.

## Review focus
- Alternative inputs that include empty collections, zero, boundaries, and duplicates.
- A saved passed draft changes: completion must clear, while saving identical code must preserve it.
- Existing databases and clients remain compatible with additive migration and evidence fields.
- Project account writes cannot overwrite a peer's records or silently discard local drafts.
- Repeated successful checks and hint use must not falsely award XP or independent mastery.

## Tasks
1. Grading: add failing coverage/anti-hardcoding tests; author cases and contract checks for all 102 required Python activities; verify computed reference answers against every added case, and reject sample-only answers. Keep six local activities explicitly self-reported.
2. Evidence: add regression tests for changed drafts and evidence validation on Python and hosted APIs; add migration and browser assessment details; label sample/test/local/legacy results distinctly and distinguish hints. Validate backward compatibility.
3. Learning pilot: add first-ten-module recall/predict/modify/build/transfer prompts, fix Day 1 prerequisite mismatch, expose modules and the primary next action while preserving day URLs. Verify content and browser navigation.
4. Project: add early inventory checkpoints, connect the existing validator milestones, sync per-account project records with local draft recovery; test account isolation and round trips across Python and hosted APIs.
5. Review and feedback: derive coding review prompts for core activities, correct one-time XP notifications and migration docs; run all tests and browser checks, then review the whole change.

## Progress
- Baseline: 12 Python tests, 15 Node tests, Chrome flow including Pyodide passed during audit.
- Ruling: use a new branch in the existing checkout to preserve the extensive uncommitted working state. A clean worktree would omit the actual app being improved.
