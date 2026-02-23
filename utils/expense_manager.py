from utils.db_helper import get_db_connection
import sqlite3

def add_expense(user_id, amount, category, date, note):
    """Add a new expense."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO expenses (user_id, amount, category, date, note) VALUES (?, ?, ?, ?, ?)',
                   (user_id, amount, category, date, note))
    conn.commit()
    conn.close()

def get_expenses(user_id, limit=None):
    """Get all expenses for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    if limit:
        cursor.execute('SELECT * FROM expenses WHERE user_id = ? ORDER BY date DESC LIMIT ?',
                       (user_id, limit))
    else:
        cursor.execute('SELECT * FROM expenses WHERE user_id = ? ORDER BY date DESC', (user_id,))
    expenses = cursor.fetchall()
    conn.close()
    return expenses

def get_expense_by_id(expense_id, user_id):
    """Get a specific expense by ID for a user."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM expenses WHERE expense_id = ? AND user_id = ?',
                   (expense_id, user_id))
    expense = cursor.fetchone()
    conn.close()
    return expense

def update_expense(expense_id, user_id, amount, category, date, note):
    """Update an existing expense."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE expenses SET amount = ?, category = ?, date = ?, note = ? WHERE expense_id = ? AND user_id = ?',
                   (amount, category, date, note, expense_id, user_id))
    conn.commit()
    conn.close()

def delete_expense(expense_id, user_id):
    """Delete an expense."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM expenses WHERE expense_id = ? AND user_id = ?',
                   (expense_id, user_id))
    conn.commit()
    conn.close()