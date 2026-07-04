# lab

팀 공용 에이전트 자산을 두는 기준 디렉터리다.

## 구조
- `commands/`: Claude Code와 Codex가 함께 참조하는 커맨드 원본
- `skills/`: Codex 기준 공용 스킬 원본

## 링크 원칙
- `.claude/commands` -> `../lab/commands`
- `.claude/skills` -> `../lab/skills`
- `.codex/commands` -> `../lab/commands`
- `.codex/skills` -> `../lab/skills`

직접 `.claude/commands`나 `.codex/*` 아래 파일을 수정하지 말고, 항상 `lab/` 아래 원본을 수정한다.

## 새 스킬 추가
- `lab/skills/<skill_name>/SKILL.md`를 만든다.
- 스킬이 참조하는 스크립트나 템플릿이 있으면 같은 디렉터리 아래에 함께 둔다.
- 새 스킬을 만들 때는 `lab/skills/`만 수정하면 된다. `.claude/skills`, `.codex/skills`는 심링크라 추가 작업이 필요 없다.
