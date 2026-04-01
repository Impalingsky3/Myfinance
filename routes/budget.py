from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import get_db
from datetime import datetime

budget_bp = Blueprint('budget', __name__)

@budget_bp.route('/budget', methods=['GET', 'POST'])
@login_required
def budget():
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    if request.method == 'POST':
        category = request.form['category']
        amount = float(request.form['amount'])
        
        conn = get_db()
        c = conn.cursor()
        c.execute('''INSERT OR REPLACE INTO budgets (user_id, category, amount, month, year)
                     VALUES (?, ?, ?, ?, ?)''',
                  (current_user.id, category, amount, current_month, current_year))
        conn.commit()
        conn.close()
        
        flash('Budget set!', 'success')
        return redirect(url_for('budget.budget'))
    
    conn = get_db()
    c = conn.cursor()
    
    c.execute('''SELECT * FROM budgets WHERE user_id = ? AND month = ? AND year = ?''',
              (current_user.id, current_month, current_year))
    budgets_list = c.fetchall()
    
    c.execute('''SELECT category, COALESCE(SUM(amount), 0) as total FROM transactions 
                 WHERE user_id = ? AND type = 'expense' 
                 AND strftime('%m', date) = ? AND strftime('%Y', date) = ?
                 GROUP BY category''',
              (current_user.id, f"{current_month:02d}", str(current_year)))
    actual_expenses = {row[0]: row[1] for row in c.fetchall()}
    
    c.execute('SELECT name FROM categories WHERE user_id = ? AND type = "expense"', (current_user.id,))
    categories_list = c.fetchall()
    
    conn.close()
    
    return render_template('budget.html', 
                         budgets=budgets_list,
                         actual_expenses=actual_expenses,
                         categories=categories_list,
                         current_month=current_month,
                         current_year=current_year)