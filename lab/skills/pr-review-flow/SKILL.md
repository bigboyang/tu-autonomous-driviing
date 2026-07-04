---
name: pr-review-flow
description: "Pull request quality-gate workflow for moving local changes into PR creation, review comment handling, conflict resolution, and revalidation. Use when the user asks to prepare a PR, review PR diffs/checks, address review comments, resolve PR conflicts, or update PR descriptions. Ask first if PR tooling, validation commands, push authority, or merge authority is unclear."
---

# PR quality gate flow

Use this skill to connect local changes to a pull request workflow: pre-PR checks, PR description, review comment handling, conflict resolution, and revalidation.

## Inputs

- Required: target branch/commit/change for the PR, original change intent.
- Optional: PR tool such as `gh`, validation commands, branch naming rules, PR template, related issue, review comments.
- If missing, ask about:
  - whether to use `gh` CLI or web UI
  - validation/test commands
  - whether Codex should create/push the PR or only draft instructions
  - merge authority and human approval boundaries

## Workflow

1. Pre-PR checklist: branch name, diff review, test result, related issue, remaining risk. If diff/commit review is needed, use `$diff-review`.
2. Draft PR description with change intent, verification result, and risks.
3. Handle review comments by translating each comment into intent, scope, and validation criteria before applying it. Leave final accept/reject judgment to the human.
4. Resolve conflicts by preserving both sides' intent. If the intents cannot both be preserved, ask the user for direction.
5. Revalidate after changes: inspect review-response diff, rerun tests/checks, and update the PR description when needed.

## Explicit Command Use

When the user invokes this like a command, follow [COMMAND.md](COMMAND.md).

## Source Rulebook

The original design memo is preserved in [RULEBOOK.md](RULEBOOK.md). Read it if the user asks about the rationale or if the concise workflow above is not enough.

## Output Contract

- Pre-PR checklist: branch name | diff checked | tests | related issue | remaining risk
- PR description: change intent | verification result | risk
- Review comment response bundle: comment | intent/scope/validation | applied diff
- Revalidation result: diff checked | tests rerun | PR description updated
- Human judgment items: merge, comment accept/reject, final conflict direction

## Guardrails

- Do not omit change intent, verification, or risk from the PR description.
- Do not apply review comments without first identifying intent, scope, and validation criteria.
- Do not resolve conflicts by blindly choosing one side.
- Do not finish comment handling or conflict resolution without revalidation.
- Do not decide merge, final comment acceptance/rejection, or final conflict direction without human approval.

