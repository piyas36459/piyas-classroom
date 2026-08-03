from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from models import db, Question, Result, Admin

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exam.db'
app.config['SECRET_KEY'] = 'piyas-classroom-secret-key-123'

db.init_app(app)

with app.app_context():
    db.create_all()
    # Default Admin (Username: admin, Password: admin123)
    if not Admin.query.filter_by(username="admin").first():
        default_admin = Admin(username="admin", password="admin123")
        db.session.add(default_admin)
        db.session.commit()

# ================= Student Routes =================
# ================= Dashboard / Home Route =================
# ================= Dashboard & Student Routes =================
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login")
def student_login():
    return render_template("login.html")

@app.route("/start_exam", methods=["POST"])
def start_exam():
    session['student_name'] = request.form.get("student_name")
    session['student_id'] = request.form.get("student_id")
    return redirect(url_for("exam"))

@app.route("/exam")
def exam():
    if not session.get('student_name'):
        return redirect(url_for("index"))
    return render_template("exam.html", 
                           student_name=session.get('student_name'), 
                           student_id=session.get('student_id'))

@app.route("/questions")
def get_questions():
    questions = Question.query.all()
    output = []
    for q in questions:
        output.append({
            "id": q.id,
            "question": q.question_text,
            "options": [q.option_1, q.option_2, q.option_3, q.option_4],
            "answer": q.correct_option
        })
    return jsonify(output)

@app.route("/save_result", methods=["POST"])
def save_result():
    student_name = request.form.get("student_name")
    student_id = request.form.get("student_id")
    score = int(request.form.get("score", 0))
    total = int(request.form.get("total", 0))

    new_result = Result(
        student_name=student_name,
        student_id=student_id,
        score=score,
        total=total
    )
    db.session.add(new_result)
    db.session.commit()
    return jsonify({"message": "Result saved successfully!"})

@app.route("/result")
def result():
    return render_template("result.html")

# ================= Admin Routes =================
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        admin = Admin.query.filter_by(username=username, password=password).first()
        if admin:
            session['admin_logged_in'] = True
            return redirect(url_for("admin_dashboard"))
        else:
            return render_template("teachers_login.html", error="Invalid Credentials!")
    return render_template("teachers_login.html")

@app.route("/admin")
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))
    questions = Question.query.all()
    results = Result.query.all()
    return render_template("admin.html", questions=questions, results=results)

@app.route("/admin/add_question", methods=["POST"])
def add_question():
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))
    new_q = Question(
        question_text=request.form.get("question_text"),
        option_1=request.form.get("option_1"),
        option_2=request.form.get("option_2"),
        option_3=request.form.get("option_3"),
        option_4=request.form.get("option_4"),
        correct_option=int(request.form.get("correct_option"))
    )
    db.session.add(new_q)
    db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/delete_question/<int:q_id>")
def delete_question(q_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))
    q = Question.query.get(q_id)
    if q:
        db.session.delete(q)
        db.session.commit()
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/logout")
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for("admin_login"))
# ==========================================
# TEACHER & ADMIN QUESTION MANAGEMENT
# ==========================================

# ১. টিচার বা অ্যাডমিন প্রশ্ন যোগ করার রাউট
@app.route("/add_question", methods=["POST"])
def add_question():
    if not session.get('admin_logged_in') and not session.get('teacher_logged_in'):
        return redirect(url_for("admin_login"))
        
    question_text = request.form.get("question_text")
    option_1 = request.form.get("option_1")
    option_2 = request.form.get("option_2")
    option_3 = request.form.get("option_3")
    option_4 = request.form.get("option_4")
    correct_option = request.form.get("correct_option")

    new_q = Question(
        question_text=question_text,
        option_1=option_1,
        option_2=option_2,
        option_3=option_3,
        option_4=option_4,
        correct_option=correct_option
    )
    db.session.add(new_q)
    db.session.commit()
    
    if session.get('teacher_logged_in'):
        return redirect(url_for("teacher_dashboard"))
    return redirect(url_for("admin_dashboard"))


# ২. টিচার বা অ্যাডমিন প্রশ্ন ডিলিট করার রাউট
@app.route("/delete_question/<int:q_id>")
def delete_question(q_id):
    if not session.get('admin_logged_in') and not session.get('teacher_logged_in'):
        return redirect(url_for("admin_login"))

    q = Question.query.get(q_id)
    if q:
        db.session.delete(q)
        db.session.commit()

    if session.get('teacher_logged_in'):
        return redirect(url_for("teacher_dashboard"))
    return redirect(url_for("admin_dashboard"))


# ==========================================
# ADMIN USER CONTROL (Approve/Block/Delete)
# ==========================================

# ৩. স্টুডেন্ট/টিচারকে পারমিশন দেওয়া বা বন্ধ করা (Block/Approve)
@app.route("/admin/toggle_approval/<int:user_id>")
def toggle_approval(user_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))
    
    user = User.query.get(user_id)
    if user:
        user.is_approved = not user.is_approved  # Toggle True <-> False
        db.session.commit()
    return redirect(url_for("admin_dashboard"))

# ৪. স্টুডেন্ট/টিচারকে স্থায়ীভাবে রিমুভ (Delete) করা
@app.route("/admin/delete_user/<int:user_id>")
def delete_user(user_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for("admin_login"))
    
    user = User.query.get(user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
    return redirect(url_for("admin_dashboard"))
# ==========================================
# TEACHER LOGIN & DASHBOARD
# ==========================================
@app.route("/teacher/login", methods=["GET", "POST"])
def teacher_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        user = User.query.filter_by(username=username, password=password, role='teacher').first()
        
        if user:
            if not user.is_approved:
                return "আপনার অ্যাকাউন্টটি এখনো অ্যাডমিন অনুমোদিত নয়! অপেক্ষা করুন।"
            
            session['teacher_logged_in'] = True
            session['teacher_name'] = user.username
            return redirect(url_for("teacher_dashboard"))
        else:
            return "ভুল ইউজারনেম/পাসওয়ার্ড অথবা আপনি টিচার হিসেবে নিবন্ধিত নন!"
            
    return render_template("teacher_login.html")


@app.route("/teacher/dashboard")
def teacher_dashboard():
    if not session.get('teacher_logged_in'):
        return redirect(url_for("teacher_login"))
        
    questions = Question.query.all()
    return render_template("teacher_dashboard.html", questions=questions)


@app.route("/teacher/logout")
def teacher_logout():
    session.pop('teacher_logged_in', None)
    session.pop('teacher_name', None)
    return redirect(url_for("teacher_login"))

if __name__ == "__main__":
    app.run(debug=True)