# ovos-tts-plugin-azure

An OpenVoiceOS text-to-speech plugin that calls the speech service of Microsoft Azure.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_tts_plugin_azure/__init__.py` | the plugin `AzureTTSPlugin` and its validator |
| `ovos_tts_plugin_azure/version.py` | the version block |
| `pyproject.toml` | package metadata, dependencies and the `opm.tts` entry point |
| `docs/` | user pages, and `check_examples.py` |
| `.github/workflows/` | CI and release workflows |

## Checks

The repository has no unit tests: `build-tests.yml` sets `test_path: ''`.

| Check | Command or action | Workflow |
| :--- | :--- | :--- |
| Build and install | `uv build`, then install of the wheel | `build-tests.yml` |
| Lint | `ruff check . --exclude _gh_automations` | `lint.yml` |
| Plugin detection | build, install and OPM entry point check | `opm-check.yml` |
| Licenses of dependencies | shared license check | `license_check.yml` |
| Known vulnerabilities | `pip-audit` | `pip_audit.yml` |
| Required files | `version.py`, README, license, `pyproject.toml` | `repo-health.yml` |

The workflows in this table call the reusable workflows of `OpenVoiceOS/gh-automations`.

No workflow runs the documentation check. Run it after a change to the code or the pages:

```bash
python3 docs/check_examples.py
```

## Rules

- The release workflows write `version.py`. Do not edit it. Keep the `START_VERSION_BLOCK` and `END_VERSION_BLOCK` lines.
- `release_workflow.yml` publishes a prerelease to PyPI when a pull request merges into `dev`. A merge publishes nothing when each changed file is documentation. Documentation is a Markdown page or an image in `docs/`, or a Markdown page in the root other than the changelog. A merge of a pull request from `allcontributors[bot]` or `pre-commit-ci[bot]` publishes nothing.
- A push to `master` or `main` starts the stable release (`publish_stable.yml`).
- The entry point name `ovos-tts-plugin-azure` is the value that users put in `tts.module`. Do not change it.
- `license_check.yml` excludes the package itself by the name with underscores.
