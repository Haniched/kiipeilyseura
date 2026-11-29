from urllib import request
import db

def get_threads(page, page_size):
    sql = """SELECT t.id, t.title, t.climbing_type, t.place, t.grade,
                    COUNT(m.id) total,
                    COALESCE(MAX(datetime(m.sent_at, 'localtime')), datetime(t.sent_at, 'localtime')) last
             FROM threads t LEFT JOIN messages m ON t.id = m.thread_id
             GROUP BY t.id
             ORDER BY t.id DESC
             LIMIT ? OFFSET ?"""
    limit = page_size
    offset = page_size * (page - 1)
    return db.query(sql, [limit, offset])

def get_thread(thread_id):
    sql = """SELECT t.id, t.title, t.content, datetime(t.sent_at, 'localtime') as sent_at, t.climbing_type, t.place, t.grade,
                    t.user_id, u.username
             FROM threads t, users u
             WHERE t.user_id = u.id AND t.id = ?"""
    result = db.query(sql, [thread_id])
    return result[0] if result else None

def get_messages(thread_id):
    sql = """SELECT m.id, m.content, datetime(m.sent_at, 'localtime') as sent_at, m.user_id, u.username
             FROM messages m, users u
             WHERE m.user_id = u.id AND m.thread_id = ?
             ORDER BY m.id"""
    return db.query(sql, [thread_id])

def get_message(message_id):
    sql = """SELECT m.id, m.content, datetime(m.sent_at, 'localtime') as sent_at, m.user_id, m.thread_id, t.title
             FROM messages m, threads t
             WHERE m.thread_id = t.id AND m.id = ?"""
    result = db.query(sql, [message_id])
    return result[0] if result else None

def add_thread(title, content, user_id, climbing_type,place,grade):
    sql = "INSERT INTO threads (title, content, sent_at, user_id, climbing_type, place, grade) VALUES (?, ?, datetime('now'), ?, ?, ?, ?)"
    db.execute(sql, [title, content, user_id, climbing_type, place, grade])
    thread_id = db.last_insert_id()
    return thread_id

def add_message(content, user_id, thread_id):
    sql = """INSERT INTO messages (content, sent_at, user_id, thread_id)
             VALUES (?, datetime('now'), ?, ?)"""
    db.execute(sql, [content, user_id, thread_id])

def new_message():
    content = request.form["content"]
    user_id = session["user_id"]
    thread_id = request.form["thread_id"]

    forum.add_message(content, user_id, thread_id)
    return redirect("/thread/" + str(thread_id))

def update_thread(thread_id, content, climbing_type, place, grade):
    sql = "UPDATE threads SET content = ?, climbing_type = ?, place = ?, grade = ? WHERE id = ?"
    db.execute(sql, [content, climbing_type, place, grade, thread_id])

def update_message(message_id, content):
    sql = "UPDATE messages SET content = ? WHERE id = ?"
    db.execute(sql, [content, message_id])


def remove_thread(thread_id):
    db.execute("DELETE FROM messages WHERE thread_id = ?", [thread_id])
    db.execute("DELETE FROM threads WHERE id = ?", [thread_id])

def remove_message(message_id):
    db.execute("DELETE FROM messages WHERE id = ?", [message_id])

def search(query):
    sql = """SELECT t.id AS thread_id,
                    t.title AS thread_title,
                    t.climbing_type,
                    t.place,
                    t.grade,
                    t.sent_at,
                    u.username
             FROM threads t, users u
             WHERE t.user_id = u.id
               AND (t.title LIKE :q
                    OR t.climbing_type LIKE :q
                    OR t.place LIKE :q
                    OR t.grade LIKE :q
                    OR t.content LIKE :q
                    OR t.id IN (SELECT thread_id FROM messages
                                WHERE content LIKE :q))
             ORDER BY t.sent_at DESC"""
    return db.query(sql, {"q": "%" + query + "%"})

def thread_count():
    sql = "SELECT COUNT(*) AS count FROM threads"
    result = db.query(sql)
    return result[0]["count"] if result else 0