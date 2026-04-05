from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'smriti-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///smriti.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


# ─── MODELS ───────────────────────────────────────────────────────────────────

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    full_name     = db.Column(db.String(150), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    contact       = db.Column(db.String(20), nullable=True)
    age           = db.Column(db.Integer, nullable=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    language      = db.Column(db.String(10), default='en')
    results       = db.relationship('TestResult', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class TestResult(db.Model):
    __tablename__ = 'test_results'
    id          = db.Column(db.Integer, primary_key=True)
    user_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    test_type   = db.Column(db.String(50), nullable=False)   # mmse, moca, ace3, cdr, image
    score       = db.Column(db.Float, nullable=True)
    max_score   = db.Column(db.Float, nullable=True)
    answers     = db.Column(db.Text, nullable=True)           # JSON string
    completed_at= db.Column(db.DateTime, default=datetime.utcnow)
    language    = db.Column(db.String(10), default='en')


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ─── AUTH ROUTES ──────────────────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        flash('Invalid email or password.', 'danger')
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        full_name  = request.form.get('full_name', '').strip()
        email      = request.form.get('email', '').strip()
        contact    = request.form.get('contact', '').strip()
        age        = request.form.get('age', '').strip()
        password   = request.form.get('password', '')
        confirm    = request.form.get('confirm_password', '')
        if not all([full_name, email, password, confirm]):
            flash('Please fill in all required fields.', 'danger')
        elif password != confirm:
            flash('Passwords do not match.', 'danger')
        elif len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
        elif User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
        else:
            user = User(full_name=full_name, email=email, contact=contact,
                        age=int(age) if age.isdigit() else None)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/feedback')
@login_required
def feedback():
    return render_template('feedback.html')


# ─── TEST ROUTES ──────────────────────────────────────────────────────────────

@app.route('/test/mmse', methods=['GET', 'POST'])
@login_required
def test_mmse():
    lang = request.args.get('lang', session.get('lang', 'en'))
    session['lang'] = lang
    if request.method == 'POST':
        answers = {k: v for k, v in request.form.items() if k != 'csrf_token'}
        score = _score_mmse(answers)
        result = TestResult(user_id=current_user.id, test_type='mmse',
                            score=score, max_score=30,
                            answers=json.dumps(answers), language=lang)
        db.session.add(result)
        db.session.commit()
        return redirect(url_for('result', result_id=result.id))
    return render_template('test_mmse.html', lang=lang)

@app.route('/test/moca', methods=['GET', 'POST'])
@login_required
def test_moca():
    lang = request.args.get('lang', session.get('lang', 'en'))
    session['lang'] = lang
    if request.method == 'POST':
        answers = {k: v for k, v in request.form.items() if k != 'csrf_token'}
        score = _score_moca(answers)
        result = TestResult(user_id=current_user.id, test_type='moca',
                            score=score, max_score=30,
                            answers=json.dumps(answers), language=lang)
        db.session.add(result)
        db.session.commit()
        return redirect(url_for('result', result_id=result.id))
    return render_template('test_moca.html', lang=lang)

@app.route('/test/ace3', methods=['GET', 'POST'])
@login_required
def test_ace3():
    lang = request.args.get('lang', session.get('lang', 'en'))
    session['lang'] = lang
    if request.method == 'POST':
        answers = {k: v for k, v in request.form.items() if k != 'csrf_token'}
        score = _score_ace3(answers)
        result = TestResult(user_id=current_user.id, test_type='ace3',
                            score=score, max_score=100,
                            answers=json.dumps(answers), language=lang)
        db.session.add(result)
        db.session.commit()
        return redirect(url_for('result', result_id=result.id))
    return render_template('test_ace3.html', lang=lang)

@app.route('/test/cdr', methods=['GET', 'POST'])
@login_required
def test_cdr():
    lang = request.args.get('lang', session.get('lang', 'en'))
    session['lang'] = lang
    if request.method == 'POST':
        answers = {k: v for k, v in request.form.items() if k != 'csrf_token'}
        result = TestResult(user_id=current_user.id, test_type='cdr',
                            score=None, max_score=None,
                            answers=json.dumps(answers), language=lang)
        db.session.add(result)
        db.session.commit()
        return redirect(url_for('result', result_id=result.id))
    return render_template('test_cdr.html', lang=lang)

@app.route('/test/image', methods=['GET', 'POST'])
@login_required
def test_image():
    lang = request.args.get('lang', session.get('lang', 'en'))
    session['lang'] = lang
    if request.method == 'POST':
        answers = {k: v for k, v in request.form.items() if k != 'csrf_token'}
        result = TestResult(user_id=current_user.id, test_type='image',
                            score=None, max_score=None,
                            answers=json.dumps(answers), language=lang)
        db.session.add(result)
        db.session.commit()
        return redirect(url_for('result', result_id=result.id))
    return render_template('test_image.html', lang=lang)

@app.route('/result/<int:result_id>')
@login_required
def result(result_id):
    r = TestResult.query.get_or_404(result_id)
    if r.user_id != current_user.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('index'))
    answers = json.loads(r.answers) if r.answers else {}
    return render_template('result.html', result=r, answers=answers)

@app.route('/api/save-test', methods=['POST'])
@login_required
def api_save_test():
    data = request.get_json()
    result = TestResult(
        user_id  = current_user.id,
        test_type= data.get('test_type'),
        score    = data.get('score'),
        max_score= data.get('max_score'),
        answers  = json.dumps(data.get('answers', {})),
        language = data.get('language', 'en')
    )
    db.session.add(result)
    db.session.commit()
    return jsonify({'success': True, 'result_id': result.id})


# ─── SCORING HELPERS ──────────────────────────────────────────────────────────

def _score_mmse(answers):
    score = 0
    now = datetime.now()
    # Orientation time (5 pts)
    if answers.get('year', '').strip() == str(now.year): score += 1
    if answers.get('season', '').strip().lower() == _get_season(now.month): score += 1
    if answers.get('date', '').strip() == str(now.day): score += 1
    if answers.get('day', '').strip().lower() == now.strftime('%A').lower(): score += 1
    if answers.get('month', '').strip().lower() == now.strftime('%B').lower(): score += 1
    # Orientation place (5 pts) – free text, give benefit of doubt if filled
    for field in ['state', 'county', 'town', 'hospital', 'floor']:
        if answers.get(field, '').strip(): score += 1
    # Registration (3 pts)
    words = ['apple', 'penny', 'table']
    for i, w in enumerate(words):
        if answers.get(f'reg_{i}', '').strip().lower() == w: score += 1
    # Attention (5 pts)
    correct_series = [93, 86, 79, 72, 65]
    for i, val in enumerate(correct_series):
        try:
            if int(answers.get(f'att_{i}', '')) == val: score += 1
        except: pass
    # Recall (3 pts)
    for i, w in enumerate(words):
        if answers.get(f'recall_{i}', '').strip().lower() == w: score += 1
    # Language (9 pts) - simplified
    if answers.get('obj1', '').strip().lower() in ['pen', 'pencil']: score += 1
    if answers.get('obj2', '').strip().lower() in ['watch', 'clock']: score += 1
    if answers.get('repetition', '').strip().lower() == 'no ifs, ands, or buts': score += 1
    if answers.get('command', '') == 'Take -> Fold -> Floor': score += 3
    if answers.get('reading', '') == 'yes': score += 1
    if answers.get('writing', '').strip(): score += 1
    if answers.get('drawing', '').strip(): score += 1
    return min(score, 30)

def _score_moca(answers):
    return 0  # MoCA scoring handled client-side; placeholder

def _score_ace3(answers):
    return 0  # ACE-III has complex scoring; placeholder

def _get_season(month):
    if month in [12, 1, 2]: return 'winter'
    if month in [3, 4, 5]:  return 'spring'
    if month in [6, 7, 8]:  return 'summer'
    return 'autumn'


# ─── INIT ─────────────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
