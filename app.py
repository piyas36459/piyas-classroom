import os
import requests
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from datetime import datetime

app = Flask(__name__)
app.secret_key = "piyas_classroom_secret_key"

# ================= Permanent Database Configuration =================
DATABASE_URL = os.environ.get(
    'DATABASE_URL', 
    'postgresql://my_database_o5yy_user:2lQ26JyhEd5GVzlGomHH4AF74dPSF4LA@dpg-d9pn8degekts739qri10-a/my_database_o5yy'
)

if DATABASE_URL and DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ================= Database Models =================
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    class_name = db.Column(db.String(50), nullable=False, default="Class 10") # NEW CLASS FIELD
    is_approved = db.Column(db.Boolean, default=False)

class Teacher(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    is_approved = db.Column(db.Boolean, default=False)

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    class_name = db.Column(db.String(50), nullable=False, default="Class 10") # NEW CLASS FIELD
    question_text = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.Text, nullable=True)
    option_a = db.Column(db.String(200), nullable=False)
    option_b = db.Column(db.String(200), nullable=False)
    option_c = db.Column(db.String(200), nullable=False)
    option_d = db.Column(db.String(200), nullable=False)
    correct_option = db.Column(db.String(10), nullable=False)

class ExamResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    student_name = db.Column(db.String(100), nullable=False)
    class_name = db.Column(db.String(50), nullable=False, default="Class 10") # NEW CLASS FIELD
    score = db.Column(db.Integer, nullable=False)
    total_questions = db.Column(db.Integer, nullable=False)
    date_submitted = db.Column(db.DateTime, default=datetime.utcnow)

# Auto Migration for new Columns
with app.app_context():
    db.create_all()
    queries = [
        "ALTER TABLE question ADD COLUMN image_url TEXT;",
        "ALTER TABLE student ADD COLUMN class_name VARCHAR(50) DEFAULT 'Class 10';",
        "ALTER TABLE question ADD COLUMN class_name VARCHAR(50) DEFAULT 'Class 10';",
        "ALTER TABLE exam_result ADD COLUMN class_name VARCHAR(50) DEFAULT 'Class 10';"
    ]
    for q in queries:
        try:
            db.session.execute(text(q))
            db.session.commit()
        except Exception:
            db.session.rollback()

# ================= Routes =================

@app.route("/")
def home():
    return render_template("index.html")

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
            password=request.form.get("password"),
            class_name=request.form.get("class_name") # Student Class
        )
        db.session.add(new_student)
        db.session.commit()
        return "<h3>রেজিস্ট্রেশন সফল! Admin এপ্রুভ করলে আপনার ক্লাসের পরীক্ষা দিতে পারবেন।</h3><a href='/student/login'>লগইন পেজে যান</a>"
    return render_template("student_register.html")

@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        student = Student.query.filter_by(username=username, password=password).first()
        if student:
            if not student.is_approved:
                return "<h3>আপনার একাউন্ট এখনো Admin এপ্রুভ করেনি!</h3><a href='/'>হোমে ফিরুন</a>"
            session['student_id'] = student.id
            session['student_name'] = student.name
            session['student_class'] = student.class_name
            return redirect(url_for("student_dashboard"))
        return "<h3>ভুল ইউজারনেম বা পাসওয়ার্ড!</h3><a href='/student/login'>আবার চেষ্টা করুন</a>"
    return render_template("student_login.html")

@app.route("/student/dashboard")
def student_dashboard():
    if 'student_id' not in session:
        return redirect(url_for("student_login"))
    return render_template("student_dashboard.html", student_name=session['student_name'], student_class=session['student_class'])

@app.route("/student/exam", methods=["GET", "POST"])
def student_exam():
    if 'student_id' not in session:
        return redirect(url_for("student_login"))
    
    # Filter questions ONLY for student's class
    student_class = session.get('student_class', 'Class 10')
    questions = Question.query.filter_by(class_name=student_class).all()
    total_time_minutes = len(questions) if len(questions) > 0 else 1
    
    if request.method == "POST":
        score = 0
        total = len(questions)
        for q in questions:
            selected = request.form.get(f"q_{q.id}")
            if selected == q.correct_option:
                score += 1
        
        result = ExamResult(
            student_id=session['student_id'],
            student_name=session['student_name'],
            class_name=student_class,
            score=score,
            total_questions=total
        )
        db.session.add(result)
        db.session.commit()
        return redirect(url_for("student_result"))
        
    return render_template("exam.html", questions=questions, student_name=session['student_name'], student_class=student_class, time_limit=total_time_minutes)

