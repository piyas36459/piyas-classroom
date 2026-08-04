from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "piyas_classroom_secret_key"

# 1. Main Dashboard Route
@app.route("/")
def home():
    return render_template("index.html")

# 2. Student Login Route
@app.route("/student/login", methods=["GET", "POST"])
def student_login():
    if request.method == "POST":
        student_name = request.form.get("name")
        student_id = request.form.get("student_id")
        session['student'] = student_name
        return f"<h2>Welcome {student_name}! (Student Dashboard & Exam Panel)</h2><a href='/'>Back to Home</a>"
    return render_template("student_login.html")

# 3. Teacher Login Route
@app.route("/teacher/login", methods=["GET", "POST"])
def teacher_login():
    if request.method == "POST":
        teacher_id = request.form.get("teacher_id")
        password = request.form.get("password")
        if password == "teacher123":  # Demo Password
            session['teacher'] = teacher_id
            return f"<h2>Welcome Teacher {teacher_id}! (Question & Answer Panel)</h2><a href='/'>Back to Home</a>"
        return "Invalid Credentials! <a href='/teacher/login'>Try again</a>"
    return render_template("teacher_login.html")

# 4. Admin Login Route
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == "admin" and password == "admin123":  # Demo Admin Credentials
            session['admin'] = username
            return "<h2>Welcome Admin! (User Management & Content Control Panel)</h2><a href='/'>Back to Home</a>"
        return "Invalid Admin Credentials! <a href='/admin/login'>Try again</a>"
    return render_template("admin_login.html")

# 5. Purchase Course Route
@app.route("/courses")
def courses():
    return render_template("courses.html")

# 6. Contact Us Route
@app.route("/contact")
def contact():
    return render_template("contact.html")

if __name__ == "__main__":
    app.run(debug=True)