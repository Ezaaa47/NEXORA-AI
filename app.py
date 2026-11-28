import os, time
from functools import wraps
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from database import init_db, query, execute
from ai_engine import ask_ai

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-before-deploy")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
init_db()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"error": "Silakan login terlebih dahulu."}), 401
        return fn(*args, **kwargs)
    return wrapper

@app.get("/")
def home():
    return render_template("index.html", logged_in=bool(session.get("user_id")))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 8 or "@" not in email:
            flash("Isi data dengan benar. Password minimal 8 karakter.", "error")
            return render_template("register.html")
        if query("SELECT id FROM users WHERE email = ?", (email,)):
            flash("Email sudah terdaftar.", "error")
            return render_template("register.html")
        execute("INSERT INTO users(username,email,password) VALUES(?,?,?)",
                (username, email, generate_password_hash(password)))
        user = query("SELECT id,username FROM users WHERE email=?", (email,), one=True)
        session["user_id"], session["username"] = user["id"], user["username"]
        return redirect(url_for("home"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = query("SELECT * FROM users WHERE email=?", (email,), one=True)
        if user and check_password_hash(user["password"], request.form.get("password", "")):
            session.clear()
            session["user_id"], session["username"] = user["id"], user["username"]
            return redirect(url_for("home"))
        flash("Email atau password salah.", "error")
    return render_template("login.html")

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.get("/api/me")
def me():
    return jsonify({"logged_in": bool(session.get("user_id")), "username": session.get("username")})

@app.get("/api/chats")
@login_required
def chats():
    rows = query("SELECT id,title,created_at FROM chats WHERE user_id=? ORDER BY id DESC",
                 (session["user_id"],))
    return jsonify(rows)

@app.get("/api/chats/<int:chat_id>")
@login_required
def chat_detail(chat_id):
    chat = query("SELECT * FROM chats WHERE id=? AND user_id=?",
                 (chat_id, session["user_id"]), one=True)
    if not chat: return jsonify({"error":"Chat tidak ditemukan."}), 404
    messages = query("SELECT role,content FROM messages WHERE chat_id=? ORDER BY id", (chat_id,))
    return jsonify({"chat": chat, "messages": messages})

@app.delete("/api/chats/<int:chat_id>")
@login_required
def delete_chat(chat_id):
    execute("DELETE FROM messages WHERE chat_id=? AND chat_id IN (SELECT id FROM chats WHERE user_id=?)",
            (chat_id, session["user_id"]))
    execute("DELETE FROM chats WHERE id=? AND user_id=?", (chat_id, session["user_id"]))
    return jsonify({"ok": True})

@app.post("/api/chat")
@login_required
def chat():
    data = request.get_json(silent=True) or {}
    prompt = (data.get("message") or "").strip()
    chat_id = data.get("chat_id")
    mode = data.get("mode", "assistant")
    if not prompt: return jsonify({"error":"Pesan tidak boleh kosong."}), 400
    if len(prompt) > 12000: return jsonify({"error":"Pesan terlalu panjang (maksimal 12.000 karakter)."}), 400

    if chat_id:
        chat_row = query("SELECT id FROM chats WHERE id=? AND user_id=?",
                         (chat_id, session["user_id"]), one=True)
        if not chat_row: return jsonify({"error":"Percakapan tidak ditemukan."}), 404
    else:
        title = prompt[:48] + ("…" if len(prompt) > 48 else "")
        execute("INSERT INTO chats(user_id,title) VALUES(?,?)", (session["user_id"], title))
        chat_id = query("SELECT last_insert_rowid() AS id", one=True)["id"]

    execute("INSERT INTO messages(chat_id,role,content) VALUES(?,?,?)", (chat_id,"user",prompt))
    history = query("SELECT role,content FROM messages WHERE chat_id=? ORDER BY id DESC LIMIT 12",
                    (chat_id,))
    history.reverse()
    try:
        answer = ask_ai(history, mode)
    except Exception as exc:
        app.logger.exception("AI request failed")
        return jsonify({"error": str(exc) if app.debug else "AI sedang bermasalah. Periksa API key dan koneksi server."}), 502
    execute("INSERT INTO messages(chat_id,role,content) VALUES(?,?,?)", (chat_id,"assistant",answer))
    return jsonify({"answer":answer, "chat_id":chat_id})

@app.get("/health")
def health():
    return jsonify({"status":"ok", "service":"NEXORA AI"})

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=True)
