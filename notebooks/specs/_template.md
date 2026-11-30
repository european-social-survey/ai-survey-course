> Specification of the course notebook template (production task 0.5). Not part of the course website.

# Notebook template

Every lab notebook (student and solution version) has the following cells, in this order.

| # | Cell | Type | Tag | Content |
|---|---|---|---|---|
| 1 | Title | Markdown | | Lab number and title, research problem in two sentences, estimated time, runtime (CPU/GPU), environments (Colab, Binder, local) |
| 2 | Course configuration | Code | `course-config` | Written by `scripts/sync_config.py`; never edited by hand. `COURSE_OWNER`, `COURSE_REPO`, `COURSE_RELEASE`, `DATA_SOURCE` |
| 3 | Setup | Code | `setup` | Environment detection and storage paths (Reading R1.1, Section 2); installs `course_tools` from `COURSE_RELEASE` in Colab |
| 4 | Versions | Code | `versions` | Python and library versions, to compare with the Library Versions annex |
| 5 | Data | Code | `data` | `DATA_SOURCE == "ess"`: reads the participant's own file from `RAW` (file name from the Data Annex). `DATA_SOURCE == "synthetic"`: reads `data/synthetic/ess_synthetic.csv` and prints the warning below |
| 6… | Tasks | Markdown + Code | `task-N` | One Markdown cell with the task, then code; gaps marked `___` in the student version |
| last | Completion check | Markdown + Code | `completion` | Assertions from the lab specification; reminder to run *Restart and run all* |

Warning printed in synthetic mode (verbatim):

> You are running this notebook on synthetic data. The file has the structure of ESS data but random content. The code runs; the results have no substantive meaning.

Rules:

- No full address of the repository, website or videos outside cell 2.
- No ESS round number outside the Data Annex: the data cell reads the file name from a constant set once.
- Module 3 notebooks: a `PATH = "C"` constant in cell 2 or 3 selects Path A, B or C; Path C runs without network access to any AI service. Notebook-level metadata tag `requires-gpu` or `requires-account` only for notebooks that cannot run on Path C (none planned).
- Student version: no outputs. Solution version (`notebooks/solutions/`): outputs saved only when computed on synthetic data or when they contain aggregated results only.
