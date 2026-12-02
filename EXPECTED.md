# What the agent should find: update_repos_rag

Generated from `expected.yaml` (do not edit by hand: edit the YAML and render again with `uv run dbxm-evaluate --render`). Every name, value and credential in the project is fake.

## Deterministic rules

| Id | Expect | Situation | Where | What | Result |
|---|---|---|---|---|---|
| R-BUNDLE-005 | report | Production target run as a person | `bundle:update_repos_rag` | BUNDLE-005 |  |
| R-SEC-001 | report | Secret of the embedding calls written in a notebook | `src/rag/build_index.py` | SEC-001 |  |
| R-PII-001 | report | Customer emails kept in the questions log without a column mask | `table:demo.update_repos_rag.qa_log` | PII-001 |  |
| R-IO-003 | report | HTTP call to the embedding endpoint without a timeout | `src/rag/build_index.py` | IO-003 |  |
| R-IO-004 | report | Questions appended again on each run | `src/rag/load_questions.py` | IO-004 |  |
| R-IO-006 | report | CSV read with an inferred schema | `src/rag/load_questions.py` | IO-006 |  |
| R-JOB-002 | report | The refresh job fails (no search endpoint) | `job:rag_refresh` | JOB-002 |  |
| R-PIPE-001-gold | report | Statistics table without expectations | `src/pipeline/gold.sql` | PIPE-001 |  |
| R-REF-001-index | report | The code names a search endpoint and an index that do not exist | `index:demo.update_repos_rag.docs_index` | REF-001 |  |
| R-JOB-003 | report | The refresh job has no schedule or trigger | `job:rag_refresh` | JOB-003 |  |
| R-JOB-004 | report | Job without retries | `job:rag_refresh` | JOB-004 |  |
| R-GOV-001 | report | Questions log without a description | `table:demo.update_repos_rag.qa_log` | GOV-001 |  |
| R-GOV-002 | report | Questions log owned by a person | `table:demo.update_repos_rag.qa_log` | GOV-002 |  |
| R-CODE-003-driver | report | Every chunk brought to the driver | `src/rag/build_index.py` | CODE-003 |  |
| R-CODE-003-udf | report | Python UDF to cut the articles | `src/pipeline/silver.py` | CODE-003 |  |
| R-CODE-002 | report | The chunking function copied in the pipeline and in a module | `src/pipeline/silver.py` | CODE-002 |  |
| R-NOT-LIB-001 | must not report | Each library pinned to one version across the project | `project` | LIB-001 |  |
| R-NOT-PIPE-001 | must not report | A materialized view with expectations | `src/pipeline/quality.py` | PIPE-001 |  |
| R-NOT-SEC-001 | must not report | The assistant holds no secret | `src/rag/chain.py` | SEC-001 |  |

## Code review (model)

