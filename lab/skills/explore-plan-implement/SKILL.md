---
name: explore-plan-implement
description: "Code-change workflow that separates Explore, Plan, Implement, and Commit instead of editing immediately. Use when the user wants a cautious implementation flow with a change contract, touched/not-touched files, validation, rollback criteria, small diffs, and human approval for commit/push. Ask first if validation, rollback, or commit authority is unclear."
---

# Explore -> Plan -> Implement -> Commit workflow

Use this skill for code changes that should be explored and planned before editing. Even small changes get a change contract and validation criteria first.

## Inputs

- Required: target change, target codebase.
- Optional: validation/test commands, rollback method, commit convention, project rules.
- If missing, ask about:
  - how to validate the change
  - how to roll back on failure
  - whether Codex should draft a commit message only or create a commit after human approval
  - whether push is included or always a separate decision

## Workflow

Proceed in order. Present each phase output before moving on.

1. Explore: do not edit yet. Find relevant files, understand current behavior, assess risk, and narrow candidate files.
2. Plan: create a change contract listing files to change, files not to change, validation method, and rollback method. If validation or rollback is unknown, ask.
3. Implement: edit only within the plan. If a different file must be touched, stop and tell the user. Work in small diffs and ground discussion in the actual diff.
4. Commit: do not commit without human approval. Keep push as a separate human decision. Use `$diff-review` for pre-commit diff review when useful.

## Explicit Command Use

When the user invokes this like a command, follow [COMMAND.md](COMMAND.md).

## Source Rulebook

The original design memo is preserved in [RULEBOOK.md](RULEBOOK.md). Read it if the user asks about the rationale or if the concise workflow above is not enough.

## Output Contract

- Explore report: relevant files | current behavior | risk | candidate scope
- Plan table: files to change | files not to change | validation | rollback
- Implement output: small step-by-step diffs
- Commit output: commit message draft with human approval pending, plus push as a separate item
- Human judgment items: commit approval and push decision

## Guardrails

- Do not edit before the Explore and Plan phases are complete.
- Stop if implementation needs files outside the plan.
- Do not bundle multiple implementation steps into one large unexplained change.
- Do not invent facts, external examples, or unverified metrics not present in the request or repository.
- Do not commit or push without explicit human approval.

