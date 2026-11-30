# update_repos_rag

A small synthetic help center on Databricks, the second example of the
[dbx_modernizer](https://github.com/O-Faraday/databricks-uptodate-agent) agent: a Lakeflow pipeline still
written for Delta Live Tables, and a retrieval (RAG) flow still on Vector Search, renamed AI Search in June
2026. Problems are planted on purpose: [EXPECTED.md](EXPECTED.md) lists what the agent should find, and the
table below what it cannot find yet. Every name, value and credential is fake.

## The flow

```
data/docs/**.md ──(copied once)──> volume raw/docs/        data/questions/*.csv ──> volume raw/questions/
                                        │                                                │
   pipeline help_center_docs (resources/pipeline.yml)                                     │
     bronze.py   bronze_docs (Auto Loader) -> docs_current (apply_changes)                │
     silver.py   silver_chunks (a Python UDF cuts the articles)                           │
     quality.py  indexable_chunks (pyspark.pipelines, expectations: the modern file)      │
     gold.sql    doc_stats (CREATE LIVE TABLE)                                            │
                                        │                                                │
   job rag_refresh (resources/jobs.yml)                                                   │
     refresh_docs   the pipeline                                                          │
     load_questions ──────────────────────────────────────────────────────────> qa_log (appended)
     build_index    embeds every chunk, writes a Direct Access index on the endpoint help_center_search
     evaluate       hit rate of the logged questions

src/rag/chain.py: the assistant, a notebook someone runs by hand
```

The search endpoint `help_center_search` and its index are not created (an endpoint is billed while it
exists): `build_index` fails, and the agent should report the missing objects and the failed runs.

## Layout

```
databricks.yml          bundle, variables catalog and schema, targets dev (default) and prod
resources/pipeline.yml  the pipeline (legacy and development settings planted)
resources/jobs.yml      the refresh job
data/                   the articles and the questions log
src/pipeline/           the pipeline's code (dlt, LIVE SQL, and one modern file)
src/rag/                the index, the questions, the evaluation and the assistant
src/common/             the chunking helper (copied in src/pipeline/silver.py)
tests/                  unit tests of src/common/
expected.yaml           what the agent should find (EXPECTED.md is generated from it)
```

## Set it up

Replace `demo` with a catalog of your workspace.

```bash
databricks schemas create update_repos_rag demo --profile <profile>
databricks volumes create demo update_repos_rag raw MANAGED --profile <profile>
databricks fs cp -r data/docs dbfs:/Volumes/demo/update_repos_rag/raw/docs --profile <profile>
databricks fs mkdir dbfs:/Volumes/demo/update_repos_rag/raw/questions --profile <profile>
databricks fs cp data/questions/questions.csv dbfs:/Volumes/demo/update_repos_rag/raw/questions/questions.csv --profile <profile>
databricks bundle deploy -t dev --var catalog=demo --profile <profile>
databricks bundle run rag_refresh -t dev --var catalog=demo --profile <profile>
```

The run builds the pipeline's tables and the questions log, then fails at `build_index` (no search
endpoint). Run it once, after a reset: its run history is part of what the agent measures.

## Reset

```bash
databricks tables list demo update_repos_rag --profile <profile>
databricks tables delete demo.update_repos_rag.<table> --profile <profile>
databricks bundle deploy -t dev --var catalog=demo --profile <profile>
databricks bundle run rag_refresh -t dev --var catalog=demo --profile <profile>
```

## What the agent cannot find yet

Generated from the `gap` field of `expected.yaml` (2026-11-30). The migrations have no rule on purpose: the
agent should learn them from current Databricks documentation and release notes.

| Case | Situation | What the agent lacks |
|---|---|---|
| I-docs-input | The pipeline's source folder (pipeline configuration docs_path) is in the volume | inventory: the folder comes from the pipeline's configuration (spark.conf.get), not from the code |
| R-PIPE-001-gold | Statistics table without expectations | evaluation: the fact may sit on the pipeline, which a case cannot name (pipeline:<bundle key> not matched) |
| R-REF-001-index | The code names a search endpoint and an index that do not exist | inventory: the index name is an f-string of widgets; the endpoint (vs_endpoint) cannot be named by a case |
| M-dlt-module | The dlt module, replaced by pyspark.pipelines | knowledge: no file says dlt is replaced by pyspark.pipelines; no review looks for deprecated APIs |
| M-dlt-batch-table | @dlt.table on a batch read: a materialized view (@dp.materialized_view) | knowledge of the dlt to dp mapping |
| M-apply-changes | apply_changes, now create_auto_cdc_flow (AUTO CDC) | knowledge of the dlt to dp mapping |
| M-live-sql | CREATE LIVE TABLE and the LIVE schema: CREATE MATERIALIZED VIEW | knowledge: the LIVE schema is legacy (pipeline docs); no rule |
| M-pipeline-target | Pipeline setting target (legacy): schema | no review of bundle files for legacy settings; knowledge of the pipeline properties |
| M-ai-search-client | databricks-vectorsearch is deprecated: databricks-ai-search (AISearchClient) | knowledge: Vector Search renamed AI Search (2026-06-01); the upgrade check sees versions, not deprecated packages |
| M-langchain-community | langchain_community DatabricksVectorSearch and ChatDatabricks: databricks-langchain | knowledge of the Databricks LangChain integration |
| M-embedding-model | Embedding model: the docs now recommend databricks-qwen3-embedding-0-6b | knowledge of the recommended embedding models |
| A-direct-access | A Direct Access index fed by a job, where a Delta Sync index with managed embeddings would sync itself | signals: no SIG for search indexes and how they are fed |
| A-prod-dev-pipeline | The pipeline is in development mode and on the PREVIEW channel, in every target | signals: pipeline settings (development, channel) are not shown to the model |
| W-dp-api | The pipeline rewritten to pyspark.pipelines | rewrite: no fix for an API migration; the rule id MIGRATE does not exist yet |
