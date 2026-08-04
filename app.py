from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "piyas_classroom_secret_key"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///classroom.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ================= Database Models =================
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    is_approved = db.Column(db.Boolean, default=False)

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    is_approved = db.Column(db.Boolean, default=False)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    question_text = db.Column(db.Text, nullable=False)
    option_a = db.Column(db.String(200), nullable=False)
    option_b = db.Column(db.String(200), nullable=False)
    option_c = db.Column(db.String(200), nullable=False)
    option_d = db.Column(db.String(200), nullable=False)
    correct_option = db.Column(db.String(10), nullable=False)

# NEW: Exam Result Model for Leaderboard
class ExamResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_name = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    date_submitted = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

# ================= Routes =================

@app.route("/")
def home():
    return render_template("index.html")

# --- Leaderboard Route ---
@app.route("/leaderboard")
def leaderboard():
    results = ExamResult.query.order_by(ExamResult.score.desc()).all()
    return render_template("leaderboard.html", results=results)

# --- Student Routes ---
@app.route("/student/register", methods=["GET", "POST"])
def student_register():
    if request.method == "POST":
        username = request.form.get("username")
        if Student.query.filter_by(username=username).first():
            return "<h3>এই ইউজারনেমটি আগেই নেওয়া হয়েছে!</h3><a href='/student/register'>আবার চেষ্টা করুন</a>"
        
        new_student = Student(
            name=request.form.get("name"),
            username=username,
            password=request.form.get("password")
        )
        db.session.add(new_student)
        db.session.commit()
        return "<h3>রেজিস্ট্রেশন সফল! Admin এপ্রুভ করলে পরীক্ষা দিতে পারবেন।</h3><a href='/'>হোম পেজে ফিরুন</a>"
    return render_template("student_register.html")

@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        student = Student.query.filter_by(username=username, password=password).first()
        if student:
            if not student.is_approved:
                return "<h3>আপনার একাউন্ট এখনো Admin এপ্রুভ করেনি বা পারমিশন রিমুভ করা হয়েছে!</h3><a href='/'>হোমে ফিরুন</a>"
            session['student'] = student.name
            return redirect(url_for("exam"))
        return "<h3>ভুল ইউজারনেম বা পাসওয়ার্ড!</h3><a href='/student/login'>আবার চেষ্টা করুন</a>"
    return render_template("student_login.html")

@app.route("/exam", methods=["GET", "POST"])
def exam():
    if 'student' not in session:
        return redirect(url_for("student_login"))
    
    questions = Question.query.all()
    total_time_minutes = len(questions)
    
    if request.method == "POST":
        score = 0
        total = len(questions)
        for q in questions:
            selected = request.form.get(f"q_{q.id}")
            if selected == q.correct_option:
                score += 1
        
        # Save Result to Database
        result = ExamResult(
            student_name=session['student'],
            score=score,
            total_questions=total
        )
        db.session.add(result)
        db.session.commit()
        
        return redirect(url_for("leaderboard"))
        
    return render_template("exam.html", questions=questions, student_name=session['student'], time_limit=total_time_minutes)

# --- Teacher Routes ---
@app.route("/teacher/register", methods=["GET", "POST"])
def teacher_register():
    if request.method == "POST":
        username = request.form.get("username")
        if Teacher.query.filter_by(username=username).first():
            return "<h3>এই ইউজারনেমটি নেওয়া হয়েছে!</h3><a href='/teacher/register'>আবার চেষ্টা করুন</a>"
            
        new_teacher = Teacher(
            name=request.form.get("name"),
            username=username,
            password=request.form.get("password")
        )
        db.session.add(new_teacher)
        db.session.commit()
        return "<h3>রেজিস্ট্রেশন রিকোয়েস্ট সফল! Admin এপ্রুভ করলে লগইন করতে পারবেন।</h3><a href='/'>হোম পেজে ফিরুন</a>"
    return render_template("teacher_register.html")

@app.route("/teacher/login", methods=["GET", "POST"])
def teacher_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        teacher = Teacher.query.filter_by(username=username, password=password).first()
        if teacher:
            if not teacher.is_approved:
                return "<h3>আপনার একাউন্ট এখনো Admin এপ্রুভ করেনি!</h3><a href='/'>হোম পেজে ফিরুন</a>"
            session['teacher'] = teacher.name
            return redirect(url_for("teacher_dashboard"))
        return "<h3>ভুল তথ্য!</h3><a href='/teacher/login'>আবার চেষ্টা করুন</a>"
    return render_template("teacher_login.html")

@app.route("/teacher/dashboard", methods=["GET", "POST"])
def teacher_dashboard():
    if 'teacher' not in session:
        return redirect(url_for("teacher_login"))
    
    if request.method == "POST":
        new_q = Question(
            question_text=request.form.get("question"),
            option_a=request.form.get("option_a"),
            option_b=request.form.get("option_b"),
            option_c=request.form.get("option_c"),
            option_d=request.form.get("option_d"),
            correct_option=request.form.get("correct_option")
        )
        db.session.add(new_q)
        db.session.commit()
        flash("প্রশ্ন যোগ করা হয়েছে!")
        
    questions = Question.query.all()
    results = ExamResult.query.order_by(ExamResult.score.desc()).all() # Teacher can view all scores
    return render_template("teacher_dashboard.html", questions=questions, teacher_name=session['teacher'], results=results)

# --- Admin Routes ---
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("username") == "admin" and request.form.get("password") == "admin123":
            session['admin'] = True
            return redirect(url_for("admin_dashboard"))
        return "<h3>ভুল এডমিন তথ্য!</h3><a href='/admin/login'>আবার চেষ্টা করুন</a>"
    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if 'admin' not in session:
        return redirect(url_for("admin_login"))
    
    pending_teachers = Teacher.query.filter_by(is_approved=False).all()
    approved_teachers = Teacher.query.filter_by(is_approved=True).all()
    
    pending_students = Student.query.filter_by(is_approved=False).all()
    approved_students = Student.query.filter_by(is_approved=True).all()
    
    return render_template("admin_dashboard.html", 
                           p_teachers=pending_teachers, a_teachers=approved_teachers,
                           p_students=pending_students, a_students=approved_students)

@app.route("/admin/approve_teacher/<int:id>")
def approve_teacher(id):
    t = Teacher.query.get(id)
    if t: t.is_approved = True; db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/remove_teacher/<int:id>")
def remove_teacher(id):
    t = Teacher.query.get(id)
    if t: db.session.delete(t); db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/approve_student/<int:id>")
def approve_student(id):
    s = Student.query.get(id)
    if s: s.is_approved = True; db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/remove_student/<int:id>")
def remove_student(id):
    s = Student.query.get(id)
    if s: s.is_approved = False; db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/courses")
def courses(): return render_template("courses.html")

@app.route("/contact")
def contact(): return render_template("contact.html")

if __name__ == "__main__":
    app.run(debug=True)