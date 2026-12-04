---
name: scirel-integration
description: Merge-line method for bringing an extraction package into SciRel — validate the package, judge each manifest verdict, file decided tickets, answer every open review comment, and prepare admitted changes for distribution.
---

# SciRel merge line

The merge line receives the editable candidate from extraction, reviews the implementation and tests, and decides which changes enter SciRel. Keep the received archive intact. Review and edit an identified working copy so a change can be compared with the producer's result. Read [the shared operating contract](../../references/scirel-development-core.md) and [the supply pipeline](../../../../docs/maintainer/supply-pipeline.md) sections 5–7.

## Receive and replay

- **Independent candidate.** Follow the run instructions inside the received package. In a fresh environment, use its editable implementation, declared dependencies, data and tests to reproduce each capability with the source project removed. Map each result to its implementation and test. If anything needed for replay is missing, return the exact gap.
- **Bind a replayed candidate.** Choose a frozen SciRel commit and compare each relation using the verdicts below. Carry the selected implementation, tests, runtime data, terms and evidence into the working copy. After an edit, rerun the affected tests and derive the SciRel contract from the resulting API. Record the original candidate and source-to-destination mapping in private evidence. Generate the patch with `git format-patch` and record the frozen commit, verdicts and comparison results in the package layout defined in section 5 of the supply pipeline. During an intake freeze, keep the results as a method trial.
- **Frozen package (`patch/`, frozen commit in `PACKAGE.md`).** Run `python3 scripts/dev.py run --exclusive python -B scripts/validate_extraction_package.py <package> --repo .` in the receiving clone. Apply the scientific review and merge checks below to the tested candidate.

## Judge each verdict

Independently establish the basis for each retained scientific claim, including candidates received as code alone. Trace the relevant equation, manual section or dataset to the implemented calculation and its assumptions. In the public contract, tell the reader why the relation holds, when to use it, and how its inputs and outputs connect to other operators. Record unresolved claims and the evidence needed to settle them.

Walk `manifest.md` row by row. Each verdict is one of four values and each has
one required action:

| Verdict | Action |
| --- | --- |
| Already present | Bind to the existing asset; add a new method only if the row carries independent evidence for it |
| New method of an existing family | Add the method to that family; the family keeps one entry and one selector convention |
| Genuinely new | New asset with its own contract, direct tests and boundary matrix |
| Not accepted | Record the reason; the capability does not enter the library |

A **physics correction** is a B-level change: two independent reviewers must
agree on the evidence. Graded review is the maintainer's authority
(see #165), so a complete evidence chain is enough to proceed — do not wait for a
separate human sign-off, and do not widen a tolerance to make a row pass. When
the evidence cannot settle the question, file a ticket (below) and apply the safe
default of `RULES.md` §6, in order: ① change no number, narrow the declared range and
warn outside it (`ApplicabilityWarning`); ② if the range cannot be stated, record
UNKNOWN in the contract's `known_limitations` and keep the current behaviour; ③ if an
out-of-range input yields a wrong result that cannot be warned about, reject it. Never
widen a tolerance or silently keep an out-of-range claim while waiting for a new model.

## Tickets

Move the package's `tickets/` into this repository as `tickets/<kind>/<id>.md`
(M3), preserving frontmatter. The repository is public: a ticket must not name
the source project, a private path or unpublished material; point at the
package's `private/` instead. Status lives only in frontmatter, and only the
owner of a field writes it — the review platform writes `decisions`,
`resolution` and the `decided` transition; agents write everything else.

Before starting any work, list tickets whose status is `decided` and handle them
first. A ticket must be readable on its own page: an expert decides from that
file without opening anything else.

## Answer every open review comment before merging

A review comment is part of the evidence chain, so an unanswered comment means
the review did not happen. Before merging, list every comment on the pull
request — `gh pr view <n> --comments` and
`gh api repos/{owner}/{repo}/pulls/<n>/comments` — and require a written response
for each of these:

- every Codex finding while `has_unresolved_findings` is true;
- every human or agent review marked as a required change.

A response is either "changed in `<sha>`" or "not changing, because …". A
reasoned refusal may merge, but it needs a tracking issue. The merge record (the
final "reviewed and merged" comment) lists the disposition of every such comment.
Skipping this step is not a shortcut; it is the failure mode where a merged
branch keeps contradicting its own contract.

## Assemble and verify

- Rebase the patch onto the latest `main`. Mechanical conflicts (a path or a name
  that already moved) are the merge line's job.
- Run the validator and the complete check with `scripts/dev.py check`; add the
  hidden tests when the case maps to one. Release evidence is that run, and it
  must carry the `EXCLUSIVE` line.
- Preserve ports, units, axes, state ownership, order, convergence, exceptions,
  native/build/ABI and dependency closure. Keep task-specific glue explicit and
  testable; do not hide a reusable scientific relation in glue and do not replace
  a declared failure with a warning.
- When several candidates merge together, open a separate integration worktree
  and re-verify the combination there; do not merge on the strength of
  per-branch runs alone.
- Reuse evidence by exact identity and rerun the affected reverse dependencies
  after a change.

Close with a merge record that names the accepted assets, the retained glue, the
affected tests, the failed and `NOT_RUN` rows, and the disposition of every review
comment. A diff without that record is still a candidate.

## What this skill cannot do

It cannot grant human approval, rights or release; it cannot decide a C-level
question; and it cannot accept a capability the maintainer froze. A freeze is a
scope decision, not a merge-line judgement.
