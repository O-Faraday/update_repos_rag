# Data flows

What the code reads and writes, from the code and from Unity Catalog lineage.

```mermaid
flowchart LR
  n1[/"/Volumes/demo/update_repos_rag/raw/docs"/]
  n2[/"/Volumes/demo/update_repos_rag/raw/questions"/]
  n3[("demo.update_repos_rag.indexable_chunks")]
  n4[("demo.update_repos_rag.qa_log")]
  n5["src/pipeline/bronze.py"]
  n6["src/rag/build_index"]
  n7["src/rag/evaluate"]
  n8["src/rag/load_questions"]
  n1 --> n5
  n3 --> n6
  n4 --> n7
  n2 --> n8
  n8 --> n4
```

| Data | Written by | Read by |
|---|---|---|
| volume folder `/Volumes/demo/update_repos_rag/raw/docs` | - | `src/pipeline/bronze.py` |
| volume folder `/Volumes/demo/update_repos_rag/raw/questions` | - | `src/rag/load_questions` |
| `demo.update_repos_rag.bronze_docs` | - | - |
| `demo.update_repos_rag.doc_stats` | - | - |
| `demo.update_repos_rag.docs_current` | - | - |
| `demo.update_repos_rag.indexable_chunks` | - | `src/rag/build_index` |
| `demo.update_repos_rag.qa_log` | `src/rag/load_questions` | `src/rag/evaluate` |
| `demo.update_repos_rag.silver_chunks` | - | - |
