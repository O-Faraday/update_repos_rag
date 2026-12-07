-- CHG-9D9D: Unity Catalog changes proposed by dbx_modernizer.
-- Complete the values in angle brackets, then run this file once after the merge (a SQL task of the
-- bundle, or a person with the grants). Syntax: docs.databricks.com, column masks, COMMENT ON,
-- ALTER TABLE ... SET OWNER TO.

COMMENT ON TABLE demo.update_repos_rag.bronze_docs IS '<what the table holds, its grain and its source>';
COMMENT ON TABLE demo.update_repos_rag.doc_stats IS '<what the table holds, its grain and its source>';
COMMENT ON TABLE demo.update_repos_rag.docs_current IS '<what the table holds, its grain and its source>';
COMMENT ON TABLE demo.update_repos_rag.indexable_chunks IS '<what the table holds, its grain and its source>';
COMMENT ON TABLE demo.update_repos_rag.silver_chunks IS '<what the table holds, its grain and its source>';

ALTER TABLE demo.update_repos_rag.bronze_docs SET OWNER TO `<owner group>`;
ALTER TABLE demo.update_repos_rag.doc_stats SET OWNER TO `<owner group>`;
ALTER TABLE demo.update_repos_rag.docs_current SET OWNER TO `<owner group>`;
ALTER TABLE demo.update_repos_rag.indexable_chunks SET OWNER TO `<owner group>`;
ALTER TABLE demo.update_repos_rag.silver_chunks SET OWNER TO `<owner group>`;
