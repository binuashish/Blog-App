from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db, bcrypt
from app.models.user import User

auth = Blueprint('auth', __name__)


@auth.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    if request.method == 'POST':
        username = request.form['username'].strip()
        email    = request.form['email'].strip()
        password = request.form['password']
        role     = request.form.get('role', 'reader')
        if role not in ['reader', 'author']:
            role = 'reader'

        if User.query.filter_by(username=username).first():
            flash('Username taken.', 'danger'); return render_template('auth/register.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger'); return render_template('auth/register.html')

        pw = bcrypt.generate_password_hash(password).decode('utf-8')
        db.session.add(User(username=username, email=email, password=pw, role=role))
        db.session.commit()
        flash('Account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')


@auth.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    if request.method == 'POST':
        user = User.query.filter_by(email=request.form['email'].strip()).first()
        if user and bcrypt.check_password_hash(user.password, request.form['password']):
            login_user(user)
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(request.args.get('next') or url_for('main.index'))
        flash('Invalid email or password.', 'danger')
    return render_template('auth/login.html')


@auth.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth.route('/profile')
@login_required
def profile():
    return render_template('auth/profile.html')


@auth.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        username = request.form['username'].strip()
        bio      = request.form.get('bio', '').strip()
        new_pw   = request.form.get('new_password', '')

        if username != current_user.username:
            if User.query.filter_by(username=username).first():
                flash('Username taken.', 'danger')
                return render_template('auth/edit_profile.html')
            current_user.username = username
        current_user.bio = bio
        if new_pw:
            current_user.password = bcrypt.generate_password_hash(new_pw).decode('utf-8')
        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('auth/edit_profile.html')
