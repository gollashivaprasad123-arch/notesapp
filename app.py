from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "notesappsecret"

# -------------------------------
# DATABASE CONNECTION FUNCTION
# -------------------------------
def get_db():
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row
    return conn


# -------------------------------
# CREATE TABLES (AUTO CREATE)
# -------------------------------
def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        content TEXT,
        user_id INTEGER
    )
    """)

    conn.commit()
    conn.close()

init_db()


# -------------------------------
# ROUTES
# -------------------------------

@app.route('/')
def home():
    return render_template("register.html")


@app.route('/register_page')
def register_page():
    return render_template("register.html")


# Register
@app.route('/register', methods=['POST'])
def register():
    conn = get_db()
    cursor = conn.cursor()

    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    query = "INSERT INTO users (username,email,password) VALUES (?,?,?)"
    cursor.execute(query, (username, email, password))

    conn.commit()
    conn.close()

    return render_template('login.html')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        conn = get_db()
        cursor = conn.cursor()

        email = request.form['email']
        password = request.form['password']

        query = "SELECT * FROM users WHERE email=? AND password=?"
        cursor.execute(query, (email, password))

        user = cursor.fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            return redirect('/dashboard')
        else:
            return "Invalid email or password <a href='/login'>LOGIN</a>"

    return render_template('login.html')


# Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()
    cursor = conn.cursor()

    user_id = session['user_id']

    query = "SELECT * FROM notes WHERE user_id=?"
    cursor.execute(query, (user_id,))
    notes = cursor.fetchall()

    conn.close()

    return render_template('dashboard.html', notes=notes)


# Add Note
@app.route('/add_note', methods=['POST'])
def add_note():
    if 'user_id' not in session:
        return redirect('/')

    conn = get_db()
    cursor = conn.cursor()

    title = request.form['title']
    content = request.form['content']
    user_id = session['user_id']

    query = "INSERT INTO notes (title,content,user_id) VALUES (?,?,?)"
    cursor.execute(query, (title, content, user_id))

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# Delete Note
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db()
    cursor = conn.cursor()

    query = "DELETE FROM notes WHERE id=?"
    cursor.execute(query, (id,))

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# Edit Note Page
@app.route('/edit/<int:id>')
def edit(id):
    conn = get_db()
    cursor = conn.cursor()

    query = "SELECT * FROM notes WHERE id=?"
    cursor.execute(query, (id,))
    note = cursor.fetchone()

    conn.close()

    return render_template('edit.html', note=note)


# Update Note
@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    conn = get_db()
    cursor = conn.cursor()

    title = request.form['title']
    content = request.form['content']

    query = "UPDATE notes SET title=?, content=? WHERE id=?"
    cursor.execute(query, (title, content, id))

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# Logout
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/feedback')
def feedback():
    return render_template('feedback.html')


# -------------------------------
# RUN APP
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)