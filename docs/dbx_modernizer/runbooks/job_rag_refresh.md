# Runbook: job `rag_refresh`

The `rag_refresh` job, deployed by the `update_repos_rag` bundle in development mode, refreshes data for Retrieval Augmented Generation (RAG) applications. Failure of this job leaves the `demo.update_repos_rag.qa_log` stale, and as no downstream processes read this data, it does not directly impact other systems. To rerun the job after a failure, repair the run, which will re-execute the failed tasks (`build_index`, `load_questions`, `evaluate`, or `refresh_docs`) and any tasks that depend on them, after the underlying issue has been addressed.

Deployed by the bundle `update_repos_rag` in development mode: a person's deployment of the bundle, which other people's runs and a production schedule should not depend on.

## What it runs

| Task | Runs | After | Reads | Writes |
|---|---|---|---|---|
| `refresh_docs` | pipeline | - | - | - |
| `build_index` | `src/rag/build_index` (notebook) | `refresh_docs` | `demo.update_repos_rag.indexable_chunks` | - |
| `load_questions` | `src/rag/load_questions` (notebook) | - | volume folder `/Volumes/demo/update_repos_rag/raw/questions` | `demo.update_repos_rag.qa_log` |
| `evaluate` | `src/rag/evaluate` (notebook) | `build_index`, `load_questions` | `demo.update_repos_rag.qa_log` | - |

## How it starts

- started by hand or through the API: no schedule, trigger or DAG found

## Data

Reads:
- volume folder `/Volumes/demo/update_repos_rag/raw/questions`
- `demo.update_repos_rag.indexable_chunks`
- `demo.update_repos_rag.qa_log`

Writes:
- `demo.update_repos_rag.qa_log`

## Safeguards

- retries: none on `build_index`, `evaluate`, `load_questions`, `refresh_docs`
- timeout: none on `build_index`, `evaluate`, `load_questions`, `refresh_docs`
- health rules: none
- recent runs: 1, of which 1 failed (window of the inventory)

## If it fails

Left stale: `demo.update_repos_rag.qa_log`.

Nothing found in the inventory that reads what it writes.

Who is told: no mail on failure.

To rerun after a failure: repair the run (only the failed tasks and those after them run again), once the cause is fixed.
