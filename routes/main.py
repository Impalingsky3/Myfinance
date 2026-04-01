from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from database import get_db
from datetime import datetime

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login'))

@main_bp.route('/dashboard')
@login_required
def dashboard():
    today = datetime.now()
    current_month = today.month
    current_year = today.year
    
    conn = get_db()
    c = conn.cursor()
    
    c.execute('''SELECT COALESCE(SUM(amount), 0) FROM transactions 
                 WHERE user_id = ? AND type = 'income' 
                 AND strftime('%m', date) = ? AND strftime('%Y', date) = ?''',
              (current_user.id, f"{current_month:02d}", str(current_year)))
    total_income = c.fetchone()[0]
    
    c.execute('''SELECT COALESCE(SUM(amount), 0) FROM transactions 
                 WHERE user_id = ? AND type = 'expense' 
                 AND strftime('%m', date) = ? AND strftime('%Y', date) = ?''',
              (current_user.id, f"{current_month:02d}", str(current_year)))
    total_expense = c.fetchone()[0]
    
    balance = total_income - total_expense
    
    c.execute('''SELECT category, SUM(amount) as total FROM transactions 
                 WHERE user_id = ? AND type = 'expense' 
                 AND strftime('%m', date) = ? AND strftime('%Y', date) = ?
                 GROUP BY category ORDER BY total DESC LIMIT 5''',
              (current_user.id, f"{current_month:02d}", str(current_year)))
    expense_by_category = c.fetchall()
    
    c.execute('''SELECT * FROM transactions WHERE user_id = ? 
                 ORDER BY date DESC LIMIT 5''', (current_user.id,))
    recent_transactions = c.fetchall()
    
    c.execute('''SELECT * FROM reminders WHERE user_id = ? AND is_paid = 0 
                 AND due_date >= date('now') ORDER BY due_date ASC LIMIT 5''',
              (current_user.id,))
    upcoming_reminders = c.fetchall()
    
    c.execute('''SELECT * FROM goals WHERE user_id = ? 
                 ORDER BY (current_amount / target_amount) DESC LIMIT 3''',
              (current_user.id,))
    goals = c.fetchall()
    
    conn.close()
    
    return render_template('dashboard.html', 
                         total_income=total_income,
                         total_expense=total_expense,
                         balance=balance,
                         expense_by_category=expense_by_category,
                         recent_transactions=recent_transactions,
                         upcoming_reminders=upcoming_reminders,
                         goals=goals)