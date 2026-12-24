# ovos-skill-color-picker

An OpenVoiceOS skill that gives the hex code and the RGB values of a color, and names a color from a hex code or from RGB values.

## Map

| Path | What it holds |
| :--- | :--- |
| `__init__.py` | the skill class, the three intent handlers and the screen page call |
| `locale/<lang>/intents/` | the `.intent` files of the three intents |
| `locale/<lang>/dialog/` | the spoken answers |
| `locale/<lang>/entities/` | sample values for the slots `color`, `hex_code` and `rgb` |
| `locale/<lang>/color.blacklist` | words that must not fill the `color` slot |
| `locale/<lang>/skill.json` | store data of the skill |
| `gui/qt5/` | the Qt 5 QML page `single-color` |
| `pyproject.toml` | dependencies, the `test` extra and the entry point `ovos-skill-color-picker.krisgesling` |
| `version.py` | the version, which the release workflows write |
| `test/unittests/` | handler, resource and loading tests |
| `test/end2end/` | ovoscope tests, golden sentences for each locale, and negative sentences for each locale except kab |
| `docs/` | user documentation |

## Test and lint

`build-tests.yml` and `coverage.yml` install the system packages `swig` and `libfann-dev` before the tests.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test/unittests    # build-tests.yml
.venv/bin/pytest test/end2end/     # ovoscope.yml
ruff check . --exclude _gh_automations    # lint.yml
python3 docs/check_examples.py
```

- `coverage.yml` runs `test/` with coverage of `ovos_skill_color_picker`.
- `skill-check.yml` fails when the `locale/en-US` folder is missing, or when `ovos-spec-lint` reports an error in `locale/`.
- Each workflow except `conventional-label.yml` calls a reusable workflow of `OpenVoiceOS/gh-automations`.
- No workflow runs `docs/check_examples.py`.

## Rules that a test enforces

- The skill has exactly three intents (`test_handlers.py`).
- A handler with no slot value speaks `color_not_found` (`test_handlers.py`).
- In each locale, each slot of an intent file has an `.entity` file of the same name, and no other `.entity` file exists (`test_resources.py`).
- The en-US `color.blacklist` holds "it", "that" and "this" (`test_resources.py`).
- The en-US `color.entity` holds "teal" and "maroon" (`test_skill_loading.py`).
- Each locale ships each en-US intent file (`test_golden_utterances.py`).
- Each locale with intent files has a golden sentence file (`test_golden_utterances.py`).
- On the m2v prototype pipeline, golden sentences must reach their intent and negative sentences must reach no intent of the skill (`test_golden_utterances.py`). `ovoscope_min_routing_rate` in `pyproject.toml` sets the pass rate.
- Each sentence of `GOLDEN_SAMPLE` in `test_m2v_effect.py` must be a row of the en-US golden file.

## Docs

`docs/check_examples.py` compares the tables and lists of the pages with `__init__.py`, `locale/` and `pyproject.toml`. Change the pages in the same commit as the code that they describe.

## Releases

A merge to `dev` publishes an alpha (`release_workflow.yml`). A merge that changes only documentation publishes none. Documentation here is the pages and images in `docs/`, and the `.md` files in the root except `CHANGELOG.md` and `LICENSE.md`. A merged pull request of `allcontributors[bot]` or `pre-commit-ci[bot]` publishes none. Do not edit `version.py`.
