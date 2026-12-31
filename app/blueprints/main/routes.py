from flask import render_template, request
from app.blueprints.main import main_bp
from app.models.db import get_all_products, get_featured_products, get_product_by_id, get_all_categories, get_products_by_category


@main_bp.route('/')
def home():
    featured = get_featured_products()
    return render_template('home.html', products=featured)


@main_bp.route('/shop')
def shop():
    category = request.args.get('category', '')
    categories = get_all_categories()

    if category:
        products = get_products_by_category(category)
    else:
        products = get_all_products()

    return render_template('shop.html',
                           products=products,
                           categories=categories,
                           active_category=category)


@main_bp.route('/product/<int:product_id>')
def product(product_id):
    item = get_product_by_id(product_id)
    if not item:
        return render_template('404.html'), 404
    return render_template('product.html', product=item)


@main_bp.route('/about')
def about():
    return render_template('about.html')
