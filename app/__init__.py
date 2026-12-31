import os
from flask import Flask
from app.config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    from app.blueprints.main import main_bp
    from app.blueprints.auth import auth_bp
    from app.blueprints.cart import cart_bp
    from app.blueprints.orders import orders_bp
    from app.blueprints.admin import admin_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp,   url_prefix='/auth')
    app.register_blueprint(cart_bp,   url_prefix='/cart')
    app.register_blueprint(orders_bp, url_prefix='/orders')
    app.register_blueprint(admin_bp,  url_prefix='/admin')

    @app.context_processor
    def inject_globals():
        from flask import session
        cart = session.get('cart', {})
        count = sum(item['quantity'] for item in cart.values())
        return dict(
            cart_count=count,
            whatsapp_number=app.config.get('WHATSAPP_NUMBER', '2348000000000')
        )

    @app.before_request
    def block_user_from_admin():

        from flask import request, session, redirect, url_for, flash
        if request.path.startswith('/admin'):
            if session.get('user_id') and not session.get('admin_id'):
                flash('You do not have permission to access that page.', 'error')
            return redirect(url_for('main.home'))

    return app
