from flask import render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from app.blueprints.auth import auth_bp
from app.models.db import get_user_by_email, create_user


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        # Basic validation
        if not name or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('register.html')

        # Check if email already exists
        existing = get_user_by_email(email)
        if existing:
            flash('An account with that email already exists.', 'error')
            return render_template('register.html')

        # Create account
        password_hash = generate_password_hash(password)
        create_user(name, email, password_hash)

        flash('Account created successfully. Please log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not email or not password:
            flash('Please enter your email and password.', 'error')
            return render_template('login.html')

        user = get_user_by_email(email)

        if not user or not check_password_hash(user['password_hash'], password):
            flash('Invalid email or password.', 'error')
            return render_template('login.html')

        # Save user to session
        session['user_id'] = user['id']
        session['user_name'] = user['name']

        flash(f"Welcome back, {user['name']}!", 'success')

        # If they were going to checkout, send them back there
        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)

        return redirect(url_for('main.home'))

    return render_template('login.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('main.home'))
