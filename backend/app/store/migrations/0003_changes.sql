CREATE TABLE changes(
  seq INTEGER PRIMARY KEY AUTOINCREMENT,
  kind TEXT NOT NULL,
  item_id TEXT,
  ref_id TEXT,
  origin TEXT
);

CREATE TABLE change_origin(
  id INTEGER PRIMARY KEY CHECK(id = 1),
  origin TEXT
);
INSERT INTO change_origin(id, origin) VALUES (1, NULL);

CREATE TRIGGER changes_prune AFTER INSERT ON changes WHEN NEW.seq % 500 = 0 BEGIN
  DELETE FROM changes WHERE seq <= NEW.seq - 5000;
END;

CREATE TRIGGER changes_item_ins AFTER INSERT ON items BEGIN
  INSERT INTO changes(kind, item_id, origin) VALUES ('item.add', NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_item_upd AFTER UPDATE ON items BEGIN
  INSERT INTO changes(kind, item_id, origin) VALUES (
    CASE
      WHEN OLD.trashed_at IS NULL AND NEW.trashed_at IS NOT NULL THEN 'item.trash'
      WHEN OLD.trashed_at IS NOT NULL AND NEW.trashed_at IS NULL THEN 'item.restore'
      ELSE 'item.edit'
    END,
    NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_item_del AFTER DELETE ON items BEGIN
  INSERT INTO changes(kind, item_id, origin) VALUES ('item.delete', OLD.id, (SELECT origin FROM change_origin WHERE id = 1));
END;

CREATE TRIGGER changes_tagged_ins AFTER INSERT ON item_tags BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('tag.add', NEW.item_id, NEW.tag_id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_tagged_del AFTER DELETE ON item_tags BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('tag.remove', OLD.item_id, OLD.tag_id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_tag_upd AFTER UPDATE ON tags BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('tag.edit', NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_tag_del AFTER DELETE ON tags BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('tag.delete', OLD.id, (SELECT origin FROM change_origin WHERE id = 1));
END;

CREATE TRIGGER changes_coll_ins AFTER INSERT ON collections BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('collection.add', NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_coll_upd AFTER UPDATE ON collections BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('collection.edit', NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_coll_del AFTER DELETE ON collections BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('collection.delete', OLD.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_filed_ins AFTER INSERT ON collection_items BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('collection.file', NEW.item_id, NEW.collection_id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_filed_del AFTER DELETE ON collection_items BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('collection.unfile', OLD.item_id, OLD.collection_id, (SELECT origin FROM change_origin WHERE id = 1));
END;

CREATE TRIGGER changes_note_ins AFTER INSERT ON notes BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('note', NEW.item_id, NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_note_upd AFTER UPDATE ON notes BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('note', NEW.item_id, NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_note_del AFTER DELETE ON notes BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('note', OLD.item_id, OLD.id, (SELECT origin FROM change_origin WHERE id = 1));
END;

CREATE TRIGGER changes_file_ins AFTER INSERT ON attachments BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('attachment', NEW.item_id, NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_file_upd AFTER UPDATE ON attachments BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('attachment', NEW.item_id, NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_file_del AFTER DELETE ON attachments BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('attachment', OLD.item_id, OLD.id, (SELECT origin FROM change_origin WHERE id = 1));
END;

CREATE TRIGGER changes_rel_ins AFTER INSERT ON relations BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('relation', NEW.from_id, NEW.to_id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_rel_del AFTER DELETE ON relations BEGIN
  INSERT INTO changes(kind, item_id, ref_id, origin) VALUES ('relation', OLD.from_id, OLD.to_id, (SELECT origin FROM change_origin WHERE id = 1));
END;

CREATE TRIGGER changes_search_ins AFTER INSERT ON saved_searches BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('search', NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_search_upd AFTER UPDATE ON saved_searches BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('search', NEW.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
CREATE TRIGGER changes_search_del AFTER DELETE ON saved_searches BEGIN
  INSERT INTO changes(kind, ref_id, origin) VALUES ('search', OLD.id, (SELECT origin FROM change_origin WHERE id = 1));
END;
