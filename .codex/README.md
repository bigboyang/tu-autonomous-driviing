# .codex

Codex team-shared assets for this repository.

## Files
- `commands/` -> symlink to `../lab/commands`
- `skills/` -> symlink to `../lab/skills`
- `config.toml` -> repository-default Codex settings for this project
- `config.local.toml` -> optional machine-local overrides, ignored by git

## Important
Codex CLI does not auto-load this file. It reads config from its own `CODEX_HOME`:
- Standard install: `~/.codex/config.toml`
- Snap install: `~/snap/codex/current/config.toml` (the snap sandbox cannot read
  `~/.codex`, so hidden-home paths like `~/.codex/skills` are unavailable at runtime)

This repository file exists so the team can version a shared baseline in the repo.
When you want to mirror these values into your personal Codex config, copy only the
settings you need into your `CODEX_HOME` `config.toml` (see the paths above).

## Team rule
Edit shared defaults in `.codex/config.toml`.
Do not commit secrets, tokens, home-directory paths, or machine-specific overrides.
