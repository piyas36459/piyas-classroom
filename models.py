from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# ১. সাধারণ স্টুডেন্ট ও টিচারদের অ্যাকাউন্ট ও পারমিশন টেবিল
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), default='student')  # 'teacher' অথবা 'student'
    is_approved = db.Column(db.Boolean, default=False) # অ্যাডমিন পারমিশন দিয়েছে কিনা (True/False)

# ২. প্রশ্ন ব্যাংক টেবিল
class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_text = db.Column(db.String(500), nullable=False)
    option_1 = db.Column(db.String(200), nullable=False)
    option_2 = db.Column(db.String(200), nullable=False)
    option_3 = db.Column(db.String(200), nullable=False)
    option_4 = db.Column(db.String(200), nullable=False)
    correct_option = db.Column(db.Integer, nullable=False)

# ৩. রেজাল্ট টেবিল
class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    student_id = db.Column(db.String(50), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)

# ৪. মেইন অ্যাডমিন টেবিল
class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)