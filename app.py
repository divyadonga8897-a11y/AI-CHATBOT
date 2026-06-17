from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

app.config['SECRET_KEY'] = 'supersecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ----------------------
# DATABASE MODELS
# ----------------------

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(250), nullable=False)


class ChatHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    message = db.Column(db.Text)
    response = db.Column(db.Text)


# ----------------------
# GROQ CLIENT
# ----------------------

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# ----------------------
# ROUTES
# ----------------------

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect('/chatbot')
    return redirect('/login')


# ----------------------
# REGISTER
# ----------------------

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            return "Passwords do not match"

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "User already exists"

        hashed_password = generate_password_hash(password)

        new_user = User(
            email=email,
            password=hashed_password
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')


# ----------------------
# LOGIN
# ----------------------

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):

            session['user_id'] = user.id
            session['email'] = user.email

            return redirect('/chatbot')

        return "Invalid Credentials"

    return render_template('login.html')


# ----------------------
# CHATBOT PAGE
# ----------------------

@app.route('/chatbot')
def chatbot():

    if 'user_id' not in session:
        return redirect('/login')

    email = session['email']

    avatar = email[0].upper()

    chats = ChatHistory.query.filter_by(
        user_id=session['user_id']
    ).all()

    return render_template(
        'chatbot.html',
        email=email,
        avatar=avatar,
        chats=chats
    )


# ----------------------
# CHAT API
# ----------------------

@app.route('/api/chat', methods=['POST'])
def chat_api():

    if 'user_id' not in session:
        return jsonify({"response": "Please Login"})

    user_message = request.json['message']

    completion = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful AI assistant."
            },
            {
                "role": "user",
                "content": user_message
            }
        ]
    )

    ai_response = completion.choices[0].message.content

    history = ChatHistory(
        user_id=session['user_id'],
        message=user_message,
        response=ai_response
    )

    db.session.add(history)
    db.session.commit()

    return jsonify({
        "response": ai_response
    })


# ----------------------
# LOGOUT
# ----------------------

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


# ----------------------
# RUN APP
# ----------------------

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)