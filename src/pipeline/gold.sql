-- Statistics of the help center: articles and chunks per folder.
CREATE OR REFRESH LIVE TABLE doc_stats
AS SELECT
  regexp_extract(path, '/docs/([^/]+)/', 1) AS folder,
  count(DISTINCT path) AS articles,
  count(*) AS chunks
FROM LIVE.silver_chunks
GROUP BY 1;
