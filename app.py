# Online Quiz Platform Flask App
from flask import Flask, render_template, redirect, url_for, flash, session, request
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, QuizResult
from forms import RegistrationForm, LoginForm
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def index():
    return render_template('index.html', title='Online Quiz Platform')


@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash("Registration successful! You can now log in.", "success")
        return redirect(url_for('login'))
    return render_template('register.html', form=form, title="Register")


@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        flash("Invalid username or password", "danger")
    return render_template('login.html', form=form, title="Login")


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for('index'))


@app.route('/dashboard')
@login_required
def dashboard():
    results = QuizResult.query.filter_by(user_id=current_user.id).all()
    return render_template('results.html', results=results, title="Your Dashboard")


@app.route('/quiz', methods=['GET', 'POST'])
@login_required
def quiz():
    questions = {
        "What is the capital of France?": "Paris",
        "Which planet is known as the Red Planet?": "Mars",
        "What is 5 + 7?": "12"
    }
    if request.method == 'POST':
        score = 0
        for q, ans in questions.items():
            user_ans = request.form.get(q)
            if user_ans and user_ans.strip().lower() == ans.lower():
                score += 1
        result = QuizResult(user_id=current_user.id, score=score)
        db.session.add(result)
        db.session.commit()
        flash(f"You completed the quiz! Your score: {score}", "success")
        return redirect(url_for('dashboard'))
    return render_template('quiz.html', questions=questions, title="Quiz")


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
