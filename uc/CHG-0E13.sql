-- CHG-0E13: Unity Catalog changes proposed by dbx_modernizer.
-- Complete the values in angle brackets, then run this file once after the merge (a SQL task of the
-- bundle, or a person with the grants). Syntax: docs.databricks.com, column masks, COMMENT ON,
-- ALTER TABLE ... SET OWNER TO.

CREATE FUNCTION IF NOT EXISTS demo.update_repos_rag.mask_personal(value STRING)
  RETURN CASE WHEN is_account_group_member('<group allowed to read personal data>') THEN value ELSE '***' END;

ALTER TABLE demo.update_repos_rag.qa_log ALTER COLUMN user_email SET MASK demo.update_repos_rag.mask_personal;
