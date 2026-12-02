# Runbook: job `rag_refresh`

Deployed by the bundle `update_repos_rag` in development mode: a person's deployment of the bundle, which other people's runs and a production schedule should not depend on.

## What it runs

| Task | Runs | After | Reads | Writes |
|---|---|---|---|---|
| `refresh_docs` | pipeline | - | - | - |
| `build_index` | `src/rag/build_index` (notebook) | `refresh_docs` | - | - |
| `load_questions` | `src/rag/load_questions` (notebook) | - | - | - |
| `evaluate` | `src/rag/evaluate` (notebook) | `build_index`, `load_questions` | - | - |

## How it starts

- started by hand or through the API: no schedule, trigger or DAG found

## Data

Reads:
- none found

Writes:
- none found

## Safeguards

- retries: none on `build_index`, `evaluate`, `load_questions`, `refresh_docs`
- timeout: none on `build_index`, `evaluate`, `load_questions`, `refresh_docs`
- health rules: none
- recent runs: 1, of which 1 failed (window of the inventory)

## If it fails

Nothing found in the inventory that reads what it writes.

Who is told: no mail on failure.

To rerun after a failure: repair the run (only the failed tasks and those after them run again), once the cause is fixed.
