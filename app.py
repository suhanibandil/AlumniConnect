from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from flask_mail import Mail, Message as MailMessage
from datetime import datetime
import os
import csv
import io


app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///alumni.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Mail configuration (read from environment)
app.config['MAIL_SERVER'] = os.environ.get('MAIL_SERVER')
app.config['MAIL_PORT'] = int(os.environ.get('MAIL_PORT', '0') or 0)
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD')
app.config['MAIL_USE_TLS'] = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
app.config['MAIL_USE_SSL'] = os.environ.get('MAIL_USE_SSL', 'false').lower() == 'true'
app.config['MAIL_DEFAULT_SENDER'] = os.environ.get('MAIL_DEFAULT_SENDER', app.config['MAIL_USERNAME'])

mail = Mail(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


class Alumni(db.Model):
    __tablename__ = 'alumni'
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    graduation_year = db.Column(db.Integer, nullable=False)
    degree = db.Column(db.String(120), nullable=True)
    industry = db.Column(db.String(120), nullable=True)
    current_role = db.Column(db.String(120), nullable=True)
    company = db.Column(db.String(120), nullable=True)
    location = db.Column(db.String(120), nullable=True)
    linkedin = db.Column(db.String(200), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Alumni {self.full_name}>"


class Message(db.Model):
    __tablename__ = 'messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_name = db.Column(db.String(120), nullable=False)
    sender_email = db.Column(db.String(120), nullable=False)
    alumni_id = db.Column(db.Integer, db.ForeignKey('alumni.id'), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    alumni = db.relationship('Alumni', backref=db.backref('messages', lazy=True))


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

    def get_id(self):
        return str(self.id)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def admin_required(view_func):
    from functools import wraps
    @wraps(view_func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if not current_user.is_admin:
            flash('Admin access required.', 'danger')
            return redirect(url_for('home'))
        return view_func(*args, **kwargs)
    return wrapper


@app.before_request
def require_login_for_site():
    # Allow unauthenticated access to login, signup, static files, and CLI commands
    allowed_endpoints = {'login', 'signup', 'static'}
    endpoint = request.endpoint or ''
    if not current_user.is_authenticated and endpoint not in allowed_endpoints:
        # Permit favicon and root redirects to login
        if request.path.startswith('/static'):
            return None
        return redirect(url_for('signup', next=request.url))


@app.route('/')
def home():
    latest_alumni = Alumni.query.order_by(Alumni.created_at.desc()).limit(6).all()
    return render_template('index.html', latest_alumni=latest_alumni)


@app.route('/directory')
def directory():
    q = request.args.get('q', '').strip()
    year = request.args.get('year', '').strip()
    industry = request.args.get('industry', '').strip()

    query = Alumni.query
    if q:
        query = query.filter(Alumni.full_name.ilike(f"%{q}%"))
    if year:
        try:
            year_i = int(year)
            query = query.filter(Alumni.graduation_year == year_i)
        except ValueError:
            pass
    if industry:
        query = query.filter(Alumni.industry.ilike(f"%{industry}%"))

    alumni = query.order_by(Alumni.full_name.asc()).all()
    return render_template('directory.html', alumni=alumni, q=q, year=year, industry=industry)


@app.route('/alumni/new', methods=['GET', 'POST'])
def create_alumni():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        graduation_year = request.form.get('graduation_year', '').strip()
        degree = request.form.get('degree', '').strip()
        industry = request.form.get('industry', '').strip()
        current_role = request.form.get('current_role', '').strip()
        company = request.form.get('company', '').strip()
        location = request.form.get('location', '').strip()
        linkedin = request.form.get('linkedin', '').strip()
        email = request.form.get('email', '').strip()
        bio = request.form.get('bio', '').strip()

        if not full_name or not graduation_year:
            flash('Full name and graduation year are required.', 'danger')
            return render_template('alumni_form.html', alumni=None)
        try:
            graduation_year = int(graduation_year)
        except ValueError:
            flash('Graduation year must be a number.', 'danger')
            return render_template('alumni_form.html', alumni=None)

        alumnus = Alumni(
            full_name=full_name,
            graduation_year=graduation_year,
            degree=degree or None,
            industry=industry or None,
            current_role=current_role or None,
            company=company or None,
            location=location or None,
            linkedin=linkedin or None,
            email=email or None,
            bio=bio or None,
        )
        db.session.add(alumnus)
        db.session.commit()
        flash('Alumni profile created.', 'success')
        return redirect(url_for('directory'))

    return render_template('alumni_form.html', alumni=None)


@app.route('/alumni/<int:alumni_id>')
def view_alumni(alumni_id: int):
    alumnus = Alumni.query.get_or_404(alumni_id)
    return render_template('profile.html', alumni=alumnus)


@app.route('/alumni/<int:alumni_id>/edit', methods=['GET', 'POST'])
def edit_alumni(alumni_id: int):
    alumnus = Alumni.query.get_or_404(alumni_id)
    if request.method == 'POST':
        alumnus.full_name = request.form.get('full_name', alumnus.full_name).strip()
        try:
            alumnus.graduation_year = int(request.form.get('graduation_year', alumnus.graduation_year))
        except ValueError:
            flash('Graduation year must be a number.', 'danger')
            return render_template('alumni_form.html', alumni=alumnus)
        alumnus.degree = request.form.get('degree', '') or None
        alumnus.industry = request.form.get('industry', '') or None
        alumnus.current_role = request.form.get('current_role', '') or None
        alumnus.company = request.form.get('company', '') or None
        alumnus.location = request.form.get('location', '') or None
        alumnus.linkedin = request.form.get('linkedin', '') or None
        alumnus.email = request.form.get('email', '') or None
        alumnus.bio = request.form.get('bio', '') or None
        db.session.commit()
        flash('Alumni profile updated.', 'success')
        return redirect(url_for('view_alumni', alumni_id=alumnus.id))

    return render_template('alumni_form.html', alumni=alumnus)


@app.route('/alumni/<int:alumni_id>/delete', methods=['POST'])
def delete_alumni(alumni_id: int):
    alumnus = Alumni.query.get_or_404(alumni_id)
    db.session.delete(alumnus)
    db.session.commit()
    flash('Alumni profile deleted.', 'info')
    return redirect(url_for('directory'))


@app.route('/connect/<int:alumni_id>', methods=['GET', 'POST'])
def connect(alumni_id: int):
    alumnus = Alumni.query.get_or_404(alumni_id)
    if request.method == 'POST':
        sender_name = request.form.get('sender_name', '').strip()
        sender_email = request.form.get('sender_email', '').strip()
        subject = request.form.get('subject', '').strip()
        body = request.form.get('body', '').strip()
        if not sender_name or not sender_email or not subject or not body:
            flash('All fields are required to send a message.', 'danger')
            return render_template('connect.html', alumni=alumnus)
        msg = Message(
            sender_name=sender_name,
            sender_email=sender_email,
            alumni_id=alumnus.id,
            subject=subject,
            body=body,
        )
        db.session.add(msg)
        db.session.commit()
        # Attempt email delivery if configured and alumni has an email
        sent_email = False
        if alumnus.email and app.config.get('MAIL_SERVER') and app.config.get('MAIL_PORT'):
            try:
                mail_msg = MailMessage(
                    subject=f"[AlumniConnect] {subject}",
                    recipients=[alumnus.email],
                    body=(
                        f"Hello {alumnus.full_name},\n\n"
                        f"You have a new message from {sender_name} ({sender_email}).\n\n"
                        f"Message:\n{body}\n\n"
                        f"— AlumniConnect"
                    ),
                )
                mail.send(mail_msg)
                sent_email = True
            except Exception as e:
                # Keep silent but inform the user
                flash('Stored message, but email delivery failed. Check email settings.', 'info')
        if sent_email:
            flash('Message sent and emailed to alumni.', 'success')
        else:
            flash('Message stored. Email not sent.', 'info')
        return redirect(url_for('view_alumni', alumni_id=alumnus.id))
    return render_template('connect.html', alumni=alumnus)


@app.route('/messages')
def messages():
    msgs = Message.query.order_by(Message.created_at.desc()).all()
    return render_template('messages.html', messages=msgs)


# Authentication routes
from werkzeug.security import generate_password_hash, check_password_hash


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            next_url = request.args.get('next') or url_for('home')
            return redirect(next_url)
        flash('Invalid credentials.', 'danger')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('home'))


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm', '')
        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('signup.html')
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('signup.html')
        if User.query.filter_by(email=email).first():
            flash('An account with this email already exists.', 'danger')
            return render_template('signup.html')
        user = User(email=email, password_hash=generate_password_hash(password), is_admin=False)
        db.session.add(user)
        db.session.commit()
        login_user(user)
        flash('Account created. You are now signed in.', 'success')
        return redirect(url_for('home'))
    return render_template('signup.html')


# Admin dashboard and CSV tools
@app.route('/admin')
@login_required
@admin_required
def admin_index():
    total_alumni = Alumni.query.count()
    total_messages = Message.query.count()
    return render_template('admin/index.html', total_alumni=total_alumni, total_messages=total_messages)


@app.route('/admin/alumni')
@login_required
@admin_required
def admin_alumni_list():
    alumni = Alumni.query.order_by(Alumni.full_name.asc()).all()
    return render_template('admin/alumni_list.html', alumni=alumni)


@app.route('/admin/export/alumni.csv')
@login_required
@admin_required
def export_alumni_csv():
    si = io.StringIO()
    writer = csv.writer(si)
    writer.writerow(['full_name','graduation_year','degree','industry','current_role','company','location','linkedin','email','bio'])
    for a in Alumni.query.order_by(Alumni.full_name.asc()).all():
        writer.writerow([
            a.full_name,
            a.graduation_year,
            a.degree or '',
            a.industry or '',
            a.current_role or '',
            a.company or '',
            a.location or '',
            a.linkedin or '',
            a.email or '',
            (a.bio or '').replace('\n', ' ').strip(),
        ])
    mem = io.BytesIO()
    mem.write(si.getvalue().encode('utf-8'))
    mem.seek(0)
    return send_file(mem, mimetype='text/csv', as_attachment=True, download_name='alumni.csv')


@app.route('/admin/import/alumni', methods=['GET', 'POST'])
@login_required
@admin_required
def import_alumni_csv():
    if request.method == 'POST':
        file = request.files.get('file')
        if not file:
            flash('Please choose a CSV file.', 'danger')
            return redirect(request.url)
        try:
            stream = io.StringIO(file.stream.read().decode('utf-8'))
            reader = csv.DictReader(stream)
            count = 0
            for row in reader:
                if not row.get('full_name') or not row.get('graduation_year'):
                    continue
                try:
                    year_i = int(row.get('graduation_year'))
                except Exception:
                    continue
                alum = Alumni(
                    full_name=row.get('full_name').strip(),
                    graduation_year=year_i,
                    degree=(row.get('degree') or '').strip() or None,
                    industry=(row.get('industry') or '').strip() or None,
                    current_role=(row.get('current_role') or '').strip() or None,
                    company=(row.get('company') or '').strip() or None,
                    location=(row.get('location') or '').strip() or None,
                    linkedin=(row.get('linkedin') or '').strip() or None,
                    email=(row.get('email') or '').strip() or None,
                    bio=(row.get('bio') or '').strip() or None,
                )
                db.session.add(alum)
                count += 1
            db.session.commit()
            flash(f'Imported {count} alumni.', 'success')
            return redirect(url_for('admin_alumni_list'))
        except Exception as e:
            flash('Failed to import CSV. Ensure header names are correct.', 'danger')
            return redirect(request.url)
    return render_template('admin/import.html')


@app.cli.command('init-db')
def init_db_command():
    """Initialize the database tables."""
    db.create_all()
    print('Initialized the database.')


@app.cli.command('seed-db')
def seed_db_command():
    """Seed the database with sample alumni and messages."""
    if Alumni.query.count() == 0:
        alumni_samples = [
            Alumni(full_name='Aisha Khan', graduation_year=2016, degree='BSc Computer Science', industry='Technology', current_role='Software Engineer', company='TechNova', location='Lahore, PK', linkedin='https://www.linkedin.com/in/aishak', email='aisha@example.com', bio='Passionate about backend systems and mentoring.'),
            Alumni(full_name='John Mensah', graduation_year=2014, degree='MBA', industry='Finance', current_role='Analyst', company='FinEdge', location='Accra, GH', linkedin='https://www.linkedin.com/in/jmensah', email='john@example.com', bio='Finance professional helping startups.'),
            Alumni(full_name='Priya Nair', graduation_year=2018, degree='BA Media', industry='Marketing', current_role='Growth Marketer', company='BrightWave', location='Bangalore, IN', linkedin='https://www.linkedin.com/in/priyanair', email='priya@example.com', bio='Focused on brand storytelling.'),
        ]
        for a in alumni_samples:
            db.session.add(a)
        db.session.commit()
    print('Seeded the database.')


@app.cli.command('create-admin')
def create_admin_command():
    """Create an admin user using env ADMIN_EMAIL and ADMIN_PASSWORD."""
    admin_email = os.environ.get('ADMIN_EMAIL')
    admin_password = os.environ.get('ADMIN_PASSWORD')
    if not admin_email or not admin_password:
        print('Set ADMIN_EMAIL and ADMIN_PASSWORD environment variables.')
        return
    if User.query.filter_by(email=admin_email.lower()).first():
        print('Admin already exists.')
        return
    user = User(email=admin_email.lower(), password_hash=generate_password_hash(admin_password), is_admin=True)
    db.session.add(user)
    db.session.commit()
    print('Admin user created.')


if __name__ == '__main__':
    with app.app_context():
        if not os.path.exists('alumni.db'):
            db.create_all()
    app.run(debug=True)


