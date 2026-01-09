from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'radiant_event_secret_key' # Secure key for sessions

# Database connection helper
def get_db_connection():
    conn = sqlite3.connect('events.db')
    conn.row_factory = sqlite3.Row
    return conn

# --- ROUTES ---

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    role = request.args.get('role', 'user') # Get role from URL (user/admin)
    if request.method == 'POST':
        identifier = request.form['identifier']
        password = request.form['password']
        role = request.form['role']
        
        db = get_db_connection()
        if role == 'admin':
            user = db.execute('SELECT * FROM admins WHERE email = ? AND password = ?',
                              (identifier, password)).fetchone()
        else:
            user = db.execute('SELECT * FROM users WHERE (email = ? OR phone = ?) AND password = ?',
                              (identifier, identifier, password)).fetchone()
        db.close()

        if user:
            session['user_id'] = user['id']
            session['role'] = role
            session['user_name'] = user['name'] if role == 'user' else 'Admin'
            
            return redirect(url_for('admin_dash' if role == 'admin' else 'user_dash'))
        else:
            flash('Invalid Credentials. Please try again.')
            
    return render_template('login.html', role=role)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        db = get_db_connection()
        try:
            db.execute('''INSERT INTO users (name, dob, age, address, phone, email, password) 
                          VALUES (?, ?, ?, ?, ?, ?, ?)''',
                       (request.form['name'], request.form['dob'], request.form['age'],
                        request.form['address'], request.form['phone'], 
                        request.form['email'], request.form['password']))
            db.commit()
            return redirect(url_for('login', role='user'))
        except sqlite3.IntegrityError:
            flash('Email already registered!')
        finally:
            db.close()
    return render_template('register.html')

@app.route('/user_dash')
def user_dash():
    if 'user_id' not in session or session['role'] != 'user':
        return redirect(url_for('landing'))
    
    db = get_db_connection()
    # Fetch the most recent booking to show status on the dashboard
    last_booking = db.execute('SELECT * FROM bookings WHERE user_id = ? ORDER BY id DESC LIMIT 1',
                              (session['user_id'],)).fetchone()
    db.close()
    return render_template('user_dash.html', user_name=session['user_name'], last_booking=last_booking)

@app.route('/book_event', methods=['GET', 'POST'])
def book_event():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    if request.method == 'POST':
        db = get_db_connection()
        db.execute('''INSERT INTO bookings (user_id, event_type, start_date, end_date, guests) 
                      VALUES (?, ?, ?, ?, ?)''',
                   (session['user_id'], request.form['event_type'], request.form['start_date'],
                    request.form['end_date'], request.form['guests']))
        db.commit()
        db.close()
        return redirect(url_for('user_dash'))
    
    return render_template('book_event.html')

@app.route('/admin_dash')
def admin_dash():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('landing'))

    db = get_db_connection()
    # Join bookings with users to get full details for the admin table
    all_bookings = db.execute('''
        SELECT b.*, u.name as user_name, u.age as user_age, u.phone as user_phone, u.address as user_address
        FROM bookings b JOIN users u ON b.user_id = u.id
        ORDER BY b.id DESC
    ''').fetchall()
    
    all_users = db.execute('SELECT * FROM users').fetchall()
    db.close()
    return render_template('admin_dash.html', all_bookings=all_bookings, all_users=all_users)

@app.route('/admin/validate/<int:booking_id>', methods=['POST'])
def validate_booking(booking_id):
    db = get_db_connection()
    db.execute("UPDATE bookings SET status = 'Accepted' WHERE id = ?", (booking_id,))
    db.commit()
    db.close()
    return redirect(url_for('admin_dash'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('landing'))

if __name__ == '__main__':
    app.run(debug=True)