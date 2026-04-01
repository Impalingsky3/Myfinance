from flask import Flask
from flask_login import LoginManager
from database import init_db
from models import User

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

# Добавляем user_loader декоратор
@login_manager.user_loader
def load_user(user_id):
    from database import get_db
    conn = get_db()
    c = conn.cursor()
    c.execute('SELECT id, username, email FROM users WHERE id = ?', (user_id,))
    user = c.fetchone()
    conn.close()
    if user:
        return User(user[0], user[1], user[2])
    return None

init_db()

from routes.auth import auth_bp
from routes.main import main_bp
from routes.transactions import transactions_bp
from routes.categories import categories_bp
from routes.reminders import reminders_bp
from routes.goals import goals_bp
from routes.budget import budget_bp
from routes.analytics import analytics_bp

app.register_blueprint(auth_bp)
app.register_blueprint(main_bp)
app.register_blueprint(transactions_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(reminders_bp)
app.register_blueprint(goals_bp)
app.register_blueprint(budget_bp)
app.register_blueprint(analytics_bp)

if __name__ == '__main__':
    print("=" * 50)
    print("Application 'My Finance' successfully started")
    print("Go to: http://127.0.0.1:5000")
    print("Register and start managing your finances")
    print("=" * 50)
    app.run(debug=True, host='127.0.0.1', port=5000)