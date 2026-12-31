from flask import render_template, request, redirect, url_for, session, flash, jsonify
from app.blueprints.cart import cart_bp
from app.models.db import get_product_by_id


def get_cart():
    """Return cart from session. Cart structure:
       { 'product_id_str': { 'name', 'price', 'image_url', 'quantity' } }
    """
    return session.get('cart', {})


def save_cart(cart):
    session['cart'] = cart
    session.modified = True


@cart_bp.route('/')
def view_cart():
    cart = get_cart()
    total = sum(item['price'] * item['quantity'] for item in cart.values())
    return render_template('cart.html', cart=cart, total=total)


@cart_bp.route('/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    product = get_product_by_id(product_id)
    if not product:
        flash('Product not found.', 'error')
        return redirect(url_for('main.shop'))

    cart = get_cart()
    key = str(product_id)

    if key in cart:
        cart[key]['quantity'] += 1
    else:
        cart[key] = {
            'name':      product['name'],
            'price':     float(product['price']),
            'image_url': product['image_url'],
            'quantity':  1
        }

    save_cart(cart)
    flash(f"'{product['name']}' added to cart.", 'success')
    return redirect(request.referrer or url_for('main.shop'))


@cart_bp.route('/update/<product_id>', methods=['POST'])
def update_cart(product_id):
    cart = get_cart()
    quantity = int(request.form.get('quantity', 1))

    if product_id in cart:
        if quantity < 1:
            cart.pop(product_id)
        else:
            cart[product_id]['quantity'] = quantity

    save_cart(cart)
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/remove/<product_id>', methods=['POST'])
def remove_from_cart(product_id):
    cart = get_cart()
    cart.pop(product_id, None)
    save_cart(cart)
    flash('Item removed from cart.', 'success')
    return redirect(url_for('cart.view_cart'))


@cart_bp.route('/clear', methods=['POST'])
def clear_cart():
    session.pop('cart', None)
    return redirect(url_for('cart.view_cart'))
