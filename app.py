import math, secrets
import sqlite3
import markupsafe
from flask import Flask, abort, redirect, render_template, request, session, flash
import config, forum, users

app = Flask(__name__)
app.secret_key = config.secret_key

def require_login():
    if "user_id" not in session:
        abort(403)

def require_owner(item):
    if "user_id" not in session or item["user_id"] != session["user_id"]:
        abort(403)

def check_csrf():
    if "csrf_token" not in request.form:
        abort(403)
    if request.form["csrf_token"] != session["csrf_token"]:
        abort(403)

def get_class_ids():
    """Valitut luokat lomakkeelta. Kaikkien on oltava tietokannassa."""
    selected = request.form.getlist("classes")
    valid = {str(class_id)
             for values in forum.get_all_classes().values()
             for class_id, _ in values}
    
    if any(class_id not in valid for class_id in selected):
        abort(403)
        
    return [int(class_id) for class_id in selected]

def check_classes(selected):
    for title, values in forum.get_all_classes().items():
        if not any(class_id in selected for class_id, _ in values):
            flash("VIRHE: valitse vähintään yksi vaihtoehto: " + title)
            return False
    return True

def check_place_and_grade(place, grade):
    if not place or len(place) > 50:
        abort(403)
    if not grade or len(grade) > 5:
        abort(403)  

# Routes

@app.route("/")
@app.route("/<int:page>")
def index(page=1):
    page_size = 10
    thread_count = forum.thread_count()
    page_count = max(math.ceil(thread_count / page_size), 1)

    if page < 1:
        return redirect("/1")
    if page > page_count:
        return redirect("/" + str(page_count))

    threads = forum.get_threads(page, page_size)
    return render_template("index.html", 
                           page=page, 
                           page_count=page_count, 
                           threads=threads, 
                           all_classes=forum.get_all_classes())

# Thread routes
@app.route("/thread/<int:thread_id>")
def show_thread(thread_id):
    thread = forum.get_thread(thread_id)
    if not thread:
        abort(404)
    messages = forum.get_messages(thread_id)
    classes = forum.get_thread_classes(thread_id)
    return render_template("thread.html", thread=thread, messages=messages, classes=classes)

@app.route("/new_thread", methods=["GET", "POST"])
def new_thread():
    require_login()
    if request.method == "GET":
        return render_template("new_thread.html", all_classes=forum.get_all_classes())

    check_csrf()
    title = request.form["title"].strip()
    content = request.form["content"].strip()
    place = request.form["place"].strip()
    grade = request.form["grade"].strip()
    class_ids = get_class_ids()

    if not check_classes(class_ids):
        return render_template(
            "new_thread.html",
            title=title,
            content=content,
            place=place,
            grade=grade,
            all_classes=forum.get_all_classes(),
            selected_classes=set(class_ids)
        )

    if not title or len(title) > 20:
        abort(403)

    check_place_and_grade(place, grade)

    if not content or len(content) > 5000:
        flash("VIRHE: sisältö on tyhjä tai liian pitkä")
        return render_template(
            "new_thread.html",
            title=title,
            content=content,
            place=place,
            grade=grade,
            all_classes=forum.get_all_classes(),
            selected_classes=set(class_ids)
        )

    thread_id = forum.add_thread(title, content, session["user_id"], place, grade, class_ids)
    return redirect("/thread/" + str(thread_id))


@app.route("/edit_thread/<int:thread_id>", methods=["GET", "POST"])
def edit_thread(thread_id):
    require_login()
    thread = forum.get_thread(thread_id)
    if not thread:
        abort(404)
    require_owner(thread)

    if request.method == "GET":
        selected = [c["id"] for c in forum.get_thread_classes(thread_id)]
        return render_template("edit.html", thread=thread, selected=selected,
                               all_classes=forum.get_all_classes())

    if request.method == "POST":
        check_csrf()
        content = request.form["content"].strip()
        place = request.form["place"].strip()
        grade = request.form["grade"].strip()
        class_ids = get_class_ids()
        if not check_classes(class_ids):
            return render_template("edit.html",
                                   thread=thread, 
                                   selected=set(class_ids),
                                   all_classes=forum.get_all_classes())
        
        if not content or len(content) > 5000:
            flash("VIRHE: sisältö on tyhjä tai liian pitkä")
            return render_template("edit.html", thread=thread, selected=set(class_ids),
                                   all_classes=forum.get_all_classes())
        check_place_and_grade(place, grade)

        forum.update_thread(thread_id, content, place, grade, class_ids)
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
        flash("VIRHE: sisältö on tyhjä tai liian pitkä")
        return redirect("/thread/" + str(thread_id))
    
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
    require_login()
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
    if "user_id" in session:
        flash("Olet jo kirjautunut sisään")
        return redirect("/")   
    
    if request.method == "GET":
        return render_template("register.html", filled={})

    if request.method == "POST":
        username = request.form["username"].strip()
        if not username or len(username) > 20:
            flash("VIRHE: tunnus on tyhjä")
            return redirect("/register")
        password1 = request.form["password1"].strip()
        if not password1 or len(password1) < 8:
            flash("VIRHE: salasana on tyhjä tai liian lyhyt (vähintään 8 merkkiä)")
            return redirect("/register")
        password2 = request.form["password2"]
    
        if password1 != password2:
            flash("VIRHE: Antamasi salasanat eivät ole samat")
            filled = {"username": username}
            return render_template("register.html", filled=filled)

        try:
            users.create_user(username, password1)
            flash("Tunnuksen luominen onnistui, voit nyt kirjautua sisään")
            return redirect("/")
        except sqlite3.IntegrityError:
            flash("VIRHE: Valitsemasi tunnus on jo varattu")
            filled = {"username": username}
            return render_template("register.html", filled=filled)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", next_page=request.referrer)

    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()
        next_page = request.form["next_page"]
        if not next_page.startswith("/") or next_page.startswith("//"):
            next_page = "/"

        user_id = users.check_login(username, password)
        if user_id:
            session["user_id"] = user_id
            session["username"] = username
            session["csrf_token"] = secrets.token_hex(16)
            return redirect(next_page)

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
    page = request.args.get("page", 1, type=int)
    page_size = 10

    if not query:
        return render_template("search.html", query=query, results=[],
                               page=1, page_count=1, count=0)

    count = forum.search_count(query)
    page_count = max(math.ceil(count / page_size), 1)
    page = max(1, min(page, page_count))
    results = forum.search(query, page, page_size, count)
    return render_template("search.html", query=query, results=results,
                           page=page, page_count=page_count, count=count)


@app.template_filter()
def show_lines(content):
    content = str(markupsafe.escape(content))
    content = content.replace("\n", "<br />")
    return markupsafe.Markup(content)
