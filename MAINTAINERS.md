# Maintainers' guide

Everything needed to run, publish, and hand over this repository. Settings that live outside the files are listed here so that they can be recreated after a transfer (plan-przebudowy-kursu.md, section 2.3, principle 9).

## Roles

| Role | Person | Since |
|---|---|---|
| Content lead | (to be filled) | |
| Repository and CI maintainer | (to be filled) | |
| ESS contact | (to be filled after decision P-01) | |

## Local work

```bash
uv venv && uv pip install -r requirements.txt && uv pip install -e . --no-deps
python scripts/make_synthetic.py      # regenerate synthetic data (deterministic)
pytest -q                             # synthetic data, notebooks, content rules
quarto preview                        # website, working profile
QUARTO_PROFILE=ess quarto render      # website, ESS profile
python scripts/check_content.py --profile ess
```

## Where things live

| What | Where |
|---|---|
| Owner-dependent addresses | `_quarto-dev.yml`, `_quarto-ess.yml` (`course:` block) — and nowhere else |
| Video identifiers, DOIs | `media/videos.yml` |
| Practice questions (public) | `assessment/practice/<module>-l<lesson>.yml` |
| Graded quiz pools (private) | separate private repository `ai-survey-course-assessment` |
| Production scripts of videos | `media/scripts/` (not rendered) |
| Notebook specifications | `notebooks/specs/` (not rendered) |
| Shortcodes | `_extensions/course/course.lua` |

## Settings outside the files (recreate after transfer)

| Setting | Value | Status |
|---|---|---|
| GitHub Pages source | GitHub Actions (`publish.yml`) | to set |
| Repository variable `QUARTO_PROFILE` | `dev` now; `ess` after migration | to set |
| Branch protection on `main` | pull request with one review; `test` must pass | to set |
| Custom domain | ESS subdomain (decision P-02) | pending |
| Zenodo integration | enable on the ESS account only, before v1.0 | pending |
| YouTube channel | ESS channel or a Brand Account (decision P-04) | pending |

## Release procedure

1. All checks green on `main`.
2. Update `CHANGELOG.md` and `version` in `CITATION.cff`.
3. Before v1.0: tags `v0.x`, profile `dev`. From v1.0: profile `ess`, `python scripts/sync_config.py --profile ess`, commit, tag.
4. Zenodo archives the tag and issues a DOI (from v1.0).

## Migration to ESS accounts

Procedure: `plan-przebudowy-kursu.md`, section 2.3. Short form: dry run in a test organisation; freeze; transfer ownership; recreate the settings above; switch the profile; `check_content.py --profile ess`; open one notebook per module in Colab and in Binder from an account without team rights; tag v1.0.

## Not done yet in the skeleton (stage R1)

- ESS visual identity: replace the provisional "japandi" palette in `assets/japandi.scss` (task 0.6).
- Accessibility check is configured in `publish.yml` but has not been run in CI yet.
- Export of practice questions to a certification platform format (`scripts/export_quiz.py`), after decision P-08.
- Analytics without cookies, after the privacy note is agreed with ESS.
