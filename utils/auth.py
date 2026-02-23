from werkzeug.security import generate_password_hash, check_password_hash
from utils.db_helper import get_db_connection
import sqlite3

def register_user(name, email, password):
    """Register a new user."""
    password_hash = generate_password_hash(password)
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)',
                       (name, email, password_hash))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # Email already exists
    finally:
        conn.close()

def authenticate_user(email, password):
    """Authenticate a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT user_id, password_hash FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    if user and check_password_hash(user['password_hash'], password):
        return user['user_id']
    return None

def get_user_by_id(user_id):
    """Get user details by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT name, email FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user