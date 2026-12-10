"""Forum database queries"""
import db

# Class functions
def get_all_classes():
    rows = db.query("SELECT id, title, value FROM classes ORDER BY id")
    classes = {}
    for row in rows:
        classes.setdefault(row["title"], []).append((row["id"], row["value"]))
    return classes

def get_thread_classes(thread_id):
    sql = """SELECT c.id, c.title, c.value
             FROM thread_classes tc, classes c
             WHERE tc.class_id = c.id AND tc.thread_id = ?
             ORDER BY c.id"""
    return db.query(sql, [thread_id])

# Threads functions
def get_threads(page, page_size):
    sql = """SELECT t.id, t.title, t.place, t.grade,
                    COUNT(m.id) total,
                    COALESCE(MAX(
                    datetime(m.sent_at, 'localtime')),
                    datetime(t.sent_at, 'localtime')) last
             FROM threads t LEFT JOIN messages m ON t.id = m.thread_id
             GROUP BY t.id
             ORDER BY t.id DESC
             LIMIT ? OFFSET ?"""
    limit = page_size
    offset = page_size * (page - 1)
    return db.query(sql, [limit, offset])

def get_thread(thread_id):
    sql = """SELECT t.id, t.title, datetime(t.sent_at, 'localtime') as sent_at,
                    t.place, t.grade, t.content, t.user_id, u.username
             FROM threads t, users u
             WHERE t.user_id = u.id AND t.id = ?"""
    result = db.query(sql, [thread_id])
    return result[0] if result else None

def add_thread(title, content, user_id, place, grade, class_ids):
    sql = """INSERT INTO threads (title, content, sent_at, user_id, place, grade)
             VALUES (?, ?, datetime('now'), ?, ?, ?)"""
    db.execute(sql, [title, content, user_id, place, grade])
    thread_id = db.last_insert_id()
    for class_id in set(class_ids):
        db.execute("INSERT INTO thread_classes (thread_id, class_id) VALUES (?, ?)",
                   [thread_id, class_id])
    return thread_id

def update_thread(thread_id, content, place, grade, class_ids):
    db.execute("UPDATE threads SET content = ?, place = ?, grade = ? WHERE id = ?",
               [content, place, grade, thread_id])
    db.execute("DELETE FROM thread_classes WHERE thread_id = ?", [thread_id])
    for class_id in set(class_ids):
        db.execute("INSERT INTO thread_classes (thread_id, class_id) VALUES (?, ?)",
                   [thread_id, class_id])

def remove_thread(thread_id):
    db.execute("DELETE FROM thread_classes WHERE thread_id = ?", [thread_id])
    db.execute("DELETE FROM messages WHERE thread_id = ?", [thread_id])
    db.execute("DELETE FROM threads WHERE id = ?", [thread_id])

# Message functions
def get_messages(thread_id):
    sql = """SELECT m.id, m.content,
                    datetime(m.sent_at, 'localtime') as sent_at,
                    m.user_id, u.username
             FROM messages m, users u
             WHERE m.user_id = u.id AND m.thread_id = ?
             ORDER BY m.id"""
    return db.query(sql, [thread_id])

def get_message(message_id):
    sql = """SELECT m.id, m.content,
                    datetime(m.sent_at, 'localtime') as sent_at,
                    m.user_id, m.thread_id, t.title
             FROM messages m, threads t
             WHERE m.thread_id = t.id AND m.id = ?"""
    result = db.query(sql, [message_id])
    return result[0] if result else None

def add_message(content, user_id, thread_id):
    sql = """INSERT INTO messages (content, sent_at, user_id, thread_id)
             VALUES (?, datetime('now'), ?, ?)"""
    db.execute(sql, [content, user_id, thread_id])

def update_message(message_id, content):
    sql = "UPDATE messages SET content = ? WHERE id = ?"
    db.execute(sql, [content, message_id])

def remove_message(message_id):
    db.execute("DELETE FROM messages WHERE id = ?", [message_id])

def thread_count():
    sql = "SELECT COUNT(*) AS count FROM threads"
    result = db.query(sql)
    return result[0]["count"] if result else 0

SEARCH_WHERE = """(t.title LIKE :q
                  OR t.place LIKE :q
                  OR t.grade LIKE :q
                  OR t.content LIKE :q
                  OR t.id IN (SELECT thread_id
                              FROM messages
                              WHERE content LIKE :q)
                  OR t.id IN (SELECT tc.thread_id
                              FROM thread_classes tc
                              JOIN classes c ON tc.class_id = c.id
                              WHERE c.value LIKE :q))"""

def search(query,page,page_size):
    sql = f"""SELECT t.id AS thread_id,
                    t.title AS thread_title,
                    t.place,
                    t.grade,
                    t.sent_at,
                    u.id AS user_id,
                    u.username
            FROM threads t
            JOIN users u ON t.user_id = u.id
            WHERE {SEARCH_WHERE}
            ORDER BY t.sent_at DESC
            LIMIT :limit OFFSET :offset"""
    params = {"q": "%" + query + "%",
              "limit": page_size,
              "offset": page_size * (page - 1)}
    return db.query(sql, params)


def search_count(query):
    sql = f"""SELECT COUNT(*) AS count
              FROM threads t
              JOIN users u ON t.user_id = u.id
              WHERE {SEARCH_WHERE}"""
    result = db.query(sql, {"q": "%" + query + "%"})
    return result[0]["count"]
