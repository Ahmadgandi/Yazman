import mysql.connector
from flask import current_app


def get_connection():
    """Open and return a fresh MySQL connection."""
    return mysql.connector.connect(
        host=current_app.config['DB_HOST'],
        user=current_app.config['DB_USER'],
        password=current_app.config['DB_PASSWORD'],
        database=current_app.config['DB_NAME'],
        port=current_app.config['DB_PORT'],
        charset='utf8mb4'
    )


# ----------------------------------------------------------------
# PRODUCTS
# ----------------------------------------------------------------

def get_all_products():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM products
        WHERE is_active = 1
        ORDER BY created_at DESC
    """)
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return products


def get_featured_products():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM products
        WHERE is_featured = 1 AND is_active = 1
        ORDER BY created_at DESC
    """)
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return products


def get_product_by_id(product_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM products
        WHERE id = %s AND is_active = 1
    """, (product_id,))
    product = cursor.fetchone()
    cursor.close()
    conn.close()
    return product


def get_products_by_category(category):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM products
        WHERE category = %s AND is_active = 1
        ORDER BY created_at DESC
    """, (category,))
    products = cursor.fetchall()
    cursor.close()
    conn.close()
    return products


def create_product(name, description, price, image_url, category, is_featured):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO products (name, description, price, image_url, category, is_featured)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (name, description, price, image_url, category, is_featured))
    conn.commit()
    product_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return product_id


def update_product(product_id, name, description, price, image_url, category, is_featured):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE products
        SET name=%s, description=%s, price=%s, image_url=%s,
            category=%s, is_featured=%s
        WHERE id=%s
    """, (name, description, price, image_url, category, is_featured, product_id))
    conn.commit()
    cursor.close()
    conn.close()


def delete_product(product_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE products SET is_active = 0 WHERE id = %s", (product_id,))
    conn.commit()
    cursor.close()
    conn.close()


def get_all_categories():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT category FROM products
        WHERE is_active = 1
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return [row[0] for row in rows]


# ----------------------------------------------------------------
# USERS
# ----------------------------------------------------------------

def get_user_by_email(email):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def get_user_by_id(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def create_user(name, email, password_hash):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (name, email, password_hash)
        VALUES (%s, %s, %s)
    """, (name, email, password_hash))
    conn.commit()
    user_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return user_id


# ----------------------------------------------------------------
# ADMINS
# ----------------------------------------------------------------

def get_admin_by_email(email):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM admins WHERE email = %s", (email,))
    admin = cursor.fetchone()
    cursor.close()
    conn.close()
    return admin


# ----------------------------------------------------------------
# ORDERS
# ----------------------------------------------------------------

def create_order(user_id, full_name, phone, address, total_price,
                 delivery_method='pickup', measurement_method='whatsapp'):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO orders 
            (user_id, full_name, phone, address, total_price,
             delivery_method, measurement_method, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, 'pending_request')
    """, (user_id, full_name, phone, address, total_price,
          delivery_method, measurement_method))
    conn.commit()
    order_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return order_id


def create_order_item(order_id, product_id, quantity, price,
                      chest, shoulder, sleeve_length,
                      neck, full_length, waist):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO order_items
            (order_id, product_id, quantity, price,
             chest, shoulder, sleeve_length, neck, full_length, waist)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (order_id, product_id, quantity, price,
          chest, shoulder, sleeve_length, neck, full_length, waist))
    conn.commit()
    cursor.close()
    conn.close()


def get_all_orders():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT o.*, u.name AS customer_name, u.email AS customer_email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
    """)
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return orders


def get_order_by_id(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT o.*, u.name AS customer_name, u.email AS customer_email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        WHERE o.id = %s
    """, (order_id,))
    order = cursor.fetchone()
    cursor.close()
    conn.close()
    return order


def get_order_items(order_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT oi.*, p.name AS product_name, p.image_url
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = %s
    """, (order_id,))
    items = cursor.fetchall()
    cursor.close()
    conn.close()
    return items


