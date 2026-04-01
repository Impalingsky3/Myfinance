# routes/__init__.py
from routes.auth import auth_bp
from routes.main import main_bp
from routes.transactions import transactions_bp
from routes.categories import categories_bp
from routes.reminders import reminders_bp
from routes.goals import goals_bp
from routes.budget import budget_bp
from routes.analytics import analytics_bp