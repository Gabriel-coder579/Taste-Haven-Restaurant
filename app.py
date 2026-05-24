from flask import Flask, request, jsonify, session
from flask_cors import CORS
from functools import wraps
import json
import os
from datetime import datetime

# Initialize Flask to serve static files from the root directory
app = Flask(__name__, static_folder='.', static_url_path='')

# Enable CORS with credentials support so login sessions (cookies) work properly
CORS(app, supports_credentials=True)

# --- SECURITY & CONFIGURATION ---
# Secret key is required to encrypt user sessions safely
app.secret_key = os.environ.get("SECRET_KEY", "super_secret_restaurant_key")
# Admin password (In production, use an environment variable)
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# --- DATABASE FILES ---
BOOKINGS_FILE = 'bookings.json'
ORDERS_FILE = 'orders.json'

# --- HELPER FUNCTIONS ---
def read_json(file_path):
    """Reads data from a JSON file. Returns an empty list if it doesn't exist."""
    if not os.path.exists(file_path):
        return []
    with open(file_path, 'r') as file:
        return json.load(file)

def save_json(file_path, data):
    """Saves data to a JSON file with nice formatting."""
    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)

# --- AUTHENTICATION DECORATOR ---
def login_required(f):
    """Protects routes by checking if the admin is logged into the session."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get("admin_logged_in"):
            return jsonify({"error": "Unauthorized. Please log in."}), 401
        return f(*args, **kwargs)
    return decorated

# --- PAGE ROUTING (To fix Render 404 errors) ---
@app.route('/')
def serve_index():
    return app.send_static_file('index.html')

@app.route('/admin.html')
def serve_admin():
    return app.send_static_file('admin.html')

@app.route('/payment.html')
def serve_payment():
    return app.send_static_file('payment.html')

# --- ADMIN AUTH API ---
@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    """Checks the submitted password and creates a session if correct."""
    data = request.json
    if data.get("password") == ADMIN_PASSWORD:
        session["admin_logged_in"] = True
        return jsonify({"message": "Login successful"}), 200
    return jsonify({"error": "Invalid password"}), 401

@app.route('/api/admin/logout', methods=['POST'])
def admin_logout():
    """Clears the admin session."""
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200

# --- BOOKINGS API ---
@app.route('/api/bookings', methods=['GET'])
@login_required
def get_bookings():
    """Admin ONLY: Fetch all active table reservations."""
    return jsonify(read_json(BOOKINGS_FILE))

@app.route('/api/bookings', methods=['POST'])
def add_booking():
    """Public: Allows customers to create a new reservation."""
    data = request.json
    bookings = read_json(BOOKINGS_FILE)

    new_booking = {
        "id": len(bookings) + 1,
        "customer_name": data.get('name'),
        "time": data.get('datetime'),
        "people": data.get('guests'),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    bookings.append(new_booking)
    save_json(BOOKINGS_FILE, bookings)
    return jsonify({"message": "Booking successful!", "id": new_booking['id']}), 201

@app.route('/api/bookings/<int:booking_id>', methods=['DELETE'])
@login_required
def delete_booking(booking_id):
    """Admin ONLY: Mark a reservation as completed/deleted."""
    bookings = read_json(BOOKINGS_FILE)
    updated_bookings = [b for b in bookings if b['id'] != booking_id]
    
    if len(bookings) == len(updated_bookings):
        return jsonify({"message": "Booking not found"}), 404
        
    save_json(BOOKINGS_FILE, updated_bookings)
    return jsonify({"message": "Booking deleted"}), 200

# --- ORDERS API ---
@app.route('/api/orders', methods=['POST'])
def add_order():
    """Public: Receives paid food orders and saves them for the kitchen."""
    data = request.json
    orders = read_json(ORDERS_FILE)
    
    new_order = {
        "id": len(orders) + 1,
        "table": data.get('table'),
        "items": data.get('items'),
        "total": data.get('total'),
        "status": "Preparing",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    orders.append(new_order)
    save_json(ORDERS_FILE, orders)
    
    print(f"--- NEW ORDER RECEIVED FOR TABLE {new_order['table']} ---")
    return jsonify({"message": "Order received by the kitchen!"}), 201

if __name__ == '__main__':
    # Start the server on port 5000
    app.run(debug=True, port=5000)