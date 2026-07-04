# explore-plan-implement command behavior

Apply the `explore-plan-implement` skill to the user's requested code change.

## Required Sequence

1. Explore without editing:
   - find relevant files
   - understand current behavior
   - assess risk
   - narrow candidate scope
2. Plan before editing:
   - files to change
   - files not to change
   - validation/test method
   - rollback method
3. Implement only as planned:
   - stop if another file must be touched
   - make small diffs
   - prefer actual diff evidence over narrative
4. Commit remains human-approved:
   - do not commit automatically
   - keep push separate
   - ask whether to proceed to `$diff-review`; do not continue automatically