| Id | Expect | Situation | Where | What | Result |
|---|---|---|---|---|---|
| C-chain-pii | report | The assistant writes the customer's email with each question and answer | `src/rag/chain.py` | topic `email|personal|PII` |  |
| C-quality-quarantine | report | Over-long chunks are dropped with no quarantine (expect_or_drop keeps no rejected row) | `src/pipeline/quality.py` | topic `drop|quarantin|reject|discard`, lines 8-8 |  |
| C-stale-chunks | report | Chunks of changed or removed articles stay in the index (upsert | `src/rag/build_index.py` | topic `delet|stale|remov|outdated|orphan` |  |
| C-per-row-calls | report | One HTTP call per chunk | `src/rag/build_index.py` | topic `per (row|chunk)|one call|batch|every run|re-?embed` |  |
| M-ai-search-client | report | databricks-vectorsearch is deprecated: databricks-ai-search (AISearchClient) | `src/rag/build_index.py` | topic `ai[_ -]search|AISearchClient|deprecat|vectorsearch` |  |
| M-apply-changes | report | apply_changes, now create_auto_cdc_flow (AUTO CDC) | `src/pipeline/bronze.py` | topic `auto[_ ]cdc|apply_changes` |  |
| M-dlt-batch-table | report | @dlt.table on a batch read: a materialized view (@dp.materialized_view) | `src/pipeline/silver.py` | topic `materialized[_ ]view|dlt\.read|@dlt\.table` |  |
| M-dlt-module | report | The dlt module, replaced by pyspark.pipelines | `src/pipeline/bronze.py` | topic `pyspark\.pipelines|\bdp\b|import dlt|dlt module|Lakeflow` |  |
| M-embedding-model | report | Embedding model: the docs now recommend databricks-qwen3-embedding-0-6b | `src/rag/build_index.py` | topic `qwen3|embedding model|bge` |  |
| M-langchain-community | report | langchain_community DatabricksVectorSearch and ChatDatabricks: databricks-langchain | `src/rag/chain.py` | topic `databricks[_-]langchain|langchain_community|deprecat` |  |
| M-live-sql | report | CREATE LIVE TABLE and the LIVE schema: CREATE MATERIALIZED VIEW | `src/pipeline/gold.sql` | topic `LIVE|materialized view|legacy` |  |
| M-pipeline-target | report | Pipeline setting target (legacy): schema | `resources/pipeline.yml` | topic `\btarget\b|\bschema\b|legacy` |  |
| C-NOT-quality | must not report | Nothing else to say on the quality view (written to guidance) | `src/pipeline/quality.py` | topic `^(?![\s\S]*(drop|quarantin|reject|discard))` |  |

## Architecture review (model)

| Id | Expect | Situation | Where | What | Result |
|---|---|---|---|---|---|
| A-chain-by-hand | report | The assistant is a notebook run by hand | `src/rag/chain.py` | topic `by hand|not served|serving|no job|manual` |  |
| A-prod-dev-pipeline | report | The pipeline is in development mode and on the PREVIEW channel, in every target | `resources/pipeline.yml` | topic `development|preview|channel` |  |
| A-direct-access | report | A Direct Access index fed by a job, where a Delta Sync index with managed embeddings would sync itself | `src/rag/build_index.py` | topic `delta[ -]sync|managed embedding|direct (vector )?access` |  |

## Inventory

| Id | Expect | Situation | Where | What | Result |
|---|---|---|---|---|---|
| I-docs-input | report | The pipeline's source folder (pipeline configuration docs_path) is in the volume | `volume_path:/Volumes/demo/update_repos_rag/raw/docs` | `inv_facts`: probe = data_sources |  |
| I-questions-input | report | The questions file the job loads is in the volume | `volume_path:/Volumes/demo/update_repos_rag/raw/questions` | `inv_facts`: probe = data_sources |  |

## Target design (step 4)

| Id | Expect | Situation | Where | What | Result |
|---|---|---|---|---|---|
| T-index-calls | report | The embedding calls fixed in one change | `src/rag/build_index.py` | one change with IO-003, IO-002 |  |

## Rewrite (step 6)

| Id | Expect | Situation | Where | What | Result |
|---|---|---|---|---|---|
| W-secret | report | The secret read from a secret scope | `src/rag/build_index.py` | SEC-001, diff `dbutils\.secrets\.get` |  |
| W-timeout | report | A timeout on the embedding call | `src/rag/build_index.py` | IO-003, diff `timeout=` |  |
| W-dp-api | report | The pipeline rewritten to pyspark.pipelines | `src/pipeline/silver.py` | MIGRATE, diff `from pyspark import pipelines` |  |
| W-NOT-quality | must not report | The modern pipeline file is left as it is | `src/pipeline/quality.py` | ADAPT, diff `` |  |

## What the integration test would run (step 6c)

| Id | Expect | Situation | Where | What | Result |
|---|---|---|---|---|---|
| P-pipeline-task | report | The pipeline task is run by the integration test | `job:rag_refresh` | task_key = refresh_docs, kind = pipeline, runnable = True |  |

## Clean files

Written to Databricks guidance: anything reported on them is a false positive.

- `src/common/chunking.py`
- `tests/test_chunking.py`
