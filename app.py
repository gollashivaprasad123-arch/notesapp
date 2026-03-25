from flask import Flask, render_template, request, redirect, session
import sqlite3
import mysql.connector

app = Flask(__name__)
app.secret_key = "notesappsecret"

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",   # change if needed
    database="batchpfs40"
)

cursor = db.cursor(buffered=True)
# Home → Login page
@app.route('/')
def home():
    return render_template("register.html")

# Register page
@app.route('/register_page')
def register_page():
    return render_template("register.html")

# Register logic
@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    query = "INSERT INTO users (username,email,password) VALUES (%s,%s,%s)"
    cursor.execute(query, (username, email, password))
    db.commit()

    return render_template('login.html')

# Login logic
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']        # ✅ get email
        password = request.form['password']  # ✅ get password

        query = "SELECT * FROM users WHERE email=%s AND password=%s"
        cursor.execute(query, (email, password))

        user = cursor.fetchone()

        if user:
            session['user_id'] = user[0] 
            return render_template('dashboard.html')  
        else:
            return "Invalid username or password <a href='/login'>LOGIN</a>" 
    
    return render_template('login.html')
        

# Dashboard
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:   # 🔐 check login
        return redirect('/')

    user_id = session['user_id']

    query = "SELECT * FROM notes WHERE user_id=%s"
    cursor.execute(query, (user_id,))
    notes = cursor.fetchall()

    return render_template('dashboard.html', notes=notes)

# Add note
@app.route('/add_note', methods=['POST'])
def add_note():
    title = request.form['title']
    content = request.form['content']
    user_id = session['user_id']

    query = "INSERT INTO notes (title,content,user_id) VALUES (%s,%s,%s)"
    cursor.execute(query, (title, content, user_id))
    db.commit()

    if 'user_id' not in session:
        return redirect('/')

    return redirect('/dashboard')

# Delete note
@app.route('/delete/<int:id>')
def delete(id):
    query = "DELETE FROM notes WHERE id=%s"
    cursor.execute(query, (id,))
    db.commit()

    return redirect('/dashboard')

@app.route('/edit/<int:id>')
def edit(id):

    query = "SELECT * FROM notes WHERE id=%s"
    cursor.execute(query, (id,))
    note = cursor.fetchone()

    return render_template('edit.html', note=note)

@app.route('/update/<int:id>', methods=['POST'])
def update(id):

    title = request.form['title']
    content = request.form['content']

    query = "UPDATE notes SET title=%s, content=%s WHERE id=%s"
    cursor.execute(query, (title, content, id))
    db.commit()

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

app.run(debug=True)
