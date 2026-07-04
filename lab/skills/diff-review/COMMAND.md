# diff-review command behavior

Apply the `diff-review` skill to a Git diff range supplied by the user.

## Range Handling

- No range: inspect `git diff`; if needed, also inspect `git diff --staged`.
- `--staged`: inspect `git diff --staged`.
- Commit/ref/range: use `git show <ref>` or `git diff <range>` as appropriate.
- Ambiguous range: ask before reviewing.

## Required Review

1. Secure the checkpoint from Git.
2. Evaluate each change:
   - what changed
   - why it changed
   - whether it meaningfully serves the original task
3. Check the four traps with diff evidence:
   - unnecessary refactor
   - excessive fallback/error handling
   - meaningless comments
   - rename-only changes
4. Draft a commit message with what / why / verification.
5. Ask whether to proceed to `$pr-review-flow`; do not continue automatically.

