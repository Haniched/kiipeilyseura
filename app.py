# flask run
from concurrent.futures import thread
import sqlite3
from flask import Flask, abort, redirect, render_template, request, session, flash
import db, config, math, secrets, markupsafe
import forum, users

app = Flask(__name__)
app.secret_key = config.secret_key
db.ensure_schema()

TYPES = ["Bouldering", "Toprope", "Lead", "Speed"]
GRADES = ["4", "5", "6A", "6B", "6C", "7A", "7B", "7C", "8A", "8B", "8C", "9A", "9B", "9C"]

def require_login():
    if "user_id" not in session:
        abort(403)

def require_owner(item):
    if "user_id" not in session or item["user_id"] != session["user_id"]:
        abort(403)
        
def check_csrf():
    if request.form["csrf_token"] != session["csrf_token"]:
        abort(403)

@app.route("/")
@app.route("/<int:page>")
def index(page=1):
    page_size = 10
    thread_count = forum.thread_count()
    page_count = math.ceil(thread_count / page_size)
    page_count = max(page_count, 1)

    if page < 1:
        return redirect("/1")
    if page > page_count:
        return redirect("/" + str(page_count))

    threads = forum.get_threads(page, page_size)
    return render_template("index.html", page=page, page_count=page_count, threads=threads, types=TYPES, grades=GRADES)

# Thread routes

@app.route("/new_thread", methods=["POST"])
def new_thread():
    check_csrf()
    require_login()

    title = request.form["title"].strip()
    content = request.form["content"].strip()
    climbing_type = request.form["climbing_type"]
    place = request.form["place"].strip()
    grade = request.form["grade"]

    if not title or len(title) > 20:
        abort(403)
    if climbing_type not in TYPES:
        abort(403)
    if not place or len(place) > 50:
        abort(403)
    if grade not in GRADES:
        abort(403)
    if not content or len(content) > 5000:
        flash("VIRHE: sisältö on tyhjä tai liian pitkä")
        return redirect("/")
        
    user_id = session["user_id"]

    thread_id = forum.add_thread(title, content, user_id, climbing_type, place, grade)
    return redirect("/thread/" + str(thread_id))

@app.route("/thread/<int:thread_id>")
def show_thread(thread_id):
    thread = forum.get_thread(thread_id)
    if not thread:
        abort(404)
    messages = forum.get_messages(thread_id)
    return render_template("thread.html", thread=thread, messages=messages)

@app.route("/edit_thread/<int:thread_id>", methods=["GET", "POST"])
def edit_thread(thread_id):
    require_login()

    thread = forum.get_thread(thread_id)
    if not thread:
        abort(404)
    require_owner(thread)

    if request.method == "GET":
        return render_template("edit.html", thread=thread, grades=GRADES, types=TYPES)

    if request.method == "POST":
        check_csrf()
        content = request.form["content"]
        if not content or len(content) > 5000:
            abort(403)
        climbing_type = request.form["climbing_type"]
        place = request.form["place"]
        grade = request.form["grade"]
        forum.update_thread(thread["id"], content, climbing_type, place, grade)
        return redirect("/thread/" + str(thread["id"]))

@app.route("/remove_thread/<int:thread_id>", methods=["GET", "POST"])
def remove_thread(thread_id):
    require_login()

    thread = forum.get_thread(thread_id)
    if not thread:
        abort(404)
    require_owner(thread)

    if request.method == "GET":
        return render_template("remove.html", thread=thread)

    if request.method == "POST":
        check_csrf()
        if "continue" in request.form:
            forum.remove_thread(thread_id)
            return redirect("/")
        return redirect("/thread/" + str(thread_id))

# Message routes

@app.route("/new_message", methods=["POST"])
def new_message():
    check_csrf()
    require_login()

    content = request.form["content"]
    thread_id = request.form["thread_id"]
    user_id = session["user_id"]

    if not content or len(content) > 5000:
        abort(403)
    
    try:
        forum.add_message(content, user_id, thread_id)
    except sqlite3.IntegrityError:
        abort(403)

    return redirect("/thread/" + str(thread_id))

@app.route("/edit_message/<int:message_id>", methods=["GET", "POST"])
def edit_message(message_id):
    require_login()

    message = forum.get_message(message_id)
    if not message:
        abort(404)
    require_owner(message)

    if request.method == "GET":
        return render_template("edit.html", message=message)

    if request.method == "POST":
        check_csrf()
        content = request.form["content"]
        if not content or len(content) > 5000:
            abort(403)
        forum.update_message(message["id"], content)
        return redirect("/thread/" + str(message["thread_id"]))

@app.route("/remove_message/<int:message_id>", methods=["GET", "POST"])
def remove_message(message_id):

    message = forum.get_message(message_id)
    if not message:
        abort(404)
    require_owner(message)

    if request.method == "GET":
        return render_template("remove.html", message=message)

    if request.method == "POST":
        check_csrf()
        if "continue" in request.form:
            forum.remove_message(message["id"])
        return redirect("/thread/" + str(message["thread_id"]))


# User routes
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html", filled={})

    if request.method == "POST":
        username = request.form["username"].strip()
        if not username:
            flash("VIRHE: tunnus on tyhjä")
            return redirect("/register")
        password1 = request.form["password1"]
        if not password1:
            flash("VIRHE: salasana on tyhjä")
            return redirect("/register")
        password2 = request.form["password2"]
    
        if password1 != password2:
            flash("VIRHE: Antamasi salasanat eivät ole samat")
            filled = {"username": username}
            return render_template("register.html", filled=filled)

        try:
            users.create_user(username, password1)
            flash("Tunnuksen luominen onnistui, voit nyt kirjautua sisään")
            return redirect("/login")
        except sqlite3.IntegrityError:
            flash("VIRHE: Valitsemasi tunnus on jo varattu")
            filled = {"username": username}
            return render_template("register.html", filled=filled)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", next_page=request.referrer)

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        next_page = request.form["next_page"]
        if not next_page.startswith("/") or next_page.startswith("//"):
            next_page = "/"

        user_id = users.check_login(username, password)
        if user_id:
            session["user_id"] = user_id
            session["username"] = username
            session["csrf_token"] = secrets.token_hex(16)
            return redirect(next_page)
        else:
            flash("VIRHE: Väärä tunnus tai salasana")
            return render_template("login.html", next_page=next_page)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# User profile route
@app.route("/user/<int:user_id>")
def show_user(user_id):
    user = users.get_user(user_id)
    if not user:
        abort(404)
    threads = users.get_threads(user_id)
    messages = users.get_messages(user_id)
    return render_template("user.html", user=user, threads=threads, messages=messages)

# Search route
@app.route("/search")
def search():
    query = request.args.get("query")
    results = forum.search(query) if query else []
    return render_template("search.html", query=query, results=results)

@app.template_filter()
def show_lines(content):
    content = str(markupsafe.escape(content))
    content = content.replace("\n", "<br />")
    return markupsafe.Markup(content)

# @app.before_request
# def before_request():
#     g.start_time = time.time()

# @app.after_request
# def after_request(response):
#     elapsed_time = round(time.time() - g.start_time, 2)
#     print("elapsed time:", elapsed_time, "s")
#     return response