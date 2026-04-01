from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import get_db

goals_bp = Blueprint('goals', __name__)

@goals_bp.route('/goals', methods=['GET', 'POST'])
@login_required
def goals():
    if request.method == 'POST':
        name = request.form['name']
        target_amount = float(request.form['target_amount'])
        current_amount = float(request.form.get('current_amount', 0))
        deadline = request.form.get('deadline')
        color = request.form.get('color', '#3498db')
        
        conn = get_db()
        c = conn.cursor()
        c.execute('''INSERT INTO goals (user_id, name, target_amount, current_amount, deadline, color)
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (current_user.id, name, target_amount, current_amount, deadline, color))
        conn.commit()
        conn.close()
        
        flash('Goal added!', 'success')
        return redirect(url_for('goals.goals'))
    
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM goals WHERE user_id = ? ORDER BY deadline ASC', (current_user.id,))
    goals_list = c.fetchall()
    conn.close()
    
    return render_template('goals.html', goals=goals_list)

@goals_bp.route('/goals/add_funds/<int:goal_id>', methods=['POST'])
@login_required
def add_funds_to_goal(goal_id):
    amount = float(request.form['amount'])
    
    conn = get_db()
    c = conn.cursor()
    c.execute('UPDATE goals SET current_amount = current_amount + ? WHERE id = ? AND user_id = ?',
              (amount, goal_id, current_user.id))
    conn.commit()
    conn.close()
    
    flash('Funds added to goal!', 'success')
    return redirect(url_for('goals.goals'))

@goals_bp.route('/goals/delete/<int:goal_id>')
@login_required
def delete_goal(goal_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('DELETE FROM goals WHERE id = ? AND user_id = ?', (goal_id, current_user.id))
    conn.commit()
    conn.close()
    flash('Goal deleted!', 'success')
    return redirect(url_for('goals.goals'))