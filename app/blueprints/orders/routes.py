import hmac
import hashlib
import requests as http_requests
from flask import render_template, request, redirect, url_for, session, flash, current_app, abort
from app.blueprints.orders import orders_bp
from app.models.db import (create_order, create_order_item,
                           get_order_by_id, get_order_items,
                           get_orders_by_user, get_approved_order,
                           mark_deposit_paid)


def login_required(f):
    from functools import wraps

    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to place an order.', 'error')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated


@orders_bp.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    cart = session.get('cart', {})

    if not cart:
        flash('Your cart is empty.', 'error')
        return redirect(url_for('cart.view_cart'))

    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        delivery_method = request.form.get('delivery_method', 'pickup')
        measurement_method = request.form.get('measurement_method', 'whatsapp')

        if not full_name or not phone or not address:
            flash('Please fill in all delivery details.', 'error')
            return render_template('checkout.html', cart=cart)

        total = sum(item['price'] * item['quantity'] for item in cart.values())

        order_id = create_order(
            user_id=session['user_id'],
            full_name=full_name,
            phone=phone,
            address=address,
            total_price=total,
            delivery_method=delivery_method,
            measurement_method=measurement_method
        )

        for product_id, item in cart.items():
            prefix = f"measurements_{product_id}_"
            create_order_item(
                order_id=order_id,
                product_id=int(product_id),
                quantity=item['quantity'],
                price=item['price'],
                chest=request.form.get(prefix + 'chest') or None,
                shoulder=request.form.get(prefix + 'shoulder') or None,
                sleeve_length=request.form.get(
                    prefix + 'sleeve_length') or None,
                neck=request.form.get(prefix + 'neck') or None,
                full_length=request.form.get(prefix + 'full_length') or None,
                waist=request.form.get(prefix + 'waist') or None,
            )

        session.pop('cart', None)

        flash('Your outfit request has been submitted! We will review it and get back to you shortly.', 'success')
        return redirect(url_for('orders.order_confirmation', order_id=order_id))

    return render_template('checkout.html', cart=cart)


@orders_bp.route('/confirmation/<int:order_id>')
@login_required
def order_confirmation(order_id):
    order = get_order_by_id(order_id)
    items = get_order_items(order_id)

    if not order or order['user_id'] != session['user_id']:
        flash('Order not found.', 'error')
        return redirect(url_for('main.home'))

    return render_template('order_confirmation.html', order=order, items=items)


@orders_bp.route('/my-orders')
@login_required
def my_orders():
    orders = get_orders_by_user(session['user_id'])
    return render_template('my_orders.html', orders=orders)


# ----------------------------------------------------------------
# Payment — Pay Deposit
# ----------------------------------------------------------------

@orders_bp.route('/pay/<int:order_id>')
@login_required
def pay_deposit(order_id):
    """Show the pay deposit page for an approved order."""
    order = get_approved_order(order_id, session['user_id'])

    if not order:
        flash('This order is not available for payment.', 'error')
        return redirect(url_for('orders.my_orders'))

    paystack_public_key = current_app.config['PAYSTACK_PUBLIC_KEY']
    return render_template('pay_deposit.html',
                           order=order,
                           paystack_public_key=paystack_public_key)


@orders_bp.route('/verify/<int:order_id>')
@login_required
def verify_payment(order_id):
    """Paystack redirects here after payment. We verify with their API."""
    reference = request.args.get('reference')

    if not reference:
        flash('Invalid payment reference.', 'error')
        return redirect(url_for('orders.my_orders'))

    # Verify with Paystack API
    secret_key = current_app.config['PAYSTACK_SECRET_KEY']
    headers = {'Authorization': f'Bearer {secret_key}'}
    response = http_requests.get(
        f'https://api.paystack.co/transaction/verify/{reference}',
        headers=headers
    )

    if response.status_code != 200:
        flash('Payment verification failed. Please contact support.', 'error')
        return redirect(url_for('orders.my_orders'))

    data = response.json()

    # Check if payment was successful
    if data['data']['status'] != 'success':
        flash('Payment was not successful. Please try again.', 'error')
        return redirect(url_for('orders.pay_deposit', order_id=order_id))

    # Check amount paid matches deposit amount
    order = get_order_by_id(order_id)
    amount_paid_ngn = data['data']['amount'] / 100  # Paystack uses kobo

    if float(amount_paid_ngn) < float(order['deposit_amount']):
        flash('Payment amount does not match deposit required.', 'error')
        return redirect(url_for('orders.my_orders'))

    # All good — mark deposit as paid
    mark_deposit_paid(order_id, reference)

    flash('Payment confirmed! Your outfit is now in production.', 'success')
    return redirect(url_for('orders.order_confirmation', order_id=order_id))
