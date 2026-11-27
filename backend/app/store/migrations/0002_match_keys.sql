CREATE TABLE match_keys(
  item_id TEXT PRIMARY KEY REFERENCES items(id) ON DELETE CASCADE,
  doi_key TEXT,
  title_key TEXT,
  source TEXT NOT NULL
);
CREATE INDEX idx_match_keys_doi ON match_keys(doi_key) WHERE doi_key IS NOT NULL;
CREATE INDEX idx_match_keys_title ON match_keys(title_key) WHERE title_key IS NOT NULL;
