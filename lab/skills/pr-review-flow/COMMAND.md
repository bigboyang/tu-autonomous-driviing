# pr-review-flow command behavior

Apply the `pr-review-flow` skill to the target branch, local change, PR, or review comment supplied by the user.

## Required Sequence

1. Run the pre-PR checklist:
   - branch name
   - diff checked
   - tests/checks result
   - related issue
   - remaining risk
2. Draft or update the PR description:
   - change intent
   - verification result
   - risk
3. For each review comment:
   - identify intent
   - define scope
   - define validation criteria
   - apply only after the above is clear
4. For conflicts:
   - preserve both sides' intent where possible
   - ask if the intents conflict
5. Revalidate:
   - inspect diff
   - rerun relevant tests/checks
   - update PR description
6. Ask whether to merge or wait for more review; do not merge automatically.

