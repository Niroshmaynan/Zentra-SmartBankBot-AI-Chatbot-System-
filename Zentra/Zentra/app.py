from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash 
import sqlite3
import random
from werkzeug.security import generate_password_hash, check_password_hash
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
DATABASE = 'users.db'

# --- GLOBALS TO SUPPORT SELF-LEARNING ---
last_unknown_question = None
awaiting_teaching = False

# --- Load Q&A from SQLite ---
def load_faqs_from_db():
    conn = sqlite3.connect("knowledge.db")
    cursor = conn.cursor()
    cursor.execute("SELECT question, answer FROM faqs")  # <-- FIXED to 'faqs'
    data = cursor.fetchall()
    conn.close()
    return data

faq_data = load_faqs_from_db()
questions = [q for q, _ in faq_data]
answers = [a for _, a in faq_data]

# --- TF-IDF Vectorizer ---
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(questions)

# --- Matching with Confidence ---
def get_best_match_with_confidence(user_input):
    user_vec = vectorizer.transform([user_input])
    similarities = cosine_similarity(user_vec, X)
    best_index = similarities.argmax()
    return (answers[best_index], similarities[0][best_index])

# --- Small Talk Handler ---
def handle_small_talk(user_input):
    input_lower = user_input.lower()
    greetings = ["hi", "hello", "hey", "good morning", "good evening"]
    thanks = ["thank you", "thanks", "thx", "appreciate it"]
    jokes = ["tell me a joke", "joke", "make me laugh"]

    if any(greet in input_lower for greet in greetings):
        return random.choice([
            "Hi, I am Zentra, a SmartBankBot. How can I assist you today?", 
            "Hello! Zentra here – your SmartBankBot. What can I do for you?", 
            "Greetings! I’m Zentra, your digital assistant from SmartBank. 😊"
        ])

    if any(thank in input_lower for thank in thanks):
        return random.choice([
            "You're welcome! 🙌", 
            "Glad I could help!", 
            "Anytime!"
        ])

    if any(joke in input_lower for joke in jokes):
        return random.choice([
            "Why did the banker break up with their calculator? They couldn't count on it anymore. 😆",
            "Why don't robots take holidays? They don't want to recharge! 🤖",
            "What do you call money that grows on trees? A branch of the bank! 🌳💰"
        ])

    return None

# --- User Auth Helpers ---
def get_user(username):
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user

# --- Routes ---
@app.route("/")
def home():
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        phone = request.form["phone"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        try:
            hashed_password = generate_password_hash(password)
            cursor.execute("INSERT INTO users (username, phone, email, password) VALUES (?, ?, ?, ?)", 
                          (username, phone, email, hashed_password))
            conn.commit()
            flash("Account created successfully! Please login.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Username already exists.", "error")
            return redirect(url_for("register"))
        finally:
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user[4], password):  # user[4] is password field
            session["username"] = username
            return redirect(url_for("chatbot"))
        else:
            flash("Invalid username or password.", "error")
            return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/chatbot")
def chatbot():
    if 'username' not in session:
        return redirect(url_for("login"))
    return render_template("index.html")

@app.route("/ask", methods=["POST"])
def ask():
    if "username" not in session:
        return jsonify({"answer": "You must be logged in to ask questions."})

    user_input = request.json.get("message", "")
    global last_unknown_question, awaiting_teaching

    if awaiting_teaching:
        new_answer = user_input
        conn = sqlite3.connect("knowledge.db")
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO faqs (question, answer) VALUES (?, ?)", (last_unknown_question, new_answer))  # <-- FIXED to 'faqs'
            conn.commit()
        except Exception as e:
            print("Database error:", e)
        finally:
            conn.close()

        # Reload updated knowledge
        global faq_data, questions, answers, vectorizer, X
        faq_data = load_faqs_from_db()
        questions = [q for q, _ in faq_data]
        answers = [a for _, a in faq_data]
        vectorizer = TfidfVectorizer()
        X = vectorizer.fit_transform(questions)

        awaiting_teaching = False
        return jsonify({"answer": "Thank you! I've learned something new."})

    small_talk_response = handle_small_talk(user_input)
    if small_talk_response:
        return jsonify({"answer": small_talk_response})

    best_answer, confidence = get_best_match_with_confidence(user_input)
    if confidence >= 0.6:
        return jsonify({"answer": best_answer})
    else:
        last_unknown_question = user_input
        awaiting_teaching = True
        return jsonify({"answer": "I'm not sure about that. Can you teach me the right response?"})

if __name__ == "__main__":
    app.run(debug=True)
