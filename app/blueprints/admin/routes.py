import os
from flask import render_template, request, redirect, url_for, session, flash, current_app
from werkzeug.security import check_password_hash
from werkzeug.utils import secure_filename
from app.blueprints.admin import admin_bp
from app.models.db import (
    get_admin_by_email, get_all_products, get_product_by_id,
    create_product, update_product, delete_product,
    get_all_orders, get_order_by_id, get_order_items,
    update_order_status, get_dashboard_stats,
    approve_request, reject_request, get_pending_requests
)


def admin_required(f):
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_id'):
            flash('Admin access required.', 'error')
            return redirect(url_for('admin.login'))
        if session.get('user_id'):
            flash('Please log out of your customer account first.', 'error')
            return redirect(url_for('main.home'))
        admin = get_admin_by_email(session.get('admin_email', ''))
        if not admin:
            session.clear()
            flash('Session expired. Please log in again.', 'error')
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    return ('.' in filename and
            filename.rsplit('.', 1)[1].lower()
            in current_app.config['ALLOWED_EXTENSIONS'])


@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        admin = get_admin_by_email(email)
        if not admin or not check_password_hash(admin['password_hash'], password):
            flash('Invalid admin credentials.', 'error')
            return render_template('admin_login.html')
        session.clear()
        session.permanent = True
        session['admin_id'] = admin['id']@admin_bp.route(
            '/login', methods=['GET', 'POST'])


def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        admin = get_admin_by_email(email)

        if admin:
            from werkzeug.security import check_password_hash
            result = check_password_hash(admin['password_hash'], password)
            print(f"Email: {email}")
            print(f"Password entered: {password}")
            print(f"Check result: {result}")
        else:
            print(f"No admin found with email: {email}")

        if not admin or not check_password_hash(admin['password_hash'], password):
            flash('Invalid admin credentials.', 'error')
            return render_template('admin_login.html')

        session.clear()
        session.permanent = True
        session['admin_id'] = admin['id']
        session['admin_name'] = admin['name']
        session['admin_email'] = admin['email']
        return redirect(url_for('admin.dashboard'))

    return render_template('admin_login.html')
    session['admin_name'] = admin['name']
    session['admin_email'] = admin['email']
    return redirect(url_for('admin.dashboard'))
    return render_template('admin_login.html')


@admin_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('admin.login'))


@admin_bp.route('/')
@admin_required
def dashboard():
    stats = get_dashboard_stats()
    return render_template('dashboard.html', stats=stats)


@admin_bp.route('/products')
@admin_required
def products():
    items = get_all_products()
    return render_template('products.html', products=items)


@admin_bp.route('/products/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', '0')
        category = request.form.get('category', "Men's Wear")
        is_featured = 1 if request.form.get('is_featured') else 0
        image_url = None
        if not name or not price:
            flash('Product name and price are required.', 'error')
            return render_template('add_product.html')
        file = request.files.get('image')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(
                current_app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)
            image_url = f'uploads/{filename}'
        create_product(name, description, float(price),
                       image_url, category, is_featured)
        flash('Product added successfully.', 'success')
        return redirect(url_for('admin.products'))
    return render_template('add_product.html')


@admin_bp.route('/products/edit/<int:product_id>', methods=['GET', 'POST'])
@admin_required
def edit_product(product_id):
    product = get_product_by_id(product_id)
    if not product:
        flash('Product not found.', 'error')
        return redirect(url_for('admin.products'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        price = request.form.get('price', '0')
        category = request.form.get('category', "Men's Wear")
        is_featured = 1 if request.form.get('is_featured') else 0
        image_url = product['image_url']
        file = request.files.get('image')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(
                current_app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)
            image_url = f'uploads/{filename}'
        update_product(product_id, name, description, float(price),
                       image_url, category, is_featured)
        flash('Product updated successfully.', 'success')
        return redirect(url_for('admin.products'))
    return render_template('edit_product.html', product=product)


@admin_bp.route('/products/delete/<int:product_id>', methods=['POST'])
@admin_required
def delete_product_route(product_id):
    delete_product(product_id)
    flash('Product deleted.', 'success')
    return redirect(url_for('admin.products'))


@admin_bp.route('/orders')
@admin_required
def orders():
    all_orders = get_all_orders()
    return render_template('orders.html', orders=all_orders)


@admin_bp.route('/orders/<int:order_id>')
@admin_required
def order_detail(order_id):
    order = get_order_by_id(order_id)
    items = get_order_items(order_id)
    if not order:
        flash('Order not found.', 'error')
        return redirect(url_for('admin.orders'))
    return render_template('order_detail.html', order=order, items=items)


@admin_bp.route('/orders/<int:order_id>/status', methods=['POST'])
@admin_required
def update_status(order_id):
    status = request.form.get('status')
    valid_statuses = ('pending_request', 'reviewed', 'approved', 'deposit_paid',
                      'in_production', 'ready', 'delivered', 'cancelled')
    if status not in valid_statuses:
        flash('Invalid status.', 'error')
        return redirect(url_for('admin.order_detail', order_id=order_id))
    success, message = update_order_status(order_id, status)
    if success:
        flash(message, 'success')
    else:
        flash(message, 'error')
    return redirect(url_for('admin.order_detail', order_id=order_id))


@admin_bp.route('/requests')
@admin_required
def requests():
    pending = get_pending_requests()
    return render_template('requests.html', requests=pending)


@admin_bp.route('/requests/<int:order_id>/approve', methods=['POST'])
@admin_required
def approve(order_id):
    deposit_amount = request.form.get('deposit_amount', '0').strip()
    admin_notes = request.form.get('admin_notes', '').strip()
    if not deposit_amount or float(deposit_amount) <= 0:
        flash('Please set a valid deposit amount.', 'error')
        return redirect(url_for('admin.order_detail', order_id=order_id))
    approve_request(order_id, float(deposit_amount), admin_notes)
    flash(
        f'Request #{order_id} approved. Deposit set to ₦{float(deposit_amount):,.0f}.', 'success')
    return redirect(url_for('admin.order_detail', order_id=order_id))


@admin_bp.route('/requests/<int:order_id>/reject', methods=['POST'])
@admin_required
def reject(order_id):
    admin_notes = request.form.get('admin_notes', '').strip()
    reject_request(order_id, admin_notes)
    flash(f'Request #{order_id} has been rejected.', 'success')
    return redirect(url_for('admin.orders'))
