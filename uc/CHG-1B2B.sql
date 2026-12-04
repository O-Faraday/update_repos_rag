-- CHG-1B2B: Unity Catalog changes proposed by dbx_modernizer.
-- Complete the values in angle brackets, then run this file once after the merge (a SQL task of the
-- bundle, or a person with the grants). Syntax: docs.databricks.com, column masks, COMMENT ON,
-- ALTER TABLE ... SET OWNER TO.

COMMENT ON TABLE demo.update_repos_rag.qa_log IS '<what the table holds, its grain and its source>';

ALTER TABLE demo.update_repos_rag.qa_log SET OWNER TO `<owner group>`;
