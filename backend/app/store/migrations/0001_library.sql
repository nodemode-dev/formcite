CREATE TABLE IF NOT EXISTS schema_version(
  version INTEGER PRIMARY KEY,
  applied_at TEXT NOT NULL
);

CREATE TABLE batches(
  id TEXT PRIMARY KEY,
  source TEXT NOT NULL,
  label TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE items(
  id TEXT PRIMARY KEY,
  type TEXT NOT NULL,
  title TEXT NOT NULL DEFAULT '',
  container_title TEXT NOT NULL DEFAULT '',
  issued TEXT,
  year INTEGER,
  doi TEXT,
  isbn TEXT,
  url TEXT,
  abstract TEXT NOT NULL DEFAULT '',
  first_creator TEXT NOT NULL DEFAULT '',
  csl TEXT NOT NULL,
  batch_id TEXT REFERENCES batches(id) ON DELETE SET NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  trashed_at TEXT
);
CREATE INDEX idx_items_trashed ON items(trashed_at);
CREATE INDEX idx_items_updated ON items(updated_at);
CREATE INDEX idx_items_title ON items(title COLLATE NOCASE);
CREATE INDEX idx_items_year ON items(year);
CREATE INDEX idx_items_doi ON items(doi);
CREATE INDEX idx_items_batch ON items(batch_id);

CREATE TABLE creators(
  item_id TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  role TEXT NOT NULL,
  position INTEGER NOT NULL,
  family TEXT,
  given TEXT,
  literal TEXT,
  PRIMARY KEY(item_id, role, position)
);
CREATE INDEX idx_creators_family ON creators(family COLLATE NOCASE);

CREATE TABLE collections(
  id TEXT PRIMARY KEY,
  parent_id TEXT REFERENCES collections(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  position INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);
CREATE INDEX idx_collections_parent ON collections(parent_id, position);

CREATE TABLE collection_items(
  collection_id TEXT NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
  item_id TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  position INTEGER NOT NULL DEFAULT 0,
  added_at TEXT NOT NULL,
  PRIMARY KEY(collection_id, item_id)
);
CREATE INDEX idx_collection_items_item ON collection_items(item_id);

CREATE TABLE tags(
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL UNIQUE COLLATE NOCASE,
  created_at TEXT NOT NULL
);

CREATE TABLE item_tags(
  item_id TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  tag_id TEXT NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
  PRIMARY KEY(item_id, tag_id)
);
CREATE INDEX idx_item_tags_tag ON item_tags(tag_id);

CREATE TABLE notes(
  id TEXT PRIMARY KEY,
  item_id TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  body TEXT NOT NULL DEFAULT '',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);
CREATE INDEX idx_notes_item ON notes(item_id);

CREATE TABLE relations(
  from_id TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  to_id TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  kind TEXT NOT NULL CHECK(kind IN ('cites', 'related')),
  created_at TEXT NOT NULL,
  PRIMARY KEY(from_id, to_id, kind),
  CHECK(from_id <> to_id)
);
CREATE INDEX idx_relations_to ON relations(to_id);

CREATE TABLE attachments(
  id TEXT PRIMARY KEY,
  item_id TEXT NOT NULL REFERENCES items(id) ON DELETE CASCADE,
  sha256 TEXT NOT NULL,
  name TEXT NOT NULL,
  mime TEXT NOT NULL,
  size INTEGER NOT NULL,
  mode TEXT NOT NULL CHECK(mode IN ('copy', 'move', 'link')),
  rel_path TEXT,
  source_path TEXT,
  created_at TEXT NOT NULL
);
CREATE INDEX idx_attachments_item ON attachments(item_id);
CREATE INDEX idx_attachments_sha ON attachments(sha256);

CREATE TABLE saved_searches(
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  rules TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE VIRTUAL TABLE items_fts USING fts5(
  item_id UNINDEXED,
  title,
  creators,
  container_title,
  abstract,
  notes,
  tags,
  tokenize = 'unicode61 remove_diacritics 2'
);
