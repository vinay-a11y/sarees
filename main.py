from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from flask_cors import CORS
import sqlite3
import hashlib
import os
from datetime import datetime
import json

app = Flask(__name__)
app.secret_key = 'shiptorockscollection-secret-key-2025'
CORS(app)

# Database initialization
def init_db():
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            phone TEXT,
            address TEXT,
            role TEXT DEFAULT 'customer',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image_url TEXT,
            category TEXT,
            fabric TEXT,
            color TEXT,
            stock INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            total_amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            shipping_address TEXT,
            phone TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Order items table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            product_id INTEGER,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Insert sample products if table is empty
    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        sample_products = [
            ('Royal Banarasi Silk Saree', 'Exquisite handwoven Banarasi silk saree with intricate gold zari work and traditional motifs', 4500.00, '/placeholder.svg?height=500&width=400', 'Traditional', 'Banarasi Silk', 'Deep Red', 8),
            ('Premium Kanjivaram Silk Saree', 'Authentic Kanjivaram silk saree with temple border design and rich color combination', 5200.00, '/placeholder.svg?height=500&width=400', 'Traditional', 'Kanjivaram Silk', 'Royal Blue', 6),
            ('Designer Georgette Party Saree', 'Contemporary georgette saree with sequin work perfect for evening parties', 2800.00, '/placeholder.svg?height=500&width=400', 'Party Wear', 'Georgette', 'Blush Pink', 12),
            ('Handloom Cotton Saree', 'Comfortable pure cotton handloom saree with traditional block prints', 1200.00, '/placeholder.svg?height=500&width=400', 'Casual', 'Cotton', 'Forest Green', 15),
            ('Chiffon Designer Saree', 'Trendy chiffon saree with modern digital prints and lightweight fabric', 2200.00, '/placeholder.svg?height=500&width=400', 'Designer', 'Chiffon', 'Lavender', 10),
            ('Tussar Silk Heritage Saree', 'Premium Tussar silk saree with hand-painted Madhubani motifs', 3800.00, '/placeholder.svg?height=500&width=400', 'Traditional', 'Tussar Silk', 'Golden Yellow', 5),
            ('Net Embroidered Bridal Saree', 'Luxurious net saree with heavy embroidery and stone work for special occasions', 6500.00, '/placeholder.svg?height=500&width=400', 'Bridal', 'Net', 'Midnight Black', 4),
            ('Linen Casual Saree', 'Eco-friendly linen saree perfect for daily wear with subtle border design', 1800.00, '/placeholder.svg?height=500&width=400', 'Casual', 'Linen', 'Off White', 20),
            ('Organza Festive Saree', 'Shimmering organza saree with gold thread work ideal for festivals', 3200.00, '/placeholder.svg?height=500&width=400', 'Festive', 'Organza', 'Sunset Orange', 8),
            ('Chanderi Silk Saree', 'Traditional Chanderi silk saree with delicate zari border and lightweight feel', 2900.00, '/placeholder.svg?height=500&width=400', 'Traditional', 'Chanderi Silk', 'Teal Blue', 7)
        ]
        
        cursor.executemany('''
            INSERT INTO products (name, description, price, image_url, category, fabric, color, stock)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_products)
    
    # Create admin user if not exists
    cursor.execute('SELECT COUNT(*) FROM users WHERE role = "admin"')
    if cursor.fetchone()[0] == 0:
        admin_password = hashlib.sha256('admin123'.encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, email, password, role)
            VALUES (?, ?, ?, ?)
        ''', ('admin', 'admin@shiptorockscollection.com', admin_password, 'admin'))
    
    conn.commit()
    conn.close()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/products')
def products():
    return render_template('products.html')

@app.route('/product-details/<int:product_id>')
def product_details(product_id):
    return render_template('product-details.html', product_id=product_id)

@app.route('/cart')
def cart():
    return render_template('cart.html')

@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('orders.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/admin')
def admin():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin.html')

# API Routes
@app.route('/api/products')
def api_products():
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products ORDER BY created_at DESC')
    products = cursor.fetchall()
    conn.close()
    
    products_list = []
    for product in products:
        products_list.append({
            'id': product[0],
            'name': product[1],
            'description': product[2],
            'price': product[3],
            'image_url': product[4],
            'category': product[5],
            'fabric': product[6],
            'color': product[7],
            'stock': product[8]
        })
    
    return jsonify(products_list)

