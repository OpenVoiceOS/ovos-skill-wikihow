# AGENTS.md

`ovos-skill-wikihow` is an OpenVoiceOS skill that reads wikiHow guides aloud. The package also holds a question solver and a persona.

## Map

| Path | Content |
| --- | --- |
| `__init__.py` | `WikiHowSkill`, `WikiHowSolver`, `WIKIHOW_PERSONA` |
| `locale/<lang>/` | `wikihow.intent` (intent), `howto.intent` (common query matcher, not a registered intent), `.voc`, `.dialog`, `.blacklist`, `.required` files, `skill.json` |
| `test/unittests/` | unit tests with a stubbed wikiHow search |
| `test/end2end/` | routing tests with golden and negative utterances |
| `docs/` | user pages, and `check_examples.py` that compares them with the source |
| `pyproject.toml` | dependencies and entry points |
| `version.py` | set by the release workflows: do not edit it |

## Commands

The system packages `swig` and `libfann-dev` are necessary. Install into the `.venv` of the clone, and install again after a code change:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow ".[test]"
.venv/bin/pytest test/unittests      # .github/workflows/build-tests.yml, coverage.yml
.venv/bin/pytest test/end2end/       # .github/workflows/ovoscope.yml
ruff check .                         # .github/workflows/lint.yml
python3 docs/check_examples.py       # docs against the source
```

## Rules that tests and workflows enforce

- Each form of `locale/en-US/wikihow.intent` holds "wiki".
- Each line of `locale/en-US/howto.intent` holds `{query}`.
- `locale/en-US/query.blacklist` excludes the pronouns that `test/unittests/test_locale.py` lists.
- Each locale with `wikihow.intent` has `wikihow.required`, with plain words only. Each template form and each golden row of the intent holds one of them. `test/unittests/test_required_keywords.py` lists the exceptions.
- A golden row must not hold all the fixed words of a template line in order (`test_rows_not_template_copies.py`).
- `misc_blacklist.voc` and `weather.voc` must not block the ordinary questions of `test_blacklist_veto.py`.
- Each locale with an intent file has a golden file, and has each `.intent` file of en-US (`test/end2end/test_golden_utterances.py`).
- A negative row must not reach an intent of the skill.
- `locale/en-US` must exist (`.github/workflows/skill-check.yml`).
