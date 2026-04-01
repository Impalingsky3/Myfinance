from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from database import get_db

categories_bp = Blueprint('categories', __name__)

@categories_bp.route('/categories', methods=['GET', 'POST'])
@login_required
def categories():
    if request.method == 'POST':
        name = request.form['name']
        type_ = request.form['type']
        icon = request.form.get('icon', 'default')
        color = request.form.get('color', '#3498db')
        
        conn = get_db()
        c = conn.cursor()
        c.execute('INSERT INTO categories (user_id, name, type, icon, color) VALUES (?, ?, ?, ?, ?)',
                  (current_user.id, name, type_, icon, color))
        conn.commit()
        conn.close()
        
        flash('Category added!', 'success')
        return redirect(url_for('categories.categories'))
    
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT * FROM categories WHERE user_id = ? ORDER BY type, name', (current_user.id,))
    categories_list = c.fetchall()
    conn.close()
    
    return render_template('categories.html', categories=categories_list)

@categories_bp.route('/categories/delete/<int:cat_id>')
@login_required
def delete_category(cat_id):
    conn = get_db()
    c = conn.cursor()
    c.execute('DELETE FROM categories WHERE id = ? AND user_id = ?', (cat_id, current_user.id))
    conn.commit()
    conn.close()
    flash('Category deleted!', 'success')
    return redirect(url_for('categories.categories'))