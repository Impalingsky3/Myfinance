import sqlite3

def get_db():
    conn = sqlite3.connect('finance.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    c = conn.cursor()
    
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  username TEXT UNIQUE NOT NULL,
                  email TEXT UNIQUE NOT NULL,
                  password TEXT NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  type TEXT NOT NULL,
                  amount REAL NOT NULL,
                  category TEXT NOT NULL,
                  description TEXT,
                  date DATE NOT NULL,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS categories
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  name TEXT NOT NULL,
                  type TEXT NOT NULL,
                  icon TEXT,
                  color TEXT,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS reminders
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  title TEXT NOT NULL,
                  description TEXT,
                  amount REAL,
                  due_date DATE NOT NULL,
                  is_paid BOOLEAN DEFAULT 0,
                  recurring TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS budgets
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  category TEXT NOT NULL,
                  amount REAL NOT NULL,
                  month INTEGER NOT NULL,
                  year INTEGER NOT NULL,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS goals
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_id INTEGER NOT NULL,
                  name TEXT NOT NULL,
                  target_amount REAL NOT NULL,
                  current_amount REAL DEFAULT 0,
                  deadline DATE,
                  color TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  FOREIGN KEY (user_id) REFERENCES users(id))''')
    
    conn.commit()
    conn.close()

def init_categories(user_id):
    conn = get_db()
    c = conn.cursor()
    
    default_categories = [
        ('Salary', 'income', 'salary', '#2ecc71'),
        ('Freelance', 'income', 'freelance', '#3498db'),
        ('Gifts', 'income', 'gift', '#f1c40f'),
        ('Investments', 'income', 'investment', '#9b59b6'),
        ('Food', 'expense', 'food', '#e74c3c'),
        ('Transport', 'expense', 'transport', '#f39c12'),
        ('Housing', 'expense', 'housing', '#16a085'),
        ('Utilities', 'expense', 'utilities', '#e67e22'),
        ('Entertainment', 'expense', 'entertainment', '#e84393'),
        ('Health', 'expense', 'health', '#27ae60'),
        ('Education', 'expense', 'education', '#2980b9'),
        ('Clothing', 'expense', 'clothing', '#8e44ad'),
        ('Communication', 'expense', 'communication', '#1abc9c'),
        ('Sports', 'expense', 'sports', '#e74c3c'),
        ('Pets', 'expense', 'pets', '#f39c12')
    ]
    
    for name, type_, icon, color in default_categories:
        c.execute('INSERT OR IGNORE INTO categories (user_id, name, type, icon, color) VALUES (?, ?, ?, ?, ?)',
                  (user_id, name, type_, icon, color))
    
    conn.commit()
    conn.close()