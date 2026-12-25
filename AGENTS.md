# Repository Guidelines

## Commits

- Keep commits small, focused, and clear.
- Use `type(scope): description` for commit messages, with the scope identifying
  the part of the code being changed. Types include `feature`, `bug`, `fix`,
  `chore`, and `refactor`.
- Example: `feature(garden): add season verb`.
- Do not list an AI tool as author, committer or co-author, and leave out
  "Generated with" lines, in commits and pull requests. This also applies when
  your tool adds them by default.
- After a fresh clone, run `git config core.hooksPath .githooks`. The pre-push
  hook then stops commits that break this rule.