@app.route("/student/result")
def student_result():
    if 'student_id' not in session:
        return redirect(url_for("student_login"))
    results = ExamResult.query.filter_by(student_id=session['student_id']).order_by(ExamResult.date_submitted.desc()).all()
    return render_template("student_result.html", results=results)

@app.route("/student/profile", methods=["GET", "POST"])
def student_profile():
    if 'student_id' not in session:
        return redirect(url_for("student_login"))
    student = Student.query.get(session['student_id'])
    if request.method == "POST":
        student.name = request.form.get("name")
        student.password = request.form.get("password")
        db.session.commit()
        session['student_name'] = student.name
        flash("প্রোফাইল আপডেট হয়েছে!")
    return render_template("student_profile.html", student=student)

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
        return "<h3>রেজিস্ট্রেশন সফল! Admin এপ্রুভ করলে লগইন করতে পারবেন।</h3><a href='/teacher/login'>লগইন পেজে যান</a>"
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
            session['teacher_id'] = teacher.id
            session['teacher_name'] = teacher.name
            return redirect(url_for("teacher_dashboard"))
        return "<h3>ভুল ইউজারনেম বা পাসওয়ার্ড!</h3><a href='/teacher/login'>আবার চেষ্টা করুন</a>"
    return render_template("teacher_login.html")

@app.route("/teacher/dashboard")
def teacher_dashboard():
    if 'teacher_id' not in session:
        return redirect(url_for("teacher_login"))
    return render_template("teacher_dashboard.html", teacher_name=session['teacher_name'])

@app.route("/teacher/add_question", methods=["GET", "POST"])
def add_question():
    if 'teacher_id' not in session:
        return redirect(url_for("teacher_login"))
    if request.method == "POST":
        image_url = None
        file = request.files.get('image_file')
        
        if file and file.filename != '':
            try:
                headers = {'Authorization': 'Client-ID c20b41c0e35fa1f'}
                response = requests.post(
                    'https://api.imgur.com/3/upload',
                    headers=headers,
                    files={'image': file.read()}
                )
                data = response.json()
                if data.get('success'):
                    image_url = data['data']['link']
            except Exception:
                pass

        new_q = Question(
            class_name=request.form.get("class_name"), # Question Class
            question_text=request.form.get("question"),
            image_url=image_url,
            option_a=request.form.get("option_a"),
            option_b=request.form.get("option_b"),
            option_c=request.form.get("option_c"),
            option_d=request.form.get("option_d"),
            correct_option=request.form.get("correct_option")
        )
        db.session.add(new_q)
        db.session.commit()
        flash("প্রশ্নটি সফলভাবে যুক্ত হয়েছে!")
    questions = Question.query.all()
    return render_template("add_question.html", questions=questions)

@app.route("/teacher/delete_question/<int:id>")
def delete_question(id):
    if 'teacher_id' not in session:
        return redirect(url_for("teacher_login"))
    q = Question.query.get(id)
    if q:
        db.session.delete(q)
        db.session.commit()
        flash("প্রশ্নটি সফলভাবে মুছে ফেলা হয়েছে!")
    return redirect(url_for("add_question"))

@app.route("/teacher/leaderboard")
def teacher_leaderboard():
    if 'teacher_id' not in session:
        return redirect(url_for("teacher_login"))
    results = ExamResult.query.order_by(ExamResult.score.desc()).all()
    return render_template("teacher_leaderboard.html", results=results)

@app.route("/teacher/profile", methods=["GET", "POST"])
def teacher_profile():
    if 'teacher_id' not in session:
        return redirect(url_for("teacher_login"))
    teacher = Teacher.query.get(session['teacher_id'])
    if request.method == "POST":
        teacher.name = request.form.get("name")
        teacher.password = request.form.get("password")
        db.session.commit()
        session['teacher_name'] = teacher.name
        flash("প্রোফাইল আপডেট হয়েছে!")
    return render_template("teacher_profile.html", teacher=teacher)

# --- Admin & General Routes ---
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
    p_teachers = Teacher.query.filter_by(is_approved=False).all()
    a_teachers = Teacher.query.filter_by(is_approved=True).all()
    p_students = Student.query.filter_by(is_approved=False).all()
    a_students = Student.query.filter_by(is_approved=True).all()
    return render_template("admin_dashboard.html", p_teachers=p_teachers, a_teachers=a_teachers, p_students=p_students, a_students=a_students)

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

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/courses")
def courses(): return render_template("courses.html")

@app.route("/contact")
def contact(): return render_template("contact.html")

if __name__ == "__main__":
    app.run(debug=True)