# Contributing

Issues and pull requests are welcome: new effect recipes, fixes to the scripts, better defaults.

- One skill per folder in `skills/<kebab-name>/` with a `SKILL.md` (YAML `name` + `description`).
  The description says what the skill does **and when to use it**; that is what makes an agent pick it.
- Keep `SKILL.md` short. Long material goes in `references/`, runnable code in `scripts/`.
- Scripts take paths as arguments. No absolute paths, no API keys, no personal data.
- Do not commit audio, video or model files. Only add assets you have the right to share, with their licence file.
- New effect recipes must pass `npx hyperframes lint` with 0 errors; describe how you tested them in the PR.
