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

## Layout

- `README.md` is the profile page. Generators rewrite the image links and the
  parts between `<!-- NAME:START -->` and `<!-- NAME:END -->`.
- `generators/` holds one folder per part of the page (`brew`, `garden`,
  `library`, `maker`, `social`, `toolbox`, `workflow`), with its state next to
  its code. Shared code sits at the top: `nord.py` (colours, SVG helpers),
  `grimoire.py` (fonts), `curios.py` (what stands beside the books on the shelf)
  and `playground.py` (entry point of the workflow).
- `assets/` holds what the generators draw, in folders with the same names. Do
  not edit these by hand and do not add files that no generator writes.
- `docs/` is the live page on GitHub Pages. `brew/brew.py` writes its data.
- `tests/` checks the generators and that the committed assets are current.

## Checks

- Install with `pip install -r generators/requirements.txt` on Python 3.12.
- Run `python -m unittest discover -s tests -t .` before pushing. The `tests`
  workflow runs the same on every pull request.
- After changing a generator, run it (`python generators/<part>/<part>.py`) and
  commit the assets it rewrites together with the change.
