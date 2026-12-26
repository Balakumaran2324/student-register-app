from flask import Flask, flash, session, redirect, request, render_template, url_for
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename
from markupsafe import escape

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-change-me")

upload_folder = 'uploads'
app.config['upload_folder'] = upload_folder
os.makedirs(upload_folder, exist_ok=True)

# Allowed Extensions
allowed_extensions =  {'png', 'jpg', 'jpeg', 'pdf', 'doc', 'docx'}

# Check File type
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in allowed_extensions


@app.route('/upload', methods = ['GET', 'POST'])
def upload_file():

    if request.method == 'POST':

        file = request.files['file']

        if file.filename == '':
            flash("No file selected", "warning")
        
        if file and allowed_file(file.filename):

            filepath = os.path.join(app.config['upload_folder'], secure_filename(file.filename))
            file.save(filepath)

            flash(f"Uploaded {file.filename}", "success")
        
        else:
            flash("That file type is not allowed", "danger")
        
    return render_template('upload.html')


# -------------------------------------------------------------
# Create Database
# -------------------------------------------------------------
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT,
            role TEXT DEFAULT 'user'
        )
    ''')

    # Students Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            student_email TEXT,
            course TEXT
        )
    ''')

    conn.commit()
    conn.close()

init_db()

# -------------------------------------------------------------
# Register
# -------------------------------------------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = 'user'

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                (name, email, hashed_password, role)
            )

            conn.commit()
            flash("Register Success", "success")

        except:
            flash("Email Already Exists", "danger")

        conn.close()

    return render_template('register.html')


# -------------------------------------------------------------
# Login
# -------------------------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()

        conn.close()

        if user and check_password_hash(user[3], password):

            session['user_id'] = user[0]
            session['name'] = user[1]
            session['role'] = user[4]

            flash("Login Success", "success")

            return redirect(url_for('dashboard'))

        flash("Wrong Email or Password", "danger")

    return render_template('login.html') 
# ----------------------------------------------------------------------------------------------------  
# Home Page - Students List
# ----------------------------------------------------------------------------------------------------  
@app.route('/')
def home():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    # Students Details
    cursor.execute("SELECT * FROM students")
    student_data = cursor.fetchall()

    # Users Deatils
    cursor.execute("SELECT id, name, email FROM users LIMIT 3")
    users_data = cursor.fetchall()
    conn.close()

    return render_template('home.html', students=student_data, users=users_data)

# ----------------------------------------------------------------------------------------------------  
# Create Students
# ----------------------------------------------------------------------------------------------------  
@app.route('/add', methods = ['GET', 'POST'])
def add():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        course = request.form['course']

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO students (student_name, student_email, course) VALUES (?, ?, ?)",
            (name, email, course)
            )
        conn.commit()
        conn.close()
    
        return redirect(url_for('home'))
    
    return render_template('add.html')

# ---------------------------------------------------------------------------------------------------
# Edit Students
# ----------------------------------------------------------------------------------------------------  
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        course = request.form['course']

        cursor.execute(
            "UPDATE students SET student_name = ?, student_email = ?, course = ? WHERE id = ?",
            (name, email, course, id)

        )
        

        conn.commit()
        conn.close()

        return redirect(url_for('home'))

    cursor.execute("SELECT * FROM students WHERE id = ?", (id,))
    row = cursor.fetchone()

    conn.close()

    return render_template('edit.html', row = row)
  
# ---------------------------------------------------------------------------------------------------
# Delete Student
# ----------------------------------------------------------------------------------------------------  
@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id = ?", (id,))
    flash("Record Deleted", "warning")
    conn.commit()
    conn.close()

    return redirect (url_for('home'))


# ---------------------------------------------------------------------------------------------------
# Parameter Pass 
# ----------------------------------------------------------------------------------------------------  
@app.route('/user/<name>')
def user(name):
    return f"Welcome {escape(name)}"

# ---------------------------------------------------------------------------------------------------
# Dashboard 
# ----------------------------------------------------------------------------------------------------  
@app.route('/dashboard')
def dashboard():
    if 'user_id' in session:
        return render_template('dashboard.html')
    return redirect(url_for('login'))

# ----------------------------------------------------------------------------------------------------
# Logout
# ----------------------------------------------------------------------------------------------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# -----------------------------------------------------------------------------------------------------
# Profile
# ----------------------------------------------------------------------------------------------------
@app.route('/profile')
def profile():
    return render_template('profile.html', name = "Bala")

# ----------------------------------------------------------------------------------------------------
# Users List
# ----------------------------------------------------------------------------------------------------
@app.route('/users')
def users():
    users_list = ["Bala","Hari", "Kumar","Ravi"]
    return render_template('users.html', users = users_list)

# ----------------------------------------------------------------------------------------------------
# About
# ----------------------------------------------------------------------------------------------------
@app.route('/about')
def about():
    return render_template('about.html')

# ----------------------------------------------------------------------------------------------------
# Status
# ----------------------------------------------------------------------------------------------------
@app.route('/status')
def status():
    age = 16
    return render_template('status.html', age = age)

# ------------------------------------------------------------------------------------------------------
# Http Connection Run
if __name__ == '__main__':
    app.run(debug = True)
            

