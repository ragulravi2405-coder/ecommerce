from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_pymongo import PyMongo
from werkzeug.security import generate_password_hash, check_password_hash
from bson.objectid import ObjectId
from datetime import datetime
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'supersecretkey123')
app.config["MONGO_URI"] = "mongodb+srv://<db_usernamerahul2005>:<rahul123>@cluster0.juxbxq8.mongodb.net/?appName=Cluster0"

mongo = PyMongo(app)

# ─── Helpers ────────────────────────────────────────────────────────────────

def login_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

# ─── Public Routes ───────────────────────────────────────────────────────────

@app.route('/')
def index():
    products = list(mongo.db.products.find())
    for p in products:
        p['_id'] = str(p['_id'])
    return render_template('index.html', products=products)

@app.route('/product/<product_id>')
def product_detail(product_id):
    product = mongo.db.products.find_one({'_id': ObjectId(product_id)})
    if not product:
        flash('Product not found', 'error')
        return redirect(url_for('index'))
    product['_id'] = str(product['_id'])
    return render_template('product_detail.html', product=product)

# ─── Auth Routes ─────────────────────────────────────────────────────────────

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        if not name or not email or not password:
            flash('All fields are required', 'error')
            return render_template('auth.html', mode='register')
        if mongo.db.users.find_one({'email': email}):
            flash('Email already registered', 'error')
            return render_template('auth.html', mode='register')
        mongo.db.users.insert_one({
            'name': name,
            'email': email,
            'password': generate_password_hash(password),
            'is_admin': False,
            'created_at': datetime.utcnow()
        })
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    return render_template('auth.html', mode='register')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = mongo.db.users.find_one({'email': email})
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['user_name'] = user['name']
            session['is_admin'] = user.get('is_admin', False)
            flash(f"Welcome back, {user['name']}!", 'success')
            if user.get('is_admin'):
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('index'))
        flash('Invalid email or password', 'error')
    return render_template('auth.html', mode='login')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

# ─── Cart Routes ─────────────────────────────────────────────────────────────

@app.route('/cart')
@login_required
def cart():
    cart_items = session.get('cart', [])
    products = []
    total = 0
    for item in cart_items:
        p = mongo.db.products.find_one({'_id': ObjectId(item['product_id'])})
        if p:
            p['_id'] = str(p['_id'])
            p['qty'] = item['qty']
            p['subtotal'] = p['price'] * item['qty']
            total += p['subtotal']
            products.append(p)
    return render_template('cart.html', products=products, total=total)

@app.route('/cart/add/<product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    qty = int(request.form.get('qty', 1))
    cart = session.get('cart', [])
    for item in cart:
        if item['product_id'] == product_id:
            item['qty'] += qty
            session['cart'] = cart
            flash('Cart updated', 'success')
            return redirect(url_for('cart'))
    cart.append({'product_id': product_id, 'qty': qty})
    session['cart'] = cart
    flash('Added to cart', 'success')
    return redirect(url_for('cart'))

@app.route('/cart/remove/<product_id>')
@login_required
def remove_from_cart(product_id):
    cart = session.get('cart', [])
    session['cart'] = [i for i in cart if i['product_id'] != product_id]
    flash('Item removed', 'success')
    return redirect(url_for('cart'))

@app.route('/cart/count')
def cart_count():
    cart = session.get('cart', [])
    return jsonify({'count': sum(i['qty'] for i in cart)})

# ─── Admin Auth ───────────────────────────────────────────────────────────────

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        user = mongo.db.users.find_one({'email': email, 'is_admin': True})
        if user and check_password_hash(user['password'], password):
            session['user_id'] = str(user['_id'])
            session['user_name'] = user['name']
            session['is_admin'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials', 'error')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

# ─── Admin Panel ──────────────────────────────────────────────────────────────

@app.route('/admin')
@admin_required
def admin_dashboard():
    products_count = mongo.db.products.count_documents({})
    users_count = mongo.db.users.count_documents({'is_admin': False})
    products = list(mongo.db.products.find())
    for p in products:
        p['_id'] = str(p['_id'])
    return render_template('admin_dashboard.html',
                           products=products,
                           products_count=products_count,
                           users_count=users_count)

@app.route('/admin/product/add', methods=['GET', 'POST'])
@admin_required
def admin_add_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        price = float(request.form.get('price', 0))
        description = request.form.get('description', '').strip()
        category = request.form.get('category', '').strip()
        stock = int(request.form.get('stock', 0))
        image_url = request.form.get('image_url', '').strip()
        if not name or price <= 0:
            flash('Name and price are required', 'error')
            return render_template('admin_product_form.html', mode='add', product=None)
        mongo.db.products.insert_one({
            'name': name,
            'price': price,
            'description': description,
            'category': category,
            'stock': stock,
            'image_url': image_url or 'https://via.placeholder.com/400x300?text=' + name,
            'created_at': datetime.utcnow()
        })
        flash('Product added successfully', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin_product_form.html', mode='add', product=None)

@app.route('/admin/product/edit/<product_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_product(product_id):
    product = mongo.db.products.find_one({'_id': ObjectId(product_id)})
    if not product:
        flash('Product not found', 'error')
        return redirect(url_for('admin_dashboard'))
    product['_id'] = str(product['_id'])
    if request.method == 'POST':
        update = {
            'name': request.form.get('name', '').strip(),
            'price': float(request.form.get('price', 0)),
            'description': request.form.get('description', '').strip(),
            'category': request.form.get('category', '').strip(),
            'stock': int(request.form.get('stock', 0)),
            'image_url': request.form.get('image_url', '').strip(),
            'updated_at': datetime.utcnow()
        }
        mongo.db.products.update_one({'_id': ObjectId(product_id)}, {'$set': update})
        flash('Product updated successfully', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('admin_product_form.html', mode='edit', product=product)

@app.route('/admin/product/delete/<product_id>', methods=['POST'])
@admin_required
def admin_delete_product(product_id):
    mongo.db.products.delete_one({'_id': ObjectId(product_id)})
    flash('Product deleted', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/users')
@admin_required
def admin_users():
    users = list(mongo.db.users.find({'is_admin': False}))
    for u in users:
        u['_id'] = str(u['_id'])
    return render_template('admin_users.html', users=users)

# ─── Seed Admin ───────────────────────────────────────────────────────────────

@app.route('/setup-admin')
def setup_admin():
    if mongo.db.users.find_one({'is_admin': True}):
        return 'Admin already exists. Login at /admin/login'
    mongo.db.users.insert_one({
        'name': 'Admin',
        'email': 'admin@shop.com',
        'password': generate_password_hash('admin123'),
        'is_admin': True,
        'created_at': datetime.utcnow()
    })
    return 'Admin created! Email: admin@shop.com | Password: admin123 — <a href="/admin/login">Login</a>'

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
