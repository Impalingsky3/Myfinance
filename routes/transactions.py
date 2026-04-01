from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import get_db
from datetime import date

transactions_bp = Blueprint('transactions', __name__)

@transactions_bp.route('/transactions', methods=['GET', 'POST'])
@login_required
def transactions():
    if request.method == 'POST':
        trans_type = request.form['type']
        amount = float(request.form['amount'])
        category = request.form['category']
        description = request.form.get('description', '')
        trans_date = request.form['date']
        
        conn = get_db()
        c = conn.cursor()
        c.execute('''INSERT INTO transactions (user_id, type, amount, category, description, date)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (current_user.id, trans_type, amount, category, description, trans_date))
        conn.commit()
        conn.close()
        
        flash('Transaction added!', 'success')
        return redirect(url_for('transactions.transactions'))
    
    conn = get_db()
    c = conn.cursor()
    
    filter_type = request.args.get('type', 'all')
    filter_category = request.args.get('category', 'all')
    filter_month = request.args.get('month', 'all')
    
    query = 'SELECT * FROM transactions WHERE user_id = ?'
    params = [current_user.id]
    
    if filter_type != 'all':
        query += ' AND type = ?'
        params.append(filter_type)
    if filter_category != 'all':
        query += ' AND category = ?'
        params.append(filter_category)
    if filter_month != 'all':
        query += ' AND strftime("%Y-%m", date) = ?'
        params.append(filter_month)
    
    query += ' ORDER BY date DESC, created_at DESC LIMIT 100'
    c.execute(query, params)
    transactions_list = c.fetchall()
    
    c.execute('SELECT DISTINCT category FROM transactions WHERE user_id = ?', (current_user.id,))
    categories = c.fetchall()
    c.execute('SELECT DISTINCT strftime("%Y-%m", date) as month FROM transactions WHERE user_id = ? ORDER BY month DESC', (current_user.id,))
    months = c.fetchall()
    
    conn.close()
    
    return render_template('transactions.html', 
                         transactions=transactions_list,
                         categories=categories,
                         months=months,
                         filter_type=filter_type,
                         filter_category=filter_category,
                         filter_month=filter_month,
                         date=date)