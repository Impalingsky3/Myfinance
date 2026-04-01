from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import get_db
from datetime import datetime, timedelta, date

reminders_bp = Blueprint('reminders', __name__)

@reminders_bp.route('/reminders', methods=['GET', 'POST'])
@login_required
def reminders():
    if request.method == 'POST':
        title = request.form['title']
        description = request.form.get('description', '')
        amount = float(request.form['amount']) if request.form.get('amount') else None
        due_date = request.form['due_date']
        recurring = request.form.get('recurring', 'none')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute('''INSERT INTO reminders (user_id, title, description, amount, due_date, recurring)
                         VALUES (?, ?, ?, ?, ?, ?)''',
                      (current_user.id, title, description, amount, due_date, recurring))
        conn.commit()
        conn.close()
        
        flash('Reminder added!', 'success')
        return redirect(url_for('reminders.reminders'))
    
    conn = get_db()
    cursor = conn.cursor()
    
    status = request.args.get('status', 'active')
    if status == 'active':
        cursor.execute('''SELECT * FROM reminders WHERE user_id = ? AND is_paid = 0 
                         ORDER BY due_date ASC''', (current_user.id,))
    elif status == 'paid':
        cursor.execute('''SELECT * FROM reminders WHERE user_id = ? AND is_paid = 1 
                         ORDER BY due_date DESC''', (current_user.id,))
    else:
        cursor.execute('''SELECT * FROM reminders WHERE user_id = ? 
                         ORDER BY due_date ASC''', (current_user.id,))
    
    reminders_list = cursor.fetchall()
    conn.close()
     
    return render_template('reminders.html', reminders=reminders_list, status=status, date=date)