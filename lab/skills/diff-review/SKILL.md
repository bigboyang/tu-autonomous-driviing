---
name: diff-review
description: "AI/session-created code changes should be reviewed against the actual Git diff before commit, with a commit message draft. Use when the user asks for diff review, commit-prep review, pre-commit validation, or to catch unnecessary refactors, excessive fallback/error handling, meaningless comments, and rename-only changes. Ask first if the diff range or judgment criteria are unclear."
---

# AI diff verification and commit message drafting

Use this skill to review code changes created by an AI/session before commit. The evidence is the real Git diff, not a verbal summary.

## Inputs

- Required: target diff or Git range, original task/request.
- Optional: commit message convention, criteria for unnecessary refactors or excessive fallbacks, project rules.
- If missing, ask about:
  - whether the target is staged changes, the last commit, a specific ref/range, or the full working tree
  - how to judge "unnecessary refactor" and "excessive fallback/error handling"
  - whether to draft only a commit message or also create a commit after human approval

## Workflow

1. Get the checkpoint from Git (`git diff`, `git diff --staged`, `git show`, or an explicit range). If the range is ambiguous, ask first.
2. For each change, evaluate what changed, why it changed, and whether it matters for the original task.
3. Check all four traps with evidence:
   - unnecessary refactor unrelated to the task
   - excessive fallback/error handling beyond the needed behavior
   - meaningless comments that restate code
   - rename-only changes without behavior value
4. Draft a commit message that covers what changed, why it changed, and how it was verified.
5. Keep final decisions for the human: refactor justification, whether to accept the diff, and whether to commit.

## Explicit Command Use

When the user invokes this like a command, follow [COMMAND.md](COMMAND.md).

## Source Rulebook

The original design memo is preserved in [RULEBOOK.md](RULEBOOK.md). Read it if the user asks about the rationale or if the concise workflow above is not enough.

## Output Contract

- Diff evaluation table: file | change summary | why | meaning relative to task
- Four-trap check: each item marked applicable/not applicable with diff evidence
- Commit message draft: what / why / verification
- Human judgment items: decisions not made by Codex

## Guardrails

- Do not approve changes without reading the actual diff.
- Do not invent facts, external examples, or unverified metrics not present in the request or diff.
- Do not skip the four-trap check.
- Do not decide final refactor legitimacy, final commit acceptance, or commit execution without human approval.