def get_orders_by_user(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM orders
        WHERE user_id = %s
        ORDER BY created_at DESC
    """, (user_id,))
    orders = cursor.fetchall()
    cursor.close()
    conn.close()
    return orders


# Define allowed transitions — no skipping steps
STATUS_TRANSITIONS = {
    'pending_request': ['reviewed', 'cancelled'],
    'reviewed':        ['approved', 'cancelled'],
    'approved':        ['deposit_paid', 'cancelled'],
    'deposit_paid':    ['in_production', 'cancelled'],
    'in_production':   ['ready', 'cancelled'],
    'ready':           ['delivered', 'cancelled'],
    'delivered':       [],
    'cancelled':       []
}


def update_order_status(order_id, status):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Get current status
    cursor.execute("SELECT status FROM orders WHERE id = %s", (order_id,))
    order = cursor.fetchone()

    if not order:
        cursor.close()
        conn.close()
        return False, 'Order not found.'

    current_status = order['status']
    allowed = STATUS_TRANSITIONS.get(current_status, [])

    if status not in allowed:
        cursor.close()
        conn.close()
        return False, f'Cannot move from "{current_status.replace("_", " ")}" to "{status.replace("_", " ")}".'

    cursor.execute("UPDATE orders SET status = %s WHERE id = %s",
                   (status, order_id))
    conn.commit()
    cursor.close()
    conn.close()
    return True, 'Status updated.'


def set_deposit_amount(order_id, deposit_amount):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE orders 
        SET deposit_amount = %s, status = 'approved'
        WHERE id = %s
    """, (deposit_amount, order_id))
    conn.commit()
    cursor.close()
    conn.close()


def mark_deposit_paid(order_id, payment_reference):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE orders
        SET deposit_paid = 1, payment_reference = %s, status = 'deposit_paid'
        WHERE id = %s
    """, (payment_reference, order_id))
    conn.commit()
    cursor.close()
    conn.close()


def update_admin_notes(order_id, notes):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE orders SET admin_notes = %s WHERE id = %s
    """, (notes, order_id))
    conn.commit()
    cursor.close()
    conn.close()


# ----------------------------------------------------------------
# ADMIN DASHBOARD STATS
# ----------------------------------------------------------------

def get_dashboard_stats():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT COUNT(*) AS total FROM products WHERE is_active = 1")
    total_products = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) AS total FROM orders")
    total_orders = cursor.fetchone()['total']

    cursor.execute(
        "SELECT COUNT(*) AS total FROM orders WHERE status = 'pending'")
    pending_orders = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) AS total FROM users")
    total_users = cursor.fetchone()['total']

    cursor.close()
    conn.close()

    return {
        'total_products': total_products,
        'total_orders':   total_orders,
        'pending_orders': pending_orders,
        'total_users':    total_users
    }


def approve_request(order_id, deposit_amount, admin_notes=''):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE orders
        SET status = 'approved',
            deposit_amount = %s,
            admin_notes = %s
        WHERE id = %s
    """, (deposit_amount, admin_notes, order_id))
    conn.commit()
    cursor.close()
    conn.close()


def reject_request(order_id, admin_notes=''):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE orders
        SET status = 'cancelled',
            admin_notes = %s
        WHERE id = %s
    """, (admin_notes, order_id))
    conn.commit()
    cursor.close()
    conn.close()


def get_pending_requests():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT o.*, u.name AS customer_name, u.email AS customer_email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        WHERE o.status = 'pending_request'
        ORDER BY o.created_at DESC
    """)
    requests = cursor.fetchall()
    cursor.close()
    conn.close()
    return requests


def get_approved_order(order_id, user_id):
    """Get an approved order that belongs to this user."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM orders
        WHERE id = %s AND user_id = %s AND status = 'approved'
    """, (order_id, user_id))
    order = cursor.fetchone()
    cursor.close()
    conn.close()
    return order