@app.route('/api/product/<int:product_id>')
def api_product(product_id):
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
    product = cursor.fetchone()
    conn.close()
    
    if product:
        return jsonify({
            'id': product[0],
            'name': product[1],
            'description': product[2],
            'price': product[3],
            'image_url': product[4],
            'category': product[5],
            'fabric': product[6],
            'color': product[7],
            'stock': product[8]
        })
    return jsonify({'error': 'Product not found'}), 404

@app.route('/api/register', methods=['POST'])
def api_register():
    data = request.json
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    phone = data.get('phone', '')
    address = data.get('address', '')
    
    if not username or not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Hash password
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO users (username, email, password, phone, address)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, email, hashed_password, phone, address))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        
        session['user_id'] = user_id
        session['username'] = username
        session['role'] = 'customer'
        
        return jsonify({'success': True, 'message': 'Registration successful'})
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'error': 'Username or email already exists'}), 400

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    
    if not email or not password:
        return jsonify({'error': 'Missing email or password'}), 400
    
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    cursor.execute('SELECT id, username, role FROM users WHERE email = ? AND password = ?', 
                   (email, hashed_password))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        session['user_id'] = user[0]
        session['username'] = user[1]
        session['role'] = user[2]
        return jsonify({'success': True, 'role': user[2], 'username': user[1]})
    else:
        return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({'success': True})

@app.route('/api/place-order', methods=['POST'])
def api_place_order():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    data = request.json
    cart_items = data.get('items', [])
    shipping_address = data.get('shipping_address', '')
    phone = data.get('phone', '')
    
    if not cart_items:
        return jsonify({'error': 'No items in cart'}), 400
    
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    
    # Calculate total
    total_amount = 0
    for item in cart_items:
        total_amount += item['price'] * item['quantity']
    
    # Create order
    cursor.execute('''
        INSERT INTO orders (user_id, total_amount, shipping_address, phone)
        VALUES (?, ?, ?, ?)
    ''', (session['user_id'], total_amount, shipping_address, phone))
    
    order_id = cursor.lastrowid
    
    # Add order items
    for item in cart_items:
        cursor.execute('''
            INSERT INTO order_items (order_id, product_id, quantity, price)
            VALUES (?, ?, ?, ?)
        ''', (order_id, item['id'], item['quantity'], item['price']))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'order_id': order_id})

@app.route('/api/orders')
def api_orders():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT o.id, o.total_amount, o.status, o.created_at,
               GROUP_CONCAT(p.name || ' (x' || oi.quantity || ')') as items
        FROM orders o
        LEFT JOIN order_items oi ON o.id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.id
        WHERE o.user_id = ?
        GROUP BY o.id
        ORDER BY o.created_at DESC
    ''', (session['user_id'],))
    
    orders = cursor.fetchall()
    conn.close()
    
    orders_list = []
    for order in orders:
        orders_list.append({
            'id': order[0],
            'total_amount': order[1],
            'status': order[2],
            'created_at': order[3],
            'items': order[4] if order[4] else 'No items'
        })
    
    return jsonify(orders_list)

@app.route('/api/admin/orders')
def api_admin_orders():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT o.id, u.username, u.email, o.total_amount, o.status, o.created_at,
               o.shipping_address, o.phone,
               GROUP_CONCAT(p.name || ' (x' || oi.quantity || ')') as items
        FROM orders o
        LEFT JOIN users u ON o.user_id = u.id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.id
        GROUP BY o.id
        ORDER BY o.created_at DESC
    ''')
    
    orders = cursor.fetchall()
    conn.close()
    
    orders_list = []
    for order in orders:
        orders_list.append({
            'id': order[0],
            'customer_name': order[1],
            'customer_email': order[2],
            'total_amount': order[3],
            'status': order[4],
            'created_at': order[5],
            'shipping_address': order[6],
            'phone': order[7],
            'items': order[8] if order[8] else 'No items'
        })
    
    return jsonify(orders_list)

@app.route('/api/admin/update-order-status', methods=['POST'])
def api_update_order_status():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.json
    order_id = data.get('order_id')
    status = data.get('status')
    
    conn = sqlite3.connect('saree_store.db')
    cursor = conn.cursor()
    cursor.execute('UPDATE orders SET status = ? WHERE id = ?', (status, order_id))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
