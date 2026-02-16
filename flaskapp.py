from flask import Flask, render_template, request, redirect, url_for, send_from_directory
import sqlite3
import os

app = Flask(__name__)

DB_PATH = '/var/www/html/flaskapp/users.db'
UPLOAD_FOLDER = '/home/ubuntu/flaskapp/uploads'


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    return conn


@app.route('/')
def index():
    return render_template('register.html')


@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    password = request.form['password']

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT INTO users (username, password, firstname, lastname, email, address) "
            "VALUES (?, ?, '', '', '', '')",
            (username, password)
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return "Username already exists. Go back and try another."

    conn.close()
    return redirect(url_for('details', username=username))


@app.route('/details', methods=['GET', 'POST'])
def details():
    if request.method == 'GET':
        username = request.args.get('username')
        return render_template('details.html', username=username)

    firstname = request.form['firstname']
    lastname = request.form['lastname']
    email = request.form['email']
    address = request.form['address']
    username = request.form['username']

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "UPDATE users SET firstname=?, lastname=?, email=?, address=? WHERE username=?",
        (firstname, lastname, email, address, username)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('profile', username=username))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')

    username = request.form['username']
    password = request.form['password']

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = cur.fetchone()
    conn.close()

    if user:
        return redirect(url_for('profile', username=username))
    else:
        return "Invalid username or password."


@app.route('/profile/<username>', methods=['GET', 'POST'])
def profile(username):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cur.fetchone()
    conn.close()

    word_count = None

    if request.method == 'POST':
        file = request.files.get('file')

        if not file:
            return "No file uploaded."

        if file.filename != 'Limerick.txt':
            return "Only Limerick.txt file is allowed."

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        filepath = os.path.join(UPLOAD_FOLDER, f"{username}_Limerick.txt")
        file.save(filepath)

        with open(filepath, 'r') as f:
            word_count = len(f.read().split())

    return render_template(
        'profile.html',
        user=user,
        username=username,
        word_count=word_count
    )


@app.route('/download/<username>')
def download(username):
    return send_from_directory(
        UPLOAD_FOLDER,
        f"{username}_Limerick.txt",
        as_attachment=True
    )


if __name__ == '__main__':
    app.run()
