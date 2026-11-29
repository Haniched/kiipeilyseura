CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password_hash TEXT
);

CREATE TABLE threads (
    id INTEGER PRIMARY KEY,
    title TEXT,
    user_id INTEGER REFERENCES users,
    sent_at TEXT,
    place TEXT,
    grade TEXT,
    content TEXT
);

CREATE TABLE messages (
    id INTEGER PRIMARY KEY,
    content TEXT,
    sent_at TEXT,
    user_id INTEGER REFERENCES users,
    thread_id INTEGER REFERENCES threads
);

CREATE TABLE classes (
    id INTEGER PRIMARY KEY,
    title TEXT,      -- 'Types', 'Styles', 
    value TEXT       -- 'Bouldering', 'Slab', ...
);

CREATE TABLE thread_classes (
    thread_id INTEGER REFERENCES threads,
    class_id INTEGER REFERENCES classes,
    PRIMARY KEY (thread_id, class_id)
);

INSERT INTO classes (title, value) VALUES
  ('Laji', 'Bouldering'), ('Laji', 'Lead'), ('Laji', 'Trad'), ('Laji', 'Toprope'), ('Laji', 'Deep water solo'), ('Laji', 'Ice'),
  ('Tyyli', 'Slab'), ('Tyyli', 'Overhang'), ('Tyyli', 'Vertical'), ('Tyyli', 'Roof');

CREATE INDEX idx_thread_messages ON messages (thread_id);