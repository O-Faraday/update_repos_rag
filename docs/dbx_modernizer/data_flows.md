# Data flows

What the code reads and writes, from the code and from Unity Catalog lineage.

```mermaid
flowchart LR
```

| Data | Written by | Read by |
|---|---|---|
| volume folder `/Volumes/demo/update_repos_rag/raw/docs` | - | - |
| volume folder `/Volumes/demo/update_repos_rag/raw/questions` | - | - |
| `demo.update_repos_rag.bronze_docs` | - | - |
| `demo.update_repos_rag.doc_stats` | - | - |
| `demo.update_repos_rag.docs_current` | - | - |
| `demo.update_repos_rag.indexable_chunks` | - | - |
| `demo.update_repos_rag.qa_log` | - | - |
| `demo.update_repos_rag.silver_chunks` | - | - |
