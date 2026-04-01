from flask import Blueprint, render_template
from flask_login import login_required, current_user
from database import get_db
from datetime import datetime, timedelta

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/analytics')
@login_required
def analytics():
    current_month = datetime.now().month
    current_year = datetime.now().year
    
    conn = get_db()
    c = conn.cursor()
    
    months = []
    incomes = []
    expenses = []
    
    for i in range(5, -1, -1):
        month_date = datetime(current_year, current_month, 1) - timedelta(days=30*i)
        month = month_date.month
        year = month_date.year
        month_name = month_date.strftime('%B')
        
        c.execute('''SELECT COALESCE(SUM(amount), 0) FROM transactions 
                     WHERE user_id = ? AND type = 'income' 
                     AND strftime('%m', date) = ? AND strftime('%Y', date) = ?''',
                  (current_user.id, f"{month:02d}", str(year)))
        income = c.fetchone()[0]
        
        c.execute('''SELECT COALESCE(SUM(amount), 0) FROM transactions 
                     WHERE user_id = ? AND type = 'expense' 
                     AND strftime('%m', date) = ? AND strftime('%Y', date) = ?''',
                  (current_user.id, f"{month:02d}", str(year)))
        expense = c.fetchone()[0]
        
        months.append(month_name)
        incomes.append(income)
        expenses.append(expense)
    
    c.execute('''SELECT category, SUM(amount) as total FROM transactions 
                 WHERE user_id = ? AND type = 'expense' 
                 AND strftime('%m', date) = ? AND strftime('%Y', date) = ?
                 GROUP BY category ORDER BY total DESC''',
              (current_user.id, f"{current_month:02d}", str(current_year)))
    expense_by_category = c.fetchall()
    
    c.execute('''SELECT category, SUM(amount) as total FROM transactions 
                 WHERE user_id = ? AND type = 'income' 
                 AND strftime('%m', date) = ? AND strftime('%Y', date) = ?
                 GROUP BY category ORDER BY total DESC''',
              (current_user.id, f"{current_month:02d}", str(current_year)))
    income_by_category = c.fetchall()
    
    c.execute('''SELECT description, amount, date FROM transactions 
                 WHERE user_id = ? AND type = 'expense' 
                 ORDER BY amount DESC LIMIT 10''', (current_user.id,))
    top_expenses = c.fetchall()
    
    conn.close()
    
    return render_template('analytics.html',
                         months=months,
                         incomes=incomes,
                         expenses=expenses,
                         expense_by_category=expense_by_category,
                         income_by_category=income_by_category,
                         top_expenses=top_expenses)