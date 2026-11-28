CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE,
    password_hash TEXT
);

CREATE TABLE threads (
    id INTEGER PRIMARY KEY,
    title TEXT,
    content TEXT,
    sent_at TEXT,
    user_id INTEGER REFERENCES users,
    climbing_type TEXT NOT NULL DEFAULT 'Bouldering',
    place TEXT,
    grade TEXT
);

CREATE TABLE messages (
    id INTEGER PRIMARY KEY,
    content TEXT,
    sent_at TEXT,
    user_id INTEGER REFERENCES users,
    thread_id INTEGER REFERENCES threads
);

