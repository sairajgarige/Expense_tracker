from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, Response
from utils.auth import register_user, authenticate_user, get_user_by_id
from utils.expense_manager import add_expense, get_expenses, get_expense_by_id, update_expense, delete_expense
from utils.analytics import get_category_data, get_monthly_data, get_trend_data, export_to_csv
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this in production

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        if register_user(name, email, password):
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        else:
            flash('Email already exists.', 'error')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user_id = authenticate_user(email, password)
        if user_id:
            session['user_id'] = user_id
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = get_user_by_id(session['user_id'])
    expenses = get_expenses(session['user_id'], limit=10)
    return render_template('dashboard.html', user=user, expenses=expenses)

@app.route('/add_expense', methods=['POST'])
def add_expense_route():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    amount = float(request.form['amount'])
    category = request.form['category']
    date = request.form['date']
    note = request.form.get('note', '')
    add_expense(session['user_id'], amount, category, date, note)
    flash('Expense added successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/edit_expense/<int:expense_id>', methods=['GET', 'POST'])
def edit_expense(expense_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    expense = get_expense_by_id(expense_id, session['user_id'])
    if not expense:
        flash('Expense not found.', 'error')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        amount = float(request.form['amount'])
        category = request.form['category']
        date = request.form['date']
        note = request.form.get('note', '')
        update_expense(expense_id, session['user_id'], amount, category, date, note)
        flash('Expense updated successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('edit_expense.html', expense=expense)

@app.route('/delete_expense/<int:expense_id>')
def delete_expense_route(expense_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    delete_expense(expense_id, session['user_id'])
    flash('Expense deleted successfully!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/analytics')
def analytics():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    category_data = get_category_data(session['user_id'])
    monthly_data = get_monthly_data(session['user_id'])
    trend_data = get_trend_data(session['user_id'])
    return render_template('analytics.html', category_data=json.dumps(category_data),
                           monthly_data=json.dumps(monthly_data), trend_data=json.dumps(trend_data))

@app.route('/export_csv')
def export_csv():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    csv_data = export_to_csv(session['user_id'])
    if csv_data:
        return Response(csv_data, mimetype='text/csv',
                        headers={'Content-Disposition': 'attachment; filename=expenses.csv'})
    else:
        flash('No expenses to export.', 'error')
        return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)