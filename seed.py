"""Script for test data generation"""
import random
import sqlite3

db = sqlite3.connect("database.db")
db.execute("PRAGMA synchronous = OFF")

USER_COUNT = 1000
THREAD_COUNT = 10**5
MESSAGE_COUNT = 10**6
BATCH_SIZE = 10000

GRADES = ["4", "5", "6A", "6B", "6C", "6C+", "7A", "7A+", "7B", "7B+", "7C",
          "8A", "8B", "8C", "9A", "9B", "9C", "V3", "V5", "5.10b+"]

class_ids = {}
for class_id, title in db.execute("SELECT id, title FROM classes"):
    class_ids.setdefault(title, []).append(class_id)
if not class_ids:
    raise SystemExit("There are no classes in the 'classes' table. Create the database using 'schema.sql'.")

db.execute("DELETE FROM thread_classes")
db.execute("DELETE FROM messages")
db.execute("DELETE FROM threads")
db.execute("DELETE FROM users")


def insert_many(sql, rows):
    batch = []
    for row in rows:
        batch.append(row)
        if len(batch) >= BATCH_SIZE:
            db.executemany(sql, batch)
            batch = []
    if batch:
        db.executemany(sql, batch)


def users():
    for i in range(1, USER_COUNT + 1):
        yield ["user" + str(i)]


def threads():
    for i in range(1, THREAD_COUNT + 1):
        yield ["thread" + str(i), "Content for " + str(i),
               random.randint(1, USER_COUNT),
               "Place " + str(i), random.choice(GRADES)]


def thread_classes():
    for thread_id in range(1, THREAD_COUNT + 1):
        for ids in class_ids.values():
            for class_id_item in random.sample(ids, random.randint(1, len(ids))):
                yield [thread_id, class_id_item]


def messages():
    for i in range(1, MESSAGE_COUNT + 1):
        yield ["message" + str(i), random.randint(1, USER_COUNT),
               random.randint(1, THREAD_COUNT)]


insert_many("INSERT INTO users (username) VALUES (?)", users())
insert_many("""INSERT INTO threads (title, content, user_id, sent_at, place, grade)
               VALUES (?, ?, ?, datetime('now'), ?, ?)""", threads())
insert_many("INSERT INTO thread_classes (thread_id, class_id) VALUES (?, ?)",
            thread_classes())
insert_many("""INSERT INTO messages (content, sent_at, user_id, thread_id)
               VALUES (?, datetime('now'), ?, ?)""", messages())

db.commit()
db.close()
